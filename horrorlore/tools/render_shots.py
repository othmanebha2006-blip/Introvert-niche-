"""Render all story shots of an episode (each in its own process).
python3 tools/render_shots.py <episode_dir> [preview|final] [shot_id ...]
preview -> one small frame per shot + contact sheet work/<ep>/preview_sheet.jpg
final   -> skips shots already finished; FORCE=1 python3 tools/render_shots.py <ep> final <id> to redo one"""
import sys, os, json, subprocess, time
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]; q = sys.argv[2] if len(sys.argv) > 2 else 'preview'; only = set(sys.argv[3:])
name = os.path.basename(ep.rstrip('/'))
tl = json.load(open(os.path.join(ROOT, 'work', name, 'timeline.json')))
base = os.path.join(ROOT, 'work', name, 'shots_' + q)
jobs = []
for k, s in enumerate(tl['shots']):
    n = max(2, round((s['t1'] - s['t0']) * 30))
    d = os.path.join(base, f"{k:02d}_{s['id']}")
    if only and s['id'] not in only and f'{k:02d}' not in only: continue
    jobs.append((k, s['id'], n, d))
t0 = time.time()
for k, sid, n, d in jobs:
    if q == 'final' and os.path.exists(os.path.join(d, 'opts.json')) and not os.environ.get('FORCE'):
        continue                       # resumable: finished shots are skipped (FORCE=1 to redo)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/render_one.py'), ep, sid, str(n), d, q], capture_output=True, text=True)
    last = [l for l in r.stdout.splitlines() if l.startswith('DONE')]
    if r.returncode or not last:
        print('FAIL', k, sid, (r.stderr or r.stdout)[-1500:]); continue
    print(f'{k:02d} {sid:16s} n={n:3d} {last[0][-60:]}  t={time.time() - t0:.0f}s', flush=True)
if q == 'preview':
    ims = []
    for k, sid, n, d in jobs:
        p = os.path.join(d, 'f_0001.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGB').resize((216, 384)); dr = ImageDraw.Draw(im); dr.text((4, 4), f'{k:02d} {sid}', fill='yellow'); ims.append(im)
    cols = 8; rows = (len(ims) + cols - 1) // cols
    sh = Image.new('RGB', (216 * cols, 384 * rows))
    for i, im in enumerate(ims): sh.paste(im, ((i % cols) * 216, (i // cols) * 384))
    sh.save(os.path.join(ROOT, 'work', name, 'preview_sheet.jpg'), quality=88)
    print('sheet saved')
