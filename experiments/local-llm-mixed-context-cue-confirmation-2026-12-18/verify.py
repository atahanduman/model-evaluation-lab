from pathlib import Path
from collections import Counter
import hashlib,json,re,statistics
d=Path(__file__).resolve().parent
def load(n):return json.loads((d/n).read_text(encoding='utf-8'))
def sha(n):return hashlib.sha256((d/n).read_bytes()).hexdigest()
res=load('result.json'); rows=load('requests.json'); protocol=load('protocol.json')
assert len(rows)==32 and len({(r['arm'],r['repeat'],r['index']) for r in rows})==32
for name in ('requests','protocol'): assert sha(name+'.json')==res[name+'_sha256']
for a in ('full','scoped'):
 for rep in range(2):
  f=load(f'fixture-{rep}-{a}.json')
  base=load(f'fixture-{rep}-full.json')
  for r in [r for r in rows if r['arm']==a and r['repeat']==rep]:
   n=r['index']; p,g=f[n]; k=r['profile']; limit=protocol[k]
   expected_n=512 if a=='scoped' and k=='document' else limit['tokens']
   assert len(p)==expected_n and p==base[n][0][-expected_n:] and g==base[n][1]==r['gold']
   assert r['scheduled_s']==n*1.5 and abs(r['offered_s']-r['scheduled_s'])<=.12
   if r['status']!=429: assert hashlib.sha256(json.dumps(p).encode()).hexdigest()==r['sha256']
   if r['status']==200: assert r['actual_prompt_tokens']==expected_n and r['tokens']==24
   assert r['correct']==bool(r['status']==200 and re.match(r'^\s*'+g+r'\b',r['generated'] or ''))
   assert r['slo']==bool(r['status']==200 and r['ttft_ms'] is not None and r['ttft_ms']<=limit['ttft_ms'] and r['e2e_ms']<=limit['e2e_ms'])
 for k in ('short','document'):
  z=[r for r in rows if r['arm']==a and r['profile']==k]; ok=[r for r in z if r['status']==200]
  print(a,k,Counter(r['status'] for r in z),'correct',sum(r['correct'] for r in z),'slo',sum(r['slo'] for r in z),'correct_slo',sum(r['slo'] and r['correct'] for r in z),'median_ttft,e2e',[round(statistics.median(vals),2) if vals else None for vals in ([r['ttft_ms'] for r in ok if r['ttft_ms'] is not None],[r['e2e_ms'] for r in ok])])
print('verified',res['requests_sha256'],res['protocol_sha256'])

 
assert sha('smoke.json')==res['smoke_sha256']
for r in load('smoke.json'):
    assert r['lead']==bool(re.match(r'^\s*'+r['gold']+r'\b',r['output']))
    assert r['semantic']==(set(re.findall(r'\bX\d{4}\b',r['output']))=={r['gold']})
print('smoke hash',res['smoke_sha256'])
for a in ('full','scoped'):
 z=[r for r in rows if r['arm']==a and r['status']==200]
 print(a,'sole-gold',sum(set(re.findall(r'\bX\d{4}\b',r['generated']))=={r['gold']} for r in z),len(z))
