"""Look-dev: render a few representative shots with the current look and put them side by side with the
same moment of the last finished video (and optional reference frames).
python3 tools/lookdev.py <episode_dir> face_rules,hall_walk,... [--q look|preview] [--ref img1,img2]
Writes work/<ep>/lookdev/<sid>.png (graded) and work/<ep>/lookdev/sheet.jpg."""
import sys, os, json, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('shots'); ap.add_argument('--q', default='look')
ap.add_argument('--ref', default=''); ap.add_argument('--norender', action='store_true')
A = ap.parse_args()
name = os.path.basename(A.ep.rstrip('/')); WK = os.path.join(ROOT, 'work', name); OUT = os.path.join(WK, 'lookdev')
os.makedirs(OUT, exist_ok=True)
TL = json.load(open(os.path.join(WK, 'timeline.json')))
by_id = {}
for s in TL['shots']: by_id.setdefault(s['id'], s)
sids = A.shots.split(',')

# grade with the real compositor's grade()
sys.argv = ['compose.py', A.ep]
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import types   # noqa: E402
_src = open(os.path.join(ROOT, 'tools/compose.py')).read()
_src = _src[:_src.index('# ============================================================================ overlays')]   # helpers + grade only
C = types.ModuleType('compose_grade'); C.__dict__['__file__'] = os.path.join(ROOT, 'tools/compose.py'); exec(_src, C.__dict__)

cols = []
for sid in sids:
    sh = by_id[sid]; n = max(1, round((sh['t1'] - sh['t0']) * 30))
    d = os.path.join(OUT, 'raw_' + sid)
    if not A.norender:
        subprocess.run([sys.executable, os.path.join(ROOT, 'tools/render_one.py'), A.ep, sid, str(n), d, A.q],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    im = Image.open(os.path.join(d, 'f_0001.png')).convert('RGB').resize((C.W, C.H), Image.LANCZOS)
    g = C.grade(np.asarray(im, np.float32) / 255.0, 0)
    new = Image.fromarray((g * 255).astype(np.uint8)); new.save(os.path.join(OUT, sid + '.png'))
    old_p = os.path.join(OUT, 'old_' + sid + '.png'); final = os.path.join(WK, 'FINAL.mp4')
    if os.path.exists(final) and not os.path.exists(old_p):
        t = sh['t0'] + min(0.4, (sh['t1'] - sh['t0']) / 2)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-i', final, '-frames:v', '1', old_p])
    cols.append((sid, Image.open(old_p).convert('RGB') if os.path.exists(old_p) else None, new))
    print('ok', sid, flush=True)

refs = [Image.open(p).convert('RGB') for p in A.ref.split(',') if p]
cw, ch = 270, 480
rows = 2 + (1 if refs else 0)
sheet = Image.new('RGB', (cw * max(len(cols), len(refs)), ch * rows + 20 * rows), (12, 12, 12)); dr = ImageDraw.Draw(sheet)
for i, (sid, old, new) in enumerate(cols):
    if old: sheet.paste(old.resize((cw, ch)), (i * cw, 20))
    sheet.paste(new.resize((cw, ch)), (i * cw, ch + 40))
    dr.text((i * cw + 4, 4), 'OLD ' + sid, fill=(200, 200, 200)); dr.text((i * cw + 4, ch + 24), 'NEW ' + sid, fill=(200, 200, 200))
for i, r in enumerate(refs):
    sheet.paste(r.resize((cw, ch)), (i * cw, 2 * ch + 60)); dr.text((i * cw + 4, 2 * ch + 44), 'REF', fill=(200, 200, 200))
sheet.save(os.path.join(OUT, 'sheet.jpg'), quality=90)
print('sheet', os.path.join(OUT, 'sheet.jpg'))
