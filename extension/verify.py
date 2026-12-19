"""Independent pass using integer masks and a complete recomputation of each counterfactual."""
from pathlib import Path
import csv
from collections import defaultdict
from functools import reduce
from operator import and_,or_
base=Path(__file__).resolve().parent
def csvread(name):
    with (base/name).open(encoding='utf8') as f:return list(csv.DictReader(f))
p={r['profile']:sum(1<<(39-i) for i in map(int,r['binary_rules'].split())) for r in csvread('input/profiles.csv')}
u=(1<<35)-1
triple=['ISO','ECSS-S','ECSS-D']
data=defaultdict(list)
for r in csvread('input/template_statements.csv'):
    data[r['project'],r['source'],r['template']].append((r['row'],int(r['passes'],2)))
def verdict(before,after,profiles,guard):
    return (before & guard) == (after & before & guard) and all((after & ~before & p[q]) for q in profiles)
def key(r):return r['project'],r['source'],r['template']
entries={}
fchanges=set()
for k,items in data.items():
    if k[-1]=='free':continue
    s=data[k[:2]+('free',)][0][1]
    units=[v for idx,v in items]
    entries[k]=(s,reduce(and_,units))
    for i,(row,b) in enumerate(items):
        for bit in range(35):
            new=units.copy()
            new[i]=b^(1<<bit)
            c=reduce(and_,new)
            if verdict(s,c,p,u)!=verdict(s,c,triple,u):
                fchanges.add(k+(row,str(39-bit)))
assert len(fchanges)==10 and fchanges=={key(r)+(r['row'],r['rule']) for r in csvread('results/single_cell_disagreements.csv')}
truth={k for k,(b,c) in entries.items() if verdict(b,c,p,u)}
assert len(truth)==187
for r in csvread('results/all_subsets.csv'):
    C=r['required'].split()
    guard=u if r['policy']=='fixed' else reduce(or_,[p[j] for j in C])
    outcome={k for k,(b,c) in entries.items() if verdict(b,c,C,guard)}
    assert truth<=outcome and len(outcome)==int(r['accepted'])
    if C==triple and r['policy']=='local':
        assert outcome-truth=={key(x) for x in csvread('results/local_triple_extras.csv')}
    if r['universal']=='0':
        # Each omitted requirement on gains needs only one missing profile as a witness.
        bad=any(verdict(0,u & ~p[j],C,guard) and not verdict(0,u & ~p[j],p,u) for j in p)
        if not bad:
            # Discarded protection can be witnessed by a source passing only that rule.
            bad=any(verdict(1<<i,u^(1<<i),C,guard) and not verdict(1<<i,u^(1<<i),p,u) for i in range(35))
        assert bad
print('Independent bit-mask audit verified subset totals, reduced-policy exceptions, counterexamples and all one-cell changes.')
