import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_handoff  # noqa: E402
from check_handoff import (
    MAX_HANDOFF_LINES,
    MAX_STATUS_LINES,
    REQUIRED_HEADINGS,
    parse_handoff,
    requires_handoff_update,
    validate_status,
)


def valid_document() -> str:
    headings = "\n\n".join(
        f"{heading}\n\nContent."
        + ("\n\n```sh\ntrue\n```" if heading == "## Next commands" else "")
        for heading in REQUIRED_HEADINGS
    )
    return (
        "# Current handoff\n\n"
        "Updated: 2026-07-26T12:00:00+08:00\n"
        "Repository: aegis-360\n"
        "Branch: main\n"
        "Baseline commit: deadbeef\n"
        "Remote status: unknown\n"
        "Working tree at checkpoint: clean\n\n"
        f"{headings}\n"
    )


class HandoffContractTests(unittest.TestCase):
    def test_complete_vendor_neutral_document_passes_content_validation(self):
        metadata, errors = parse_handoff(valid_document())
        self.assertFalse(errors)
        self.assertEqual(metadata["Repository"], "aegis-360")

    def test_missing_heading_and_shell_command_fail(self):
        document = valid_document().replace(
            "## Pending\n\nContent.\n\n", ""
        ).replace("```sh\ntrue\n```", "true")
        _, errors = parse_handoff(document)
        self.assertIn("missing heading: ## Pending", errors)
        self.assertIn("Next commands must contain a sh code fence", errors)

    def test_absolute_paths_and_chat_dependencies_fail(self):
        document = valid_document().replace(
            "## Objective\n\nContent.",
            "## Objective\n\nSee the previous conversation and /Users/alice/file.",
        )
        _, errors = parse_handoff(document)
        self.assertTrue(any("absolute macOS user path" in error for error in errors))
        self.assertTrue(any("prior-chat dependency" in error for error in errors))

    def test_significant_change_requires_current_handoff_in_same_diff(self):
        self.assertTrue(requires_handoff_update(["src/aegis360/so3.py"]))
        self.assertTrue(requires_handoff_update(["docs/README.md"]))
        self.assertFalse(requires_handoff_update([
            "src/aegis360/so3.py",
            "docs/handoff/current.md",
        ]))
        self.assertFalse(requires_handoff_update(["LICENSE"]))

    def test_current_documents_reject_embedded_history_and_unbounded_growth(self):
        handoff = valid_document().replace(
            "## Pending\n", "## History\n\nOld checkpoint.\n\n## Pending\n"
        )
        _, handoff_errors = parse_handoff(handoff)
        self.assertTrue(any("history or timeline" in error for error in handoff_errors))

        oversized_handoff = valid_document() + ("filler\n" * MAX_HANDOFF_LINES)
        _, oversized_errors = parse_handoff(oversized_handoff)
        self.assertTrue(any("exceeds" in error for error in oversized_errors))

        status_errors = validate_status(
            "# Project status\n\n## Timeline\n\nOld checkpoint.\n"
        )
        self.assertTrue(any("history or timeline" in error for error in status_errors))

        oversized_status = "# Project status\n" + ("filler\n" * MAX_STATUS_LINES)
        self.assertTrue(any("exceeds" in error for error in validate_status(oversized_status)))


