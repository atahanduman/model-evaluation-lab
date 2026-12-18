import json,hashlib,re,collections as C
from pathlib import Path
p=Path(__file__).parent
def r(n):return json.loads((p/n).read_text(encoding='utf8'))
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
proto=r('protocol.json')
for n,k in [('plan.json','plan'),('gold.json','gold'),('scorer.py','scorer')]:assert h(n)==proto[k+'_sha256']
G=r('gold.json'); ids=[x['id'] for x in r('plan.json')]; assert len(G)==len(ids)==len(set(ids))==32
M={}
for m in ('bilge','qwen'):
 if not (p/m/'complete.json').exists():continue
 a=r(m+'/artifact.json'); x=r(m+'/raw.json');done=r(m+'/complete.json')
 assert done['raw_sha256']==h(m+'/raw.json') and done['n']==32 and [y['id'] for y in x]==ids
 D=C.defaultdict(C.Counter); examples=C.Counter()
 for row in x:
  g=G[row['id']]; out=row['response'].strip()
  patt=r'(?<!\w)[A-Z]{2}-[0-9]{4}(?!\w)' if g['kind']=='copy' else r'(?<![\w.])[0-9]+(?!\w|\.[0-9])'
  atoms=set(re.findall(patt,out.upper()))
  sm=row['stop_metadata']; typ=sm.get('stop_type','unobserved')
  examples[out]+=1
  for k in ('all',g['kind'],g['stop'],g['kind']+'/'+g['stop'],g['kind']+'/'+g['lang']+'/'+g['stop']):
   d=D[k]; d['n']+=1;d['content']+=atoms=={g['value']};d['strict']+=out==g['value'];d['blank']+=not out;d['literal_zero']+=out=='0';d['stop_'+str(typ)]+=1
   if not out:d['blank_stop_'+str(typ)]+=1
 M[m]=dict(counts=D,raw_sha256=done['raw_sha256'],model_sha256=a['model']['local_sha256'])
 print(m,M[m]['raw_sha256'],[(k,v) for k,v in D.items() if k.count('/')<=1],examples.most_common(8))
(p/'verified-summary.json').write_text(json.dumps(M,indent=2)+'\n',encoding='utf8')


