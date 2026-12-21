"""Render the roulette hook (frames 1..N at 30 fps) and the title-card still.
python3 tools/render_hook.py <episode_dir> [preview|final] [hook|title|both]"""
import sys, os, json, importlib.util, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))
import bpy
import toon as K, hook as H
ep = sys.argv[1]; q = sys.argv[2] if len(sys.argv) > 2 else 'preview'; what = sys.argv[3] if len(sys.argv) > 3 else 'both'
name = os.path.basename(ep.rstrip('/'))
spec = importlib.util.spec_from_file_location('script', os.path.join(ep, 'script.py')); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
out = os.path.join(ROOT, 'work', name, 'hook_' + q); os.makedirs(out, exist_ok=True)
F_LAND = 121          # ~4.03 s (refs land at ~4.0 s)
F_END = 137           # white flash at 4.57 s


def build(title=False):
    K.reset((720, 1280) if q == 'final' else (288, 512), samples=10 if q == 'final' else 4)
    sc = bpy.context.scene
    b = H.lab_room(); H.spin_beacon(b, 1, F_END + 5)
    row, ci = H.build_row(S.ROSTER, S.CHOSEN)
    if title:
        K.INK = True
        row.location.x = -(ci * H.SP)
        # chosen monster presses both palms against the front glass, reaching for the viewer
        for o in bpy.data.objects:
            if o.name in (f'm{ci}_arm-1', f'm{ci}_arm1'):
                sx = -1 if o.name.endswith('-1') else 1
                o.rotation_euler = (math.radians(-142), 0, sx * math.radians(28))
        armR = bpy.data.objects.get(f'm{ci}_armR')
        if armR is not None:                 # dictator: raises a hand to the viewer (refs: the leader waves from the tube)
            armR.rotation_euler = (math.radians(-20), math.radians(-150), 0)
        K.point_light('titlekey', (0, -0.8, 1.4), 25 if armR is None else 6, '#ffffff', 0.3)
        K.camera((0, -1.55, 1.2), (0, 0, 1.2), lens=24)
    else:
        K.INK = False   # fast motion-blurred pan: outlines add ~3x render time on the glass tubes and are not readable
        H.animate_row(row, ci, F_LAND, n_travel=10.5, f_end=F_END + 2)
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.6
        K.camera((0, -2.75, 1.22), (0, 0, 1.3), lens=24)
    return sc


if what in ('hook', 'both'):
    sc = build(False)
    if q == 'preview':
        for f in (1, 30, 60, 90, 110, 121):
            K.still(os.path.join(out, f'p_{f:04d}.png'), f)
    else:
        K.render(os.path.join(out, 'f_'), 1, F_END, 1)
if what in ('title', 'both'):
    sc = build(True)
    if q == 'final':
        sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.cycles.samples = 24
    K.still(os.path.join(out, 'title.png'), 1)
json.dump(dict(f_land=F_LAND, f_end=F_END), open(os.path.join(out, 'hook.json'), 'w'))
print('DONE hook', q, what)
