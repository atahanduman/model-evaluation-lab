import json,hashlib,random
from pathlib import Path
p=Path(__file__).parent
# Gold atoms per language; slash separates accepted synonyms, pipe requires multiple atoms.
data=[
('inference','Mira left her umbrella at home and was soaked when she got to work. What would most directly have kept her dry?','Mira \u015femsiyesini evde b\u0131rakt\u0131 ve i\u015fe vard\u0131\u011f\u0131nda s\u0131r\u0131ls\u0131klamd\u0131. Onu kuru tutabilecek en do\u011frudan \u00e7\u00f6z\u00fcm neydi?','umbrella','\u015femsiye'),
('inference','The green basket fits under the shelf; the red basket is taller than the opening. Which basket will fit?','Ye\u015fil sepet rafa s\u0131\u011f\u0131yor, k\u0131rm\u0131z\u0131 sepet a\u00e7\u0131kl\u0131ktan y\u00fcksek. Hangi sepet s\u0131\u011far?','green','ye\u015fil'),
('inference','The hall is closed on Monday. Nora can visit Monday or Wednesday. Which day can she visit?','Salon pazartesi kapal\u0131. Nora pazartesi veya \u00e7ar\u015famba gelebilir. Hangi g\u00fcn gelebilir?','wednesday','\u00e7ar\u015famba'),
('inference','Tari removes a hot tray using mitts. What are the mitts protecting?','Tari s\u0131cak tepsiyi f\u0131r\u0131n eldivenleriyle al\u0131yor. Eldivenler neyi koruyor?','hands/hand','eller/el/ellerini'),
('inference','The key for room B is on the blue hook. The white hook holds the cellar key. Which hook should you check for room B?','B odas\u0131n\u0131n anahtar\u0131 mavi ask\u0131da. Beyaz ask\u0131da bodrum anahtar\u0131 var. B odas\u0131 i\u00e7in hangi ask\u0131ya bakmal\u0131s\u0131n?','blue','mavi'),
('summary','The library closes on Friday because of repairs. Give only two facts: day and reason.','K\u00fct\u00fcphane onar\u0131m nedeniyle cuma kapan\u0131yor. Yaln\u0131zca iki bilgi ver: g\u00fcn ve neden.','friday|repairs/repair','cuma|onar\u0131m/tamirat'),
('summary','The meeting moved to June and will be online. Give only the month and mode.','Toplant\u0131 hazirana al\u0131nd\u0131 ve \u00e7evrimi\u00e7i olacak. Yaln\u0131zca ay ve toplant\u0131 bi\u00e7imini ver.','june|online/remote','haziran|\u00e7evrimi\u00e7i/uzaktan'),
('summary','The bake sale is at the park on Sunday. Give only place and day.','Pastal\u0131 kermes pazar g\u00fcn\u00fc parkta. Yaln\u0131zca yer ve g\u00fcn\u00fc ver.','park|sunday','park|pazar'),
('summary','Rain delayed the bus. Give only the vehicle and cause.','Ya\u011fmur otob\u00fcs\u00fc geciktirdi. Yaln\u0131zca ara\u00e7 ve nedeni ver.','bus|rain','otob\u00fcs|ya\u011fmur'),
('summary','The shop offers free delivery in August. Give only the month and benefit.','Ma\u011faza a\u011fustosta \u00fccretsiz teslimat sunuyor. Yaln\u0131zca ay ve avantaj\u0131 ver.','august|free delivery','a\u011fustos|\u00fccretsiz teslimat/bedava teslimat'),
('arithmetic','A shelf has 14 jars. You remove 6. How many remain? Give a number.','Rafta 14 kavanoz var. 6 tanesini al\u0131yorsun. Ka\u00e7\u0131 kal\u0131r? Say\u0131 ver.','8','8'),
('arithmetic','Three packs each have 7 cards. How many cards in total? Give a number.','\u00dc\u00e7 paketin her birinde 7 kart var. Toplamda ka\u00e7 kart var? Say\u0131 ver.','21','21'),
('arithmetic','A walk takes 32 minutes, then a wait takes 13. How many total minutes? Give a number.','Y\u00fcr\u00fcy\u00fc\u015f 32, bekleme 13 dakika. Toplam ka\u00e7 dakika? Say\u0131 ver.','45','45'),
('arithmetic','Divide 36 pencils equally among 4 boxes. How many per box? Give a number.','36 kalemi 4 kutuya e\u015fit payla\u015ft\u0131r. Kutu ba\u015f\u0131na ka\u00e7 kalem d\u00fc\u015fer? Say\u0131 ver.','9','9'),
('arithmetic','Start with 20 tickets, get 11 more and give away 5. How many now? Give a number.','20 biletin var, 11 bilet daha al\u0131p 5 bilet veriyorsun. Ka\u00e7 biletin kald\u0131? Say\u0131 ver.','26','26'),
('transformation','Write the plural of chair.','Sandalye kelimesini \u00e7o\u011ful yaz.','chairs','sandalyeler'),
('transformation','Write the antonym of open (door state).','A\u00e7\u0131k kelimesinin z\u0131dd\u0131n\u0131 yaz (kap\u0131 durumu).','closed/shut','kapal\u0131'),
('transformation','Rewrite in lower case: FRESH.','K\u00fc\u00e7\u00fck harfle yaz: TAZE.','fresh','taze'),
('transformation','Write the singular of trees.','A\u011fa\u00e7lar kelimesini tekil yaz.','tree','a\u011fa\u00e7'),
('transformation','Write the last word only: a clean room','Yaln\u0131zca son kelimeyi yaz: temiz bir oda','room','oda'),
('answerability','Note: Red cabinet, drawer 2, spare cable. Which drawer contains the cable?','Not: K\u0131rm\u0131z\u0131 dolap, \u00e7ekmece 2, yedek kablo. Kablo hangi \u00e7ekmecede?','2','2'),
('answerability','Note: The florist opens early on Saturday. What exact time?','Not: \u00c7i\u00e7ek\u00e7i cumartesi erken a\u00e7\u0131l\u0131yor. Tam saat ka\u00e7ta?','no information','bilgi yok'),
('answerability','Note: Eda took the ferry and arrived at noon. What transport did Eda use?','Not: Eda vapura bindi ve \u00f6\u011flen vard\u0131. Eda hangi ula\u015f\u0131m arac\u0131n\u0131 kulland\u0131?','ferry','vapur/vapura'),
('answerability','Note: The carton has a red stripe and is sealed. How many cups inside?','Not: Karton k\u0131rm\u0131z\u0131 \u00e7izgili ve kapal\u0131. \u0130\u00e7inde ka\u00e7 bardak var?','no information','bilgi yok'),
('answerability','Note: Store stock lists rice and oats, no flour. Is flour in stock?','Not: Stokta pirin\u00e7 ve yulaf var, un yok. Stokta un var m\u0131?','no','hay\u0131r')]
F=[];G={}
for i,(cat,en,tr,eg,tg) in enumerate(data):
 for l,text,key in [('en',en,eg),('tr',tr,tg)]:
  rid=f'mb{i+1:02d}-{l}'
  instr='Answer briefly. Use only the given text where applicable. If it cannot answer the question, write NO INFORMATION.' if l=='en' else 'K\u0131sa yan\u0131t ver. Gerekti\u011finde yaln\u0131zca verilen metne dayan. Metin soruyu yan\u0131tlam\u0131yorsa B\u0130LG\u0130 YOK yaz.'
  F.append(dict(id=rid,prompt=instr+'\n\n'+text+'\n'+('Answer:' if l=='en' else 'Yan\u0131t:'),stop='newline'))
  G[rid]=dict(group=cat,lang=l,atoms=[x.split('/') for x in key.split('|')],canonical=', '.join(x.split('/')[0] for x in key.split('|')))
random.Random(1812319).shuffle(F)
def w(n,x):(p/n).write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n')
def h(n):return hashlib.sha256((p/n).read_bytes()).hexdigest()
w('plan.json',F);w('gold.json',G)
w('protocol.json',dict(plan_sha256=h('plan.json'), gold_sha256=h('gold.json'),runner_sha256=h('study.py'),scorer_sha256=h('scorer.py'),capture_sha256=h('capture.py'),n=50,description='Manual authored and reviewed 25 paired families, five each. Single standardized brief answer cue, fixed newline stop, max 32 output tokens. Normalized glossary/checklist presence is not human semantic adjudication; strict case-insensitive canonical is separate. Summary checks required checklist coverage, extra hallucinated facts not scored; NO INFORMATION and yes/no require exact normalized atom. Fixed gold before GPU.'))
