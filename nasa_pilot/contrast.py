"""Follow-up on disjoint descriptions within the cFE catalogue, motivated by the pilot."""
import re,sys,itertools,collections,json
from sample import read,write,BASE
from generate import models,request
from screen import test,edit
def canon(t):return tuple(re.findall(r'\w+',t.casefold()))
def distance(x,y):
    v=list(range(len(y)+1))
    for i,t in enumerate(x,1):
        u=[i]
        for j,k in enumerate(y,1):
            u.append(min(v[j]+1,u[-1]+1,v[j-1]+(t!=k)))
        v=u
    return v[-1]
def select():
    z=read('input/cFE_FunctionalRequirements.csv')
    p={canon(x['source']) for x in read('input/sources.csv')}
    assert len(p)==48
    d={}
    for r in read('input/selection.csv'):
        if r['reason']!='eligible':continue
        t=z[int(r['csv_record'])-1]['Description'].strip()
        if canon(t) in p:continue
        d.setdefault(canon(t),dict(id=r['id'],module=r['module'],source=t))
    pairs=[dict(left=d[x]['id'],right=d[y]['id'],distance=n)
        for x,y in itertools.combinations(d,2) if abs(len(x)-len(y))<=3 and 1<=(n:=distance(x,y))<=3]
    keep={t[k] for t in pairs for k in ['left','right']}
    sources=[v for v in d.values() if v['id'] in keep]
    assert (len(d),len(pairs),len(sources))==(219,106,93)
    write('input/challenge.csv',sources);write('input/pairs.csv',pairs)
    print('Follow-up',len(sources),'distinct statements and',len(pairs),'overlapping pairs.')
def get(rows,mod,prompt):
    if mod in ('copy','rule'):
        return {k:('stop',edit(t) if mod=='rule' else t) for k,t in rows.items()}
    out={}
    for l in (BASE/'challenge'/(mod+'.jsonl')).read_text().splitlines():
        r=json.loads(l)
        if r['condition']!=prompt:continue
        k=r['id']
        assert k not in out and r['tag']==mod and r['response']['model']==mod
        assert r['request']==request(dict(source=rows[k]),prompt,mod)
        ans=r['response']['choices'][0]
        out[k]=(ans['finish_reason'],ans['message']['content'].strip())
    assert out.keys()==rows.keys()
    return out
def analyze():
    sources={r['id']:r['source'] for r in read('input/challenge.csv')}
    pairs=read('input/pairs.csv')
    detail=[];summary=[];items=[]
    for m in list(models)+['copy','rule']:
        for cond in (['brief','explicit'] if m in models else ['control']):
            responses=get(sources,m,cond)
            measured={}
            for k,(end,t) in responses.items():
                measured[k]=test(sources[k],t,end)
                items.append(dict(model=m,condition=cond,id=k,source=sources[k],response=t,finish=end,**measured[k]))
            temp=[]
            for pair in pairs:
                a,b=pair['left'],pair['right']
                x,y=(canon(responses[k][1]) for k in (a,b))
                dist=distance(x,y)
                r=dict(model=m,condition=cond,**pair,after=dist,collapse=int(dist==0),reduced=int(dist<int(pair['distance'])),
                    both_retain=measured[a]['retains']*measured[b]['retains'],both_joint=measured[a]['joint']*measured[b]['joint'],
                    both_copied=measured[a]['copy']*measured[b]['copy'],left_output=responses[a][1],right_output=responses[b][1])
                temp.append(r)
            detail+=temp
            summary.append(dict(model=m,condition=cond,pairs=len(pairs),sources=len(responses),
                copied=sum(x['copy'] for x in measured.values()),shorter=sum(x['shorter'] for x in measured.values()),
                retains=sum(x['retains'] for x in measured.values()),joint=sum(x['joint'] for x in measured.values()),
                both_copied=sum(r['both_copied'] for r in temp),collapsed=sum(r['collapse'] for r in temp),
                both_retain_collapsed=sum(r['collapse']*r['both_retain'] for r in temp),
                reduced=sum(r['reduced'] for r in temp)))
    write('results/challenge_pairs.csv',detail)
    write('results/challenge_outputs.csv',items)
    write('results/challenge_summary.csv',summary)
if __name__=='__main__':
    select()
    if '--score' in sys.argv:analyze()
