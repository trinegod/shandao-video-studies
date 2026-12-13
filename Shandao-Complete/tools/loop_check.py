"""Two seconds of the end followed by two seconds of the opening."""
import argparse,subprocess as sp,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('input',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
def streams(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
def check(f,n):
 t=streams(f)
 for kind in ('video','audio'):
  x=next(s for s in t if s['codec_type']==kind)
  if abs(float(x['duration'])-n)>.001 or (kind=='video' and int(x['nb_frames'])!=n*24):raise SystemExit('Check timing in '+str(f))
check(a.input,84)
filt='[0:v]trim=end_frame=48,setpts=N/(24*TB)[v0];[1:v]trim=end_frame=48,setpts=N/(24*TB)[v1];[0:a]atrim=end_sample=96000,asetpts=N/SR/TB[a0];[1:a]atrim=end_sample=96000,asetpts=N/SR/TB[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]'
sp.run(['ffmpeg','-n','-nostdin','-v','error','-xerror','-ss','82','-threads','1','-i',str(a.input),'-threads','1','-i',str(a.input),'-filter_complex_threads','2','-filter_complex',filt,'-map','[v]','-map','[a]','-r','24','-c:v','libx264','-threads','3','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(a.output)],check=True)
check(a.output,4)
print('Loop check passed  |  96 frames. Inspect the bell at 00:02.')
