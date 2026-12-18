import json,hashlib,re,collections as C
from pathlib import Path
p=Path(__file__).parent
def r(n):return json.loads((p/n).read_text(encoding='utf8'))
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
proto=r('protocol.json')
for n,k in [('plan.json','plan'),('gold.json','gold'),('scorer.py','scorer')]:assert h(n)==proto[k+'_sha256']
G=r('gold.json'); ids=[x['id'] for x in r('plan.json')]; M={}
for m in ('bilge','qwen'):
 if not (p/m/'complete.json').exists():continue
 a=r(m+'/artifact.json');x=r(m+'/raw.json'); done=r(m+'/complete.json')
 assert done['raw_sha256']==h(m+'/raw.json') and done['n']==20 and [y['id'] for y in x]==ids
 D=C.defaultdict(C.Counter); items=[]
 for row in x:
  g=G[row['id']]; out=row['response'].replace('I','\u0131').replace('\u0130','i') if g['lang']=='tr' else row['response']
  hit=re.search(r'\b[a-z]{2}-[0-9]{3}\b' if g['kind']=='identifier' else r'[^\W_]+',out.casefold())
  candidate=hit.group() if hit else None; ok=(candidate in g['key']) if g['kind']!='open' else None
  for key in ('all',g['kind'],g['lang'],g['lang']+'/'+g['kind']):
   d=D[key]; d['n']+=1; d['scored']+=ok is not None; d['pass']+=ok is True; d['blank']+=not out;d['stop_'+row['stop_metadata'].get('stop_type','unobserved')]+=1
  items.append({'id':row['id'],'ok':ok,'observed':row['response'],'first_visible':row['first_visible_fragment']})
 M[m]=dict(counts=D,raw_sha256=done['raw_sha256'],model_sha256=a['model']['local_sha256'],items=items)
 print(m,M[m]['raw_sha256'],[(k,v) for k,v in D.items() if '/' not in k])
(p/'verified-summary.json').write_text(json.dumps(M,indent=2,ensure_ascii=True)+'\n',encoding='utf8')

