import json,hashlib,statistics
from pathlib import Path
p=Path(__file__).resolve().parent
def load(n): return json.loads((p/n).read_text(encoding='utf-8-sig'))
for n,h in load('sha256.json').items():
 assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h,n
rs=load('requests.json')
assert len(rs)==32
for r in rs:
 twin=[z for z in rs if (z['pair'],z['fixture'])==(r['pair'],r['fixture']) and z['mode']!=r['mode']]
 assert len(twin)==1 and twin[0]['prompt_sha256']==r['prompt_sha256']
 assert r['input_tokens']==2048 and r['output_tokens']==24 and 0<=r['cache_n']<2048
for m in ('grouped','alternating'):
 a=[r for r in rs if r['mode']==m and r['phase']=='measured']
 assert len(a)==12
 for pair in (0,1):
  b=sorted((z for z in a if z['pair']==pair), key=lambda x:x['index'])
  assert len(b)==6 and all(abs(x['offered_s']-10*(x['index']-2))<=.15 for x in b)
  assert all(x['finish_s']<y['offered_s'] for x,y in zip(b,b[1:]))
 print(m,'hits',sum(r['cache_n']>0 for r in a),'/',len(a),{k:round(statistics.median(r[k] for r in a),3) for k in ('ttft_ms','e2e_ms')})
