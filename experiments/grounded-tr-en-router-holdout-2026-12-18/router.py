import re
from collections import Counter
from selector import select
labels={'en':('Unapproved draft','Revoked code','Code in active approved record'),'tr':('Onays\u0131z taslak','\u0130ptal edilen kod','Aktif ve onayl\u0131 kay\u0131ttaki kod')}
def route(doc,lang):
    """Strict full-document grammar; no ID, gold label, stratum or model output."""
    if lang not in labels: return 'fallback', None
    draft, revoked, active=labels[lang]
    fields=Counter()
    pattern=r'('+ '|'.join(map(re.escape,labels[lang])) + r'): [A-Z]{2}-[0-9]{4}\.'
    for line in doc.splitlines():
        m=re.fullmatch(pattern,line)
        if m is None: return 'fallback',None
        fields[m[1]]+=1
    if fields[draft]!=1 or fields[revoked]!=1:return 'fallback',None
    return 'rule',select(doc,lang)
