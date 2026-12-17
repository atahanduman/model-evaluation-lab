"""Recompute published serving metrics using nothing but Python's stdlib."""
import hashlib,json,math,re
from pathlib import Path
p=Path(__file__).resolve().parent
def read(n): return json.loads((p/n).read_text(encoding='utf-8'))
m=read('sha256.json')
for k,h in m.items(): assert hashlib.sha256((p/k).read_bytes()).hexdigest()==h,k
data=read('requests.json')
assert len(data)==180
def quantile(values):
 s=sorted(values); i=(len(s)-1)*.95
 return s[math.floor(i)] +(s[math.ceil(i)]-s[math.floor(i)])*(i-math.floor(i))
for study in ('admission','prompt-length'):
 for arm in sorted({r['arm'] for r in data if r['study']==study}):
  rows=[r for r in data if r['study']==study and r['arm']==arm and r['paired']]
  done=[r for r in rows if r['status']==200]
  assert len(rows)==(48 if study=='admission' else 36)
  for z in rows:
   assert abs(z['scheduled_s']-z['index']*(.35 if study=='admission' else 2.5))<1e-7
   assert z['slo']==(z['status']==200 and z['ttft_ms']<=(1000 if z['profile']=='short' else 3000) and z['e2e_ms']<=(4000 if z['profile']=='short' else 8000))
  span=sum(max(r['finish_s'] for r in rows if r['repeat']==i) for i in {r['repeat'] for r in rows})
  print(study,arm,f"offered={len(rows)} completed={len(done)} SLO={sum(r['slo'] for r in rows)} goodput={sum(r['slo'] for r in rows)/span:.3f}/s p95_TTFT={quantile([z['ttft_ms'] for z in done]):.1f}ms p95_E2E={quantile([z['e2e_ms'] for z in done]):.1f}ms")
