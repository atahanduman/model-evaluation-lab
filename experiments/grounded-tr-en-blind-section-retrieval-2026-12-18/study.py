import collections as C, hashlib,json,math,random,re,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent
D=(
('seal interval','muh\u00fcr aral\u0131\u011f\u0131'),('battery reserve','pil rezervi'),('queue ceiling','kuyruk tavan\u0131'),('printer margin','yaz\u0131c\u0131 kenar bo\u015flu\u011fu'),
('water pressure','su bas\u0131nc\u0131'),('filter lifetime','filtre \u00f6mr\u00fc'),('delivery window','teslim aral\u0131\u011f\u0131'),('sample tempo','\u00f6rnekleme temposu'),
('door delay','kap\u0131 gecikmesi'),('lamp brightness','lamba parlakl\u0131\u011f\u0131'),('archive retention','ar\u015fiv saklama s\u00fcresi'),('ticket age','bilet ya\u015f\u0131'),
('staging allowance','haz\u0131rl\u0131k pay\u0131'),('packing capacity','paketleme kapasitesi'),('shelf spacing','raf aral\u0131\u011f\u0131'),('drain offset','tahliye mesafesi'),
('cooling threshold','so\u011futma e\u015fi\u011fi'),('drive rotation','s\u00fcr\u00fcc\u00fc devri'),('tank volume','tank hacmi'),('screen timeout','ekran zaman a\u015f\u0131m\u0131'),
('cart clearance','araba bo\u015flu\u011fu'),('inspection period','denetim d\u00f6nemi'),('valve limit','vana s\u0131n\u0131r\u0131'),('scan resolution','tarama \u00e7\u00f6z\u00fcn\u00fcrl\u00fc\u011f\u00fc'))
def write(n,x): (P/n).write_text(json.dumps(x,ensure_ascii=True,sort_keys=True,indent=2)+'\n',encoding='ascii')
def read(n): return json.loads((P/n).read_text(encoding='ascii'))
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
def freeze():
 fs=[]; key={}
 for i,(en,tr) in enumerate(D):
  cls=['single','absent','conflict'][i%3]; a,b=13+i,57+i
  for l,t in [('en',en),('tr',tr)]:
   v=lambda e,z:e if l=='en' else z
   q=v(f'What value for {t} currently applies in the North unit?',f'Kuzey biriminde {t} i\u00e7in \u015fu anda ge\u00e7erli de\u011fer nedir?')
   # Matched distractors reuse topic and plausible values but concern other units/parameters.
   pool=[('Annex',v(f'For the South unit, {t} is {a}. North unit fields are outside scope.',f'G\u00fcney biriminde {t}: {a}. Kuzey birimi kapsam d\u0131\u015f\u0131.')),
         ('Resource note',v(f'North unit inventory lists {a} and {b} spare parts. Discussion topic: {t}.',f'Kuzey biriminde {a} ve {b} yedek par\u00e7a var. G\u00fcndem: {t}.')),
         ('Glossary',v(f'The index defines {t} as an operating variable. Code {a} identifies this index.',f'S\u00f6zl\u00fckte {t} bir i\u015fletim de\u011fi\u015fkenidir. Dizin kodu: {a}.')),
         ('Workshop',v(f'Training uses examples {a} and {b} for measurement exercises.',f'E\u011fitimde \u00f6l\u00e7\u00fcm al\u0131\u015ft\u0131rmalar\u0131 i\u00e7in {a} ve {b} kullan\u0131l\u0131r.')),
         ('Overview',v(f'The North and South units publish separate technical schedules each quarter.',f'Kuzey ve G\u00fcney birimleri \u00fc\u00e7 ayda bir ayr\u0131 teknik \u00e7izelge yay\u0131mlar.')),
         ('Operations memo',v(f'West unit operating value for {t}: {b}.',f'Bat\u0131 birimi i\u015fletim de\u011feri, {t}: {b}.'))]
   gold=[]
   def evidence(value):
    return v(f'Effective technical schedule. Facility: North. {t.capitalize()}: {value}.', f'Y\u00fcr\u00fcrl\u00fckteki teknik \u00e7izelge. Tesis: Kuzey. {t}: {value}.')
   if cls!='absent':
    for x in ([a] if cls=='single' else [a,b]):
     gold.append(len(pool)); pool.append(('Technical sheet',evidence(x)))
   else:
    pool.append(('Technical sheet',v(f'Approved North unit schedule. The {t} field is not specified.',f'Onayl\u0131 Kuzey birimi \u00e7izelgesi. {t} alan\u0131 belirtilmemi\u015f.')))
   while len(pool)<8: pool.append(('Bulletin',v('General operating notes; applies across all campuses.','Genel i\u015fletim bilgileri; t\u00fcm yerle\u015fkelerde uygulan\u0131r.')))
   order=list(range(8));random.Random(181226+i).shuffle(order)
   rid=f'br{i+1:02d}-{l}'; fs.append(dict(id=rid,family=i+1,lang=l,query=q,sections=[dict(id=f's{j+1}',title=pool[o][0],text=pool[o][1]) for j,o in enumerate(order)]))
   key[rid]=dict(stratum=cls,required=[f's{order.index(x)+1}' for x in gold])
 write('fixtures.json',fs);write('gold.json',key)
 write('protocol.json',dict(families=24,per_language=24,sections=8,k=[1,3,5],primary_k=3,bm25=[1.2,.75],lexical='unique overlap / unique query tokens',tokens='NFC, TR I/uppercase dotted I handling then casefold; Unicode alphanumeric; no stemming or stopwords',tie='section ID',limitations='Synthetic template-based authored families with repeated constructions, not evidence of live or unseen-template accuracy. No downstream answer or calibrated rejection measured. Titles are opaque labels excluded from ranking.'))
 write('frozen.json',{n:sha(n) for n in ['fixtures.json','gold.json','protocol.json','study.py']})
