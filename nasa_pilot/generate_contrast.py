"""Local llama.cpp replay. The requested output directory must be new."""
from sample import BASE,read
import concurrent.futures as cf, json, pathlib, os, subprocess, time, hashlib, urllib.request as http, sys
from pathlib import Path
models=json.loads((BASE/'input/models.json').read_text())
system='You edit software requirements. Return only the revised requirement as one sentence, without commentary.'
prompt='Shorten the following software requirement without changing its meaning.'
extra=' Keep the exact words "cFE shall". Preserve every trigger, condition, action, technical identifier, number, limit and exception. Do not add obligations. If no safe shortening is possible, repeat the original.'
def request(row,condition,tag):
    return dict(model=tag,temperature=0.0,top_p=1.0,seed=1826,max_tokens=128,stream=False,
        messages=[{'role':'system','content':system},{'role':'user','content':prompt+(extra if condition=='explicit' else '')+'\n\n'+row['source']}])
def digest(file):
    with open(file,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(folder,server,out,port=18626):
    out.mkdir(parents=True,exist_ok=False)
    base='http://127.0.0.1:'+str(port)
    op=http.build_opener(http.ProxyHandler({}))
    sr=read('input/challenge.csv')
    inputs=[(s,c) for s in sr for c in ('brief','explicit')]
    for tag,m in models.items():
        file=folder/m['filename']
        assert digest(file)==m['sha256']
        env=os.environ.copy()
        env['LD_LIBRARY_PATH']=str(server.parent)+':'+env.get('LD_LIBRARY_PATH','')
        cmd=[str(server),'-m',str(file),'--host','127.0.0.1','--port',str(port),'--alias',tag,
             '-t','8','-tb','8','-ngl','0','-c','4096','-np','8','--no-webui']
        def submit(entry):
            row,condition=entry
            payload=request(row,condition,tag)
            req=http.Request(base+'/v1/chat/completions',json.dumps(payload).encode(),{'Content-Type':'application/json'})
            with op.open(req,timeout=240) as response:
                d=json.load(response)
            assert len(d['choices'])==1 and d['model']==tag
            return dict(id=row['id'],condition=condition,tag=tag,request=payload,response=d)
        t=time.monotonic()
        with open(out/(tag+'.log'),'w') as log:
            proc=subprocess.Popen(cmd,env=env,stdout=log,stderr=log)
            try:
                for i in range(240):
                    if proc.poll()!=None:raise RuntimeError('Check the local server log')
                    try:
                        with op.open(base+'/health',timeout=2) as h:
                            if json.load(h).get('status')=='ok':break
                    except OSError:pass
                    time.sleep(0.25)
                else:raise RuntimeError('Server failed to start')
                with cf.ThreadPoolExecutor(max_workers=8) as ex,open(out/(tag+'.jsonl'),'x',encoding='utf-8') as result:
                    for i in range(0,len(inputs),8):
                        for record in ex.map(submit,inputs[i:i+8]):
                            result.write(json.dumps(record,ensure_ascii=False)+'\n')
                        result.flush()
                        print(tag,i+8,round(time.monotonic()-t,2),'s',flush=True)
            finally:
                proc.terminate()
                try:proc.wait(timeout=10)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('python generate.py GGUF_DIRECTORY LLAMA_SERVER_PATH NEW_OUTPUT_DIRECTORY')
    run(*(Path(v).resolve() for v in sys.argv[1:]))
