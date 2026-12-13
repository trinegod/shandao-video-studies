"""Inspect supplied camera continuity and render comparison-only Rainbell F1."""
import bpy
import json
import sys
from pathlib import Path

root = Path.cwd()
out = root / 'loop-alignment'
out.mkdir(mode=0o700, exist_ok=True)
report = {}


def camera_state(scene, frame):
    scene.frame_set(frame)
    camera = scene.camera.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return {
        'frame': frame,
        'matrix_world': [list(row) for row in camera.matrix_world],
        'lens': camera.data.lens,
        'sensor_width': camera.data.sensor_width,
        'sensor_fit': camera.data.sensor_fit,
        'shift_x': camera.data.shift_x,
        'shift_y': camera.data.shift_y,
    }


for number, source, frames in [
    ('06', root / 'scenes/06-Beyond-the-Mountain.blend', [109, 110, 258, 327, 576, 577]),
    ('01', root / 'Shandao-Village-V3.blend', [1, 2]),
]:
    bpy.ops.wm.open_mainfile(filepath=str(source))
    scene = bpy.context.scene
    report[number] = {
        'scene': scene.name,
        'objects': len(scene.objects),
        'packed_images': sum(bool(image.packed_file) for image in bpy.data.images),
        'unpacked_images': [image.name for image in bpy.data.images if image.source == 'FILE' and not image.packed_file],
        'camera': [camera_state(scene, frame) for frame in frames],
    }
    if number == '01':
        image = out / 'Rainbell-F0001.png'
        if image.exists():
            raise RuntimeError('Comparison output already exists; inspect it before rerunning')
        scene.frame_set(1)
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 12
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 6
        scene.render.resolution_percentage = 100
        scene.render.resolution_x = 1080
        scene.render.resolution_y = 1920
        scene.render.image_settings.file_format = 'PNG'
        scene.render.image_settings.color_mode = 'RGB'
        scene.render.image_settings.color_depth = '8'
        scene.render.filepath = str(image)
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Comparison render did not finish')

(out / 'camera-continuity.json').write_text(json.dumps(report, indent=2) + '\n')
print('Loop camera metadata and comparison-only opening frame saved.')
