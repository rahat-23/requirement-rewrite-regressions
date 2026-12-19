"""Compute paired outcomes and reproducibility from the archived responses."""
from sample import BASE,read,write
from blind import codes,output_rows,models
from screen import edit,test
from collections import Counter,defaultdict
import json,hashlib,statistics,math,random,sys
def loadcodes(key):
    lut={'copy':('P','Exact copy after stripping outer whitespace.')}
    for line in (BASE/'assessment.txt').read_text().splitlines():
        if not line.strip():continue
        num,code,text=line.split(' ',2)
        assert code in ('P','C','U') and num not in lut and text
        lut[num]=(code,text)
    assert set(lut)==set(key.values())
    return lut
def evaluate(samples=True):
    key=codes()
    lut=loadcodes(key) if samples else None
    rows=[]
    for d in output_rows():
        ix=key[d['id'],d['response']]
        code,note=lut[ix] if lut else ('','')
        rows.append(dict(**d,**test(d['source'],d['response'],d['finish']),blind_id=ix,ai_code=code,ai_note=note))
    for mode in ['copy','rule']:
        for r in read('input/sources.csv'):
            s=r['source']
            t=edit(s) if mode=='rule' else s
            rows.append(dict(id=r['id'],module=r['module'],marker=r['marker'],model=mode,condition='control',source=s,response=t,finish='stop',**test(s,t),blind_id='',ai_code='',ai_note=''))
    return rows
def grouped(rows):
    out=defaultdict(list)
    for r in rows:out[r['model'],r['condition']].append(r)
    return out
def aggregate(rows):
    report=[]
    for (model,prompt),rs in grouped(rows).items():
        counts={f:sum(x[f] for x in rs) for f in ['copy','shorter','retains','joint']}
        losses={f+'_fail':sum(1-x[f] for x in rs) for f in ['line','actor','modal','trigger','polarity','numbers','placeholders']}
        ai={f'{pop}_{lab}':sum(x['ai_code']==lab and (pop=='all' or x[pop]) for x in rs) if rs[0]['ai_code'] else '' for pop in ['all','shorter','joint'] for lab in ['P','C','U']}
        report.append(dict(model=model,condition=prompt,n=len(rs),**counts,shorter_flagged=counts['shorter']-counts['joint'],**losses,**ai))
    return report
def quantile(xs,p):
    f=(len(xs)-1)*p
    i=int(f);return xs[i]+(f-i)*(xs[i+1]-xs[i])
def paired(rows):
    out=[]
    for tag in models:
        d={p:{r['id']:r for r in rows if r['model']==tag and r['condition']==p} for p in ['brief','explicit']}
        a,b=d.values()
        assert a.keys()==b.keys()
        buckets=defaultdict(list)
        for k in a:buckets[a[k]['module'],a[k]['marker']].append(k)
        for v in ['shorter','retains','joint','copy']:
            delta={k:b[k][v]-a[k][v] for k in a}
            cnt=Counter(delta.values())
            rng=random.Random(1826)
            dist=sorted(sum(delta[k] for ids in buckets.values() for k in rng.choices(ids,k=len(ids)))*100/len(a) for _ in range(10000))
            out.append(dict(model=tag,metric=v,both=sum(a[k][v]*b[k][v] for k in a),brief_only=cnt[-1],explicit_only=cnt[1],
                    neither=sum(not(a[k][v] or b[k][v]) for k in a),difference_pp=round(sum(delta.values())*100/len(a),3),
                    lo=round(quantile(dist,.025),3),hi=round(quantile(dist,.975),3)))
    return out
def replay():
    z=lambda d:(d['id'],d['model'],d['condition'])
    a={z(d):d for d in output_rows()}
    b={z(d):d for d in output_rows(BASE/'repeat')}
    assert a.keys()==b.keys()
    out=[]
    for k,v in a.items():
        r=b[k]
        first=test(v['source'],v['response'],v['finish'])
        rerun=test(r['source'],r['response'],r['finish'])
        out.append(dict(id=k[0],model=k[1],condition=k[2],same_text=int(v['response']==r['response']),same_finish=int(v['finish']==r['finish']),first_joint=first['joint'],repeat_joint=rerun['joint'],first_retains=first['retains'],repeat_retains=rerun['retains']))
    return out
if __name__=='__main__':
    rows=evaluate()
    write('results/outputs.csv',rows)
    write('results/summary.csv',aggregate(rows));write('results/paired.csv',paired(rows))
    write('results/replay.csv',replay())
    write('results/module.csv',[dict(module=m,**a) for m in sorted({r['module'] for r in rows}) for a in aggregate([v for v in rows if v['module']==m])])
    write('results/trigger_subset.csv',[dict(prefix=flag,**a) for flag in [0,1] for a in aggregate([v for v in rows if int(v['source'].startswith('Upon receipt of '))==flag])])
    print('Written',len(rows),'records, including 96 controls.')
