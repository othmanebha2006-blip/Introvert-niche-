"""Final compositor: renders + timeline -> 1080x1920 30 fps video (silent) work/<ep>/video.mp4
python3 tools/compose.py <episode_dir> [--from S --to S] [--q final|preview]
Everything measured from the references lives here: caption style/position, hook overlays, flashes,
title card (speed rays + name + tagline), grade (bloom, vignette, grain)."""
import sys, os, json, math, glob, random, subprocess, importlib.util, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
F_BLACK = os.path.join(ROOT, 'assets/fonts/Montserrat-Black.ttf')
F_XB = os.path.join(ROOT, 'assets/fonts/Montserrat-ExtraBold.ttf')
RED = (212, 38, 51)
GOLD = (222, 170, 40)

ap = argparse.ArgumentParser(); ap.add_argument('ep'); ap.add_argument('--from', dest='t0', type=float, default=0)
ap.add_argument('--to', dest='t1', type=float, default=None); ap.add_argument('--q', default='final')
ap.add_argument('--out', default=None); ap.add_argument('--frames', default=None, help='dump PNGs of these comma-separated times')
A = ap.parse_args()
name = os.path.basename(A.ep.rstrip('/'))
WK = os.path.join(ROOT, 'work', name)
TL = json.load(open(os.path.join(WK, 'timeline.json')))
spec = importlib.util.spec_from_file_location('script', os.path.join(A.ep, 'script.py')); SC = importlib.util.module_from_spec(spec); spec.loader.exec_module(SC)


