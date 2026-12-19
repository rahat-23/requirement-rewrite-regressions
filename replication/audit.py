"""A partial-information audit of binary writing-rule changes. No model calls."""
from itertools import combinations, product
from math import inf

def verdict(s, rows, profiles):
    """Direct definition. All arguments contain sets of passing or applicable fields."""
    c=set.intersection(*rows)
    return all(bool((c-s)&p) and not ((s-c)&p) for p in profiles)

def hitting(g, profiles):
    """One smallest set of improved rules that intersects every profile."""
    for n in range(1,min(len(g),len(profiles))+1):
        for x in combinations(sorted(g),n):
            if all(p.intersection(x) for p in profiles):return x
    return ()

def bound(s, rows, profiles):
    """Minimal certificate size when cells can vary independently. Uses complete labels."""
    u=set.union(*profiles); c=set.intersection(*rows); s=s&u
    if verdict(s,rows,profiles):
        return len(rows)*(len(s)+len(hitting(c-s,profiles)))
    witnesses=[len(p-s) for p in profiles if not (p&(c-s))]
    if s-c:witnesses.append(1)
    return min(witnesses)

def inspect(s,n,profiles,read,order='bottleneck',risk=None,rng=None):
    """Ask read(child,rule) only for needed fields. Child indices start at zero.
    Return decision, queried (child,rule,value) triples and reason for stopping.
    Only s,n,profiles, previously revealed values, order and historical risk are visible.
    """
    need=set.union(*profiles)&s
    missing=[p-s for p in profiles]
    log=[]
    while True:
        if any(not q for q in missing):return False,log,'no_possible_gain'
        if not need and not missing:return True,log,'proved'
        choices=set().union(*missing)
        if order=='number':j=min(choices|need)
        elif order=='random':j=rng.choice(sorted(choices|need))
        elif need and (order in ('loss','historical') or not choices):
            j=min(need,key=lambda r:(-risk.get(r,0),r)) if order in ('historical','hybrid') else min(need)
        elif order=='gain':j=min(choices)
        elif order in ('loss','historical','bottleneck','hybrid'):
            p=min(missing,key=len)
            j=min(p,key=lambda r:(-sum(r in q for q in missing),r))
        else:raise ValueError(order)
        for k in range(n):
            value=read(k,j)
            assert value in (0,1)
            log.append((k,j,int(value)))
            if not value: break
        if j in need:
            if not value:return False,log,'loss'
            need.remove(j)
        elif value:missing=[q for q in missing if j not in q]
        else:missing=[q-{j} for q in missing]

def tiny_checks():
    """Exhaustive small-world check, incl. all certificates via enumerated partial masks."""
    tested=0
    for width,n in [(2,2),(3,1)]:
        u=set(range(width))
        allsets=[{r for r in u if mask>>r&1} for mask in range(1<<width)]
        for s in allsets:
            for np in [1,2,3]:
                for fam in combinations(allsets[1:],np):
                    worlds=list(product(allsets,repeat=n))
                    labels=[verdict(s,x,fam) for x in worlds]
                    def word(rows):return sum(1<<(k*width+j) for k,r in enumerate(rows) for j in r)
                    words=list(map(word,worlds))
                    for i,x in enumerate(worlds):
                        masks=[(words[i]^v) for v,y in zip(words,labels) if y!=labels[i]]
                        actual=min(m.bit_count() for m in range(1<<(width*n)) if all(m&v for v in masks))
                        assert actual==bound(s,x,fam)
                        for how in ['number','loss','gain','bottleneck','historical','hybrid']:
                            y,log,_=inspect(s,n,fam,lambda k,j:j in x[k],how,{})
                            assert y==labels[i] and len(log)>=actual
                            obs=sum(1<<(k*width+j) for k,j,_ in log)
                            assert all(obs&v for v in masks)
                        tested+=1
    return tested
if __name__=='__main__':print(tiny_checks(),'small instances verified')
