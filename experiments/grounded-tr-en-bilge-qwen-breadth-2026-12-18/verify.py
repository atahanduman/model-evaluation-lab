import collections as c,json,hashlib,statistics as st
from pathlib import Path
from scorer import score
p=Path(__file__).parent
def rd(n):return json.loads((p/n).read_text(encoding="utf8"))
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
proto=rd('protocol.json')
for n,k in [('scorer.py','scorer'),('plan.json','plan'),('gold.json','gold')]: assert h(n)==proto[k+'_sha256']
ids=[x['id'] for x in rd('plan.json')]; G=rd('gold.json'); assert len(ids)==len(set(ids))==len(G)==72
report={}
for model in ('bilge','qwen'):
 if not (p/model/'complete.json').exists():continue
 raw=rd(f'{model}/raw.json'); complete=rd(f'{model}/complete.json'); art=rd(f'{model}/artifact.json')
 assert complete['n']==72 and complete['raw_sha256']==h(f'{model}/raw.json') and [x['id'] for x in raw]==ids
 counts=c.defaultdict(c.Counter); perf=c.defaultdict(list)
 for x in raw:
  assert x['cache_tokens'] in (0,None) and x['input_tokens']>0
  g=G[x['id']]; status,fmt=score(x['response'],g['expected'],g['lang'])
  for k in ('all',g['lang'],g['arm'],g['stratum'],g['lang']+'/'+g['arm'],g['stratum']+'/'+g['lang']+'/'+g['arm']):
   cnt=counts[k]; cnt['n']+=1;cnt['status_'+status]+=1;cnt['strict_correct']+=fmt and status in ('correct','right_abstention');cnt['success']+=status in ('correct','right_abstention');cnt['answerable']+=g['expected'] is not None
   perf[k].append((x['input_tokens'],x['output_tokens'],x['ttft_ms']))
 report[model]={'raw_sha256':complete['raw_sha256'],'model_sha256':art['model']['local_sha256'],'source_model_revision':art['model']['revision'],'engine_sha256':art['engine']['server_executable_sha256'],'counts':counts,'median':{k:dict(zip(('input_tokens','output_tokens','ttft_ms'),(dict(n=len(z),value=st.median(z) if z else None) for zz in zip(*v) for z in [[i for i in zz if i is not None]]))) for k,v in perf.items()}}
(p/'verified-summary.json').write_text(json.dumps(report,indent=2)+'\n')
for m,a in report.items(): print(m,a['raw_sha256'],a['model_sha256'],[(k,v) for k,v in a['counts'].items() if '/' not in k],a['median']['all'])


