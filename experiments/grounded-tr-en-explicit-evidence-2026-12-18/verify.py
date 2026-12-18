import json,collections,hashlib
from pathlib import Path
from scorer import score,check
p=Path(__file__).resolve().parent
def read(f):return json.loads((p/f).read_text(encoding='utf8'))
def rows(f):return [json.loads(l) for l in (p/f).read_text(encoding='utf8').splitlines()]
def sha(f):return hashlib.sha256((p/f).read_bytes()).hexdigest()
def verify():
 expected={'fixtures.jsonl','evidence.jsonl','protocol.json','historical-summary.json','scorer.py','README.md','DATASET_CARD.md','verify.py','test_verify.py'}
 sums=[x.split('  ',1) for x in (p/'SHA256SUMS').read_text().splitlines()]
 assert {n for _,n in sums}==expected and len(sums)==len(expected)
 for h,n in sums: assert h==sha(n),n
 check()
 plan=rows('fixtures.jsonl')
 assert len(plan)==len({r['id'] for r in plan})==96
 cells=collections.defaultdict(dict)
 for r in plan:
  k=(r['family'],r['language'],r['gold'] is not None)
  assert r['arm'] not in cells[k]
  cells[k][r['arm']]=r
 assert len(cells)==48
 for pair in cells.values():
  a,b=(pair[i] for i in ('native','explicit'))
  assert (a['prompt'].split('\n\n',1)[1],a['gold'],a['decoys'])==(b['prompt'].split('\n\n',1)[1],b['gold'],b['decoys'])
  assert a['prompt']!=b['prompt']
 source=read('historical-summary.json')
 assert len({r['family'] for r in plan})==12 and len(cells)==48
 evidence=rows('evidence.jsonl')
 assert len(evidence)==192
 overall={}
 for m in ('bilge','qwen'):
  raw=[r for r in evidence if r['model']==m]
  assert [r['id'] for r in raw]==[r['id'] for r in plan]
  receipt={'raw_sha256':source[m]['sha256']}
  d=collections.defaultdict(collections.Counter); paired=collections.defaultdict(dict)
  for r,u in zip(plan,raw):
   st,ok=score(u['response'],r['gold'],r['language']); cat='answerable' if r['gold'] else 'absent'
   s=d[(r['language'],r['arm'],cat)]; s['n']+=1;s['format']+=ok;s[st]+=1
   paired[(r['language'],cat,r['family'])][r['arm']]=st
  trans=collections.defaultdict(collections.Counter)
  for (l,c,_),v in paired.items(): trans[l+'/'+c][v['native']+' -> '+v['explicit']]+=1
  overall[m]={'sha256':receipt['raw_sha256'],'slices':{'/'.join(k):v for k,v in sorted(d.items())},'pair_transitions':trans}
 assert overall==source
 return overall
if __name__=='__main__': print(json.dumps(verify(),indent=2))
