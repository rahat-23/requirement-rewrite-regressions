"""Check both upstream Zenodo archives and reconstruct the numerical inputs without running external code."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import csv
import hashlib
import json
import sys
import extract

TEMPLATE = 'c1573a19420c77e29a705e0ba7691a7b3db64cda307ff58fb8dc836926c4c0f8'
REFACTORING = '1297dcaf7c0140bdb6b232e21e275fa604b46bcad5eb1eb47144dd778212194d'
PREVIOUS = '1a83897121fbd1974c34c46e24f3504a47f38aeb6b174de7f00a271b1c3a5e60'
NASA = 'a882610cd282660c1dc457ee8b4d128f567811767d100812987833a1e1089017'
ROOT = Path(__file__).resolve().parent

def check(p, expected):
    if hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
        raise ValueError(f'Unexpected SHA-256 for {p.name}. Use the exact release in README.md.')

def member(archive, suffix, target):
    matches=[n for n in archive.namelist() if n==suffix or n.endswith('/'+suffix)]
    assert len(matches)==1, (suffix,matches)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(archive.read(matches[0]))

def old_comparison(raw, previous):
    """Optional historical cross-check. The primary extraction reads only the named May package."""
    for f in ('original_requirements.csv','random_improvements.csv'):
        assert (previous/f).read_bytes()==(raw/f).read_bytes(), f
    check(previous/'all_improvements.csv', PREVIOUS)
    old=extract.read(previous/'all_improvements.csv')
    new=extract.read(raw/'improved_requirements.csv')
    lookup={r['improvement_id']:r for r in old}
    assert len(old)==len(lookup)==len(new)==79
    assert set(lookup)=={r['improved_uuid'] for r in new}
    n_duplicate=0
    for r in new:
        earlier=lookup[r['improved_uuid']]
        assert earlier['original_id']==r['original_uuid']
        assert earlier['original_requirement']==r['original_requirement']
        assert earlier['improvement']==r['improved_requirement']
        history=json.loads(earlier['user_input'])
        current=json.loads(r['user_inputs'])
        assert isinstance(current,dict) and isinstance(history,list)
        assert bool(history)==bool(current)
        merged={}
        seen=False
        for obj in history:
            if set(merged).intersection(obj):
                seen=True
            merged.update(obj)
        assert merged==current
        n_duplicate += int(seen)
    assert n_duplicate==2
    print('Historical check passed. Both rating files are byte-identical. All 79 output IDs, source IDs, texts and input-presence indicators agree. Two input histories have repeated keys.')

def main():
    if not __debug__:
        sys.exit('Run with assertions enabled.')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('template_zip',type=Path,help='Zenodo 13343495 original ZIP')
    parser.add_argument('refactoring_zip',type=Path,help='Zenodo 20394418 original ZIP')
    parser.add_argument('--earlier',type=Path,help='optional folder containing the three CSVs from Zenodo 18771450')
    parser.add_argument('--nasa',type=Path,default=ROOT.parent/'nasa_pilot/input/cFE_FunctionalRequirements.csv')
    args=parser.parse_args()
    check(args.template_zip,TEMPLATE)
    check(args.refactoring_zip,REFACTORING)
    check(args.nasa,NASA)
    with TemporaryDirectory() as tmp:
        raw=Path(tmp)/'raw'
        out=Path(tmp)/'rebuilt'
        with ZipFile(args.template_zip) as t, ZipFile(args.refactoring_zip) as r:
            member(t,extract.wbfile,raw/extract.wbfile)
            for name in extract.digests:
                if name!=extract.wbfile:
                    member(r,'data/'+name,raw/name)
        # Independent reconstruction from the 28 shared violation indicators.
        from collections import Counter
        original=extract.read(raw/'original_requirements.csv')
        revised=extract.read(raw/'random_improvements.csv')
        fields=list(original[0])[3:]
        assert len(fields)==28 and fields==list(revised[0])[3:-1]
        assert len(original)==len(revised)==75
        assert len({x['uuid'] for x in original})==75
        assert {x['uuid'] for x in original}=={x['base_id'] for x in revised}
        assert all(row[k] in ('0','1') for row in original+revised for k in fields)
        before,after=[sum(int(row[k]) for row in rows for k in fields) for rows in (original,revised)]
        codes=Counter(r['semantic_change'] for r in revised)
        assert (before,after)==(275,112) and codes=={'0':69,'1':5,'2':1}
        print(f"Released binary flags, 75 rows. Violations fell from {before} to {after} ({100*(before-after)/before:.1f}%). Zero semantic-change codes: {codes['0']}/75 ({100*codes['0']/75:.1f}%).")
        extract.build(raw,out)
        assert {p.name for p in out.iterdir()}=={p.name for p in (ROOT/'input').iterdir() if p.is_file() and not p.name.startswith('.')}
        for p in out.iterdir():
            assert p.read_bytes()==(ROOT/'input'/p.name).read_bytes(),p.name
        issues=extract.read(raw/'issues.csv')
        keys={r['uuid'] for r in original}
        common=[r for r in issues if r['uuid'] in keys]
        assert len(common)==75 and sum(r[k]!='0' for r in common for k in fields)==274
        print('The issue log has 274 positive cells on the matched sources. The binary CSV has 275.')
        if args.earlier:
            old_comparison(raw,args.earlier)
    print('PASS. The two named releases reproduce all five input files exactly. The cFE snapshot also matches.')

if __name__=='__main__':
    main()
