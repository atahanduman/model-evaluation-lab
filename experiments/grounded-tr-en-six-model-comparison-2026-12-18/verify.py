from pathlib import Path
import hashlib,json,re
P=Path(__file__).parent
def read(n):return json.loads((P/n).read_text(encoding='utf-8'))
def rows(n):return [json.loads(x) for x in (P/n).read_text(encoding='utf8').splitlines()]
def verify():
 names={'fixture-index.jsonl','quality.jsonl','repeat.jsonl','speed.jsonl','summary.json','verify.py','README.md'}
 sums={}
 for line in (P/'SHA256SUMS').read_text().splitlines():
  d,n=line.split('  '); assert n in names and n not in sums and re.fullmatch('[0-9a-f]{64}',d)
  sums[n]=d
 assert set(sums)==names and {p.name for p in P.iterdir()}==names|{'SHA256SUMS'}
 for n,h in sums.items():assert hashlib.sha256((P/n).read_bytes()).hexdigest()==h
 q,rep,sp,fixtures=[rows(n+'.jsonl') for n in ('quality','repeat','speed','fixture-index')]
 assert (len(q),len(rep),len(sp),len(fixtures))==(1728,144,192,144)
 byid={f['id']:f for f in fixtures}; assert len(byid)==144 and len({f['family'] for f in fixtures})==72
 data=read('summary.json')
 def unique(rs,fields):assert len({tuple(r[k] for k in fields.split()) for r in rs})==len(rs)
 unique(q,'model id language');unique(rep,'model id language');unique(sp,'model id language arm repeat')
 assert all(r['id'] in byid and r['language'] in ('tr','en') and r['model'] in data['models'] for r in q+rep+sp)
 for row in q:assert row['category']==byid[row['id']]['category'] and type(row['exact'])==type(row['decoy_hit'])==bool
 for m,info in data['models'].items():
  assert info['quality_n']==sum(r['model']==m for r in q)==288
  assert info['repeat_identical']==sum(r['identical'] for r in rep if r['model']==m)
  assert sum(r['model']==m for r in rep)==24
  assert info['speed_n']==sum(r['model']==m for r in sp)==32
  assert all(r['prompt_tokens']==256 for r in sp if r['arm']=='equal_tokens')
  for lang in ('tr','en','both'):
   z=[r for r in q if r['model']==m and (lang=='both' or r['language']==lang)]
   a=[r for r in z if r['category']=='answerable']; b=[r for r in z if r['category']=='absent']
   result=dict(answerable_n=len(a),absent_n=len(b),correct_value=sum(r['status']=='correct_value' for r in a),strict_correct=sum(r['exact'] for r in a),false_refusal=sum(r['status']=='wrong_refusal' for r in a),abstention_strict=sum(r['exact'] for r in b),abstention_flexible=sum(r['status']=='abstention' for r in b),distractor_mentioned=sum(r['decoy_hit'] for r in b),unclassified_absent=sum(r['status']=='review' for r in b),runtime_error=sum(r['status']=='runtime_error' for r in z))
   assert result==info['metrics'][lang],(m,lang)
 print('Verified 6 models, 18 metric groups, 1728 quality / 144 repeat / 192 speed rows.')
if __name__=='__main__':verify()

