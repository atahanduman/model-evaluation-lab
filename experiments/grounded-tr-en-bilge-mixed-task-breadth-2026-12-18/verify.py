import json,hashlib,re,unicodedata,collections as C
from pathlib import Path
p=Path(__file__).parent
def r(n):return json.loads((p/n).read_text(encoding='utf8'))
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
def norm(x,lang):
 x=unicodedata.normalize('NFC',x)
 if lang=='tr':x=x.translate({73:305,304:105})
 return ' '.join(x.casefold().split())
def success(raw,g):
 o=norm(raw,g['lang']); trim=o.strip(' .*:;!?,')
 canonical=g['canonical']; l=g['lang']; g0=norm(canonical,l)
 if g['group']=='arithmetic' or g0.isdigit():
  ok=set(re.findall(r'(?<![\w.,])[0-9]+(?!\w|[.,][0-9])',o))=={g0}
 elif g['group']=='transformation' or g0 in ('no information','bilgi yok','no','hay\u0131r'):
  ok=trim in {norm(a,l) for a in g['atoms'][0]}
 else:
  ok=all(any(re.search(r'(?<!\w)'+re.escape(norm(a,l))+r'(?!\w)',o) for a in group) for group in g['atoms'])
 return ok,raw.strip()==canonical
def run():
 proto=r('protocol.json')
 for n,k in [('plan.json','plan'),('gold.json','gold'),('scorer.py','scorer')]:assert h(n)==proto[k+'_sha256']
 assert (p/'verifier-sha.txt').read_text().strip()==h('verify.py')
 G=r('gold.json');ids=[x['id'] for x in r('plan.json')];assert len(G)==len(ids)==len(set(ids))==50
 D=C.Counter()
 for g in G.values():
  assert success(g['canonical'],g)==(True,True)
  assert success('banana irrational xyz',g)==(False,False)
  D[g['group']+'/'+g['lang']]+=1
 assert set(D.values())=={5} and len(D)==10
 M={}
 for m in ('bilge','qwen'):
  if not (p/m/'complete.json').exists():continue
  a=r(m+'/artifact.json');x=r(m+'/raw.json');d=r(m+'/complete.json')
  assert d['raw_sha256']==h(m+'/raw.json') and d['n']==50 and [y['id'] for y in x]==ids
  S=C.defaultdict(C.Counter); items=[]
  for row in x:
   g=G[row['id']];out=row['response'];ok,strict=success(out,g)
   for k in ('all',g['group'],g['lang'],g['group']+'/'+g['lang']):
    q=S[k];q['n']+=1;q['normalized']+=ok;q['strict']+=strict;q['blank']+=not out
   items.append(dict(id=row['id'],normalized=ok,strict=strict))
  M[m]=dict(counts=S,raw_sha256=d['raw_sha256'],model_sha256=a['model']['local_sha256'],items=items)
  print(m,M[m]['raw_sha256'],[(k,v) for k,v in S.items() if '/' not in k])
 (p/'verified-summary.json').write_text(json.dumps(M,indent=2)+'\n',encoding='utf8')
run()

