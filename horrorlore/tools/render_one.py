"""Render one shot in a fresh Blender session.
python3 tools/render_one.py <episode_dir> <shot_id> <n_frames> <out_dir> [preview|final]
Writes out_dir/f_####.png (+ out_dir/blink.png for still shots with a blink) and out_dir/opts.json."""
import sys, os, json, time, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
import bpy
import toon as K

ep, sid, n, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
quality = sys.argv[5] if len(sys.argv) > 5 else 'final'
os.makedirs(out, exist_ok=True)
if os.environ.get('FORCE') or quality != 'final':      # a redo must not reuse old frames
    for f in os.listdir(out):
        if f.startswith('f_') and f.endswith('.png'): os.remove(os.path.join(out, f))
spec = importlib.util.spec_from_file_location('shots', os.path.join(ep, 'shots.py'))
shots = importlib.util.module_from_spec(spec); spec.loader.exec_module(shots)

Q = {'preview': ((288, 512), 6, (900, 1600), 6), 'look': ((540, 960), 16, (540, 960), 16), 'motion': ((180, 320), 3, (180, 320), 3),
     'final': ((720, 1280), 10, (1080, 1920), 20)}[quality]
K.reset(Q[0], samples=Q[1])
opts = getattr(shots, sid)(n) or {}
sc = bpy.context.scene
t = time.time()
if opts.get('mode') == 'anim' and quality in ('final', 'motion'):
    sc.render.resolution_x, sc.render.resolution_y = Q[0]; sc.cycles.samples = Q[1]
    K.render(os.path.join(out, 'f_'), 1, n, step=2 if quality == 'final' else 3)
else:
    if quality == 'final':
        sc.render.resolution_x, sc.render.resolution_y = Q[2]; sc.cycles.samples = Q[3]
    fr = 1 if opts.get('mode') != 'anim' else max(1, n // 2)
    K.still(os.path.join(out, 'f_0001.png'), fr)
    if opts.get('blink') and quality == 'final' and opts.get('mode') != 'anim':
        for o in bpy.data.objects:
            if '_eyepiv' in o.name:
                o.animation_data_clear(); o.scale = (1, 1, 0.08)
        K.still(os.path.join(out, 'blink.png'), fr)
opts['render_s'] = round(time.time() - t, 1); opts['n'] = n; opts['quality'] = quality
json.dump(opts, open(os.path.join(out, 'opts.json'), 'w'))
print('DONE', sid, opts)
