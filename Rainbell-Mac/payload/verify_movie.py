"""Validate a V3 master or preview and decode both tracks through the final frame."""
import argparse,json,shutil,subprocess
from fractions import Fraction
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('file',type=Path)
p.add_argument('--preview',action='store_true')
a=p.parse_args()
if not (shutil.which('ffmpeg') and shutil.which('ffprobe')):raise SystemExit('FFmpeg and ffprobe needed')
src=str(a.file.resolve())
if not a.file.is_file():raise SystemExit('File missing')
x=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','2','-count_frames','-show_streams','-of','json',src]))
video=[t for t in x['streams'] if t.get('codec_type')=='video']
audio=[t for t in x['streams'] if t.get('codec_type')=='audio']
if len(audio)!=1 or len(video)!=1:raise SystemExit('Expected one video and one audio track')
v=video[0];a1=audio[0]
size=(720,1280) if a.preview else (1080,1920)
checks={
 'H.264':v['codec_name']=='h264' and v['pix_fmt']=='yuv420p',
 'Portrait resolution':(v['width'],v['height'])==size,
 'Frame count':int(v['nb_read_frames'])==288,
 'Frame rate':Fraction(v['avg_frame_rate'])==24 and Fraction(v['r_frame_rate'])==24,
 'Timeline':all(abs(float(t.get('duration',0))-12)<.001 and abs(float(t.get('start_time',1)))<.001 for t in (v,a1)),
 'Stereo AAC':a1['codec_name']=='aac' and a1['channels']==2 and int(a1['sample_rate'])==48000}
if not all(checks.values()):raise SystemExit('Unexpected output. Review '+', '.join(k for k,v in checks.items() if not v))
subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-i',src,'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
print(f'Verified {a.file.name} | {size[0]} × {size[1]} | 24 fps | 288 frames | 12 s | H.264 + stereo AAC 48 kHz')
