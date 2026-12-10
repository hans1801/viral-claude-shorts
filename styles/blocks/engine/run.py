"""Runs inside Blender, in the background (the adapter starts it):  blender -b --factory-startup --python run.py -- job.json
job.json: { files: [world, visuals], fps, width, height, samples, font, scenes: [{ id, frames, t1, keys, words, strong, shots: [[frame, file]...] }] }"""
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import kit  # noqa: E402
import stage  # noqa: E402


def settings(job):
    sc = bpy.context.scene
    r = sc.render
    r.engine = 'BLENDER_EEVEE' if bpy.app.version >= (5, 0) else 'BLENDER_EEVEE_NEXT'
    r.resolution_x, r.resolution_y, r.resolution_percentage = job['width'], job['height'], 100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.compression = 10
    e = sc.eevee
    e.taa_render_samples = job['samples']
    for k, v in dict(use_raytracing=True, use_shadows=True, use_fast_gi=True, fast_gi_distance=2.0, shadow_ray_count=1, shadow_step_count=4).items():
        if hasattr(e, k):
            setattr(e, k, v)
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.render.fps = job['fps']


def main():
    job = json.load(open(sys.argv[sys.argv.index('--') + 1], encoding='utf8'))
    bad = 0
    for sc in job['scenes']:
        kit.reset()
        kit.use_font(job['font'])
        settings(job)
        if not stage.SCENES:
            for f in job['files']:
                sys.path.insert(1, os.path.dirname(f))
                exec(compile(open(f, encoding='utf8').read(), f, 'exec'), globals().setdefault('_video', {'__name__': 'video'}))
        if sc['id'] not in stage.SCENES:
            raise SystemExit("ERROR there is no @scene('%s') in visuals_blocks.py" % sc['id'])
        w = stage.World(sc, job['fps'])
        stage.SCENES[sc['id']](w)
        w.measure()
        w.captions(sc['words'], sc['strong'])
        seen = {}
        for i, (f, out) in enumerate(sc['shots']):
            t = f / job['fps']
            s = w.update(t)
            if len(sc['shots']) < 20 or i % 5 == 0:
                for p in w.check(t, s):
                    seen.setdefault(p.split(' (x')[0], (t, p))
            bpy.context.scene.render.filepath = out
            bpy.ops.render.render(write_still=True)
        for t, p in seen.values():
            bad += 1
            print('CHECK %s at %.2f s: %s' % (sc['id'], t, p), flush=True)
        print('DONE %s' % sc['id'], flush=True)


try:
    main()
except SystemExit:
    raise
except BaseException:
    traceback.print_exc()
    sys.exit(1)
