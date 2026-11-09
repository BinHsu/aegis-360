#!/usr/bin/env python3
"""Audit all scored new-source observations and repeat stability."""
import hashlib,json
from pathlib import Path
ROOT=Path('/Volumes/T7/aegis-360-items/build/stage-a-two-source-nov09')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,message):
 if not ok:raise SystemExit(message)
def main():
 labels_path=ROOT/'review/local-labels.json'
 require(sha(labels_path)=='eb83d85df984e247980cb2eb9dea3f14e87a66eb41d6ea13df55dcca163b9431','label hash')
 rows=[];correct=0;total=0;elapsed=[];rss=[];swap=[]
 for item in json.loads(labels_path.read_text())['cases']:
  n=item['id'];case=f'case-{n:02d}'
  g=json.loads((ROOT/f'review/run-{n}/result.json').read_text())
  m=json.loads((ROOT/f'review/manifest-{n}.json').read_text())
  digest=hashlib.sha256(json.dumps(m['request'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
  require(digest==m['request_sha256']==g['request_sha256'],'review request')
  require(g['state']=='complete' and not g['tool_seen'] and g['stop_reason']=='end_turn','review operational')
  for image in m['request']['images']:require(sha(Path(image['path']))==image['sha256'],'review image')
  a=json.loads(g['response_text'])
  require(a['center_relation']==item['relation'] and a['capture_artifact']==item['artifact'],'independent labels')
  proof=json.loads((ROOT/'qwen-input'/case/'result.json').read_text())
  req=json.loads((ROOT/'qwen-input'/case/'request.json').read_text())
  require([sha(ROOT/'qwen-input'/case/'bundle'/x['path']) for x in req['media']]==proof['image_sha256s'],'actual input hashes')
  require(proof['grok_sha256']==sha(ROOT/f'review/run-{n}/result.json'),'review lineage')
  for question,field,expected in [('relation','center_relation',item['relation']),('artifact','capture_artifact',item['artifact'])]:
   raws=[];values=[]
   for serial in ('first','repeat'):
    run=ROOT/('qwen-'+question)/serial/case
    if question=='relation':run=run/'relation'
    result=json.loads((run/'result.json').read_text());raw=(run/'stdout.bin').read_bytes()
    require(result['state']!='operational_fail' and result['exit_code']==0 and result['stop_reason'] is None and result['validation_error'] is None and result['unexecuted_invocations']==0,'operational result')
    require(not (run/'stderr.bin').read_bytes(),'stderr')
    require(result['output_sha256']==hashlib.sha256(raw).hexdigest() and result['request_sha256']==sha(run/'request.json'),'run hashes')
    require(result['input_sha256s']==proof['image_sha256s'],'image lineage')
    require((run/'choice-trace.json').is_file() and (run/'stage-a-guided-metrics.json').is_file(),'metrics/trace')
    value=json.loads(raw);require(set(value)=={field} and value==result['observation'],'schema')
    raws.append(raw);values.append(value[field]);total+=1;correct+=value[field]==expected
    elapsed.append(result['elapsed_seconds']);rss.append(result['peak_sampled_rss_bytes']);swap.append(result['swap_rise_bytes'])
   rows.append(dict(case=case,source=item['source'],question=question,expected=expected,values=values,identical=raws[0]==raws[1]))
 print(json.dumps(dict(audit='pass',correct=correct,invocations=total,all_repeats_identical=all(r['identical'] for r in rows),elapsed_range=[min(elapsed),max(elapsed)],max_sampled_rss=max(rss),max_swap_rise=max(swap),rows=rows),sort_keys=True))
if __name__=='__main__':main()
