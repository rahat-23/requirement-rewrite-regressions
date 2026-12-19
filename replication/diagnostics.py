"""Additional tabulations and sensitivities. No new labels are created."""
from extract import read,write,ROOT
import numpy as np
from collections import Counter,defaultdict
from math import sqrt
o=ROOT/'results'
def get(name):return read(o/(name+'.csv'))
m=get('candidate_decisions');r=get('external_pairs')
def wilson(x,n):
    z=1.95996398454
    p=x/n;adj=1+z*z/n
    mid=(p+z*z/(2*n))/adj
    d=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/adj
    return mid-d,mid+d
res=[]
for sample,data in [('one',[z for z in r if z['n']=='1']),('strict',[z for z in r if z['strict']=='1'])]:
    for stratum in ('all','0','1'):
        f=[v for v in data if stratum in ('all',v['input'])]
        for outcome,denom in [('masked','net'),('flag','clear'),('flag','net'),('joint',None)]:
            z=[v for v in f if not denom or int(v[denom])]
            x=sum(int(v[outcome]) for v in z)
            lo,hi=wilson(x,len(z))
            res.append(dict(sample=sample,input=stratum,outcome=outcome,denominator=denom or 'all',x=x,n=len(z),lower=lo,upper=hi))
write(o,'external_intervals',res)
blocks=defaultdict(lambda:np.zeros(5,dtype=int))
for v in get('statement_rule_cost'):
    if v['endpoint']=='Six':
        blocks[v['project'],v['source']]+=np.array([int(v[k]) for k in ('hybrid','bottleneck','number','gain','candidate_cells')])
gen=np.random.default_rng(1826)
out=[]
for p in sorted({k[0] for k in blocks}):
    a=np.array([v for (pp,_),v in blocks.items() if pp==p])
    out.append(a[gen.integers(len(a),size=(10000,len(a)))].sum(axis=1))
hy,sm,num,gn,total=sum(out).T
cost=[]
for k,v in [('hybrid_vs_numeric',1-hy/num),('hybrid_vs_bottleneck',1-hy/sm),('bottleneck_vs_gain',1-sm/gn),('hybrid_vs_full',1-hy/total)]:
    q=np.quantile(v,[.025,.975])
    cost.append(dict(comparison=k,lo=q[0],hi=q[1]))
write(o,'query_intervals',cost)
def count(f,*keys):return [sum(int(v[k]) for v in f) for k in keys]
t=[]
for name in sorted({v['template'] for v in m}):
    g=[v for v in m if v['template']==name]
    t.append(dict(template=name,**{k:sum(int(v[k]) for v in g) for k in ['n','positive_mean','any_profile','All35','Six']},masked=sum(int(v['positive_mean']) and int(v['nl'])>0 for v in g)))
write(o,'templates',t)
stats=dict(six_histogram=dict(sorted(Counter(v['n_profiles'] for v in m).items())),headroom_losses=sum(v['All35']=='1' and v['room']=='0' for v in m),core_count=sum(v['Core4']=='1' and v['Six']=='1' for v in m),extra_rule_count=sum(v['core_gain']=='0' and v['Six']=='1' for v in m),relaxed=sum(int(v['permitted_saturation']) for v in m),relabeling_quantiles=np.quantile([int(v['passes']) for v in get('relabeling')],[.025,.50,.975]).tolist(),relabeling_at_least_observed=sum(int(v['passes'])>=187 for v in get('relabeling')),no_query=sum(v['endpoint']=='Six' and v['hybrid']=='0' for v in get('statement_rule_cost')),split_any_loss=sum(int(v['n'])>1 and int(v['nl'])>0 for v in m))
import json
(o/'checks.json').write_text(json.dumps(stats,indent=2)+'\n')
print(stats)
