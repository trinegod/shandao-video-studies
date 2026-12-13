"""Collect completed studies from the authorized job, validate, and finish locally."""
import datetime
import fcntl
import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = json.loads((ROOT / 'production/run-state.json').read_text())
KIT = Path(STATE['local_kit'])
DEST = Path(STATE['exports'])
SSH = ['/usr/bin/ssh', '-o', 'IdentitiesOnly=yes', '-o', 'ForwardAgent=no',
       '-o', 'ClearAllForwardings=yes', '-o', 'ConnectTimeout=15',
       '-o', 'ControlMaster=no', '-o', 'ControlPath=none', '-o', 'BatchMode=yes',
       '-o', 'StrictHostKeyChecking=yes', '-o', 'ServerAliveInterval=15',
       '-o', 'ServerAliveCountMax=4', '-i', STATE['ssh_key_path']]
REMOTE = r'''
import json
from pathlib import Path
p=Path('.')
c=Path('/sys/fs/cgroup/user.slice/user-1001.slice')
jobs={}
for n in ('02','03','04','05','06'):
 d=p/'out/master'/n
 jobs[n]={'frames':len(list(d.glob('[0-9][0-9][0-9][0-9].png'))),'complete':(d/'hashes.json').is_file()}
status={'jobs':jobs,'exit':int((p/'master.exit').read_text()) if (p/'master.exit').is_file() else None,
        'memory_current':int((c/'memory.current').read_text()),'memory_peak':int((c/'memory.peak').read_text()),
        'memory_events':(c/'memory.events').read_text()}
print(json.dumps(status))
'''


def run(*args, **kwargs):
    return subprocess.run(*args, check=True, **kwargs)


def main():
    if DEST.exists():
        raise RuntimeError('Delivery folder already exists; preserve it and review before any retry.')
    collected = set()
    failures = 0
    finished = False
    remote_command = 'cd ' + shlex.quote(STATE['server_job']) + ' && python3 -c ' + shlex.quote(REMOTE)
    while len(collected) < 5 or not finished:
        try:
            response = run(SSH + [STATE['host'], remote_command], capture_output=True, text=True, timeout=90)
            status = json.loads(response.stdout)
            failures = 0
        except (subprocess.SubprocessError, ValueError) as exc:
            failures += 1
            print(f'Connection check failed ({failures}/3): {exc}', flush=True)
            if failures >= 3:
                raise
            time.sleep(30)
            continue
        status['checked_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        (ROOT / 'production/latest-server-status.json').write_text(json.dumps(status, indent=2) + '\n')
        counts = ', '.join(f"{n}: {v['frames']}/{576 if n == '06' else 288}" for n, v in status['jobs'].items())
        print(f"{status['checked_at']} | {counts} | RAM {status['memory_current']/2**30:.2f} GiB", flush=True)
        for study, info in status['jobs'].items():
            if not info['complete'] or study in collected:
                continue
            folder = KIT / 'out/master' / study
            folder.mkdir(parents=True, exist_ok=True)
            source = f"{STATE['host']}:{STATE['server_job']}/out/master/{study}/"
            run(['/usr/bin/rsync', '-a', '-e', shlex.join(SSH), source, str(folder) + '/'])
            job = json.loads((folder / 'job.json').read_text())
            scene = next((KIT / 'scenes').glob(study + '-*.blend'))
            expected = {'study': study, 'mode': 'master', 'width': 1080, 'height': 1920,
                        'samples': STATE['render_samples'],
                        'frames': list(range(1, 577 if study == '06' else 289)),
                        'source': hashlib.sha256(scene.read_bytes()).hexdigest()}
            if any(job.get(key) != value for key, value in expected.items()):
                raise RuntimeError(f'Unexpected production settings or source in Study {study}')
            run([sys.executable, str(ROOT / 'production/validate_frames.py'), str(folder),
                 '--report', str(ROOT / f'production/master-{study}-validation.json')])
            collected.add(study)
            print(f'Study {study} copied to Mac and independently hash/PNG validated.', flush=True)
        if status['exit'] not in (None, 0):
            raise RuntimeError(f"Remote renderer failed with exit {status['exit']}; completed frames preserved.")
        finished = status['exit'] == 0
        if finished and len(collected) < 5:
            raise RuntimeError('Renderer exited successfully but one or more study manifests are absent.')
        if len(collected) < 5 or not finished:
            time.sleep(45)
    if collected != {'02', '03', '04', '05', '06'}:
        raise RuntimeError('Incomplete production collection')
    environment = os.environ.copy()
    environment['PATH'] = str(ROOT / '.tools/bin') + os.pathsep + environment.get('PATH', '')
    print('All 1,728 new frames verified locally. Starting supplied movie assembly.', flush=True)
    started = time.monotonic()
    with (ROOT / 'production/export.log').open('a') as log:
        run([sys.executable, str(KIT / 'export.py'), 'master', '--out', str(KIT / 'out'),
             '--dest', str(DEST)], env=environment, stdout=log, stderr=subprocess.STDOUT)
        run([sys.executable, str(KIT / 'verify.py'), str(DEST / 'Review/Loop-check.mp4'),
             '--seconds', '4'], env=environment, stdout=log, stderr=subprocess.STDOUT)
    (ROOT / 'production/local-assembly-timing.json').write_text(json.dumps({
        'elapsed_seconds': time.monotonic() - started,
        'finished_at': datetime.datetime.now(datetime.timezone.utc).isoformat()
    }, indent=2) + '\n')
    print('All six clips, the full film and loop check passed the supplied verifier. Visual/audio review remains.', flush=True)


if __name__ == '__main__':
    lock = (ROOT / 'production/collection.lock').open('a+')
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise SystemExit('Another collector is already active; no duplicate started.')
    try:
        main()
    except BaseException:
        (ROOT / 'production/collection.exit').write_text('1\n')
        raise
    else:
        (ROOT / 'production/collection.exit').write_text('0\n')
