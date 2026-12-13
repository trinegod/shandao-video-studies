"""Assemble 12, 24, 72 or 84 seconds from a verified sequence. Requires ffmpeg and ffprobe."""
import sys,os,subprocess as sp,shutil,json,argparse
from pathlib import Path
from render import studies,ROOT,settings,sha,validate
def runprobe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
def check(path,count,wh=None):
 streams=runprobe(path);aud=next(t for t in streams if t['codec_type']=='audio');v=next(t for t in streams if t['codec_type']=='video')
 if (v['avg_frame_rate']!='24/1' or int(v.get('nb_frames',0))!=count or abs(float(aud['duration'])-count/24)>.022 or (wh and (v['width'],v['height'])!=wh)):sys.exit('Check frame count, resolution, sound or rate of '+str(path))
def sun():
 # Frames 282–293 inclusive, centered on the last sun in the photographed gate.
 # A warm light leak follows its screen position across the cut for exactly 12 frames.
 fall='exp(-3.25*pow((N-287.5)/6,2))'
 rad='(pow((X/W-.533+.032*max(0,N-287)),2)+pow((Y/H-.48+.011*max(0,N-287))*1.7777778,2))'
 beam=f'(1-exp(-2.35*{fall}*exp(-{rad}*3.6)))'
 return 'format=gbrp,geq='+':'.join(f"{c}='{c}(X,Y)+({target}-{c}(X,Y))*{beam}'" for c,target in zip('rgb',[255,216,125]))+":enable='between(n,282,293)',scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p"
def glimmer(f,x,y,sigma,energy):
 # Fast optical echoes at each change in scale. Use frame counts so the edit stays sample-accurate.
 g=f'(1-exp(-{energy}*exp(-0.098*(N-{f}+.5)^2-{sigma}*((X/W-{x})^2+((Y/H-{y})*1.77777778)^2))))'
 return 'geq='+':'.join(f"{c}='{c}(X,Y)+({val}-{c}(X,Y))*{g}'" for c,val in zip('rgb',[255,198,91]))+f":enable='between(n,{f-6},{f+5})'"
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('mode',choices=['preview','master']);p.add_argument('movie',type=Path)
 p.add_argument('--out',type=Path,default=ROOT/'out')
 which=p.add_mutually_exclusive_group();which.add_argument('--new-only',action='store_true');which.add_argument('--study',choices=studies)
 a=p.parse_args();dst=a.movie.resolve()
 if dst.suffix.lower()!='.mp4' or dst.exists():sys.exit('Choose an unused .mp4 filename.')
 if not all(shutil.which(t) for t in ['ffmpeg','ffprobe']):sys.exit('Run finish.py on a computer with ffmpeg and ffprobe.')
 w,h,_=settings[a.mode];slate=[a.study] if a.study else studies
 first=not a.study and not a.new_only
 length=(24 if a.study=='06' else 12) if a.study else (84 if first else 72)
 cmd=['ffmpeg','-n','-v','error','-nostdin','-filter_complex_threads','3','-i',str(ROOT/'film/bridge.m4a'),'-i',str(ROOT/'film/summit.m4a')]
 filters=[];tags=[]
 if first:
  opening=ROOT/'Shandao-Village-V3.mp4'
  check(opening,288,(1080,1920))
  cmd+=['-threads','1','-i',str(opening)]
  filters.append(f'[2:v]scale={w}:{h}:in_color_matrix=bt709:flags=lanczos,setsar=1,format=gbrp,setpts=PTS-STARTPTS[gate]');tags.append('[gate]')
  filters+=['[2:a]atrim=duration=12,asetpts=PTS-STARTPTS[a1]','[0:a]atrim=duration=49,asetpts=PTS-STARTPTS,volume=1.18,adelay=11000|11000[a2]','[1:a]asplit=2[end][tail]','[end]atrim=duration=25,asetpts=PTS-STARTPTS,adelay=59000|59000[a3]','[tail]atrim=start=25:duration=1,asetpts=PTS-STARTPTS[a4]','[a1][a2][a3][a4]amix=inputs=4:duration=longest:normalize=0,atrim=duration=84[a]']
 elif a.new_only:
  filters+=['[0:a]atrim=start=1:duration=48,asetpts=PTS-STARTPTS,volume=1.18,afade=t=in:d=0.06[a1]','[1:a]atrim=duration=25,asetpts=PTS-STARTPTS,adelay=47000|47000[a2]','[a1][a2]amix=inputs=2:duration=longest:normalize=0,atrim=duration=72,afade=t=out:st=71.85:d=0.15[a]']
 else:
  skip=1 if a.study=='06' else 1+(int(a.study)-2)*12
  audio='1:a' if a.study=='06' else '0:a'
  volume=1 if a.study=='06' else 1.18
  filters.append(f'[{audio}]atrim=start={skip}:duration={length},asetpts=PTS-STARTPTS,volume={volume},afade=t=in:d=0.045,afade=t=out:st={length-.1}:d=0.10[a]')
 for num in slate:
  d=a.out.resolve()/a.mode/num;info=json.loads((d/'job.json').read_text());hashes=json.loads((d/'hashes.json').read_text())
  if info['mode']!=a.mode or info['study']!=num or info['source']!=sha(next((ROOT/'scenes').glob(num+'-*.blend'))):sys.exit('Scene or mode mismatch. '+num)
  count=576 if num=='06' else 288
  for j in range(1,count+1):
   image=d/f'{j:04d}.png'
   if not validate(image,(w,h)) or hashes.get(image.name)!=sha(image):sys.exit('Check '+str(image))
  idx=len(tags)+2
  cmd+=['-threads','1','-framerate','24','-start_number','1','-i',str(d/'%04d.png')]
  filters.append(f'[{idx}:v]trim=end_frame={count},setsar=1,format=gbrp,setpts=PTS-STARTPTS[v{num}]');tags.append(f'[v{num}]')
 fx=[]
 if first:fx.append(sun().split(',scale=')[0])
 if '06' in slate:
  if not a.study:fx.append(glimmer((length-24)*24,.272,.514,12,1.74))
  fx.append(glimmer((length-24)*24+109,.51,.515,6,1.19))
 fx+=['scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int','format=yuv420p']
 if a.mode=='preview':fx.append('hqdn3d=1.25:1.2:1.9:1.7')
 filters.append(''.join(tags)+f'concat=n={len(tags)}:v=1:a=0,fps=24,'+','.join(fx)+'[v]')
 tmp=dst.with_name(dst.stem+'.encoding.mp4')
 cmd+=['-filter_complex',';'.join(filters),'-map','[v]','-map','[a]','-c:v','libx264','-threads','3','-preset','fast','-crf','19' if a.mode=='preview' else '15','-maxrate','3M' if a.mode=='preview' else '32M','-bufsize','5M' if a.mode=='preview' else '48M','-g','48','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-t',str(length),'-movflags','+faststart',str(tmp)]
 sp.run(cmd,check=True);check(tmp,length*24,(w,h));tmp.rename(dst);print('Verified',dst,length*24,'frames, stereo')
if __name__=='__main__':main()
