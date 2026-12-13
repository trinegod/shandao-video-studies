"""Package all six studies after rendering. Use one output folder per take."""
import argparse,sys,subprocess as sp,hashlib,shutil,json,csv
from pathlib import Path
from render import ROOT,sha,studies
def run(*args):
    sp.run([sys.executable,*map(str,args)],check=True,cwd=ROOT)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['preview','master'])
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    parser.add_argument('--dest',type=Path,default=ROOT/'Shandao-Exports')
    args=parser.parse_args()
    out=args.out.resolve()
    dest=args.dest.resolve()
    mode=args.mode
    suffix=['--preview'] if mode=='preview' else []
    metadata={n:json.loads((out/mode/n/'job.json').read_text()) for n in studies}
    info={'mode':mode,'jobs':metadata,'sources':{s:sha(ROOT/s) for s in ['Shandao-Village-V3.mp4','film/summit.m4a','film/bridge.m4a','finish.py','tools/loop_check.py']}}
    dest.mkdir(parents=True,exist_ok=True)
    manifest=dest/'production.json'
    if manifest.is_file():
        if info!=json.loads(manifest.read_text()):sys.exit('Source or settings changed. Choose a fresh --dest.')
    elif any(dest.iterdir()): sys.exit('Choose a fresh --dest.')
    else:manifest.write_text(json.dumps(info,indent=2)+'\n')
    first=dest/'01-Rainbell-III.mp4'
    if not first.exists():shutil.copy2(ROOT/'Shandao-Village-V3.mp4',first)
    if sha(first)!=info['sources']['Shandao-Village-V3.mp4']:sys.exit('Opening differs from the original')
    run('verify.py',first,'--seconds',12)
    def finish(name,seconds,*extra):
        path=dest/name
        if not path.exists():run('finish.py',mode,path,'--out',out,*extra)
        run('verify.py',path,'--seconds',seconds,*suffix)
        return path
    for n in studies:
        finish(next((ROOT/'scenes').glob(n+'-*.blend')).stem+'.mp4',24 if n=='06' else 12,'--study',n)
    movie=finish('Shandao-Film.mp4',84)
    ref=dest/'Review'
    ref.mkdir(exist_ok=True)
    check=ref/'Loop-check.mp4'
    if not check.exists():run('tools/loop_check.py',movie,check)
    else:run('verify.py',check,'--seconds',4,*suffix)
    for n in studies:
        for p in (out/'detail'/n).glob('*.png'):
            q=ref/(n+'-F'+p.name)
            if not q.exists():shutil.copy2(p,q)
            if sha(p)!=sha(q):sys.exit('Check detail '+str(q))
    with (ref/'timing.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Study','Size','Frames','Samples','Logged frames','Logged render seconds','Blender'])
        for n,j in metadata.items():
            logfile=out/mode/n/'blender.log'
            times={}
            if logfile.is_file():
                for line in logfile.read_text(errors='replace').splitlines():
                    if line.startswith('Saved frame ') and line.endswith(' s'):
                        z=line.split()
                        if len(z)==6:times[z[2]]=float(z[4])
            w.writerow([n,str(j['width'])+'x'+str(j['height']),len(j['frames']),j['samples'],len(times),round(sum(times.values()),2) if times else '',j['version']])
    checks=dest/'SHA256SUMS'
    with checks.open('w') as f:
        for path in sorted(dest.rglob('*')):
            if path.is_file() and path!=checks:f.write(sha(path)+'  '+path.relative_to(dest).as_posix()+'\n')
    print('Delivery validated in',dest)
if __name__=='__main__':main()
