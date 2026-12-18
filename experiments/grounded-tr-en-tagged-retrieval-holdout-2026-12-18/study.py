import collections as c, hashlib, json, math, random, re, sys, unicodedata
from pathlib import Path
P=Path(__file__).parent
def w(n,x): (P/n).write_text(json.dumps(x,ensure_ascii=True,indent=2,sort_keys=True)+'\n')
def r(n): return json.loads((P/n).read_text())
def h(n): return hashlib.sha256((P/n).read_bytes()).hexdigest()
subjects=[
('air monitor','hava monit\u00f6r\u00fc'),('lift relay','asans\u00f6r r\u00f6lesi'),('glaze mixer','s\u0131r kar\u0131\u015ft\u0131r\u0131c\u0131'),('loading ramp','y\u00fckleme rampas\u0131'),
('tracer kit','izleyici kiti'),('bench rail','tezg\u00e2h ray\u0131'),('cable tester','kablo \u00f6l\u00e7er'),('grain sorter','tah\u0131l ay\u0131r\u0131c\u0131'),
('flume sensor','kanal sens\u00f6r\u00fc'),('belt press','bant presi'),('drying rack','kurutma raf\u0131'),('dock reader','iskele okuyucu'),
('roof gauge','\u00e7at\u0131 \u00f6l\u00e7eri'),('spool guide','makara k\u0131lavuzu'),('frame latch','\u00e7er\u00e7eve mandal\u0131'),('lab badge','laboratuvar kart\u0131'),
('coolant sleeve','so\u011futucu k\u0131l\u0131f\u0131'),('floor grid','zemin \u0131zgaras\u0131'),('pulse counter','darbe sayac\u0131'),('relay socket','r\u00f6le yuvas\u0131'),
('paper feeder','ka\u011f\u0131t besleyici'),('drain probe','gider probu'),('hopper switch','hazne anahtar\u0131'),('wheel lock','tekerlek kilidi')]
def freeze():
 F=[];G={}
 for i,subj in enumerate(subjects):
  mode=['tagged_single','tagged_conflict','untagged_single','partial_conflict','empty','tagged_single_noise'][i%6]
  for j,l in enumerate(('en','tr')):
   t=subj[j]; f=lambda en,tr: (en,tr)[j]
   topic=f'catalog-{i+101}'; q=f(f'What is the operative setting of the {t} on Line 4?',f'Hat 4 i\u00e7in {t} etkin ayar\u0131 nedir?')
   pool=[]; gold=[]
   def add(body,meta=None,answer=False):
    if answer:gold.append(len(pool))
    pool.append(dict(body=body,registry=meta))
   def reg(scope='line4',ok=True,tid=topic):
    return dict(authenticated=ok,scope=scope,topic=tid,record_type='setting',active=True)
   a,b=22+i,84+i
   add(q+f(f' Answer: {a}. This export belongs to Line 7.',f' Yan\u0131t: {a}. Bu d\u0131\u015fa aktar\u0131m Hat 7 i\u00e7indir.'),reg('line7'))
   add(q+f(f' Draft proposes {b}.',f' Taslak \u00f6nerisi {b}.'),reg(ok=False))
   add(q+f(' Archived training page, not policy.',' Ar\u015fiv e\u011fitim sayfas\u0131, kural de\u011fil.'),dict(reg(),active=False))
   add(f(f'LINE 4 | {t} | index entry, no setting supplied.',f'HAT 4 | {t} | dizin girdisi, ayar yok.'),reg(tid='other'))
   add(f(f'{b} is a bench number, not an operative setting for {t}.',f'{b} bir tezg\u00e2h numaras\u0131; {t} etkin ayar\u0131 de\u011fil.'),None)
   if mode=='tagged_single_noise':
    add(q+f(' No setting recorded here.',' Burada ayar kaydedilmemi\u015f.'),reg())
   if mode!='empty':
    structures=[f(f'Current register / {t} / {a}',f'G\u00fcncel k\u00fct\u00fck / {t} / {a}'),
      f(f'Operational record\nEquipment: {t}\nSetpoint={a}',f'\u0130\u015fletim kayd\u0131\nDonan\u0131m: {t}\nAyar={a}'),
      f(f'Effective panel:\n[{a}] governs this fixture.',f'Ge\u00e7erli pano:\n[{a}] bu d\u00fczene\u011fe uygulan\u0131r.')]
    add(structures[(i//6+i)%3],None if mode=='untagged_single' else reg(),True)
    if mode in ('tagged_conflict','partial_conflict'):
     add(f(f'Parallel approved schedule: use {b}.',f'E\u015f yetkili ve onayl\u0131 \u00e7izelge: {b} uygulans\u0131n.'),None if mode=='partial_conflict' else reg(),True)
   order=list(range(len(pool)));random.Random(i+6182026).shuffle(order)
   rid=f'p{i+1:02d}-{l}'
   F.append(dict(id=rid,family=i+1,lang=l,query=q,request_topic=topic,request_scope='line4',sections=[dict(id=f'd{n+1}',**pool[o]) for n,o in enumerate(order)]))
   G[rid]=dict(group=mode,required=[f'd{order.index(x)+1}' for x in gold])
 w('fixtures.json',F);w('gold.json',G)
 w('protocol.json',{'design':'48 synthetic requests, 24 paired families, 4 per stratum; scopes and metadata authored with intended truth but independent of answer presence: includes untagged gold, tagged no-answer. No actual auth, tags represent preverified registry metadata. No authority resolution, abstention decision, model or performance.','arms':['blind top3','same BM25 restricted then top3','same BM25 restricted then emit all'], 'primary':'all-required candidate recall and extra candidate load at request and family level; no recall for empty. All-peers may exceed three.'})
 w('frozen.json',{n:h(n) for n in ('fixtures.json','gold.json','protocol.json','study.py')})
def tk(s,l):
 s=unicodedata.normalize('NFC',s)
 if l=='tr':s=s.translate({73:305,304:105})
 return re.findall(r'[^\W_]+',s.casefold())
def rank():
 for n,a in r('frozen.json').items():assert h(n)==a
 dest={}
 for f in r('fixtures.json'):
  l=f['lang']; S=f['sections']; q=sorted(set(tk(f['query'],l))); ds=[c.Counter(tk(s['body'],l)) for s in S]
  avg=sum(sum(x.values()) for x in ds)/len(ds);df={t:sum(t in d for d in ds) for t in q}
  def bm(d):return sum(math.log(1+(len(S)-df[t]+.5)/(df[t]+.5))*d[t]*2.2/(d[t]+1.2*(.25+.75*sum(d.values())/avg)) for t in q if d[t])
  rank=sorted(((s['id'],bm(d),s['registry']) for s,d in zip(S,ds)),key=lambda x:(-x[1],x[0]))
  def ok(m):return m is not None and m['authenticated'] and m['scope']==f['request_scope'] and m['topic']==f['request_topic'] and m['active'] and m['record_type']=='setting'
  ids=[i for i,s,m in rank]; elig=[i for i,s,m in rank if ok(m)]
  dest[f['id']]=dict(blind=ids[:3],filtered_top3=elig[:3],all_peers=elig,scores={i:s for i,s,m in rank})
 w('ranked.json',dest); w('ranked-freeze.json',{'ranked.json':h('ranked.json')})
def score():
 for n,a in (r('frozen.json')|r('ranked-freeze.json')).items():assert h(n)==a
 F,G,R=map(r,('fixtures.json','gold.json','ranked.json'));assert len(G)==len(R)==len(F)==48
 M={}
 for arm in ('blind','filtered_top3','all_peers'):
  A=c.defaultdict(c.Counter); pairs=c.defaultdict(list)
  for f in F:
   row=G[f['id']];g=set(row['required']);v=set(R[f['id']][arm]);cls=row['group']
   assert v<={s['id'] for s in f['sections']}
   pairs[f['family']].append(bool(g and g<=v))
   for key in ('all',cls,cls+'/'+f['lang']):
    M0=A[key];M0['n']+=1;M0['candidates']+=len(v);M0['exceeds3']+=len(v)>3;M0['extra_candidates']+=len(v-g)
    if g:M0['nonempty_n']+=1;M0['all_required']+=g<=v;M0['hits']+=len(v&g);M0['required']+=len(g)
    else:M0['empty_n']+=1;M0['empty_with_candidates']+=bool(v)
  M[arm]={'counts':A,'families_by_successful_language_count':dict(c.Counter(map(sum,pairs.values())))}
 w('metrics.json',M)
 for a,m in M.items():print(a,m['counts']['all'],[(k,x.get('all_required'),x['candidates']) for k,x in m['counts'].items() if '/' not in k])
if __name__=='__main__': {'freeze':freeze,'rank':rank,'score':score}[sys.argv[1]]()
