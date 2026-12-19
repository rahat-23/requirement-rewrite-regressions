"""Build both extracts from the v3.0.0 template workbook and the named May 2026 archive."""
import hashlib, csv, re, sys, json
from collections import defaultdict
from pathlib import Path
import openpyxl
ROOT=Path(__file__).resolve().parent
rev='96ea441a17cd805d38f9cedba596e124d668191c'
wbfile='Data/TemplateComparisonAnalytics.xlsx'
digests={wbfile:'0a4dbb5bf8cdcce77c4ea042dc6c7464a69248e668b4c5b9c666748fa8f123ba',
'original_requirements.csv':'b28f4b08da5109ec5209e03582d87dfb7f0dd95fb0d40df5e2bcfda9ee8973cd',
'random_improvements.csv':'edc9929ee5d77068b51bb06438ffc263276c1d2663f7cc5750191976bd3d1190',
'improved_requirements.csv':'25c6f6bf76801fde31323625475f6d037874a66f4c88b08b6b91169cbb24cbae',
'issues.csv':'c27ff724b61a11434586461acbd09ec3e29d06270929d0e39669e2a70b1ad4da'}
def write(out,name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def read(name):
    with Path(name).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def clean(s):return ' '.join(s.split())
def build(raw,out):
    out.mkdir(exist_ok=True,parents=True)
    for f,d in digests.items():
        h=hashlib.sha256
        assert h((raw/f).read_bytes()).hexdigest()==d,f
    w=openpyxl.load_workbook(raw/wbfile,read_only=True,data_only=True)
    projects=['FLEX','ECSS_E60-30','CS_E 50','TSS','EVS']
    templates=['EARS','MASTER','advEARS','boilerplates (DODT)','SPIDER']
    ignore={('TSS','14'),('TSS','15'),('EVS','24.1')}
    overview={'ISO':'ISO 29148','INCOSE':'INCOSE GWR','SOPHIST':'Sophist Rules','ECSS-S':'ECSS-E-ST-10-06C','ECSS-D':'ECSS-D-00-01','NASA':'NASA HB'}
    prof=[]
    for k,name in overview.items():
        ids=[int(m[1]) for row in w['Overview '+name].iter_rows(values_only=True) if (m:=re.match(r'^R(\d+)\s',str(row[0])))]
        assert len(ids)==len(set(ids))
        prof.append(dict(profile=k,worksheet='Overview '+name,original_rules=' '.join(map(str,ids)),binary_rules=' '.join(str(i) for i in ids if i>=5)))
    write(out,'profiles',prof)
    A=[]; alltext=set()
    for p in projects:
        for t in ['free']+templates:
            it=w[p+' '+t].iter_rows(min_row=15,values_only=True)
            header=next(it)
            cols={int(m[1]):j for j,name in enumerate(header) if (m:=re.search(r'\(R(\d+)\)',str(name))) and not name.startswith('Ø')}
            assert sorted(cols)==list(range(1,40))
            for i,row in enumerate(it,16):
                if row[0] is None or not isinstance(row[1],str) or not row[1].strip():continue
                k=str(row[0])
                if (p,k) in ignore:continue
                if t=='free':alltext.add(clean(row[1]).casefold())
                bits=[row[cols[j]] for j in range(5,40)]
                assert set(bits)<={0,1}
                A.append(dict(project=p,source=k,template=t,row=i,passes=''.join(str(int(b)) for b in bits)))
    # Do not keep orphaned split/merged identifiers outside the retained keys.
    keys={(v['project'],v['source']) for v in A if v['template']=='free'}
    A=[v for v in A if (v['project'],v['source']) in keys]
    assert len(keys)==246 and len(A)==1738
    write(out,'template_statements',A)
    a,b,c,issues=[read(raw/f) for f in ('original_requirements.csv','random_improvements.csv',
                                         'improved_requirements.csv','issues.csv')]
    A={v['uuid']:v for v in a}
    # Keys in the May release are explicit. The human-readable ID is a separate cross-check.
    for v in c:
        assert v['original_id']==A[v['original_uuid']]['id']
        assert isinstance(json.loads(v['user_inputs']),dict)
    C=defaultdict(list)
    for v in c:C[v['original_uuid']].append(v)
    assert len(a)==len(b)==len(A)==75 and len(c)==79 and len(set(v['improved_uuid'] for v in c))==79
    assert set(A)==set(C)==set(v['base_id'] for v in b) and len(set(v['improvement_id'] for v in b))==75
    rules=list(a[0])[3:]
    assert rules==list(b[0])[3:-1] and len(rules)==28
    assert not alltext.intersection(clean(v['text']).casefold() for v in a)
    def bits(r):
        s=''.join(str(1-int(r[j])) for j in rules)
        assert len(s)==28 and set(s)<={'0','1'}
        return s
    B=[]
    for r in b:
        k=r['base_id'];s=A[k];items=C[k]
        same=[v for v in items if clean(v['improved_requirement'])==clean(r['text'])]
        assert len(same)==1
        v=same[0]; idok=v['improved_uuid']==r['improvement_id']
        assert idok or (len(items)==1 and r['improvement_id'] not in {j['improved_uuid'] for j in c})
        assert all(clean(u['original_requirement']).lstrip('"')==clean(s['text']).lstrip('"') for u in items)
        B.append(dict(source_id=s['id'],uuid=k,rated_id=r['improvement_id'],inventory_id=v['improved_uuid'],n_outputs=len(items),
            exact_id=int(idok),source_match=int(clean(s['text'])==clean(v['original_requirement'])),input_present=int(bool(json.loads(v['user_inputs']))),
            source_pass=bits(s),rated_pass=bits(r),semantic_code=int(r['semantic_change'])))
    write(out,'refactoring',B)
    # Independently extract issue presence for the same 75 source UUIDs.
    # No explanatory text or new ratings are needed for this sensitivity check.
    D={r['uuid']:r for r in issues}
    assert len(issues)==len(D)==78 and set(A)<=set(D) and len(set(D)-set(A))==3
    assert list(issues[0])[3:]==rules
    alt=[]
    for src in B:
        u=src['uuid']
        assert clean(A[u]['text'])==clean(D[u]['text'])
        for rule in rules:
            cell=D[u][rule]
            assert cell=='0' or isinstance(json.loads(cell),dict)
        alt.append(dict(uuid=u,issue_pass=''.join('1' if D[u][rule]=='0' else '0' for rule in rules)))
    write(out,'issue_indicators',alt)
    (out/'refactoring_fields.txt').write_text('\n'.join(rules)+'\n',encoding='utf-8',newline='\n')
    print('Verified inputs, complete joins and zero normalized cross-dataset source matches.')
if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else ROOT/'input')