# ============================================================================ text helpers
_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def text_layer(txt, size, fill, stroke=5, glow=(255, 255, 255), glow_a=0.42, glow_r=26, tracking=0, path=F_BLACK, maxw=W * 0.92):
    """RGBA layer (W x box) with glow + stroke text, centred. Returns (img, height)."""
    while True:
        f = font(path, size)
        if tracking:
            widths = [f.getlength(c) for c in txt]; tw = sum(widths) + tracking * (len(txt) - 1)
        else:
            tw = f.getlength(txt)
        if tw + stroke * 2 <= maxw or size < 20: break
        size = int(size * 0.95)
    asc, desc = f.getmetrics(); th = asc + desc
    pad = glow_r * 2 + stroke * 2
    LW, LH = W, th + pad * 2
    mask = Image.new('L', (LW, LH), 0); d = ImageDraw.Draw(mask)
    x0 = (LW - tw) / 2; y0 = pad
    def draw(dr, fillv, sw):
        if tracking:
            x = x0
            for c, wv in zip(txt, widths):
                dr.text((x, y0), c, font=f, fill=fillv, stroke_width=sw, stroke_fill=fillv); x += wv + tracking
        else:
            dr.text((x0, y0), txt, font=f, fill=fillv, stroke_width=sw, stroke_fill=fillv)
    draw(d, 255, stroke)
    out = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))
    if glow_a > 0:
        g = mask.filter(ImageFilter.GaussianBlur(glow_r))
        ga = (np.asarray(g, np.float32) * glow_a).clip(0, 255).astype(np.uint8)
        gl = Image.new('RGBA', (LW, LH), glow + (0,)); gl.putalpha(Image.fromarray(ga)); out = Image.alpha_composite(out, gl)
    st = Image.new('RGBA', (LW, LH), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    draw(sd, (0, 0, 0, 255), stroke)
    fl = Image.new('L', (LW, LH), 0); draw(ImageDraw.Draw(fl), 255, 0)
    st.paste(Image.new('RGBA', (LW, LH), fill + (255,)), (0, 0), fl)
    out = Image.alpha_composite(out, st)
    return out, LH


_cap_cache = {}
def caption_img(txt, red):
    k = (txt, red)
    if k not in _cap_cache:
        _cap_cache[k] = text_layer(txt, 82, RED if red else (255, 255, 255), stroke=5,
                                   glow=(255, 40, 50) if red else (255, 255, 255), glow_a=0.5 if red else 0.38, glow_r=24)
    return _cap_cache[k]


def paste_rgba(base, layer, cy):
    """base float32 HxWx3 (0..1); layer PIL RGBA full width; centred vertically at cy."""
    a = np.asarray(layer, np.float32) / 255.0
    lh = a.shape[0]; y0 = int(cy - lh / 2); y1 = y0 + lh
    sy0 = max(0, -y0); y0c = max(0, y0); y1c = min(H, y1)
    if y1c <= y0c: return
    seg = a[sy0:sy0 + (y1c - y0c)]
    al = seg[..., 3:4]
    base[y0c:y1c] = base[y0c:y1c] * (1 - al) + seg[..., :3] * al


# ============================================================================ image helpers
_img = {}
def load(p, size=(W, H)):
    k = (p, size)
    if k not in _img:
        im = Image.open(p).convert('RGB')
        if im.size != size: im = im.resize(size, Image.LANCZOS)
        _img[k] = np.asarray(im, np.float32) / 255.0
        if len(_img) > 40: _img.pop(next(iter(_img)))
    return _img[k]


def zoom(a, s, dx=0.0, dy=0.0):
    """scale >=1 about centre (+ offset in px)."""
    if abs(s - 1) < 1e-4 and dx == 0 and dy == 0: return a
    im = Image.fromarray((a * 255).clip(0, 255).astype(np.uint8))
    cw, ch = W / s, H / s; cx, cy = W / 2 + dx, H / 2 + dy
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return np.asarray(im.transform((W, H), Image.EXTENT, box, Image.BICUBIC), np.float32) / 255.0


def ease(t): return t * t * (3 - 2 * t)


# ============================================================================ grade
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.42 * (((xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((yy - H / 2) / (H / 2)) ** 2 * 0.6) ** 1.1
VIG = VIG.clip(0.35, 1)[..., None]
GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(8)]


SAT = 1.18


def grade(a, fi, warm=1.0, vig=1.0, bloom=0.4, grain=0.016, lift=0.006):
    small = Image.fromarray((a * 255).clip(0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    s = np.asarray(small, np.float32) / 255.0
    hi = np.clip(s - 0.5, 0, 1) / 0.5
    b = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
    a = a + bloom * np.asarray(b, np.float32) / 255.0
    # filmic shoulder
    a = a / (1 + 0.18 * a)
    a = np.clip(a * 1.12, 0, 1)
    # contrast around a low pivot (the refs: deep blacks, bright practicals)
    pv = 0.3
    lo = pv * (np.clip(a, 1e-4, pv) / pv) ** 1.28
    hi_ = 1 - (1 - pv) * ((1 - np.clip(a, pv, 1)) / (1 - pv)) ** 1.12
    a = np.where(a < pv, lo, hi_)
    # targeted colour: richer saturation, teal shadows / warm highlights split-tone
    lum = (a * np.array([0.3, 0.59, 0.11], np.float32)).sum(2, keepdims=True)
    a = lum + (a - lum) * SAT
    ws = np.clip(1 - lum / 0.35, 0, 1) ** 2; wh = np.clip((lum - 0.35) / 0.65, 0, 1)
    a = a + ws * np.array([-0.006, 0.004, 0.012], np.float32) + wh * np.array([0.015, 0.006, -0.012], np.float32)
    a = np.clip(a, 0, 1)
    a = a * (1 - lift) + lift * np.array([0.8, 0.95, 1.1], np.float32)
    if vig: a = a * (1 - (1 - VIG) * vig)
    g = GRAIN[fi % len(GRAIN)]
    g = np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None]
    a = a + g * grain
    return np.clip(a, 0, 1)


# ============================================================================ overlays
def brand_layer():
    lay, h = text_layer(SC.BRAND, 76, (255, 60, 60), stroke=0, glow=(255, 20, 20), glow_a=0.95, glow_r=18, path=F_BLACK)
    # bright core
    core, _ = text_layer(SC.BRAND, 76, (255, 190, 180), stroke=0, glow_a=0, glow_r=18, path=F_BLACK)   # same padding as lay
    a = np.array(lay, np.float32); c = np.asarray(core, np.float32)
    # outer red letter body, inner pinkish core (shrink core with erosion)
    cm = Image.fromarray(c[..., 3].astype(np.uint8)).filter(ImageFilter.MinFilter(5))
    cm = np.asarray(cm, np.float32)[..., None] / 255 * 0.55
    a[..., :3] = a[..., :3] * (1 - cm) + np.array([255, 205, 195], np.float32) * cm
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)), h


BRAND = None
def draw_brand(base):
    global BRAND
    if BRAND is None: BRAND = brand_layer()
    paste_rgba(base, BRAND[0], 300)


def draw_pointer(base, alpha=1.0):
    x = W // 2; y0, y1 = 403, 1462
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.line([x, y0, x, y1], fill=GOLD + (160,), width=12)
    glow = glow.filter(ImageFilter.GaussianBlur(6))
    d.line([x, y0, x, y1], fill=(250, 205, 70, 255), width=5)
    d.line([x - 1, y0, x - 1, y1], fill=(255, 240, 170, 255), width=1)
    t = 22
    d.polygon([(x - t, y0 - t * 0.9), (x + t, y0 - t * 0.9), (x, y0 + t * 0.4)], fill=(240, 190, 50, 255), outline=(120, 80, 10, 255))
    d.polygon([(x - t, y1 + t * 0.9), (x + t, y1 + t * 0.9), (x, y1 - t * 0.4)], fill=(240, 190, 50, 255), outline=(120, 80, 10, 255))
    lay = Image.alpha_composite(glow, lay)
    a = np.asarray(lay, np.float32) / 255; al = a[..., 3:4] * alpha
    base[:] = base * (1 - al) + a[..., :3] * al


_rays_rng = random.Random(3)
def speed_rays(base, fi):
    """Red anime speed lines streaming outward from the centre, re-randomised each frame (as in refs)."""
    lay = Image.new('RGB', (W // 2, H // 2), (0, 0, 0)); d = ImageDraw.Draw(lay)
    r = random.Random(fi * 7919)
    cx, cy = W / 4, H / 4 * 0.98
    for i in range(46):
        a = r.uniform(0, 2 * math.pi)
        r0 = r.uniform(330, 520) * 0.5 / max(0.35, abs(math.cos(a)) ** 0.25 if False else 1)
        r0 = r.uniform(170, 300); r1 = r0 + r.uniform(140, 520)
        w = r.choice([2, 2, 3, 4, 6])
        c = (255, r.randint(10, 60), r.randint(10, 50)) if r.random() > 0.15 else (255, 200, 190)
        d.line([cx + math.cos(a) * r0, cy + math.sin(a) * r0 * 1.25, cx + math.cos(a) * r1, cy + math.sin(a) * r1 * 1.25], fill=c, width=w)
    lay = lay.resize((W, H), Image.BILINEAR)
    g = lay.filter(ImageFilter.GaussianBlur(8))
    a = np.asarray(lay, np.float32) / 255; ga = np.asarray(g, np.float32) / 255
    # keep the centre (character) mostly clear
    rr = np.sqrt(((xx - W / 2) / (W * 0.5)) ** 2 + ((yy - H * 0.47) / (H * 0.42)) ** 2)[..., None]
    m = np.clip((rr - 0.55) / 0.35, 0, 1)
    base[:] = np.clip(base + (a * 0.9 + ga * 0.8) * m, 0, 1)
    # red edge glow
    edge = np.clip((rr - 0.7) / 0.6, 0, 1) * 0.45
    base[:] = base * (1 - edge) + edge * np.array([0.85, 0.02, 0.04], np.float32)


TITLE = None
def draw_title(base):
    global TITLE
    if TITLE is None:
        l1, l2 = SC.TITLE
        size = 190
        # common size that fits both lines
        f = font(F_BLACK, size)
        while max(f.getlength(l1), f.getlength(l2)) > W * 0.9: size -= 4; f = font(F_BLACK, size)
        a, ha = text_layer(l1, size, (255, 255, 255), stroke=9, glow=(255, 255, 255), glow_a=0.35, glow_r=30)
        b, hb = text_layer(l2, size, (226, 30, 42), stroke=9, glow=(255, 30, 30), glow_a=0.5, glow_r=30)
        c, hc = text_layer(SC.TAGLINE, 46, (255, 255, 255), stroke=4, glow_a=0.25, glow_r=14, tracking=17, path=F_XB)
        TITLE = (a, b, c, size)
    a, b, c, size = TITLE
    y = 1310
    paste_rgba(base, a, y - size * 0.52); paste_rgba(base, b, y + size * 0.42); paste_rgba(base, c, y + size * 0.42 + size * 0.62 + 18)


# ============================================================================ shots
def shot_dir(k, sid):
    return os.path.join(WK, 'shots_final', f'{k:02d}_{sid}')


def story_frame(k, s, j, n, fi):
    d = shot_dir(k, s['id'])
    o = json.load(open(os.path.join(d, 'opts.json')))
    mode = o.get('mode', 'still')
    if mode == 'anim' and os.path.exists(os.path.join(d, 'f_0003.png')):
        fr = sorted(glob.glob(os.path.join(d, 'f_*.png')))
        nums = [int(os.path.basename(p)[2:6]) for p in fr]
        t = j + 1
        i1 = next((i for i, v in enumerate(nums) if v >= t), len(nums) - 1); i0 = max(0, i1 - 1) if nums[i1] > t else i1
        if i0 == i1: a = load(fr[i1])
        else:
            w = (t - nums[i0]) / (nums[i1] - nums[i0]); a = load(fr[i0]) * (1 - w) + load(fr[i1]) * w
        s0, s1 = 1.0, 1.035
    else:
        a = load(os.path.join(d, 'f_0001.png'))
        bl = os.path.join(d, 'blink.png')
        if o.get('blink') and os.path.exists(bl):
            for bf in o['blink']:
                if bf - 1 <= j <= bf + 1: a = load(bl)
        s0, s1 = o.get('push', (1.0, 1.05))
    t = j / max(1, n - 1)
    sc = s0 + (s1 - s0) * (0.25 * t + 0.75 * ease(t))
    # refs cut on (almost) every caption (median shot 0.8 s): inside a still, every caption change, and the
    # middle of any caption held > 1.15 s, is a hard cut to the next framing of a 3-framing cycle
    if mode != 'anim':
        tt = fi / FPS; b = cut_points(s)
        sub = sum(1 for x in b if x <= tt + 1e-3)
        k3 = sub % 3
        if k3:
            fx, fy = o.get('focus', (0.5, 0.44))
            z, ox = FRAMINGS[k3]
            sc *= z
            mx, my = (W - W / sc) / 2 - 4, (H - H / sc) / 2 - 4          # keep the crop inside the frame
            return _finish(a, sc, fi, o, (max(-mx, min(mx, (fx + ox - 0.5) * W)), max(-my, min(my, (fy - 0.5) * H))))
    return _finish(a, sc, fi, o, (0.0, 0.0))


FRAMINGS = {1: (1.3, 0.0), 2: (1.14, 0.05)}       # (zoom, horizontal focus shift)
LONG_CAP = 1.15


def cut_points(s):
    pts = []
    for i in s.get('caps', []):
        c = caps[i]
        if c['t0'] > s['t0'] + 1e-3: pts.append(c['t0'])
        if c['t1'] - c['t0'] > LONG_CAP: pts.append((c['t0'] + c['t1']) / 2)
    return sorted(pts)


def _finish(a, sc, fi, o, off):
    dx = 3.0 * math.sin(fi * 0.05) + off[0]; dy = 2.5 * math.sin(fi * 0.037 + 1) + off[1]
    a = zoom(a, sc * 1.01, dx, dy)
    if o.get('flicker'):
        r = random.Random(fi // 2); f = 0.94 + 0.09 * r.random()
        a = a * f
    return a


HOOK_GAIN = 2.0


def hook_frame(fi):
    d = os.path.join(WK, 'hook_final')
    p = os.path.join(d, f'f_{fi + 1:04d}.png')
    if not os.path.exists(p): p = sorted(glob.glob(os.path.join(d, 'f_*.png')))[-1]
    a = load(p) * HOOK_GAIN                     # refs' lab reads brighter (QA luma 65 vs 38 before)
    a = grade(a, fi, vig=0.6, bloom=0.4, grain=0.012)
    if fi in (123, 124): a = a * 0.12          # landing blackout flicker
    draw_brand(a); draw_pointer(a)
    return a


def title_frame(fi, f0, f1):
    a = load(os.path.join(WK, 'hook_final', 'title.png'))
    t = (fi - f0) / max(1, f1 - f0)
    sh = 6 * math.exp(-t * 18) * math.sin(fi * 2.1)
    a = zoom(a, 1.0 + 0.06 * ease(t), sh, sh * 0.6)
    a = grade(a, fi, vig=0.5, bloom=0.45, grain=0.012)
    speed_rays(a, fi)
    draw_brand(a); draw_title(a)
    return a


# ============================================================================ main loop
total = TL['total']; NF = int(round(total * FPS))
f_flash = int(round(TL['title_flash'] * FPS))                 # 137
f_story = int(round(TL['story_start'] * FPS))
f_endflash = int(round(TL['end_flash'] * FPS)) if TL.get('end_flash') else None
shots = TL['shots']
caps = TL['captions']

fa = int(A.t0 * FPS); fb = int(A.t1 * FPS) if A.t1 else NF
out = A.out or os.path.join(WK, 'video.mp4')
dump = [int(float(x) * FPS) for x in A.frames.split(',')] if A.frames else None
if not dump:
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
frames_iter = dump if dump else range(fa, fb)
for fi in frames_iter:
    t = fi / FPS
    if fi < f_flash:
        a = hook_frame(fi)
    elif fi < f_flash + 2:                     # refs: exactly 2 white frames (137, 138)
        a = np.ones((H, W, 3), np.float32); draw_brand(a); draw_pointer(a)
    elif fi < f_story:
        a = title_frame(fi, f_flash + 2, f_story)
    elif f_endflash is not None and f_endflash <= fi < f_endflash + 2:
        a = np.ones((H, W, 3), np.float32)
    else:
        ts = max(t, shots[0]['t0'])                 # frame-rounding: the first story frame can sit just before shot 0
        k = next((i for i, s in enumerate(shots) if s['t0'] - 1e-3 <= ts < s['t1'] - 1e-3), len(shots) - 1)
        s = shots[k]; j0 = min(fi, int(round(s['t0'] * FPS))); n = max(2, int(round((s['t1'] - s['t0']) * FPS)))
        if f_endflash is not None and fi >= f_endflash + 2: j0 = f_endflash + 2
        a = story_frame(k, s, fi - j0, n, fi) * getattr(SC, 'STORY_GAIN', 1.0)
        ending = s['part'] == 'ending'
        a = grade(a, fi, vig=1.15 if ending else 1.0)
        if ending:
            a = a * np.array([1.08, 0.82, 0.82], np.float32)
    c = next((c for c in caps if c['t0'] <= t < c['t1']), None)
    if c:
        lay, _ = caption_img(c['text'], c['red']); paste_rgba(a, lay, 1353)
    u8 = (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)
    if dump:
        os.makedirs(os.path.join(WK, 'frames'), exist_ok=True)
        Image.fromarray(u8).save(os.path.join(WK, 'frames', f'fr_{fi:05d}.png'))
    else:
        ff.stdin.write(u8.tobytes())
    if fi % 150 == 0: print('frame', fi, '/', NF, flush=True)
if not dump:
    ff.stdin.close(); ff.wait(); print('wrote', out)
