"""Internal Blender entry point. Launched only by run.py in a dedicated folder."""
import bpy as b
import hashlib,json,struct,sys,time
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1])
req=json.loads((out/'request.json').read_text())
sc=b.context.scene
if not b.app.background or sc.frame_start!=1 or sc.frame_end!=288 or sc.render.fps!=24 or not sc.camera or len(sc.objects)<140 or 'Rainbell' not in sc.name: raise RuntimeError('Unexpected scene or launch')
sc.render.engine='CYCLES'
sc.render.threads_mode='FIXED';sc.render.threads=req['threads']
mode=req['mode'];dev=req['backend']
result=dict(blender=b.app.version_string,backend=dev,frames=[],mode=mode,threads=req['threads'],source_sha256=req['sha256'])
def save(filename):
    temp=out/(filename+'.partial')
    temp.write_text(json.dumps(result,indent=2))
    temp.replace(out/filename)
if dev!='CPU' or not (1<=req['threads']<=6):raise RuntimeError('CPU only, one to six threads')
if not (4,3)<=b.app.version[:2]<=(4,5):raise RuntimeError('Use the approved Blender 4.5 LTS or the reference Blender 4.3.2')
result['device']='CPU'
sc.cycles.device='CPU'
if mode in ('sample','shot','check','preview'):
    if any(im.source=='FILE' and not im.packed_file for im in b.data.images): raise RuntimeError('Expected packed assets only')
    result['packed_images']=sum(1 for im in b.data.images if im.packed_file)
    if result['packed_images']<6:raise RuntimeError('Missing packed maps')
    small=mode in ('check','preview')
    sc.render.resolution_percentage=100
    sc.render.resolution_x=720 if small else 1080
    sc.render.resolution_y=1280 if small else 1920
    sc.render.use_persistent_data=True
    sc.cycles.samples=4 if small else req['samples']
    sc.cycles.use_denoising=False
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.use_file_extension=True
    frames=range(req['first'],req['last']+1) if mode in ('shot','preview') else [req['single']]
    result.update(samples=sc.cycles.samples,scene_device=sc.cycles.device,dimensions=[720,1280] if small else [1080,1920])
    for frame in frames:
        path=out/('blue-%04d.png'%frame)
        if path.exists():raise FileExistsError(path)
        sc.frame_set(frame);sc.render.filepath=str(path)
        tic=time.monotonic()
        result_code=b.ops.render.render(write_still=True)
        t=time.monotonic()-tic
        if 'FINISHED' not in result_code:raise RuntimeError('Frame cancelled')
        data=path.read_bytes()
        if data[:8]!=bytes.fromhex('89504e470d0a1a0a') or list(struct.unpack('>II',data[16:24]))!=result['dimensions'] or data[-8:-4]!=b'IEND':
            raise RuntimeError('Incomplete or invalid frame')
        result['frames'].append(dict(frame=frame,seconds=round(t,3),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        save('progress.json')
    save('result.json')
