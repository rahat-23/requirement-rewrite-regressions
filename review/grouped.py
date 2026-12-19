"""Compute review results from counts only. No individual observations or source keys."""
import csv,math,itertools,collections
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent;out=root/'results';out.mkdir(exist_ok=True)
def load(name):
    with (root/'input'/name).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (out/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def count(rows,test=lambda r:True):return sum(int(r['n']) for r in rows if test(r))
def ok(r,s=''):return r['meaning'+s]=='preserved' and r['writing'+s]=='better'
limits=[];mats=[];agreements=[];tallies=[];bounds=[];dif={};magr=[]
paired=load('paired_counts.csv');final=load('final_counts.csv')
dim={'meaning':['preserved','changed','unclear'],'writing':['better','similar','worse','unclear']}
def tally(g,j,rr):
    k='' if j=='final' else '_'+j
    t=dict(group=g,stage=j,n=count(rr))
    for var,l in dim.items():
        for v in l:t[var+'_'+v]=count(rr,lambda r:r[var+k]==v)
    t['joint']=count(rr,lambda r:ok(r,k));tallies.append(t)
    dif[g,j]=t['joint']/t['n']
for g in ['pass','flagged','prefix','model','all']:
    choose=lambda r: g==r['group'] or g=='all' or (g=='model' and r['group']!='prefix')
    rr=list(filter(choose,paired));ff=list(filter(choose,final));n=count(rr)
    assert n==count(ff)
    for j in ('A','B'):tally(g,j,rr)
    tally(g,'final',ff)
    same=lambda r:r['meaning_A']==r['meaning_B'] and r['writing_A']==r['writing_B']
    referred=count(rr,lambda r:not same(r) or 'unclear' in (r['meaning_A'],r['writing_A']))
    both=count(rr,lambda r:ok(r,'_A') and ok(r,'_B'))
    intact=count(rr,lambda r:ok(r,'_A') or ok(r,'_B'))
    sep=count(rr,lambda r:'preserved' in (r['meaning_A'],r['meaning_B']) and 'better' in (r['writing_A'],r['writing_B']))
    bounds.append(dict(group=g,n=n,same_both=count(rr,same),referred=referred,minimum=both,maximum_intact=intact,maximum_separate=sep))
    for column,levels in dim.items():
        c=collections.Counter()
        for r in rr:c[r[column+'_A'],r[column+'_B']]+=int(r['n'])
        po=sum(c[k,k] for k in levels)/n
        pe=sum(sum(c[k,l] for l in levels)*sum(c[l,k] for l in levels) for k in levels)/n**2
        agreements.append(dict(group=g,dimension=column,n=n,raw=po,kappa=(po-pe)/(1-pe) if pe<1 else 'undefined'))
        # Cohen (1960), pp. 39–42. Hold both marginal distributions fixed.
        row=[sum(c[k,l] for l in levels) for k in levels]
        col=[sum(c[l,k] for l in levels) for k in levels]
        observed=sum(c[k,k] for k in levels)
        ceiling=sum(min(x,y) for x,y in zip(row,col))
        assert sum(row)==sum(col)==n
        assert observed<=ceiling==n-sum(abs(x-y) for x,y in zip(row,col))/2
        expected=sum(x*y for x,y in zip(row,col))
        def coefficient(matches):
            if n*n==expected:
                return 'undefined'
            return (n*matches-expected)/(n*n-expected)
        k=coefficient(observed)
        if k=='undefined':
            assert agreements[-1]['kappa']=='undefined'
        else:
            assert math.isclose(k,agreements[-1]['kappa'],abs_tol=1e-12)
        limits.append(dict(group=g,dimension=column,n=n,observed_matches=observed,
                           maximum_matches=ceiling,minimum_disagreements=n-ceiling,
                           additional_disagreements=ceiling-observed,chance_agreement=pe,
                           kappa=k,maximum_kappa=coefficient(ceiling)))
        for k,l in itertools.product(levels,repeat=2):
            mats.append(dict(group=g,dimension=column if column=='meaning' else 'quality',A=k,B=l,n=c[k,l]))
write('marginal_limits.csv',limits)
write('confusion.csv',mats);write('agreement.csv',agreements);write('tallies.csv',tallies);write('bounds.csv',bounds)
assert bounds[-1]['n']==120 and bounds[-1]['referred']==73 and bounds[-1]['same_both']==49
assert [r['joint'] for r in tallies if r['stage']=='final']==[4,2,1,6,7]
assert [r['minimum'] for r in bounds[:3]]==[3,0,0]
modal=load('modal_counts.csv');mf=load('modal_final.csv')
for v in ['0','1']:
    rr=[r for r in modal if r['shall']==v];ff=[r for r in mf if r['shall']==v]
    magr.append(dict(shall=v,n=count(rr),matches=count(rr,lambda r:r['meaning_A']==r['meaning_B']),
                     changed=count(ff,lambda r:r['meaning']=='changed'),unclear=count(ff,lambda r:r['meaning']=='unclear'),joint=count(ff,ok)))
write('modal.csv',magr)
assert [r['matches'] for r in magr]==[8,40]
test=[]
for r in load('sign_counts.csv'):
    a,b,t=map(int,[r['positive'],r['negative'],r['tie']]);n=a+b
    p=min(1,2*sum(math.comb(n,i) for i in range(min(a,b)+1))/2**n)
    j=r['stage'];k=j if j in 'AB' else 'final'
    test.append(dict(stage=j,delta=dif['pass',k]-dif['flagged',k],positive=a,negative=b,tied=t,p=p,
        adjusted=min(1,2*p) if j in 'AB' else 'exploratory'))
write('contrasts.csv',test)
assert [r['p'] for r in test]==[.03125,.25,.5]
hist=collections.defaultdict(list)
for r in load('bootstrap_histograms.csv'):hist[r['statistic']].extend([float(r['value'])]*int(r['frequency']))
interval=[]
for k,v in sorted(hist.items()):
    assert len(v)==50000
    l,h=np.quantile(v,[.025,.975],method='linear')
    interval.append(dict(statistic=k,n=len(v),low=round(float(l),7),high=round(float(h),7)))
write('intervals.csv',interval)
for axis in ('meaning','writing'):
    z=[r for r in load('author_transitions.csv') if r['axis']==axis]
    assert sum(int(r['cases']) for r in z)==73
    assert all(r['reviewer_A']!=r['reviewer_B'] or r['author']==r['reviewer_A'] for r in z)
print('Recomputed rater agreement, bounds, final counts, contrasts and bootstrap percentiles from grouped data.')
