"""Single-host renderer for the packed village scene. No login, transfer, install or queue functions."""
import argparse,datetime,hashlib,json,os,pathlib,shutil,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent

def require(ok,why):
    if not ok: raise SystemExit(why)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--blender',default='blender')
    p.add_argument('--device',type=str.upper,required=True,choices=['CPU','OPTIX','CUDA','HIP','ONEAPI','METAL'])
    p.add_argument('--index',type=int,help='Zero-based index within this backend and the visible device allocation')
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--mode',choices=['list','check','sample','shot','preview'],default='check')
    p.add_argument('--frame',type=int,default=124,help='single check or sample frame')
    p.add_argument('--samples',type=int,default=32,help='final samples for sample and shot modes')
    p.add_argument('--first',type=int,default=1)
    p.add_argument('--last',type=int,default=288)
    p.add_argument('--seconds',type=int,default=300)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    require(1<=a.frame<=288 and 1<=a.samples<=1024,'Check frame or sample count out of bounds.')
    require(1<=a.threads<=256 and a.seconds>0,'Provide an approved positive thread and time limit.')
    require(1<=a.first<=a.last<=288,'Frames must stay within 1–288.')
    require(a.mode in ('shot','preview') or (a.first,a.last)==(1,288),'Ranges are for shot or preview mode.')
    exe=shutil.which(a.blender)
    require(exe,'Blender not found. Set --blender to the approved executable.')
    scene=HERE/'Shandao-Village-V3.blend'
    require(scene.is_file(),'Build or supply Shandao-Village-V3.blend first.')
    SHA=hashlib.sha256(scene.read_bytes()).hexdigest()
    out=(a.out or Path('shandao-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))).absolute()
    require(not out.exists(),'Provide a new output directory to protect existing results.')
    out.mkdir(mode=0o700)
    spec={'single':a.frame,'samples':a.samples,'backend':a.device,'index':a.index,'mode':a.mode,'threads':a.threads,'first':a.first,'last':a.last,'timeout':a.seconds,'sha256':SHA}
    (out/'request.json').write_text(json.dumps(spec,indent=2))
    cmd=[exe,'--background','--factory-startup','--disable-autoexec','--threads',str(a.threads),str(scene),
        '--python-exit-code','9','--python',str(HERE/'tools'/'cycles.py'),'--',str(out)]
    print('Run directory',out,flush=True)
    start=time.monotonic()
    with (out/'blender.log').open('wb') as log:
        try:
            proc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=a.seconds,check=False)
        except subprocess.TimeoutExpired:
            raise SystemExit('Time limit reached. Keep validated frames and inspect the log.')
    elapsed=time.monotonic()-start
    require(proc.returncode==0 and (out/'result.json').is_file(),'Stopped. Inspect blender.log locally. No automatic CPU retry.')
    report=json.loads((out/'result.json').read_text())
    report['wall_seconds']=round(elapsed,3)
    (out/'result.json').write_text(json.dumps(report,indent=2))
    print('Blender',report['blender'],'|',a.mode,'|',report['backend'],'|',report['device'],'|',len(report['frames']),'frames |',round(elapsed,2),'seconds')
    print('Check result.json and compare the still visually. No files were transferred.')
if __name__=='__main__':main()
