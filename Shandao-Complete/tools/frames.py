"""Executed by Blender in background mode."""
import bpy,sys,json,os,time
from pathlib import Path
where,threads,*frames=sys.argv[sys.argv.index('--')+1:];out=Path(where)
s=bpy.context.scene;j=json.loads((out/'job.json').read_text())
if not s.camera or s.frame_start!=1 or s.frame_end!=(576 if j['study']=='06' else 288) or s.render.fps!=24:raise ValueError('Unexpected camera or timeline')
for a in bpy.data.images:
 if a.source=='FILE' and not a.packed_file:raise RuntimeError('Unpacked image '+a.name)
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=j['samples'];s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=False
s.render.threads_mode='FIXED';s.render.threads=int(threads);s.render.use_persistent_data=True
s.render.resolution_percentage=100;s.render.resolution_x=j['width'];s.render.resolution_y=j['height']
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.use_file_extension=True
for f in frames:
 t=time.monotonic();dest=out/f'{int(f):04d}.png';partial=out/'rendering.png'
 if dest.exists():raise RuntimeError('Another process wrote '+str(dest))
 s.frame_set(int(f));s.render.filepath=str(partial)
 if 'FINISHED' not in bpy.ops.render.render(write_still=True):raise RuntimeError('Cancelled')
 os.replace(partial,dest)
 print('Saved frame',dest.name,'in',round(time.monotonic()-t,3),'s',flush=True)
