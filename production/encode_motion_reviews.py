"""Encode the supplied eight-frame trials as two-second loops for comparison."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ffmpeg = ROOT / '.tools/bin/ffmpeg'
review = ROOT / 'production/review'
review.mkdir(exist_ok=True)
for samples in (12, 24):
    for study in ('03', '05', '06'):
        folder = ROOT / f'Shandao-Complete/test{samples}/motion/{study}'
        job = json.loads((folder / 'job.json').read_text())
        output = review / f'motion-{study}-samples{samples}.mp4'
        if output.exists():
            continue
        subprocess.run([
            str(ffmpeg), '-n', '-v', 'error', '-nostdin', '-threads', '2',
            '-framerate', '24', '-start_number', str(job['frames'][0]),
            '-i', str(folder / '%04d.png'),
            '-vf', 'loop=loop=5:size=8:start=0,setpts=N/(24*TB),scale=out_color_matrix=bt709,format=yuv420p',
            '-frames:v', '48', '-threads', '3', '-c:v', 'libx264', '-crf', '15', str(output)
        ], check=True)
        print(output, flush=True)
