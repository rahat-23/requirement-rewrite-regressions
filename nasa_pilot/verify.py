"""Check the frozen pilot with alternative counts and a second word-edit algorithm."""
from pathlib import Path
import csv,json,re,hashlib,collections,itertools
base=Path(__file__).resolve().parent
def read(fn):
    with open(base/fn,newline='') as f:return list(csv.DictReader(f))
def archived(sub):
    records={}
    for f in (base/sub).glob('*.jsonl'):
        for line in f.read_text().splitlines():
            r=json.loads(line)
            ans=r['response']
            k=(r['tag'],r['condition'],r['id'])
            assert ans['model']==r['tag']==f.stem and k not in records
            assert ans['system_fingerprint']=='b6500-a7a98e0f'
            assert r['request']['temperature']==0 and r['request']['seed']==1826
            records[k]=ans['choices'][0]['message']['content'].strip()
    return records
def split(t):return re.findall(r'\w+',t.casefold())
def check(d):
    s,t=d['source'],d['response']
    assert str(int(bool(t) and len(t.split())<len(s.split())))==d['shorter']
    assert str(int(s==t))==d['copy']
    assert len(s.split())==int(d['source_words'])
    assert len(t.split())==int(d['output_words'])
    assert str(int(all(d[f]=='1' for f in ['line','actor','modal','trigger','polarity','numbers','placeholders'])))==d['retains']
    assert str(int(d['retains']=='1' and d['shorter']=='1'))==d['joint']
def edit(a,b):
    m=[[0]*(len(b)+1) for _ in range(len(a)+1)]
    for i in range(len(a)+1):m[i][0]=i
    for j in range(len(b)+1):m[0][j]=j
    for i,x in enumerate(a,1):
        for j,y in enumerate(b,1):
            m[i][j]=min(m[i-1][j]+1,m[i][j-1]+1,m[i-1][j-1]+int(x!=y))
    return m[-1][-1]
def main():
    for fn in ['DESIGN.sha256','CHALLENGE.sha256']:
        for row in (base/fn).read_text().splitlines():
            digest,file=row.split()
            assert digest==hashlib.sha256((base/file).read_bytes()).hexdigest()
    a=archived('raw');b=archived('repeat');z=archived('challenge')
    assert a.keys()==b.keys() and len(a)==288 and len(z)==558
    assert sum(a[k]==b[k] for k in a)==264
    source={x['Requirement ID']:x['Description'].strip() for x in read('input/cFE_FunctionalRequirements.csv') if x['Requirement ID']}
    assert len(source)==414
    first=read('results/outputs.csv'); second=read('results/challenge_outputs.csv')
    def check_rows(rows,out):
        for d in rows:
            check(d)
            assert source[d['id']]==d['source']
            if d['condition']!='control':
                assert d['response']==out[d['model'],d['condition'],d['id']]
    check_rows(first,a);check_rows(second,z)
    first=[d for d in first if d['condition']!='control']
    assert [sum(int(x[f]) for x in first) for f in ['copy','shorter','joint']]==[133,95,49]
    assert collections.Counter(x['ai_code'] for x in first if x['joint']=='1')=={'P':31,'C':7,'U':11}
    orig={tuple(split(x['source'])) for x in first};new={tuple(split(x['source'])) for x in second}
    assert len(orig)==48 and len(new)==93 and not orig&new
    pairs=read('input/pairs.csv')
    assert len(pairs)==106
    for p in pairs:assert 1<=int(p['distance'])==edit(split(source[p['left']]),split(source[p['right']]))<=3
    for r in read('results/challenge_pairs.csv'):
        x,y=split(r['left_output']),split(r['right_output'])
        assert edit(x,y)==int(r['after']) and (x==y)==bool(int(r['collapse']))
    for r in read('results/challenge_summary.csv'):
        p=[v for v in read('results/challenge_pairs.csv') if v['condition']==r['condition'] and v['model']==r['model']]
        assert len(p)==106 and sum(int(x['collapse']) for x in p)==int(r['collapsed'])
    print('Verified all 1,134 model calls, example provenance, pilot totals, disjoint source texts and follow-up distances.')
if __name__=='__main__':main()
