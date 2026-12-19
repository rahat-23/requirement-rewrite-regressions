"""Run all numerical analyses from the frozen, text-free inputs. Python 3.11+."""
from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
import csv, statistics as st, random, json, math
import numpy as np
from audit import verdict, hitting, bound, inspect, tiny_checks
from extract import read, write
ROOT=Path(__file__).resolve().parent
IN=ROOT/'input'
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)
SEED=1826
def decode(bits,start=5):return {k for k,x in enumerate(bits,start) if x=='1'}
def encode(x):return ' '.join(map(str,sorted(x)))
P={r['profile']:set(map(int,r['binary_rules'].split())) for r in read(IN/'profiles.csv')}
Q=list(P.values()); U=set.union(*Q); core=set.intersection(*Q)
assert U==set(range(5,40)) and core=={6,17,29,36}
manual={6,7,9,11,14,25,27,29,31,32,33,36,37,38,39}
S={};A=defaultdict(list);loc=defaultdict(list);sr={}
for r in read(IN/'template_statements.csv'):
    k=r['project'],r['source'];key=k+(r['template'],);v=decode(r['passes'])
    if key[2]=='free':
        assert k not in S
        S[k]=v;sr[k]=r['row']
    else:A[key].append(v);loc[key].append(r['row'])
assert len(A)==1230 and len(S)==246 and Counter(k[:2] for k in A)=={k:5 for k in S}
assert sum(map(len,A.values()))==1492
projects=sorted(set(k[0] for k in S))
T=sorted({k[2] for k in A})
scenarios={**{p:[q] for p,q in P.items()},'All35':[U],'Manual15':[manual],'Core4':[core],'Six':Q,'ISO_NASA':[P['ISO'],P['NASA']]}
for rem in [{5},{5,30},{12},{5,12,30}]:
    scenarios['omit_'+encode(rem).replace(' ','_')]=[p-rem for p in Q]
for j in U:scenarios['drop_R'+str(j)]=[p-{j} for p in Q]
for p in P:scenarios['drop_'+p]=[q for k,q in P.items() if k!=p]
matrix=[];snap=[];X=[];single=[];notes=[];raw={}
def cases(k):
    p,i,t=k; return dict(project=p,source=i,template=t)
for key,cs in A.items():
    s=S[key[:2]];c=set.intersection(*cs);g=c-s;l=s-c;n=len(cs)
    result={p:int(verdict(s,cs,q)) for p,q in scenarios.items()}
    frac=sum(len(v)-len(s) for v in cs)>0
    assert result['Six']==int(not l and all(g&p for p in Q))
    head=all(p-s for p in Q)
    relaxed=bool(g) and not l and all(g&p or not p-s for p in Q)
    labels=[p for p in P if result[p]]
    d=dict(**cases(key),source_row=sr[key[:2]],candidate_rows=' '.join(loc[key]),n=n,gains=encode(g),losses=encode(l),ng=len(g),nl=len(l),positive_mean=int(frac),positive_net=int(len(g)>len(l)),room=int(head),any_profile=int(bool(labels)),n_profiles=len(labels),permitted_saturation=int(relaxed),core_gain=int(bool(g&core)),witness=encode(hitting(g,Q)) if result['Six'] else '',**{p:result[p] for p in list(scenarios)[:11]})
    raw[key]=result
    matrix.append(d)
    for name,q in {**P,'All35':U,'Manual15':manual,'Core4':core}.items():
        gain=g&q;loss=l&q;mean=sum(len(v&q)-len(s&q) for v in cs)>0
        single.append(dict(**cases(key),profile=name,n=n,positive=int(mean),nochange_positive=int(mean and not gain and not loss),masked=int(mean and bool(loss)),compensation=int(bool(loss) and len(gain)>len(loss)),loss=int(bool(loss)),passes=result[name]))
    if n>1:
        for name,qs in list(scenarios.items())[:11]:
            each=[int(verdict(s,[x],qs)) for x in cs]
            assert min(each)>=result[name]
            snap.append(dict(**cases(key),profile=name,n=n,full=result[name],passing_children=sum(each),uniform=st.mean(each),first=each[0],last=each[-1],any_child=max(each),every_child=min(each),lost_rule=int(bool(l&set.union(*qs)))))
write(OUT,'candidate_decisions',matrix)
write(OUT,'split_sampling',snap)
write(OUT,'within_profile',single)
def sums(rows,names):return {k:sum(r[k] for r in rows) for k in names.split()}
for p in list(P)+['All35','Manual15','Core4']:
    rr=[r for r in single if r['profile']==p]
    notes.append(dict(profile=p,**sums(rr,'positive nochange_positive masked compensation loss passes')))
