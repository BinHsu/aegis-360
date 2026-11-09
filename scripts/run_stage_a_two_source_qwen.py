#!/usr/bin/env python3
"""One bounded invocation of unchanged Stage A prompts on the frozen holdout."""
import hashlib,json,sys
import run_stage_a_qwen_crossview_pilot_one as relation
import run_stage_a_qwen_artifact as artifact
ROOT=relation.ROOT
STAGE=ROOT/'build/stage-a-two-source-nov09'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 case,question,serial=sys.argv[1:]
 if case not in [f'case-{n:02d}' for n in range(1,6)] or question not in ('relation','artifact') or serial not in ('first','repeat'):raise SystemExit('invalid invocation')
 manifest=STAGE/'qwen-input/manifest.json'
 if sha(manifest)!='9e937fe0d85de0e752dde908b40496d1bfc8f191dbbc7765f48665ed5d6d2f27':raise SystemExit('manifest changed')
 item=next(x for x in json.loads(manifest.read_text()) if x['case']==case)
 for name in ('request','result'):
  if sha(STAGE/'qwen-input'/case/(name+'.json'))!=item[name+'_sha256']:raise SystemExit('input changed')
 sources={case:'stage-a-two-source-nov09/qwen-input/'+case}
 if question=='relation':
  relation.STAGE=STAGE/'qwen-relation';relation.SOURCES=sources
  sys.argv[:]=[sys.argv[0],'relation',case,serial]
  return relation.main()
 artifact.STAGE=STAGE/'qwen-artifact'/serial;artifact.SOURCES=sources
 artifact.PROMPT=ROOT/'build/stage-a-qwen-artifact-presence-prompt-v1'
 artifact.PROMPT_MANIFEST=artifact.REPO/'docs/experiments/stage-a-qwen-artifact-presence-v1-manifest.json'
 sys.argv[:]=[sys.argv[0],case]
 return artifact.main()
if __name__=='__main__':raise SystemExit(main())
