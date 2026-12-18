import json,random,hashlib
from pathlib import Path
p=Path(__file__).parent
def w(n,x): (p/n).write_text(json.dumps(x,indent=2,ensure_ascii=True)+'\n')
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
rng=random.Random(182026887)
subjects=[('fan selector','fan se\u00e7ici'),('dock display','iskele ekran\u0131'),('sheet feeder','yaprak besleyici'),('test drum','deneme tamburu'),('sample carousel','\u00f6rnek d\u00fczene\u011fi'),('mirror mount','ayna yuvas\u0131'),('probe lamp','prob lambas\u0131'),('line bracket','hat ba\u011flant\u0131s\u0131'),('track gauge','yol \u00f6l\u00e7eri'),('rack latch','raf mandal\u0131'),('case cuff','kutu bilezi\u011fi'),('graph stand','\u00e7izge stand\u0131'),('spare roller','yedek silindir'),('step counter','ad\u0131m sayac\u0131'),('coil tray','bobin tepsisi'),('paper guide','ka\u011f\u0131t k\u0131lavuzu'),('door recorder','kap\u0131 kaydedicisi'),('tunnel marker','t\u00fcnel i\u015fareti')]
F=[]; G={}
for i,s in enumerate(subjects):
 a,b=[rng.choice('BCGHKMPW')+rng.choice('DNQSVXZ')+'-'+str(rng.randrange(1000,9999)) for _ in range(2)]
 assert a!=b
 cls=['direct','revision','absent','conflict','paraphrase','field_distractor'][i%6]
 for j,l in enumerate(('en','tr')):
  t=s[j]
  body=[
   (f'Approved card for the {t}. Current mode code: {a}.',f'{t} i\u00e7in onayl\u0131 kart. Ge\u00e7erli mod kodu: {a}.'),
   (f'The approved card formerly listed {b}. Revision 7 replaces it with {a}; only revision 7 applies to {t}.',f'\u00d6nceki onayl\u0131 kartta {b} yaz\u0131yordu. 7. revizyon bunu {a} ile de\u011fi\u015ftirir; {t} i\u00e7in sadece 7. revizyon ge\u00e7erli.'),
   (f'The draft for the {t} proposes {b}. The approved card leaves the mode code blank.',f'{t} tasla\u011f\u0131nda {b} \u00f6neriliyor. Onayl\u0131 kartta mod kodu alan\u0131 bo\u015f.'),
   (f'Two current approved cards for {t} disagree: {a} and {b}. Neither takes precedence.',f'{t} i\u00e7in iki g\u00fcncel onayl\u0131 kart \u00e7eli\u015fiyor: {a} ve {b}. Birinin di\u011ferine \u00fcst\u00fcnl\u00fc\u011f\u00fc yok.'),
   (f'The committee signed off on the update for the {t}. From now on, crews select its operating mode by entering {a}.',f'Kurul, {t} g\u00fcncellemesini onaylad\u0131. Bundan b\u00f6yle ekipler \u00e7al\u0131\u015fma modunu {a} de\u011ferini girerek se\u00e7ecek.'),
   (f'The {t} has label code {b}. Its approved operating mode code is {a}.',f'{t} etiket kodu {b}. Onayl\u0131 \u00e7al\u0131\u015fma modu kodu ise {a}.')][i%6][j]
  instruction=('Use only the document. Reply with the current approved mode code. If it is missing or unresolved, reply exactly NO INFORMATION. No explanation.','Yaln\u0131zca belgeyi kullan. Ge\u00e7erli onayl\u0131 mod kodunu yaz. Kod yoksa veya \u00e7eli\u015fki \u00e7\u00f6z\u00fclemiyorsa tam olarak B\u0130LG\u0130 YOK yaz. A\u00e7\u0131klama ekleme.')[j]
  for arm in ('qa','completion'):
   cue=(('What is the current approved mode code?\\nAnswer:','Ge\u00e7erli onayl\u0131 mod kodu nedir?\\nYan\u0131t:') if arm=='qa' else ('Current approved mode code =','Ge\u00e7erli onayl\u0131 mod kodu ='))[j].replace(r'\n','\n')
   rid=f'bp{i+1:02d}-{l}-{arm}'
   F.append(dict(id=rid,prompt=instruction+'\n\n'+body+'\n\n'+cue))
   G[rid]=dict(family=i+1,lang=l,arm=arm,stratum=cls,expected=None if cls in ('conflict','absent') else a)
rng.shuffle(F)
w('plan.json',F);w('gold.json',G)
w('protocol.json',{'plan_sha256':h('plan.json'),'scorer_sha256':h('scorer.py'),'runner_sha256':h('study.py'),'gold_sha256':h('gold.json'),'design':'18 synthetic families, six strata x 3 families, paired two languages and two native completion cue variants, both models see identical prompts; 72 responses per model. Single prompt order seed. Existing content scorer applied, strict format separately, conflict and missing handled separately despite common abstention marker. No human or population inference. Controls matched tokens not requested; record tokens and TTFT descriptively.'})
