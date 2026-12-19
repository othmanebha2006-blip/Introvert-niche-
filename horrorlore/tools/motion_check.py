"""Quick motion check of animated shots: tiny low-sample renders -> one filmstrip per shot.
python3 tools/motion_check.py <episode_dir> [shot_id ...]   -> work/<ep>/motion_sheet.jpg"""
import sys, os, json, subprocess, glob
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = sys.argv[1]; only = set(sys.argv[2:]); name = os.path.basename(ep.rstrip('/'))
tl = json.load(open(os.path.join(ROOT, 'work', name, 'timeline.json')))
src = open(os.path.join(ep, 'shots.py')).read()
rows = []
for k, s in enumerate(tl['shots']):
    if only and s['id'] not in only: continue
    blk = src.split(f"def {s['id']}(n)")[1].split('\ndef ')[0] if f"def {s['id']}(n)" in src else ''
    if "mode='anim'" not in blk and not only: continue
    n = max(2, round((s['t1'] - s['t0']) * 30)); d = os.path.join(ROOT, 'work', name, 'shots_motion', f"{k:02d}_{s['id']}")
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/render_one.py'), ep, s['id'], str(n), d, 'motion'], capture_output=True, text=True)
    if r.returncode: print('FAIL', s['id'], r.stderr[-800:]); continue
    fr = sorted(glob.glob(os.path.join(d, 'f_*.png')))
    pick = [fr[int(i * (len(fr) - 1) / 5)] for i in range(6)] if len(fr) >= 6 else fr
    row = Image.new('RGB', (180 * 6, 320))
    for i, p in enumerate(pick): row.paste(Image.open(p).convert('RGB'), (i * 180, 0))
    ImageDraw.Draw(row).text((4, 4), f"{k:02d} {s['id']} n={n}", fill='yellow'); rows.append(row)
    print('ok', s['id'], len(fr), flush=True)
sh = Image.new('RGB', (1080, 320 * len(rows)))
for i, r in enumerate(rows): sh.paste(r, (0, i * 320))
sh.save(os.path.join(ROOT, 'work', name, 'motion_sheet.jpg'), quality=85); print('sheet')
