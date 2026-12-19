"""Sensitivity of rewrite decisions to mandatory gains and protected rules.
Standard library only. Inputs are fixed, text-free benchmark projections.
"""
from pathlib import Path
from collections import defaultdict,Counter
from itertools import combinations
from fractions import Fraction
import csv
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
def read(file):
    with (ROOT/'input'/file).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def write(file,rows):
    with (OUT/file).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
def fmt(x):return ' '.join(str(i) for i in sorted(x))
P={r['profile']:set(map(int,r['binary_rules'].split())) for r in read('profiles.csv')}
U=set.union(*P.values())
assert U==set(range(5,40)) and len(P)==6
full=tuple(P)
triple=('ISO','ECSS-S','ECSS-D')
def union(C):return set.union(*(P[j] for j in C))
def hit(G,C):return all(G & P[j] for j in C)
def accepted(G,L,C,fixed):
    return not (L & (U if fixed else union(C))) and hit(G,C)
def implied(C):
    return all(any(P[k]<=P[j] for k in C) for j in P)
subsets=[c for k in range(1,len(P)+1) for c in combinations(full,k)]
raw=defaultdict(list)
for r in read('template_statements.csv'):
    assert len(r['passes'])==35 and set(r['passes'])<={'0','1'}
    raw[r['project'],r['source'],r['template']].append((int(r['row']),{j for j,x in enumerate(r['passes'],5) if x=='1'}))
data={}
sources=defaultdict(list)
for key,rr in raw.items():
    doc,src,t=key
    if t=='free':continue
    original=raw[doc,src,'free']
    assert len(original)==1
    s=original[0][1]
    rows=[x for _,x in rr]
    c=set.intersection(*rows)
    g,l=c-s,s-c
    a=accepted(g,l,full,True)
    direct=all(all(s & profile <= row for row in rows) and
               any(all(j in row for row in rows) for j in profile-s) for profile in P.values())
    assert direct==a
    data[key]=(g,l,a)
    sources[doc,src].append((key,Fraction(sum(map(len,rows)),len(rows))-len(s),g,l,a))
assert len(data)==1230 and sum(a for g,l,a in data.values())==187
assert len(sources)==246 and all(len(v)==5 for v in sources.values())
records=[]
errors={}
for C in subsets:
    for fixed in [True,False]:
        err=set()
        for k,(g,l,a) in data.items():
            b=accepted(g,l,C,fixed)
            assert b or not a
            if b and not a:err.add(k)
        errors[C,fixed]=err
        records.append(dict(policy='fixed' if fixed else 'local',number=len(C),required=' '.join(C),
            universe=35 if fixed else len(union(C)),accepted=187+len(err),extra=len(err),
            lost=0,universal=int(implied(C) and (fixed or union(C)==U))))
write('all_subsets.csv',records)
def minimal(fixed,train):
    good=[c for c in subsets if not (errors[c,fixed] & train)]
    return [c for c in good if len(c)==len(good[0])]
assert minimal(True,set(data))==[triple] and minimal(False,set(data))==[full[:-1]]
assert not errors[triple,True] and len(errors[triple,False])==66
assert {j for j in P if any(P[k]<P[j] for k in P)}=={'INCOSE'}
assert [x['number'] for x in records if x['universal'] and x['policy']=='fixed']==[5,6]
assert [x['number'] for x in records if x['universal'] and x['policy']=='local']==[6]
assert all(hit({j},triple) and not hit({j},full) for j in [5,7])
assert accepted({6},{20},tuple(j for j in full if j!='INCOSE'),False) and not accepted({6},{20},full,False)
projects=sorted({k[0] for k in data})
report=[]
for p in ['All']+projects:
    a=[k for k in data if p=='All' or k[0]==p]
    pos=sum(data[k][2] for k in a)
    report.append(dict(project=p,n=len(a),full=pos,fixed_triple=pos+len(set(a)&errors[triple,True]),
        local_triple=pos+len(set(a)&errors[triple,False]),additional=len(set(a)&errors[triple,False])))
