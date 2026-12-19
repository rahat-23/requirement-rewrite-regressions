"""Pair net change with new violations and test the alternative issue log.

Feneberger & Plösch (2026), pp. 47–51. Inputs are derived solely from
the May 2026 archive, DOI 10.5281/zenodo.20394418. No changes to either
source file are inferred from the rounded percentage in the paper.
"""
from collections import Counter
from extract import ROOT,read,write
from audit import bound,inspect

inp=ROOT/'input'
out=ROOT/'results'
out.mkdir(exist_ok=True)
fields=(inp/'refactoring_fields.txt').read_text().splitlines()
main=read(inp/'refactoring.csv')
alt={x['uuid']:x['issue_pass'] for x in read(inp/'issue_indicators.csv')}
assert len(main)==len(alt)==75 and {x['uuid'] for x in main}==set(alt)
assert len(fields)==28
universe=set(range(len(fields)))
def passes(bits):
    assert len(bits)==28 and set(bits)<={'0','1'}
    return {j for j,x in enumerate(bits) if x=='1'}

changes=[]
for r in main:
    src=passes(r['source_pass'])
    chk=passes(alt[r['uuid']])
    for j in sorted(src^chk):
        changes.append(dict(source=r['source_id'],uuid=r['uuid'],rule=fields[j],
                            original_violation=int(j not in src),issue_present=int(j not in chk),
                            rated_violation=int(r['rated_pass'][j]=='0')))
assert len(changes)==3 and Counter(r['rule'] for r in changes)=={'R03':1,'R12-14':2}
write(out,'baseline_differences',changes)

summary=[]
for choice in ['binary','issues']:
    rows=[]
    for item in main:
        uid=item['uuid']
        s=passes(item['source_pass'] if choice=='binary' else alt[uid])
        t=passes(item['rated_pass'])
        old=len(universe-s)
        after=len(universe-t)
        loss=bool(s-t)
        better=old>after
        # Net change, a new violation, and a semantic change are distinct events.
        flag=item['semantic_code']!='0'
        single=item['n_outputs']=='1'
        row=dict(source=old,rated=after,fixed=len(t-s),added=len(s-t),with_loss=int(loss),
                 lower_total=int(better),same_total=int(old==after),higher_total=int(old<after),
                 lower_with_loss=int(better and loss),same_with_loss=int(old==after and loss),
                 higher_with_loss=int(old<after and loss),clear=int(t>s),
                 clear_flag=int(t>s and flag),zero_code=int(not flag),net_flag=int(better and flag))
        if single:
            row['minimum']=bound(s,[t],[universe])
            for policy in ('number','gain','loss','bottleneck'):
                decision,trace,_=inspect(s,1,[universe],lambda k,j:j in t,policy)
                assert decision==(t>s)
                row[policy]=len(trace)
        rows.append((item,row))
    for label,pick in [('all_rated',lambda r:True),('single',lambda r:r['n_outputs']=='1'),
        ('strict',lambda r:r['n_outputs']==r['exact_id']==r['source_match']=='1'),
        ('with_input',lambda r:r['n_outputs']==r['input_present']=='1'),
        ('without_input',lambda r:r['n_outputs']=='1' and r['input_present']=='0')]:
        z=[v for key,v in rows if pick(key)]
        result=dict(baseline=choice,sample=label,n=len(z))
        for key in rows[0][1]:
            if key not in ['minimum','number','gain','loss','bottleneck']:
                result[key]=sum(v[key] for v in z)
        for key in ['minimum','number','gain','loss','bottleneck']:
            result[key]=sum(v[key] for v in z) if label!='all_rated' else ''
        assert result['fixed']-result['added']==result['source']-result['rated']
        assert result['lower_total']==result['clear']+result['lower_with_loss']
        assert result['with_loss']==sum(result[k+'_with_loss'] for k in ('lower','same','higher'))
        summary.append(result)
write(out,'baseline_sensitivity',summary)
print('Compared the binary source and the issue log on 75 common sources across five samples.')
