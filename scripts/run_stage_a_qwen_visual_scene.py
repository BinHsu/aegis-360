#!/usr/bin/env python3
"""Frozen visual-setting development screen using unchanged native runners."""
import sys
import run_stage_a_qwen_crossview_relation as synthetic
import run_stage_a_qwen_crossview_pilot_one as real

def main():
 mode,case=sys.argv[1:3]
 base=synthetic if mode=='synthetic' else real
 base.PROMPT=base.ROOT/'build/stage-a-qwen-visual-scene-prompt-v1'
 base.PROMPT_MANIFEST=base.REPO/'docs/experiments/stage-a-qwen-visual-scene-v1-manifest.json'
 base.STAGE=base.ROOT/('build/stage-a-qwen-visual-scene-'+mode+'-v1')
 if mode=='synthetic':sys.argv[:]=[sys.argv[0],case]
 elif mode=='real':
  serial=sys.argv[3]
  base.SOURCES={f'case-{i:02d}':f'stage-a-two-source-nov09/qwen-input/case-{i:02d}' for i in range(1,6)}
  sys.argv[:]=[sys.argv[0],'relation',case,serial]
 else:raise SystemExit('invalid mode')
 return base.main()
if __name__=='__main__':raise SystemExit(main())