class BranchLifecycleTests(unittest.TestCase):
    """Run the validator against real repositories in each checkout state."""

    HEAD = "agent/issue-1"
    MISMATCH = "Branch metadata does not match the checked-out branch"

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve() / "aegis-360"
        self.handoff = self.root / "docs/handoff/current.md"
        self.handoff.parent.mkdir(parents=True)
        environment = {
            key: value for key, value in os.environ.items()
            if not key.startswith("GIT_") and key != "GITHUB_HEAD_REF"
        }
        environment.update(
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
            GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.invalid",
            GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.invalid",
        )
        for patch in (
            mock.patch.dict(os.environ, environment, clear=True),
            mock.patch.object(check_handoff, "ROOT", self.root),
        ):
            patch.start()
            self.addCleanup(patch.stop)
        self.git("init", "-q", "-b", "main")
        (self.root / "seed.txt").write_text("seed\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "seed")
        self.base = self.commit_handoff("main", self.sha())

    def git(self, *arguments):
        return subprocess.run(
            ["git", *arguments], cwd=self.root, text=True, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.strip()

    def sha(self):
        return self.git("rev-parse", "HEAD")

    def write_handoff(self, branch, baseline):
        self.handoff.write_text(
            valid_document()
            .replace("Branch: main", f"Branch: {branch}")
            .replace("deadbeef", baseline),
            encoding="utf-8",
        )

    def commit_handoff(self, branch, baseline):
        self.write_handoff(branch, baseline)
        self.git("add", "-A")
        self.git("commit", "-qm", f"checkpoint {branch}")
        return self.sha()

    def pull_request(self, recorded=HEAD, *, branch_only_baseline=False):
        """Create a two-commit head branch that diverges from main."""
        self.git("switch", "-qc", self.HEAD)
        (self.root / "work.txt").write_text("work\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "work")
        self.commit_handoff(
            recorded, self.sha() if branch_only_baseline else self.base)
        self.git("switch", "-q", "main")
        (self.root / "other.txt").write_text("other\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "main moves on")
        self.base_ref = self.sha()

    def checkout_like_actions(self):
        """Detach at the synthetic merge commit, as refs/pull/N/merge does."""
        self.git("checkout", "-q", "--detach", "main")
        self.git("merge", "-q", "--no-ff", "--no-edit", self.HEAD)
        self.assertEqual(self.git("branch", "--show-current"), "")

    def merge(self, method):
        self.git("switch", "-q", "main")
        if method == "merge":
            self.git("merge", "-q", "--no-ff", "--no-edit", self.HEAD)
        elif method == "squash":
            self.git("merge", "-q", "--squash", self.HEAD)
            self.git("commit", "-qm", "squashed")
        else:
            self.git("cherry-pick", f"{self.base}..{self.HEAD}")

    def validate(self, *, base_ref=None, head_ref=None):
        metadata, errors = parse_handoff(self.handoff.read_text(encoding="utf-8"))
        self.assertEqual(errors, [])
        environment = {} if head_ref is None else {"GITHUB_HEAD_REF": head_ref}
        output = io.StringIO()
        with mock.patch.dict(os.environ, environment), \
                contextlib.redirect_stdout(output):
            errors = check_handoff.validate_repository(metadata, base_ref)
        self.output = output.getvalue()
        return errors

    def assert_mismatch(self, errors):
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(self.MISMATCH, errors[0])

    def test_named_branch_accepts_match_and_rejects_mismatch(self):
        self.assertEqual(self.validate(), [])
        self.git("switch", "-qc", "topic")
        self.assert_mismatch(self.validate())
        self.commit_handoff("topic", self.base)
        self.assertEqual(self.validate(), [])

    def test_named_branch_ignores_github_head_ref(self):
        self.git("switch", "-qc", "topic")
        self.assert_mismatch(self.validate(head_ref="main"))
        self.commit_handoff("topic", self.base)
        self.assertEqual(self.validate(head_ref=self.HEAD), [])

    def test_detached_pull_request_uses_github_head_ref(self):
        self.pull_request()
        self.checkout_like_actions()
        self.assertEqual(self.validate(head_ref=self.HEAD), [])
        self.assertEqual(
            self.validate(head_ref=self.HEAD, base_ref=self.base_ref), [])

    def test_detached_pull_request_still_rejects_wrong_branch(self):
        self.pull_request(recorded="agent/other")
        self.checkout_like_actions()
        self.assert_mismatch(self.validate(head_ref=self.HEAD))

    def test_pull_request_head_named_main_stays_strict(self):
        # A fork can open a pull request from its own main branch.
        self.pull_request(recorded="agent/other")
        self.checkout_like_actions()
        self.assert_mismatch(self.validate(head_ref="main"))

    def test_detached_head_without_a_branch_name_is_an_explicit_error(self):
        self.git("checkout", "-q", "--detach")
        for head_ref in (None, ""):
            with self.subTest(head_ref=head_ref):
                errors = self.validate(head_ref=head_ref)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("HEAD is detached", errors[0])

    def test_main_accepts_inherited_checkpoint_after_every_merge_method(self):
        self.pull_request()
        for method in ("merge", "squash", "rebase"):
            with self.subTest(method=method):
                self.git("switch", "-q", "main")
                self.git("reset", "-q", "--hard", self.base_ref)
                self.merge(method)
                self.assertEqual(
                    self.validate(head_ref="", base_ref=self.base_ref), [])
                self.assertIn(f"inherited from '{self.HEAD}'", self.output)

    def test_checkpoint_edited_on_main_must_name_main(self):
        self.pull_request()
        self.merge("merge")
        self.handoff.write_text(
            self.handoff.read_text(encoding="utf-8") + "Edited.\n", encoding="utf-8")
        self.assert_mismatch(self.validate())
        self.git("add", "-A")
        self.assert_mismatch(self.validate())
        self.write_handoff("main", self.base)
        self.assertEqual(self.validate(), [])

    def test_branch_only_baseline_is_rejected_before_squash_breaks_main(self):
        self.pull_request(branch_only_baseline=True)
        self.checkout_like_actions()
        errors = self.validate(head_ref=self.HEAD, base_ref=self.base_ref)
        self.assertEqual(
            errors,
            ["Baseline commit must already be on the pull request's base branch"])
        self.merge("squash")
        self.assertEqual(
            self.validate(base_ref=self.base_ref),
            ["Baseline commit is not an ancestor of HEAD"])

    def test_push_to_main_may_use_a_baseline_from_the_same_push(self):
        (self.root / "work.txt").write_text("work\n", encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-qm", "work")
        self.commit_handoff("main", self.sha())
        self.assertEqual(self.validate(base_ref=self.base), [])


if __name__ == "__main__":
    unittest.main()
