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
if dev=='CPU':
    result['device']='CPU'
    sc.cycles.device='CPU'
else:
    prefs=b.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type=dev
    except (ValueError,TypeError):
        raise RuntimeError('This Blender build does not support '+dev+'. Select an available backend on the assigned device.') from None
    candidates=[d for d in prefs.get_devices_for_type(dev) if d.type==dev]
    result['device']=[d.name for d in candidates]
    if mode!='list':
        if not candidates: raise RuntimeError('No visible accelerator for '+dev)
        idx=req['index']
        if idx is None and len(candidates)>1: raise RuntimeError('Multiple devices. Run --mode list and specify --index for your allocation.')
        if idx is None: idx=0
        if not 0<=idx<len(candidates): raise RuntimeError('Invalid visible device index')
        selected=candidates[idx]
        for d in prefs.devices: d.use=(d.type==dev and d.id==selected.id)
        if not selected.use or not prefs.has_active_device(): raise RuntimeError('Requested Cycles backend did not activate.')
        sc.cycles.device='GPU'
        result['device']=selected.name
        result['visible_index']=idx
if mode=='list':save('result.json')
else:
    if any(im.source=='FILE' and not im.packed_file for im in b.data.images): raise RuntimeError('Expected packed assets only')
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
