"""Optional local replay. Download the three pinned public GGUF weights, about 2.7 GB."""
import sys,shutil,urllib.request as http
from generate import digest,models,Path
if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    for m in models.values():
        url="https://huggingface.co/{repo}/resolve/{revision}/{filename}".format(**m)
        p=out/m['filename']
        if not p.exists():
            temp=p.with_suffix('.gguf.incomplete')
            print('Downloading',p.name,flush=True)
            with http.urlopen(url,timeout=240) as resp,temp.open('xb') as f:
                shutil.copyfileobj(resp,f)
            if digest(temp)!=m['sha256']:raise ValueError('Unexpected checkpoint digest')
            temp.rename(p)
        if digest(p)!=m['sha256']:raise ValueError('Wrong checkpoint digest')
        print('Verified',p.name)