def tok(s,l):
 s=unicodedata.normalize('NFC',s)
 if l=='tr':s=s.translate({73:305,304:105})
 return re.findall(r'[^\W_]+',s.casefold())
def rank():
 for n,h in read('frozen.json').items():assert sha(n)==h,n
 out={}
 for f in read('fixtures.json'):
  q=set(tok(f['query'],f['lang'])); docs=[C.Counter(tok(s['text'],f['lang'])) for s in f['sections']]
  lengths=[sum(x.values()) for x in docs]; avg=sum(lengths)/len(docs)
  df={t:sum(t in d for d in docs) for t in q}
  dst={}
  for arm in ('overlap','bm25'):
   ss=[]
   for s,d,ll in zip(f['sections'],docs,lengths):
    v=len(q&d.keys())/len(q) if arm=='overlap' else sum(math.log(1+(len(docs)-df[t]+.5)/(df[t]+.5))*d[t]*2.2/(d[t]+1.2*(.25+.75*ll/avg)) for t in sorted(q) if t in d)
    ss.append(dict(id=s['id'],score=v))
   dst[arm]=sorted(ss,key=lambda s:(-s['score'],s['id']))
  out[f['id']]=dst
 write('rankings.json',out)
 write('rankings-frozen.json',{'rankings.json':sha('rankings.json')})
def score():
 for n,h in (read('frozen.json')|read('rankings-frozen.json')).items():assert sha(n)==h,n
 key=read('gold.json'); ranks=read('rankings.json');fs=read('fixtures.json')
 assert len(key)==len(ranks)==len({f['id'] for f in fs})==48
 assert set(key)==set(ranks)
 M={}; paired={}
 for arm in ('overlap','bm25'):
  m=C.defaultdict(C.Counter);p=C.defaultdict(C.Counter)
  for f in fs:
   i=f['id']; c=key[i]['stratum']; g=set(key[i]['required']); r=ranks[i][arm]
   assert {s['id'] for s in r}=={s['id'] for s in f['sections']}
   for l in ('both',f['lang']):
    d=m[c+'/'+l];d['n']+=1
    if not g:
     d['top_irrelevant_positive']+=r[0]['score']>0
    else:
     for k in (1,3,5):
      top={s['id'] for s in r[:k]}
      d[f'all@{k}']+=g<=top;d[f'hits@{k}']+=len(g&top)
     d['required_count']+=len(g)
   if g:p[(f['family'],c)]['success']+=g<={s['id'] for s in r[:3]}
  M[arm]=m
  paired[arm]={c:{str(n):sum(d['success']==n for (i,x),d in p.items() if x==c) for n in range(3)} for c in ('single','conflict')}
 metrics=dict(results=M,family_success_languages_at_3=paired)
 write('metrics.json',metrics);print(json.dumps(metrics))
if __name__=='__main__':
 import sys
 {'freeze':freeze,'rank':rank,'score':score}[sys.argv[1]]()
