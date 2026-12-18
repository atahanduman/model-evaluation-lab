import re,unicodedata
def score(answer,expected,lang):
    s=unicodedata.normalize('NFKC',answer).strip()
    atoms=set(re.findall(r'(?<![A-Z0-9_])(?:[A-Z][0-9][A-Z]-[0-9]{2}|NO_EVIDENCE|AMBIGUOUS)(?![A-Z0-9_])',s.upper()))
    atom=next(iter(atoms)) if len(atoms)==1 else None
    return {'content':atom==expected,'strict':s==expected,'atom':atom,'reason':'correct' if atom==expected else 'empty' if not s else 'no_atom' if not atoms else 'multiple_atoms' if len(atoms)>1 else 'false_abstention' if atom in ('NO_EVIDENCE','AMBIGUOUS') and expected not in ('NO_EVIDENCE','AMBIGUOUS') else 'wrong_abstention_class' if atom in ('NO_EVIDENCE','AMBIGUOUS') else 'unsupported_code' if expected in ('NO_EVIDENCE','AMBIGUOUS') else 'wrong_code'}
def check():
    assert score('  A1B-23 ','A1B-23','tr')['strict']
    assert score('Code A1B-23.','A1B-23','en')['content']
    assert score('A1B-23 or C4D-56','A1B-23','en')['reason']=='multiple_atoms'
    assert score('AMBIGUOUS','NO_EVIDENCE','en')['reason']=='wrong_abstention_class'
check()
