"""Post-run diagnostics. These definitions do not replace the primary endpoint."""
from analyze import *
from contrast import canon,distance
from itertools import combinations
import re
def loose(t):
    if t.startswith('"') and t.endswith('"'):return t[1:-1].strip()
    return t
def skeleton(t):
    return tuple(w for w in canon(t) if w not in {'a','an','the'})
def compare(k,rs):
    tag,cond=k
    collisions=[]
    for a,b in combinations(rs,2):
        x,y=canon(a['source']),canon(b['source'])
        assert x!=y
        if canon(a['response'])==canon(b['response']):
            collisions.append(dict(model=tag,condition=cond,left=a['id'],right=b['id'],distance=distance(x,y),output_left=a['response'],output_right=b['response']))
    summary=dict(model=tag,condition=cond,n=len(rs),primary=sum(r['joint'] for r in rs),
        unquote=sum(test(r['source'],loose(r['response']),r['finish'])['joint'] for r in rs),
        ten_percent=sum(r['joint'] and 10*r['output_words']<=9*r['source_words'] for r in rs),
        article_only=sum(r['joint'] and skeleton(r['response'])==skeleton(r['source']) for r in rs),
        collisions=len(collisions))
    return summary,collisions
if __name__=='__main__':
    measures=[];collisions=[]
    for k,rs in grouped(evaluate()).items():
        summary,changes=compare(k,rs)
        measures.append(summary);collisions.extend(changes)
    write('results/sensitivity.csv',measures);write('results/pilot_collisions.csv',collisions)
    reps=[]
    for (tag,prompt),rs in grouped(replay()).items():
        reps.append(dict(model=tag,condition=prompt,n=len(rs),equal_text=sum(r['same_text'] for r in rs),
            equal_joint=sum(r['first_joint']==r['repeat_joint'] for r in rs),joint_first=sum(r['first_joint'] for r in rs),
            joint_repeat=sum(r['repeat_joint'] for r in rs)))
    write('results/replay_summary.csv',reps)
    s=read('results/outputs.csv')
    alts={(r['id'],r['response']):r for r in s if r['shorter']=='1'}
    assert len(alts)==120