write(OUT,'means',notes)
for name,qs in list(scenarios.items())[:11]:
    rr=[r for r in snap if r['profile']==name];total=sum(r['uniform'] for r in rr);ideal=sum(r['full'] for r in rr)
    X.append(dict(profile=name,groups=len(rr),**sums(rr,'full uniform first last any_child every_child'),excess=total-ideal,excess_loss=sum(r['uniform']*r['lost_rule'] for r in rr),error_share=(total-ideal)/total))
write(OUT,'sampling_summary',X)
source=[]
for k,v in S.items():
    f=[r for r in matrix if (r['project'],r['source'])==k]
    m={z:max(r[z] for r in f) for z in ['positive_mean','All35','Six','any_profile','permitted_saturation','room','ISO_NASA']+list(P)}
    source.append(dict(project=k[0],source=k[1],separate=int(all(m[z] for z in P)),**m))
write(OUT,'source_decisions',source)
totals=[]
for proj in ['All']+projects:
    r=[r for r in source if proj=='All' or r['project']==proj]
    totals.append(dict(project=proj,n=len(r),**sums(r,'positive_mean any_profile All35 room separate Six permitted_saturation ISO_NASA '+' '.join(P))))
write(OUT,'project_totals',totals)
ss=[]
for name in scenarios:
    items=[k for k,v in raw.items() if v[name]]
    ss.append(dict(test=name,passes=len(items),sources=len({k[:2] for k in items}),leaving_six=sum(raw[k]['Six'] and not r[name] for k,r in raw.items()),entering_six=sum(not r['Six'] and r[name] for k,r in raw.items())))
write(OUT,'sensitivity',ss)
transfer=[]
for p,q in P.items():
    for h,u in P.items():
        chosen=[k for k in A if raw[k][p]]
        veto=sum(bool((S[k[:2]]-set.intersection(*A[k]))&u) for k in chosen)
        both=sum(raw[k][h] for k in chosen)
        transfer.append(dict(origin=p,target=h,eligible=len(chosen),retained=both,veto=veto,no_gain=len(chosen)-veto-both))
write(OUT,'transfer',transfer)
# External, separate rule system. Keep all 75 base-level pairings, report singletons separately.
fields=(IN/'refactoring_fields.txt').read_text().splitlines()
B={};ext=[]
for r in read(IN/'refactoring.csv'):
    s=decode(r['source_pass'],0);c=decode(r['rated_pass'],0);g=c-s;l=s-c
    singleton=int(r['n_outputs'])==1
    better=len(g)>len(l);clear=bool(g) and not l
    code=int(r['semantic_code'])
    ext.append(dict(source=r['source_id'],n=int(r['n_outputs']),strict=int(singleton and int(r['exact_id']) and int(r['source_match'])),input=int(r['input_present']),source_violations=len(fields)-len(s),rated_violations=len(fields)-len(c),gains=' '.join(fields[j] for j in sorted(g)),losses=' '.join(fields[j] for j in sorted(l)),ng=len(g),nl=len(l),net=int(better),masked=int(better and not clear),clear=int(clear),semantic_code=code,flag=int(code!=0),joint=int(clear and not code),lower=int(singleton and clear),upper=int(clear)))
    if singleton:B[r['source_id']]=(s,[c])
assert len(B)==71 and len(ext)==75
write(OUT,'external_pairs',ext)
summary=[]
for label,subset in [('All rated',ext),('One output',[v for v in ext if v['n']==1]),('Strict join',[v for v in ext if v['strict']]),('Multiple outputs',[v for v in ext if v['n']>1]),('One with input',[v for v in ext if v['n']==1 and v['input']]),('One without input',[v for v in ext if v['n']==1 and not v['input']])]:
    summary.append(dict(population=label,n=len(subset),**sums(subset,'source_violations rated_violations ng nl net masked clear flag joint lower upper'),net_flag=sum(v['flag']*v['net'] for v in subset),clear_flag=sum(v['flag']*v['clear'] for v in subset),clear_code2=sum(v['semantic_code']==2 and v['clear'] for v in subset)))
write(OUT,'external_totals',summary)
# Uncertainty conditional on fixed project mix. Paired resampling keeps all templates together.
rg=np.random.default_rng(SEED)
blocks=[]
for p in projects:
    part=[]
    for r in source:
        if r['project']!=p:continue
        k=(p,r['source']); z=[raw[k+(t,)] for t in T]
        part.append([sum(t['All35'] for t in z),sum(t['Six'] for t in z),sum(t['ISO']!=t['NASA'] for t in z),r['All35'],r['Six'],r['room'],sum(t['ISO']-t['NASA'] for t in z)])
    a=np.array(part)
    blocks.append(a[rg.integers(len(a),size=(10000,len(a)))].sum(axis=1))
