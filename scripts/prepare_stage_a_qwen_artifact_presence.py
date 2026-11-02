#!/usr/bin/env python3
"""Freeze the separately versioned artifact-presence prompt tree on T7."""

import prepare_stage_a_qwen_artifact as base


base.SOURCE = base.REPO / 'prompts/stage-a-qwen-artifact-presence-v1'
base.DEST = base.Path('/Volumes/T7/aegis-360-items/build/stage-a-qwen-artifact-presence-prompt-v1')
base.MANIFEST = base.REPO / 'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'
base.EXPECTED = {
    'prompt.txt': 'd166d781ccdb78937484702a7d2dc5f59614b2b93017543fb901e4bc8f55511b',
    'raw-observation-schema.json': '8f828cf5d8c3ae767d91fb71a3c890691b17d01ce8ebf4e8b2d65f117c0b6000',
}


if __name__ == '__main__':
    base.main()
