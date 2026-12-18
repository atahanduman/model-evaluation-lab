import re
def select(doc,lang):
 # Select only exact approved field lines at line start and require one well-formed declaration.
 key={'en':'Code in active approved record','tr':'Aktif ve onaylı kayıttaki kod'}[lang]
 physical=doc.splitlines()
 approved=[x for x in physical if x.startswith(key+':')]
 if len(approved)!=1:return None
 m=re.fullmatch(re.escape(key)+r': ([A-Z]{2}-\d{4})\.',approved[0])
 return m.group(1) if m else None
