"""Check one or more render folders and mux one twelve-second vertical shot. Offline."""
from pathlib import Path
import argparse, json, shutil, subprocess, os, hashlib, tempfile, struct
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('dirs',nargs='+',type=Path)
p.add_argument('--out',type=Path,default=Path('Shandao-V3-Master.mp4'))
p.add_argument('--verify-only',action='store_true')
args=p.parse_args()
shots={}; prev=None
for folder in args.dirs:
    report=folder/'result.json'
    if not report.is_file():report=folder/'progress.json'
    job=json.loads(report.read_text())
    if job['mode'] not in ('shot','preview'):raise SystemExit('Use only shot or preview outputs.')
    dims=(720,1280) if job['mode']=='preview' else (1080,1920)
    if tuple(job['dimensions'])!=dims:raise SystemExit('Mode and dimensions disagree')
    key=(job['source_sha256'],tuple(job['dimensions']),job['samples'],job['blender'],job['backend'])
    if prev and key!=prev:raise SystemExit('The scene, backend, sample count, dimensions or Blender version changed across jobs.')
    prev=key
    for meta in job['frames']:
        f=int(meta['frame'])
        if not 1<=f<=288:raise SystemExit('Frame outside the shot')
        src=folder/('blue-%04d.png'%f)
        buf=src.read_bytes()
        if hashlib.sha256(buf).hexdigest()!=meta['sha256'] or struct.unpack('>II',buf[16:24])!=dims:
            raise SystemExit('Unexpected PNG in '+str(src))
        if f in shots:raise SystemExit('Duplicate frame '+str(f))
        shots[f]=src
print('Validated',len(shots),'frames')
missing=sorted(set(range(1,289))-set(shots))
if missing:
    print('Missing',missing[:16],'...' if len(missing)>16 else '')
    if not args.verify_only:raise SystemExit('Render missing intervals to another folder, then include it here.')
if args.verify_only:raise SystemExit(0)
if args.out.exists():raise SystemExit('Choose a fresh --out filename')
if not shutil.which('ffmpeg'):raise SystemExit('ffmpeg required for muxing')
preview=prev[1]==(720,1280)
filterchain='scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p'
if preview:filterchain+=',hqdn3d=1.85:1.55:2.0:1.65'
quality=['-crf','16','-maxrate','10M','-bufsize','15M','-profile:v','high','-level','4.0'] if preview else (['-crf','15'] if prev[2]>16 else ['-crf','16','-maxrate','32M','-bufsize','34M','-profile:v','high','-level','4.1'])
with tempfile.TemporaryDirectory(dir=args.out.absolute().parent) as scratch:
    for f,src in shots.items():
        dst=Path(scratch)/src.name
        try:os.link(src,dst)
        except OSError:shutil.copyfile(src,dst)
    subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','error','-n','-threads','2','-framerate','24','-start_number','1',
        '-i',str(Path(scratch)/'blue-%04d.png'),'-i',str(root/'ambience.m4a'),'-map','0:v','-map','1:a',
        '-vf',filterchain,
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-pix_fmt','yuv420p',
        *quality,'-preset','medium','-threads','2','-g','48','-c:a','copy','-t','12','-movflags','+faststart',str(args.out)],check=True)
print('Created',args.out)
