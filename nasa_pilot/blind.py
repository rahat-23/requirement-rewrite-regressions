"""Build the coding view without the model label or automated screen outcome."""
from sample import BASE,read,sha
from generate import models,request
from pathlib import Path
import json
def output_rows(folder=BASE/'raw'):
    src={r['id']:r for r in read('input/sources.csv')}
    for tag in models:
        seen=set()
        for line in (folder/(tag+'.jsonl')).read_text().splitlines():
            row=json.loads(line)
            key=row['id'],row['condition']
            assert key not in seen and row['tag']==tag and row['condition'] in ('brief','explicit')
            seen.add(key)
            orig=src[row['id']]
            assert row['request']==request(orig,row['condition'],tag)
            ans=row['response']
            assert ans['system_fingerprint']=='b6500-a7a98e0f' and ans['model']==tag
            result=ans['choices'][0]
            yield dict(id=row['id'],module=orig['module'],marker=orig['marker'],model=tag,condition=row['condition'],source=orig['source'],response=result['message']['content'].strip(),finish=result['finish_reason'])
        assert len(seen)==96
def codes():
    out=list(output_rows())
    code={}
    idx=0
    for r in read('input/sources.csv'):
        s=r['source']; k=r['id']
        code[k,s]='copy'
        alt={x['response'] for x in out if x['id']==k and x['response']!=s}
        for t in sorted(alt,key=lambda text:sha((k+'|'+text).encode())):
            idx+=1
            code[k,t]=str(idx)
    return code
if __name__=='__main__':
    key=codes()
    for r in read('input/sources.csv'):
        print(r['id'],r['source'])
        for (k,t),n in key.items():
            if r['id']==k and n!='copy':print(n,t.replace('\n',' | '))
