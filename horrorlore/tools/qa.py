"""30 fps frame-by-frame QA of a finished video, measured exactly like the references were.
python3 tools/qa.py episodes/<ep> [video.mp4]      (default work/<ep>/FINAL.mp4)
Writes work/<ep>/qa/: report.json, hook_frames.jpg (every 2nd frame 0-8.5 s), shots.jpg (middle frame
of every detected shot), captions.jpg (every caption crop) and prints a side-by-side table vs the refs."""
import sys, os, json, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(os.path.dirname(ROOT), 'ref')
ep = sys.argv[1]; name = os.path.basename(ep.rstrip('/')); wk = os.path.join(ROOT, 'work', name)
src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(wk, 'FINAL.mp4')
out = os.path.join(wk, 'qa'); os.makedirs(out, exist_ok=True)
W, H = 576, 1024; Y0, Y1 = 670, 770            # same geometry the refs were measured at


def frames(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H},fps=30', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)


def analyse(path, keep_thumbs=False):
    masks, small, luma, sat, thumbs, crops = [], [], [], [], [], []
    for f in frames(path):
        band = f[Y0:Y1].astype(int)
        masks.append((band.min(2) > 215) | ((band[..., 0] > 170) & (band[..., 1] < 80) & (band[..., 2] < 90)))
        g = np.asarray(Image.fromarray(f).convert('L').resize((72, 128)), np.float32); small.append(g)
        luma.append(float(g[10:84].mean())); hsv = np.asarray(Image.fromarray(f[::8, ::8]).convert('HSV'))
        sat.append(float(hsv[..., 1].mean()))
        if keep_thumbs: thumbs.append(Image.fromarray(f).resize((144, 256))); crops.append(f[Y0:Y1].copy())
    n = len(masks)
    sim = lambda a, b: 1.0 if (a | b).sum() == 0 else (a & b).sum() / (a | b).sum()
    segs, start = [], 0
    for i in range(1, n + 1):
        if i == n or sim(masks[i], masks[i - 1]) < 0.55 and (masks[i].sum() > 150 or masks[i - 1].sum() > 150):
            segs.append((start, i - 1)); start = i
    caps = [dict(f0=a, f1=b, t0=round(a / 30, 2), ink=int(masks[(a + b) // 2].sum())) for a, b in segs]
    caps = [c for c in caps if c['ink'] > 150]
    reg = np.array(small)[:, 10:84]
    d = np.abs(np.diff(reg, axis=0)).mean((1, 2))
    hist = lambda a: np.histogram(a, 32, (0, 255))[0] / a.size
    hd = np.array([np.abs(hist(reg[i + 1]) - hist(reg[i])).sum() for i in range(n - 1)])
    cuts = [0]
    for i in range(n - 1):
        if ((d[i] > 14 and hd[i] > 0.25) or d[i] > 28) and i + 1 - cuts[-1] >= 3: cuts.append(i + 1)
    cuts.append(n)
    shots = [dict(f0=a, f1=b - 1, t0=round(a / 30, 2), dur=round((b - a) / 30, 2)) for a, b in zip(cuts[:-1], cuts[1:])]
    flashes = [i for i in range(n) if luma[i] > 215]
    L = np.array([g.mean() for g in small])                      # isolated 1-frame dips/spikes = glitches
    glitches = [i for i in range(1, n - 1) if abs(L[i] - L[i - 1]) > 12 and abs(L[i] - L[i + 1]) > 12
                and np.sign(L[i] - L[i - 1]) == np.sign(L[i] - L[i + 1])]
    st = [i for i in range(n) if 9 * 30 < i < n - 8 * 30]
    rep = dict(frames=n, dur=round(n / 30, 2), captions=len(caps), shots=len(shots),
               median_shot=float(np.median([s['dur'] for s in shots])), flash_frames=flashes,
               first_caption=caps[0]['t0'] if caps else None, glitch_frames=glitches, story_luma=round(float(np.mean([luma[i] for i in st])), 1),
               story_sat=round(float(np.mean([sat[i] for i in st])), 1), hook_luma=round(float(np.mean(luma[:120])), 1))
    return rep, caps, shots, thumbs, crops, luma


rep, caps, shots, thumbs, crops, luma = analyse(src, True)
refs = {}
for r in sorted(glob.glob(os.path.join(REF, 'R*.mp4'))):
    cache = r[:-4] + '_qa.json'
    if not os.path.exists(cache): json.dump(analyse(r)[0], open(cache, 'w'))
    refs[os.path.basename(r)[:-4]] = json.load(open(cache))
keys = ['dur', 'captions', 'shots', 'median_shot', 'first_caption', 'hook_luma', 'story_luma', 'story_sat']
print(f"{'metric':14s}{'OURS':>9s}" + ''.join(f'{k:>9s}' for k in refs))
for k in keys: print(f'{k:14s}{rep[k]!s:>9s}' + ''.join(f'{refs[r][k]!s:>9s}' for r in refs))
print('1-frame glitches (should be [] apart from deliberate flickers):', rep['glitch_frames'])
print('flash frames ours', rep['flash_frames'][:12], '| refs', {k: v['flash_frames'][:6] for k, v in refs.items()})
# caption timing vs the master timeline
tl = json.load(open(os.path.join(wk, 'timeline.json'))); exp = [c['t0'] for c in tl['captions']]
det = [c['t0'] for c in caps]; errs = []
for e in exp:
    j = int(np.argmin([abs(x - e) for x in det])) if det else None
    if j is not None: errs.append(det[j] - e)
rep['caption_timing_err_ms'] = dict(median=round(float(np.median(np.abs(errs))) * 1000), max=round(float(np.max(np.abs(errs))) * 1000)) if errs else None
print('caption detect vs timeline (ms):', rep['caption_timing_err_ms'], f"| expected {len(exp)} detected {len(det)}")
json.dump(dict(report=rep, refs=refs, captions=caps, shots=shots), open(os.path.join(out, 'report.json'), 'w'), indent=1)
# sheets
hk = thumbs[0:255:2]; cols = 16
sh = Image.new('RGB', (144 * cols, 256 * ((len(hk) + cols - 1) // cols)))
for i, t in enumerate(hk):
    t = t.copy(); ImageDraw.Draw(t).text((3, 3), f'{2 * i}', fill='yellow'); sh.paste(t, ((i % cols) * 144, (i // cols) * 256))
sh.save(os.path.join(out, 'hook_frames.jpg'), quality=82)
ms = [thumbs[(s['f0'] + s['f1']) // 2] for s in shots]
sh = Image.new('RGB', (144 * cols, 256 * ((len(ms) + cols - 1) // cols)))
for i, (t, s) in enumerate(zip(ms, shots)):
    t = t.copy(); ImageDraw.Draw(t).text((3, 3), f"{s['t0']:.2f}", fill='yellow'); sh.paste(t, ((i % cols) * 144, (i // cols) * 256))
sh.save(os.path.join(out, 'shots.jpg'), quality=82)
ch = Image.new('RGB', (W * 2, (Y1 - Y0) * ((len(caps) + 1) // 2)))
for i, c in enumerate(caps):
    im = Image.fromarray(crops[(c['f0'] + c['f1']) // 2]); ImageDraw.Draw(im).text((3, 3), f"{c['t0']:.2f}", fill='yellow')
    ch.paste(im, ((i % 2) * W, (i // 2) * (Y1 - Y0)))
ch.save(os.path.join(out, 'captions.jpg'), quality=82)
print('sheets ->', out)