u,v,d,x,y,h,net=sum(blocks).T
intervals=[]
for name,f in [('conditional_attrition',1-v/u),('candidate_difference',(u-v)/1230),('source_difference',(x-y)/246),('iso_nasa_disagreement',d/1230),('iso_nasa_net',net/1230),('portable_source',y/246),('portable_given_room',y/h)]:
    lo,hi=np.quantile(f,[.025,.975])
    intervals.append(dict(statistic=name,lo=lo,hi=hi))
write(OUT,'conditional_intervals',intervals)
# A diagnostic relabeling of rule columns preserves all profile overlaps exactly.
G=np.array([[int(j in set.intersection(*A[k])-S[k[:2]]) for j in sorted(U)] for k in A if raw[k]['All35']],dtype=np.int16)
M=np.array([[int(j in q) for q in Q] for j in sorted(U)],dtype=np.int16)
rg=np.random.default_rng(SEED)
draws=[int(((G@rg.permutation(M))>0).all(axis=1).sum()) for _ in range(5000)]
assert int(((G@M)>0).all(axis=1).sum())==187
write(OUT,'relabeling',[dict(repetition=j+1,passes=x) for j,x in enumerate(draws)])
print('Relabeling',np.quantile(draws,[.025,.5,.975]),np.mean(np.array(draws)>=187))
# Cross-project loss risk. Omit the other course document when holding out TSS or EVS.
def risk_for(p):
    den=Counter();num=Counter()
    for key,cs in A.items():
        if key[0]==p or (key[0] in ('TSS','EVS') and p in ('TSS','EVS')):continue
        s=S[key[:2]]
        den.update(s);num.update(s-set.intersection(*cs))
    return {j:(num[j]+1)/(den[j]+2) for j in U}
R={p:risk_for(p) for p in projects}
def run_costs():
    rng=random.Random(SEED);costs=[];logs=[];sensitivity=[];repeat=100
    tests=[('Six',Q,[(k,S[k[:2]],cs) for k,cs in A.items()]),('All35',[U],[(k,S[k[:2]],cs) for k,cs in A.items()]),('External',[set(range(28))],[(('B',k,'rated'),v[0],v[1]) for k,v in B.items()])]
    for name,qs,items in tests:
        for key,s,cs in items:
            n=len(cs);y=verdict(s,cs,qs);lower=bound(s,cs,qs)
            row=dict(endpoint=name,**cases(key),positive=int(y),candidate_cells=n*len(set.union(*qs)),minimum=lower)
            for how in ['number','loss','gain','bottleneck','historical','hybrid','random']:
                if how in ('historical','hybrid') and name=='External':
                    row[how]='';continue
                vals=[]
                for rep in range(repeat if how=='random' else 1):
                    observed,trace,reason=inspect(s,n,qs,lambda k,j:j in cs[k],how,R.get(key[0]),rng)
                    assert observed==y and lower<=len(trace)<=row['candidate_cells']
                    assert len({(k,j) for k,j,_ in trace})==len(trace)
                    vals.append(len(trace))
                    if how!='random' and name=='Six':
                        sensitivity.append(dict(**cases(key),policy=how,total=len(trace),manual=sum(j in manual for k,j,v in trace),rows=len(set(k for k,j,v in trace))))
                    if how in ('bottleneck','hybrid'):
                        logs.append(dict(endpoint=name,**cases(key),policy=how,positive=int(y),stop=reason,cells=' '.join(f'{k+1}/{j}/{v}' for k,j,v in trace)))
                    if how=='bottleneck':
                        row['reason']=reason

                row[how]=st.mean(vals)
            costs.append(row)
    write(OUT,'statement_rule_cost',costs)
    write(OUT,'traces',logs)
    write(OUT,'sensitivity_costs',[dict(policy=policy,**sums([r for r in sensitivity if r['policy']==policy],'total manual rows')) for policy in sorted(set(r['policy'] for r in sensitivity))])
    res=[]
    for name,_,_ in tests:
        for p in ['All','Accepted','Rejected']+([] if name=='External' else projects):
            g=[r for r in costs if r['endpoint']==name and (p in ('All',r['project']) or (p=='Accepted' and r['positive']) or (p=='Rejected' and not r['positive']))]
            tot=sums(g,'candidate_cells minimum number loss gain bottleneck random'+(' historical hybrid' if name!='External' else ''))
            res.append(dict(endpoint=name,group=p,n=len(g),**tot))
    write(OUT,'costs',res)
    print('Verified',len(costs),'candidate-endpoint evaluations and',len(costs)*repeat,'random runs')
run_costs()
print('Checked',tiny_checks(),'enumerated small cases')
