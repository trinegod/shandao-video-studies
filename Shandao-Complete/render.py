"""Render the packed follow-up studies sequentially. Runs on the machine with Blender."""
import argparse, hashlib, json, os, shutil, struct, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
studies=('02','03','04','05','06')
proof={'02':[63,188],'03':[81,250],'04':[82,162,195],'05':[66,244],'06':[1,78,110,237,288,315,342,388,456,512,576]}
focus={'02':188,'03':81,'04':162,'05':244,'06':326}
settings={'proof':(540,960,4),'detail':(1080,1920,12),'motion':(1080,1920,12),'preview':(432,768,2),'master':(1080,1920,12)}
def sha(path):
 return hashlib.sha256(path.read_bytes()).hexdigest()
def validate(path,wh):
 if not path.is_file():return False
 with path.open('rb') as f:
  h=f.read(24); f.seek(-12,2); tail=f.read(12)
 return h[:8]==b'\x89PNG\r\n\x1a\n' and tuple(wh)==struct.unpack('>II',h[16:24]) and tail==b'\0\0\0\0IEND\xaeB`\x82'
def write(path,data):
 temp=path.with_suffix('.new');temp.write_text(json.dumps(data,indent=2)+'\n');temp.replace(path)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('mode',choices=settings);p.add_argument('--study',default='all',choices=['all',*studies])
 p.add_argument('--out',default=ROOT/'out',type=Path)
 p.add_argument('--blender',default='blender');p.add_argument('--threads',type=int,choices=range(1,7),default=6)
 p.add_argument('--samples',type=int,choices=[2,4,6,8,12,16,24,32])
 a=p.parse_args()
 b=shutil.which(a.blender)
 if not b:sys.exit('Blender missing. Pass --blender and the path to the executable.')
 ver=subprocess.check_output([b,'--version'],text=True).splitlines()[0]
 w,h,n=settings[a.mode]; n=a.samples or n
 print(ver,'Cycles CPU ·',a.threads,'threads ·',w,h,n,'samples')
 for num in (studies if a.study=='all' else [a.study]):
  path=next((ROOT/'scenes').glob(num+'-*.blend'))
  folder=a.out.resolve()/a.mode/num;folder.mkdir(mode=0o700,parents=True,exist_ok=True)
  req=proof[num] if a.mode=='proof' else [focus[num]] if a.mode=='detail' else list(range((303 if num=='06' else focus[num]-3),(311 if num=='06' else focus[num]+5))) if a.mode=='motion' else list(range(1,(577 if num=='06' else 289)))
  meta={'study':num,'mode':a.mode,'width':w,'height':h,'samples':n,'version':ver,'source':sha(path),'frames':req}
  manifest=folder/'job.json';saved=folder/'hashes.json'
  if manifest.exists() and json.loads(manifest.read_text())!=meta:sys.exit('Changed job. Use another --out directory.')
  if not manifest.exists() and any(folder.iterdir()):sys.exit('Use an empty output folder.')
  write(manifest,meta); hashes=json.loads(saved.read_text()) if saved.is_file() else {}
  run=[]
  for i in req:
   name=f'{i:04d}.png';im=folder/name
   if im.exists():
    if not validate(im,(w,h)) or (name in hashes and sha(im)!=hashes[name]):sys.exit('Check existing frame '+str(im))
   else:run.append(str(i))
  if run:
   print('Rendering',num,len(run),'frames. Log',folder/'blender.log',flush=True)
   before=time.monotonic()
   cmd=[b,'--background','--factory-startup','--disable-autoexec',str(path),'-t',str(a.threads),'--python-exit-code','5','-P',str(ROOT/'tools'/'frames.py'),'--',str(folder),str(a.threads),*run]
   with (folder/'blender.log').open('ab') as log:
    code=subprocess.call(cmd,stdout=log,stderr=subprocess.STDOUT)
   if code:sys.exit(f'Exit {code}. Review {folder / "blender.log"}')
   print('Elapsed %.2f seconds'%(time.monotonic()-before),flush=True)
  for i in req:
   im=folder/f'{i:04d}.png'
   if not validate(im,(w,h)):sys.exit('Missing or invalid frame '+str(im))
   hashes[im.name]=sha(im)
  write(saved,hashes);print('Verified',num,len(hashes),'frames',flush=True)
if __name__=='__main__':main()
