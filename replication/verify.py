"""Check published aggregates and witness logs independently of the selection code."""
from collections import defaultdict,Counter
from pathlib import Path
from extract import ROOT,read
import json
I=ROOT/'input';O=ROOT/'results'
def result(name):return read(O/(name+'.csv'))
A=defaultdict(list)
for r in read(I/'template_statements.csv'):
    A[r['project'],r['source'],r['template']].append(list(map(int,r['passes'])))
Q=[{int(j)-5 for j in r['binary_rules'].split()} for r in read(I/'profiles.csv')]
def direct(b,c,prof):
    values=[min(z) for z in zip(*c)]
    return all(all(values[j]>=b[j] for j in p) and any(values[j]>b[j] for j in p) for p in prof)
mat=result('candidate_decisions')
assert len(mat)==1230
for r in mat:
    k=(r['project'],r['source'])
    c=A[k+(r['template'],)];s=A[k+('free',)][0]
    assert direct(s,c,Q)==int(r['Six'])
    assert direct(s,c,[range(35)])==int(r['All35'])
    assert int(r['positive_mean'])==(sum(map(sum,c))>len(c)*sum(s))
assert [sum(int(r[k]) for r in mat) for k in ['Six','All35','ISO','NASA','positive_mean']]==[187,336,385,384,621]
assert sum(r['ISO']!=r['NASA'] for r in mat)==115
B={r['source_id']:r for r in read(I/'refactoring.csv')}
t=result('traces')
assert len(t)==4991
for r in t:
    ext=r['endpoint']=='External'
    if ext:
        b=B[r['source']]
        s=list(map(int,b['source_pass'])); c=[list(map(int,b['rated_pass']))]
    else:
        k=(r['project'],r['source']); c=A[k+(r['template'],)];s=A[k+('free',)][0]
    prof=Q if r['endpoint']=='Six' else [range(len(s))]
    y=int(r['positive'])
    # Complete all unknown cells adversarially. Monotonicity makes this decisive.
    test=[[1-y]*len(s) for line in c]
    for triple in r['cells'].split():
        k,j,v=map(int,triple.split('/'));j-=0 if ext else 5
        assert c[k-1][j]==v
        test[k-1][j]=v
    assert direct(s,test,prof)==y==direct(s,c,prof)
z=next(x for x in result('costs') if x['group']=='All' and x['endpoint']=='Six')
assert [int(z[k]) for k in ['candidate_cells','minimum','number','gain','bottleneck','hybrid']]==[52220,8235,17199,13430,11510,10816]
assert sum(len(r['cells'].split()) for r in t if r['policy']=='hybrid' and r['endpoint']=='Six')==10816
b=[v for v in B.values() if int(v['n_outputs'])==1]
net=[v for v in b if v['rated_pass'].count('1')>v['source_pass'].count('1')]
clear=[v for v in net if all(x<=y for x,y in zip(v['source_pass'],v['rated_pass']))]
assert [len(b),len(net),len(clear),sum(v['semantic_code']!='0' for v in clear)]==[71,63,44,2]
assert sum(v['input_present']=='1' and v not in clear for v in net)==19
assert {v['source_id'] for v in clear if v['semantic_code']!='0'}=={'41','51'}
print('Verified 1,230 group decisions, 4,991 complete traces under adverse completions, external pairs and primary totals.')
