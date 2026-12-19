"""Cross-check central claims across the four analytical directories."""
import csv
from pathlib import Path
root=Path(__file__).resolve().parent

def rows(d, name, **where):
    with (root/d/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k]==v for k,v in where.items())]

def first(d, name, **where):
    a,=rows(d, name, **where)
    return a

def ints(row, *keys):
    return tuple(int(row[k]) for k in keys)

r='replication/results'
for name in ['profiles.csv','template_statements.csv']:
    assert (root/'replication/input'/name).read_bytes()==(root/'extension/input'/name).read_bytes()
z=first(r,'transfer',origin='ISO',target='NASA')
y=first(r,'transfer',origin='NASA',target='ISO')
assert ints(z,'eligible','retained','veto','no_gain')==(385,327,46,12)
assert ints(y,'eligible','retained','veto','no_gain')==(384,327,8,49)
disagree=int(z['eligible'])+int(y['eligible'])-2*int(y['retained'])
assert disagree==115
v=rows(r,'templates')
assert [sum(int(t[k]) for t in v) for k in ['n','positive_mean','masked','All35','Six']]==[1492,621,284,336,187]
assert ints(first('extension/results','projects',project='All'),'n','full','fixed_triple','local_triple','additional')==(1230,187,187,253,66)
print(f'RQ1: {disagree} disagreements. Full and reduced gain tests both accept 187 with fixed protection. Narrower protection admits 66 more.')
a=first(r,'costs',endpoint='Six',group='All')
n,h=ints(a,'number','hybrid')
u,v=[first(r,'sensitivity_costs',policy=p) for p in ('number','hybrid')]
assert (n,h)==(17199,10816) and (n,h)==(int(u['total']),int(v['total']))
delta=int(v['rows'])-int(u['rows'])
assert delta==11
print(f'RQ2: {n-h} fewer rule queries ({100*(n-h)/n:.1f}%), {delta} more statements opened.')
ref=rows('replication/input','refactoring')
assert len(ref)==len({t['uuid'] for t in ref})==75
assert all(len(t[k])==28 and set(t[k])<={'0','1'} for t in ref for k in ('source_pass','rated_pass'))
before,after=[sum(t[k].count('0') for t in ref) for k in ('source_pass','rated_pass')]
codes=[sum(t['semantic_code']==value for t in ref) for value in ('0','1','2')]
assert (before,after)==(275,112) and codes==[69,5,1]
print(f'All 75 rated rows. Violations fell by {100*(before-after)/before:.1f}%. Zero codes occurred in {100*codes[0]/len(ref):.1f}% of rows.')
# Reconcile the workshop report with two representations of the same 75 sources.
assert len(rows(r,'baseline_differences'))==3
for mode,total,fixed,numeric,gain in [('binary',275,195,1507,1452),('issues',274,194,1509,1454)]:
    z=first(r,'baseline_sensitivity',baseline=mode,sample='all_rated')
    assert ints(z,'n','source','rated','fixed','added','with_loss','zero_code')==(75,total,112,fixed,32,23,69)
    assert ints(z,'lower_total','same_total','higher_total')==(67,7,1)
    assert ints(z,'lower_with_loss','same_with_loss','higher_with_loss')==(19,3,1)
    z=first(r,'baseline_sensitivity',baseline=mode,sample='single')
    assert ints(z,'n','lower_total','lower_with_loss','clear','clear_flag')==(71,63,19,44,2)
    assert ints(z,'number','gain')==(numeric,gain)
    for sample,expected in [('strict',(67,60,18,42,2)),('with_input',(41,40,19,21,1)),('without_input',(30,23,0,23,1))]:
        z=first(r,'baseline_sensitivity',baseline=mode,sample=sample)
        assert ints(z,'n','lower_total','lower_with_loss','clear','clear_flag')==expected
print('Two source representations checked. The 23 revisions with new violations split into 19 lower, 3 equal and 1 higher total.')
x=first(r,'external_totals',population='One output')
assert ints(x,'n','net','masked','clear','clear_flag')==(71,63,19,44,2)
m=rows('nasa_pilot/results','summary')
m=[t for t in m if t['condition'] in ('brief','explicit')]
assert [sum(int(t[k]) for t in m) for k in ['n','copy','shorter','joint']]==[288,133,95,49]
for folder,expected in [('raw',288),('repeat',288),('challenge',558)]:
    assert sum(len(f.read_text(encoding='utf8').splitlines()) for f in (root/'nasa_pilot'/folder).glob('*.jsonl'))==expected
# Check the omission count directly from the public responses, independently of any ratings.
import re
omitted=[t for t in rows('nasa_pilot/results','outputs') if t['condition'] in ('brief','explicit')
         and t['shorter']=='1' and not re.search(r'\bshall\b',t['response'],re.I)]
assert len(omitted)==len({(t['id'],t['response']) for t in omitted})==38
assert sum(t['model']=='q15' and t['condition']=='brief' for t in omitted)==34
d='review/results'
for group,dimension,expected in [('all','meaning',(85,88)),('all','writing',(77,89)),('flagged','meaning',(13,13))]:
    item=first(d,'marginal_limits',group=group,dimension=dimension)
    assert ints(item,'observed_matches','maximum_matches')==expected
assert [ints(first(d,'tallies',group='all',stage=j),'meaning_changed')[0] for j in ('A','B')]==[48,16]
assert [ints(first(d,'tallies',group='flagged',stage=j),'meaning_changed')[0] for j in ('A','B')]==[41,9]
for dimension,cap in [('meaning',.454),('writing',.609)]:
    assert round(float(first(d,'marginal_limits',group='all',dimension=dimension)['maximum_kappa']),3)==cap
assert ints(first(d,'confusion',group='pass',dimension='meaning',A='changed',B='changed'),'n')==(7,)
assert ints(first(d,'tallies',group='all',stage='final'),'n','meaning_preserved','meaning_changed','meaning_unclear','joint')==(120,67,46,7,7)
assert ints(first(d,'bounds',group='all'),'same_both','referred')==(49,73)
for grp,n,val in [('pass',38,4),('flagged',45,2)]:
    assert ints(first('review/input','formatting',setting='literal',group=grp),'n','joint')==(n,val)
    assert ints(first(d,'tallies',group=grp,stage='final'),'n','joint')==(n,val)
print('RQ3: 19 of 63 net improvements have new violations. Both raters judged meaning changed for 7 of 38 passing model rewrites.')