write('projects.csv',report)
def record(k):
    g,l,a=data[k]
    return dict(project=k[0],source=k[1],template=k[2],workbook_rows=fmt(i for i,r in raw[k]),gains=fmt(g),
                losses=fmt(l),missing_gain=' '.join(p for p in P if not g & P[p]),six=int(a))
write('local_triple_extras.csv',[record(k) for k in sorted(errors[triple,False])])
assert all(data[k][1] and hit(data[k][0],triple) for k in errors[triple,False])
folds=[{p} for p in projects]+[{'TSS','EVS'}]
held=[];fail=[]
for fold in folds:
    test={k for k in data if k[0] in fold}
    train=set(data)-test
    for fixed in (True,False):
        best=minimal(fixed,train)
        for C in best:
            extras=test&errors[C,fixed]
            common=dict(held_out=fmt(fold),mode='fixed' if fixed else 'local',required=' '.join(C))
            held.append(dict(**common,training_n=len(train),minimal_ties=len(best),test_n=len(test),
                truth_positive=sum(data[k][2] for k in test),extra=len(extras),missed=0,affected_sources=len({k[:2] for k in extras})))
            fail.extend(dict(**common,**record(k)) for k in sorted(extras))
write('document_holdouts.csv',held)
write('document_holdout_extras.csv',fail)
assert [(x['required'],x['extra'],x['affected_sources']) for x in held if x['held_out']=='EVS TSS' and x['mode']=='fixed']==[('ECSS-S ECSS-D',8,3)]
stress=[];seen=0;counts=Counter()
for k,(g,l,a) in data.items():
    doc,src,t=k
    origin=raw[doc,src,'free'][0][1]
    rows=raw[k]
    both=set.intersection(*(r for _,r in rows))
    for index,(locator,passed) in enumerate(rows):
        for j in sorted(U):
            seen+=1
            if j in passed:
                after=both-{j}
            elif all(j in r for i,(_,r) in enumerate(rows) if i!=index):
                after=both|{j}
            else:after=both
            g2,l2=after-origin,origin-after
            reduced=accepted(g2,l2,triple,True)
            complete=accepted(g2,l2,full,True)
            assert not complete or reduced
            if reduced!=complete:
                counts[k]+=1
                stress.append(dict(**record(k),row=locator,rule=j,observed_pass=int(j in passed),
                    flipped_pass=int(j not in passed),new_gains=fmt(g2),new_losses=fmt(l2),
                    new_missing_gain=' '.join(p for p in P if not g2 & P[p])))
assert seen==52220
write('single_cell_disagreements.csv',stress)
print('Single-cell changes tested, disagreements, affected rewrites and affected sources',seen,len(stress),len(counts),len({k[:2] for k in counts}))
print('Uncovered gain conditions after a change',Counter(r['new_missing_gain'] for r in stress))
rank=[]
for k,v in sources.items():
    def top(items):
        items=list(items)
        return [x for x in items if x[1]==max(y[1] for y in items)]
    mean=top(x for x in v if x[1]>0)
    safe=top(x for x in v if x[2] and not x[3])
    strict=top(x for x in v if x[4])
    rank.append(dict(project=k[0],source=k[1],positive=int(bool(mean)),all_mean_top_lose=int(bool(mean) and all(x[3] for x in mean)),
      any_mean_top_lose=int(any(x[3] for x in mean)),pooled=int(bool(safe)),strict=int(bool(strict)),
      all_pooled_top_strict=int(bool(safe) and all(x[4] for x in safe)),any_pooled_top_strict=int(any(x[4] for x in safe)),
      mean_top=' | '.join(x[0][2] for x in mean),pooled_top=' | '.join(x[0][2] for x in safe),strict_top=' | '.join(x[0][2] for x in strict)))
write('selection.csv',rank)
assert [sum(x[f] for x in rank) for f in ['positive','all_mean_top_lose','any_mean_top_lose','pooled','strict','all_pooled_top_strict','any_pooled_top_strict']]==[197,58,63,152,89,87,88]
assert sum(r['all_mean_top_lose'] and r['pooled'] for r in rank)==13
print('Verified 126 policies, selection and all holdouts.')
