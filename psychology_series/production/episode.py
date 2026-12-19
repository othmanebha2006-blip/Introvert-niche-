"""Reusable episode framework: shot list, cuts, camera moves, word timing, render + QA.

An episode file defines:
    WORDS  (from words.json)  -> T('word', k) gives the start time of the k-th occurrence
    SHOTS = [Shot(start, fn, xf=..), ...]   fn(t) -> ShotOut(bg_key, cam, world_fn, ui_fn, ui_follow, shake)
    BGS = {'cafe': cafe_bg, ...} builders (cached)
then calls episode.main(globals()).

Measured reference rules this encodes (analysis/08_camera_edit.md):
  - cuts every ~3 s; transition = LINEAR crossfade 0.10 s centred on the cut (xf=0.05), or hard cut (xf=0)
  - every shot drifts: push-in 1-2 %/s from the first frame, still moving at the cut
  - beat moves: punch-in +25..35 % over 0.4-0.5 s, pull-out -20..40 % over 0.7-1 s
  - one impact shake per episode, ~6 px, 0.33 s
"""
import json, math, os, sys, subprocess, time
import numpy as np, cv2
from engine import *
from comp import frame

class Shot:
    def __init__(self, start, fn, xf=0.05, name=''):
        self.start, self.fn, self.xf, self.name = start, fn, xf, name or fn.__name__

class ShotOut:
    def __init__(self, bg, cam, world, ui=None, ui_follow=None, shake=(0, 0), refl=1.0, glow=None, grade=None):
        self.bg, self.cam, self.world, self.ui, self.ui_follow, self.shake = bg, cam, world, ui, ui_follow, shake
        self.refl, self.glow, self.grade = refl, glow, grade

# ---------------------------------------------------------------- words
def load_words(ep_dir):
    return json.load(open(os.path.join(ep_dir, 'words.json')))

def make_T(words):
    def T(word, k=0):
        n = 0
        for w in words:
            if w['w'].lower().strip('.,?!"') == word.lower():
                if n == k: return w['t']
                n += 1
        raise KeyError(f'{word}#{k}')
    return T

# ---------------------------------------------------------------- camera
def drift_zoom(t, t0, z0, rate=0.015, beats=()):
    """slow push-in from the first frame of the shot (rate per second, negative = pull-out).
    beats: (t_start, amount, duration) multiplicative moves with smoothstep, e.g. (T('opposite'), 0.30, 0.45)."""
    d = max(0.0, t - t0)
    z = z0 * math.exp(rate * d)
    for ts, amt, dur in beats:
        z *= 1 + amt * ease((t - ts) / dur)
    return z

def hook_zoom(t, z0, rate=0.015):
    """first shot: start 1.08x, ease-out to z0 by 0.5 s, then normal push."""
    if t < 0.5: return z0 * (1 + 0.08 * (1 - ease_out(t / 0.5)))
    return z0 * math.exp(rate * (t - 0.5))

def drift_xy(t, t0, cx, cy, dx=0.0, dy=0.0, dur=3.0):
    u = clamp((t - t0) / dur); return cx + dx * u, cy + dy * u

def impact_shake(t, t0, amp=6.0, dur=0.33):
    if not (t0 <= t < t0 + dur): return (0, 0)
    p = (t - t0) / dur; k = amp * (1 - p) ** 2
    return (0.5 * k * math.sin(t * 97.0), k * math.sin(t * 131.0 + 1.3))

# ---------------------------------------------------------------- renderer
class Episode:
    def __init__(self, shots, bgs, caption_fn, floor=1390, end=None):
        self.shots = sorted(shots, key=lambda s: s.start); self.bgs = bgs; self.cache = {}
        self.caption_fn = caption_fn; self.floor = floor; self.end = end

    def bg(self, key):
        if key not in self.cache: self.cache[key] = self.bgs[key]()
        return self.cache[key]

    def shot_index(self, t):
        k = 0
        for i, s in enumerate(self.shots):
            if t >= s.start: k = i
        return k

    def render_shot(self, k, t, fi):
        o = self.shots[k].fn(t)
        return frame(t, self.bg(o.bg), o.cam, o.world, o.ui, self.floor, o.refl, o.glow, o.grade, fi,
                     cap_fn=self.caption_fn, ui_follow=o.ui_follow, shake=o.shake).astype(np.float32)

    def render(self, t, fi=0):
        k = self.shot_index(t)
        img = self.render_shot(k, t, fi)
        if k + 1 < len(self.shots):
            nx = self.shots[k + 1]; xf = nx.xf
            if xf > 0 and t > nx.start - xf:
                u = clamp((t - (nx.start - xf)) / (2 * xf)); img = img * (1 - u) + self.render_shot(k + 1, max(t, nx.start), fi) * u
        if k > 0:
            cur = self.shots[k]; xf = cur.xf
            if xf > 0 and t < cur.start + xf:
                u = clamp((t - (cur.start - xf)) / (2 * xf)); img = self.render_shot(k - 1, min(t, cur.start - 1e-3), fi) * (1 - u) + img * u
        return np.clip(img, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- QA (reference stats, analysis/05 GAP #16)
def frame_stats(img_bgr):
    small = cv2.resize(img_bgr, (576, 1024), interpolation=cv2.INTER_AREA)
    L = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return dict(mean=float(L.mean()), dark=float((L < 20).mean()), lit=float((L > 40).mean()))

def contact_sheet(ep, times, path, cols=6, w=360):
    ims = []
    for t in times:
        im = ep.render(t, int(t * 60)); st = frame_stats(im)
        im = cv2.resize(im, (w, int(w * 16 / 9)))
        cv2.putText(im, f'{t:.2f} m{st["mean"]:.0f}', (8, 26), 0, 0.7, (0, 255, 255), 2)
        ims.append(im)
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(path, np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]))

def main(ep, end, out_dir, argv):
    """python3 epNN.py <part> <parts>  -> out_dir/part{part}.mp4 (60 fps, crf 17)"""
    cv2.setNumThreads(1)
    fps = int(os.environ.get('FPS', 60)); part, parts = int(argv[1]), int(argv[2])
    n = int(end * fps); a0, a1 = n * part // parts, n * (part + 1) // parts
    out = f'{out_dir}/part{part}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(a0, a1):
        p.stdin.write(ep.render(i / fps, i).tobytes())
        if (i - a0) % 300 == 0: print(part, i - a0, '/', a1 - a0, round(time.time() - t0), flush=True)
    p.stdin.close(); p.wait(); print('done', part, round(time.time() - t0))
