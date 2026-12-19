"""Sample ID-bearing, standalone cFE requirements without continuation rows."""
from pathlib import Path
import re,hashlib,csv,collections,json
BASE=Path(__file__).resolve().parent
def sha(a): return hashlib.sha256(a).hexdigest()
def write(name,rows):
    with (BASE/name).open("w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader();w.writerows(rows)
def read(name):
    with (BASE/name).open(encoding="utf8",newline="") as f:return list(csv.DictReader(f))
def assemble():
    file='input/cFE_FunctionalRequirements.csv'
    assert sha((BASE/file).read_bytes())=='a882610cd282660c1dc457ee8b4d128f567811767d100812987833a1e1089017'
    raw=read(file)
    eligible=collections.defaultdict(list); ledger=[]
    for i,row in enumerate(raw):
        rid=row['Requirement ID'].strip()
        text=row['Description'].strip()
        mod=re.sub(r'[0-9].*','',rid)
        marker=bool(re.search(r'\d|<[^>]+>|\b(?:not|never|unless|except|only|without)\b',text,re.I))
        reason=next((label for test,label in [
             (not rid,'no_id'),(i+1<len(raw) and not raw[i+1]['Requirement ID'].strip(),'has_continuation'),
             (mod not in ('cES','cSB','cTBL','cTIME'),'other_module'),(('\n' in text or '\r' in text) or not text.endswith('.') or bool(re.search(r'[.!?]\s+',text)),'sentence_form'),
             (not 12<=len(text.split())<=46,'length'),(len(re.findall(r'\bshall\b',text,re.I))!=1 or not re.search(r'\bcFE shall\b',text),'actor_modal')]
             if test),'eligible')
        rank=sha(('sqj-1826|'+rid).encode())
        reg=dict(csv_record=i+1,id=rid,module=mod,marker=int(marker),reason=reason,rank=rank if reason=='eligible' else '')
        ledger.append(reg)
        if reason=='eligible':
            eligible[mod,marker].append(dict(id=rid,module=mod,marker=int(marker),rank=rank,source=text))
    selected=[]
    for mod in ('cES','cSB','cTBL','cTIME'):
        for mark,n in [(True,3),(False,9)]:
            records=sorted(eligible[mod,mark],key=lambda r:r['rank'])
            print(mod,mark,len(records))
            assert len(records)>=n
            selected.extend(records[:n])
    ids={r['id'] for r in selected}
    assert len(ids)==len(selected)==48
    for r in ledger:r['sampled']=int(r['id'] in ids)
    write('input/selection.csv',ledger)
    write('input/sources.csv',selected)
    print(collections.Counter(r['reason'] for r in ledger),len({r['source'] for r in selected}))
if __name__=='__main__':assemble()
