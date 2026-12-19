"""Extra background sets + world-layer props, built to analysis/05_sets_props.md (R1-R6) and 06_floor_reflection_dof.md.

Every *_bg() returns a float32 premultiplied BGRA array (H=1920, W=1080), like sets.cafe_bg(); render once and cache.
Layering: FAR (sigma ~4, x0.85) -> MID (sigma 1.2, set pieces, no outlines, top-lit) -> SHARP (lit windows, LED digits)
-> additive light (cones, washes, glows) -> crisp floor pools. One warm-neutral light per set, everything else near-black.
No real depth of field: background blur stays <= ~4 px (far) / 1.2 px (mid).

World-layer props (draw them in the episode's world_fn so they sit in front of / behind characters and reflect):
  dinner_table, table_round, chair_back, cup2, phone2, plant2   -> character style: light fill + dark outline.

check_stats(img) -> the shot-level dark-space QA from 05 section 7 / GAP #16.
"""
import math, random
import numpy as np, cairo, cv2
from sets import *            # FLOOR, LIGHT, helpers (base_wall, cone_layer, wall_wash, floor_pool, pendant, ...)
from sets import _arr, _layer, _soft, _over, _add
from engine import *

PROP_OUT = '#0A0B0E'          # prop outline colour
PROP_FILL = '#E9E9EC'         # prop body fill
PROP_LW = 2.5                 # prop outline width (px @1080, times s)


# ======================================================================= QA
def check_stats(img, top_max=14.0):
    """Downscale to 576x1024 and measure the reference dark-space stats.
    Returns dict: mean (target 16-34), dark (= frac px L<20, target >= 0.55), lit (= frac px L>40, target <= 0.25),
    top (mean L of the top 30 %, target <= top_max; reference frames measure 9-17 incl. titles), top_lit (frac of top-30% px with L>40), ok (bool)."""
    a = np.asarray(img)
    if a.dtype != np.uint8: a = np.clip(a, 0, 255)
    a = a[..., :3].astype(np.float32)
    b = cv2.resize(a, (576, 1024), interpolation=cv2.INTER_AREA)
    L = b.mean(axis=2)
    top = L[:int(1024 * 0.30)]
    st = dict(mean=float(L.mean()), dark=float((L < 20).mean()), lit=float((L > 40).mean()),
              top=float(top.mean()), top_lit=float((top > 40).mean()))
    st['ok'] = bool(16 <= st['mean'] <= 34 and st['dark'] >= 0.55 and st['lit'] <= 0.25 and st['top'] <= top_max)
    return st


# ======================================================================= helpers
def _fin(far=None, far_sigma=4.0, mid=None, mid_sigma=1.2, sharp=None, adds=(), pools=(), wall=None):
    """wall: base array; far: blurred sigma far_sigma and darkened x0.85; mid: sigma mid_sigma; sharp: no blur;
    adds: additive light layers; pools: floor_pool kwargs. Returns opaque premult BGRA float32."""
    img = wall
    if far is not None:
        f = _soft(far, far_sigma); f[..., :3] *= 0.85; img = _over(img, f)
    if mid is not None: img = _over(img, _soft(mid, mid_sigma))
    if sharp is not None: img = _over(img, sharp)
    for a in adds: img = _add(img, a)
    for p in pools: pool2(img, **p)
    img[..., 3] = 255
    return img

def pool2(img, cx, floor_y=FLOOR, w=680, k=1.0, ry=30, band=True):
    """reference floor pool (v3 43 s measured): a thin bright warm ellipse ON the floor line (peak ~L 160 incl. cone),
    falling off within ~+-30 px vertically, plus a short warm band just under the seam. In-place on img (BGR additive)."""
    yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - cx) / (w / 2)) ** 2 + ((yy - (floor_y + 2)) / ry) ** 2).astype(np.float32)
    m = np.clip(1.0 - r, 0, 1) ** 1.25
    m = cv2.GaussianBlur(m, (0, 0), 2.5)
    img[..., :3] += m[..., None] * np.float32((78, 108, 136)) * k
    if band:
        yb = np.arange(H, dtype=np.float32)[:, None]
        bm = np.clip(1 - (yb - floor_y) / 52.0, 0, 1) * (yb >= floor_y)
        xm = np.clip(1 - np.abs(np.arange(W, dtype=np.float32)[None, :] - cx) / (w * 0.6), 0, 1) ** 1.2
        img[..., :3] += (bm * xm)[..., None] * np.float32((10, 14, 18)) * k
    return img

def _wall(floor_y=FLOOR, cool=0.0, dado_y=None):
    s, c = _layer(); base_wall(c, floor_y, cool)
    if dado_y: dado(c, dado_y)
    return _arr(s)

def _rgb(h): return hexc(h)[:3]

def _vgrad(ctx, y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for st, col in stops:
        if isinstance(col, str): g.add_color_stop_rgb(st, *_rgb(col))
        else: g.add_color_stop_rgba(st, *col)
    return g

def cone2(x, y_shade, half_top=50, half_floor=300, a=0.22, floor_y=FLOOR, lean=0.0, col=LIGHT, sigma=20, hot=0.30):
    """cone_layer with a lean: the floor end is shifted by `lean` px (for angled wall spots)."""
    s, c = _layer(); cc = hexc(col); xf = x + lean
    c.move_to(x - half_top, y_shade + 10); c.line_to(x + half_top, y_shade + 10)
    c.line_to(xf + half_floor, floor_y); c.line_to(xf - half_floor, floor_y); c.close_path()
    c.set_source(_vgrad(c, y_shade, floor_y, ((0, (*cc[:3], a * 1.05)), (1, (*cc[:3], a * 0.9))))); c.fill()
    if hot > 0:
        g = cairo.RadialGradient(x, y_shade + 30, 0, x, y_shade + 30, 140)
        g.add_color_stop_rgba(0, *cc[:3], hot); g.add_color_stop_rgba(1, *cc[:3], 0)
        c.set_source(g); c.arc(x, y_shade + 30, 140, 0, 7); c.fill()
    arr = _soft(_arr(s), sigma); arr[floor_y + 2:] = 0
    return arr

def _glow(x, y, r, a, col=LIGHT, sigma=0):
    s, c = _layer(); cc = hexc(col)
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *cc[:3], a); g.add_color_stop_rgba(0.35, *cc[:3], a * 0.4); g.add_color_stop_rgba(1, *cc[:3], 0)
    c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()
    return _soft(_arr(s), sigma)

def door(ctx, x, y_top, w=140, h=400, knob_side=-1):
    """flat dark door, frame 15 px, two inset panels (+3 L), knob dot."""
    vol(ctx, (x - 15, y_top - 15, w + 30, h + 15), '#191D23', top_k=0.03)
    vol(ctx, (x, y_top, w, h), '#16171C', top_k=0.035, rim=False)
    for (py, ph) in ((y_top + 26, h * 0.36), (y_top + 52 + h * 0.36, h * 0.46)):
        rrect(ctx, x + 18, py, w - 36, ph, 4); ctx.set_source_rgb(*_rgb('#191A20')); ctx.fill()
        rrect(ctx, x + 18, py, w - 36, 2, 1); ctx.set_source_rgb(*_rgb('#1E1F26')); ctx.fill()
    kx = x + (14 if knob_side < 0 else w - 14)
    ctx.arc(kx, y_top + h * 0.52, 5, 0, 7); ctx.set_source_rgb(*_rgb('#2A2B30')); ctx.fill()

_door_fn = door

def door_glow_layer(x=880, y_top=None, w=140, h=400, col=AMBER, a=0.6, floor_y=FLOOR):
    """ADDITIVE layer for an open/glowing door (the 'he leaves' beat). Episode: frame_bg = bg + k * layer, k in 0..1.
    Contains the lit opening (gradient) + a sigma-40 glow + a short spill on the floor."""
    y_top = floor_y - h if y_top is None else y_top
    s, c = _layer(); cc = hexc(col)
    c.rectangle(x, y_top, w, h)
    c.set_source(_vgrad(c, y_top, y_top + h, ((0, (*cc[:3], 0.55)), (0.6, (*cc[:3], 0.75)), (1, (*cc[:3], 0.85))))); c.fill()
    g = cairo.RadialGradient(x + w / 2, y_top + h * 0.62, 0, x + w / 2, y_top + h * 0.62, h * 0.55)
    g.add_color_stop_rgba(0, 1, 0.95, 0.85, 0.75); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    c.rectangle(x, y_top, w, h); c.set_source(g); c.fill()
    core = _soft(_arr(s), 1.0)
    s2, c2 = _layer()
    c2.rectangle(x - 10, y_top - 10, w + 20, h + 10); c2.set_source_rgba(*cc[:3], a); c2.fill()
    halo = _soft(_arr(s2), 40)
    halo[floor_y + 2:] = 0
    s3, c3 = _layer()   # floor spill: a short trapezoid under the door
    c3.move_to(x, floor_y + 2); c3.line_to(x + w, floor_y + 2); c3.line_to(x + w + 90, floor_y + 70); c3.line_to(x - 90, floor_y + 70); c3.close_path()
    c3.set_source(_vgrad(c3, floor_y, floor_y + 70, ((0, (*cc[:3], 0.35)), (1, (*cc[:3], 0.0))))); c3.fill()
    spill = _soft(_arr(s3), 6)
    out = core * 0.9 + halo * 0.75 + spill
    out[..., 3] = 0
    return out

def seven_seg(ctx, txt, x, y, dh, on='#FFB547', off='#3A2810', lw=None):
    """7-segment LED text, top-left (x, y), digit height dh. Supports 0-9 and ':'. Returns end x."""
    SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc',
           '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
    dw = dh * 0.52; t = lw or dh * 0.13; hh = dh / 2
    segs = dict(a=((0, 0), (dw, 0)), b=((dw, 0), (dw, hh)), c=((dw, hh), (dw, dh)), d=((0, dh), (dw, dh)),
                e=((0, hh), (0, dh)), f=((0, 0), (0, hh)), g=((0, hh), (dw, hh)))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(t)
    cx = x
    for ch in txt:
        if ch == ':':
            for yy in (dh * 0.3, dh * 0.7):
                ctx.arc(cx + t * 0.6, y + yy, t * 0.6, 0, 7); ctx.set_source_rgb(*_rgb(on)); ctx.fill()
            cx += t * 2.6; continue
        lit = SEG.get(ch, '')
        for k, ((x0, y0), (x1, y1)) in segs.items():
            sh = t * 0.75   # shrink ends so segments do not touch
            ux, uy = (x1 - x0), (y1 - y0); L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
            ctx.move_to(cx + x0 + ux * sh, y + y0 + uy * sh); ctx.line_to(cx + x1 - ux * sh, y + y1 - uy * sh)
            ctx.set_source_rgb(*_rgb(on if k in lit else off)); ctx.stroke()
        cx += dw + dh * 0.28
    return cx

def moon_window(ctx, x, y, w, h, moon=None, moon_r=48, seed=5, lit_p=0.12, frame='#121114', pane='#08070C'):
    """night window with an optional FULL moon disc + dark halo ring, sparse tan city windows, stars, 2x2 muntins."""
    rng = random.Random(seed)
    ctx.rectangle(x, y, w, h); ctx.set_source_rgb(*_rgb(pane)); ctx.fill()
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    for i in range(12):
        ctx.arc(x + rng.uniform(0, w), y + rng.uniform(0, h * 0.5), rng.uniform(1.0, 1.7), 0, 7)
        ctx.set_source_rgba(0.62, 0.64, 0.68, rng.uniform(0.4, 0.8)); ctx.fill()
    if moon:
        mx, my = moon
        ctx.arc(mx, my, moon_r + 16, 0, 7); ctx.set_source_rgb(*_rgb('#1E1F25')); ctx.fill()
        ctx.arc(mx, my, moon_r + 6, 0, 7); ctx.set_source_rgb(*_rgb(pane)); ctx.fill()
        g = cairo.RadialGradient(mx - moon_r * 0.3, my - moon_r * 0.3, 0, mx, my, moon_r)
        g.add_color_stop_rgb(0, *_rgb('#E6E9EE')); g.add_color_stop_rgb(1, *_rgb('#B9BFC8'))
        ctx.arc(mx, my, moon_r, 0, 7); ctx.set_source(g); ctx.fill()
    bx = x - 20
    while bx < x + w:
        bw = rng.uniform(55, 120); bh = rng.uniform(h * 0.22, h * 0.48)
        ctx.rectangle(bx, y + h - bh, bw, bh); ctx.set_source_rgb(*_rgb('#0D0E15')); ctx.fill()
        for k in range(int((bh - 20) / 30)):
            for m in range(int((bw - 10) / 22)):
                if rng.random() < lit_p:
                    ctx.rectangle(bx + 8 + m * 22, y + h - bh + 14 + k * 30, 10, 14)
                    ctx.set_source_rgba(*_rgb(rng.choice(['#8A7656', '#7E674F'])), 0.85); ctx.fill()
        bx += bw + rng.uniform(4, 16)
    ctx.restore()
    ctx.set_source_rgb(*_rgb(frame))
    ctx.set_line_width(18); ctx.rectangle(x - 9, y - 9, w + 18, h + 18); ctx.stroke()
    ctx.set_line_width(12); ctx.move_to(x + w / 2, y); ctx.line_to(x + w / 2, y + h); ctx.stroke()
    ctx.move_to(x, y + h * 0.5); ctx.line_to(x + w, y + h * 0.5); ctx.stroke()
    vol(ctx, (x - 26, y + h + 9, w + 52, 18), '#18181C')


# ======================================================================= R1 spotlight
def spotlight_bg(x=540, y_shade=665, a=0.24, door=False, door_x=880, door_glow=0.0, door_col=AMBER):
    """R1 dark void + one pendant spotlight at x; optional dark door at door_x (glow 0..1 baked in; for an
    animated glow cache spotlight_bg(door=True) and add door_glow_layer(door_x) * k per frame)."""
    wall = _wall(dado_y=830)
    sm, cm = _layer()
    for px in (210, 870):          # faint vertical panel seams (+2 L)
        cm.rectangle(px, 850, 2, FLOOR - 880); cm.set_source_rgb(*_rgb('#0E0F13')); cm.fill()
    if door: _door_fn(cm, door_x, FLOOR - 400)
    if x is not None: pendant(cm, x, y_shade)
    adds = []
    if x is not None:
        adds += [cone_layer(x, y_shade, 50, 320, a), pendant_glow(x, y_shade)]
    if door and door_glow > 0: adds.append(door_glow_layer(door_x, col=door_col) * door_glow)
    return _fin(wall=wall, mid=_arr(sm), adds=adds, pools=[dict(cx=x, w=680)] if x is not None else [])


# ======================================================================= close-up
def closeup_bg(cx=540, cy=850, warm=0.11):
    """bust close-up: near-black radial gradient, faint warm glow behind the head at (cx, cy), no floor."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - cx) / 1.0) ** 2 + ((yy - cy) / 1.15) ** 2)
    rb = np.sqrt((xx - cx) ** 2 + ((yy - cy - 220) / 1.1) ** 2)
    base = 3.5 + 9.5 * np.exp(-(rb / 760) ** 2)                 # L ~4 at the edges/top -> 13 behind the shoulders
    img = np.zeros((H, W, 4), np.float32)
    img[..., 0] = base * 1.18; img[..., 1] = base * 1.05; img[..., 2] = base * 0.95     # tiny cool cast (BGR)
    g = np.exp(-(r / 300) ** 2) * warm * 255 + np.exp(-(r / 620) ** 2) * warm * 0.35 * 255
    lc = np.float32(hexc(LIGHT)[:3])[::-1]                    # BGR
    img[..., :3] += g[..., None] * lc[None, None, :]
    rng = np.random.default_rng(3)                            # dither against banding
    img[..., :3] += rng.uniform(-0.6, 0.6, (H, W, 1)).astype(np.float32)
    img[..., 3] = 255
    return img


# ======================================================================= R3 bedroom
def bedroom_bg(lamp=True, clock='1:47'):
    """R3 bedroom at night: moon window above the bed, bed (headboard left), nightstand + AMBER LED clock,
    bedside pendant lamp (lamp=False -> only moonlight). Action area x ~380-760."""
    wall = _wall(cool=0.006)
    sm, cm = _layer()
    moon_window(cm, 560, 520, 340, 420, moon=(650, 610), moon_r=46, seed=7)
    # --- bed (headboard at the left, next to the nightstand)
    bx0, bx1 = 230, 1030
    vol(cm, (bx0, FLOOR - 380, 44, 380), '#24252B', top_k=0.05, r=10)               # headboard
    vol(cm, (bx1 - 34, FLOOR - 250, 34, 250), '#212228', top_k=0.05, r=8)           # footboard
    for lx in (bx0 + 50, bx1 - 60):
        cm.rectangle(lx, FLOOR - 112, 12, 112); cm.set_source_rgb(*_rgb('#121317')); cm.fill()   # legs
    vol(cm, (bx0 + 30, FLOOR - 200, bx1 - bx0 - 60, 92), '#1B1E27', top_k=0.03, r=12)   # mattress / frame
    # blanket: rounded blob with a gentle top curve
    y0 = FLOOR - 236
    cm.move_to(bx0 + 250, FLOOR - 120)
    cm.line_to(bx0 + 250, y0 + 22); cm.curve_to(bx0 + 300, y0 - 8, bx0 + 450, y0 - 18, bx0 + 560, y0 + 2)
    cm.curve_to(bx0 + 650, y0 + 18, bx1 - 70, y0 + 14, bx1 - 44, y0 + 34)
    cm.line_to(bx1 - 44, FLOOR - 120); cm.close_path()
    cm.set_source(_vgrad(cm, y0 - 18, FLOOR - 120, ((0, '#2A2F44'), (1, '#1C2030')))); cm.fill_preserve()
    cm.set_source_rgba(*_rgb('#363C54'), 1); cm.set_line_width(2); cm.stroke()
    rrect(cm, bx0 + 60, FLOOR - 262, 180, 66, 33)                                       # pillow
    cm.set_source(_vgrad(cm, FLOOR - 262, FLOOR - 196, ((0, '#3A3C44'), (1, '#2B2D33')))); cm.fill()
    # --- nightstand + clock
    vol(cm, (40, FLOOR - 170, 160, 170), '#18191E', top_k=0.04, r=4)
    cm.rectangle(52, FLOOR - 104, 136, 2); cm.set_source_rgb(*_rgb('#16171C')); cm.fill()   # drawer line
    rrect(cm, 54, FLOOR - 228, 131, 56, 8); cm.set_source_rgb(*_rgb('#0E0F12')); cm.fill()
    rrect(cm, 62, FLOOR - 220, 115, 40, 4); cm.set_source_rgb(*_rgb('#0A0A0C')); cm.fill()
    ss, cs = _layer()
    ex = seven_seg(cs, clock, 0, 0, 30, on=AMBER, off='#21170B')                        # measure width
    cs.set_operator(cairo.OPERATOR_CLEAR); cs.paint(); cs.set_operator(cairo.OPERATOR_OVER)
    seven_seg(cs, clock, 120 - ex / 2, FLOOR - 215, 30, on=AMBER, off='#21170B')
    sharp = _arr(ss)
    adds = [_soft(sharp, 7) * 0.9]                                                     # LED glow
    pools = []
    lx, ly = 112, 860
    if lamp:
        pendant(cm, lx, ly)
        adds += [cone2(lx, ly, 40, 150, 0.16, floor_y=FLOOR - 172, sigma=16, hot=0.25), pendant_glow(lx, ly),
                 wall_wash(lx + 40, 960, 360, 0.085)]
        pools.append(dict(cx=300, w=700, k=0.22))
    adds.append(wall_wash(600, 1150, 760, 0.045))
    # moonlight: a faint cool shaft from the window down to the action plane
    s2, c2 = _layer()
    c2.move_to(560, 940); c2.line_to(900, 940); c2.line_to(760, FLOOR); c2.line_to(400, FLOOR); c2.close_path()
    c2.set_source(_vgrad(c2, 940, FLOOR, ((0, (0.62, 0.68, 0.80, 0.075)), (1, (0.62, 0.68, 0.80, 0.045))))); c2.fill()
    adds.append(_soft(_arr(s2), 24))
    adds.append(_glow(650, 610, 120, 0.06, '#C8D2E6', 4))                              # moon halo
    return _fin(wall=wall, mid=_arr(sm), sharp=sharp, adds=adds, pools=pools)


# ======================================================================= R4 street
def street_bg(lamp_x=500):
    """R4 street at night: navy night sky, very soft far building blocks (barely +3 L) with crisp sparse warm
    windows, curved street lamp (post at lamp_x, head to the right) with a dim cone + glow + floor pool, horizon haze."""
    s0, c0 = _layer()
    c0.rectangle(0, 0, W, FLOOR)
    c0.set_source(_vgrad(c0, 0, FLOOR, ((0, '#030407'), (0.22, '#080A12'), (0.45, '#0D101B'), (0.80, '#101421'), (1, '#0E111B')))); c0.fill()
    c0.rectangle(0, FLOOR, W, H - FLOOR)
    c0.set_source(_vgrad(c0, FLOOR, H, ((0, '#0A0B0F'), (0.35, '#060709'), (1, '#030404')))); c0.fill()
    c0.rectangle(0, FLOOR - 1, W, 2); c0.set_source_rgb(*_rgb('#191B24')); c0.fill()
    wall = _arr(s0)
    rng = random.Random(11)
    sf, cf = _layer(); ss, cs = _layer()
    blocks = [(-40, 250, 600), (190, 230, 470), (400, 210, 640), (590, 200, 520), (770, 190, 420), (940, 200, 610)]
    for i, (bx, bw, top) in enumerate(blocks):
        cf.rectangle(bx, top, bw, FLOOR - top); cf.set_source_rgb(*_rgb(rng.choice(['#0F1321', '#0E121F', '#101424']))); cf.fill()
    # crisp windows only on 3 buildings
    for (bx, bw, top) in (blocks[1], blocks[3], blocks[4]):
        for k in range(int((FLOOR - 320 - top) / 76)):
            for m in range(int((bw - 40) / 64)):
                if rng.random() < 0.16:
                    cs.rectangle(bx + 30 + m * 64, top + 50 + k * 76, 30, 40)
                    cs.set_source_rgba(*_rgb(rng.choice(['#7E674F', '#8F7A58', '#8A7656'])), 0.88); cs.fill()
    sharp = _soft(_arr(ss), 0.8)
    sm, cm = _layer()
    # lamp post with a curved top
    hx, hy = lamp_x + 80, 800
    cm.set_line_cap(cairo.LINE_CAP_ROUND); cm.set_source_rgb(*_rgb('#272A37')); cm.set_line_width(10)
    cm.move_to(lamp_x, FLOOR); cm.line_to(lamp_x, hy + 40); cm.arc(lamp_x + 40, hy + 40, 40, math.pi, 1.5 * math.pi)
    cm.line_to(hx, hy); cm.stroke()
    cm.rectangle(lamp_x - 9, FLOOR - 40, 18, 40); cm.fill()                             # base collar
    rrect(cm, hx - 30, hy - 10, 60, 16, 7); cm.set_source_rgb(*_rgb('#2C2F3C')); cm.fill()
    cm.save(); cm.translate(hx, hy + 7); cm.scale(1, 0.22); cm.arc(0, 0, 26, 0, 7); cm.restore()
    cm.set_source_rgb(*_rgb('#FCE9D2')); cm.fill()
    adds = [cone2(hx, hy, 30, 250, 0.11, sigma=26, hot=0.30), pendant_glow(hx, hy), _glow(hx, hy + 10, 230, 0.13, sigma=8)]
    # horizon haze just above the floor
    s4, c4 = _layer()
    c4.rectangle(0, FLOOR - 250, W, 250)
    c4.set_source(_vgrad(c4, FLOOR - 250, FLOOR, ((0, (0.08, 0.09, 0.13, 0.0)), (1, (0.08, 0.09, 0.13, 0.20))))); c4.fill()
    adds.append(_soft(_arr(s4), 30))
    return _fin(wall=wall, far=_arr(sf), far_sigma=9, mid=_arr(sm), mid_sigma=1.5, sharp=sharp, adds=adds,
                pools=[dict(cx=hx, w=560, k=0.8)])


# ======================================================================= R5 rooftop
def rooftop_bg(sunset=False):
    """R5 rooftop at night: hazy far skyline with dim windows, railing, far string lights, one warm off-screen glow.
    sunset=True: dusky brown sky gradient + big golden moon + string of warm bulbs."""
    s0, c0 = _layer()
    if sunset:
        sky = ((0, '#040406'), (0.18, '#09080B'), (0.34, '#191418'), (0.50, '#2B2325'), (0.60, '#251E21'), (0.72, '#111115'), (1, '#0C0D11'))
    else:
        sky = ((0, '#030306'), (0.28, '#08090E'), (0.45, '#15151D'), (0.56, '#201F27'), (0.68, '#1A1A21'), (0.85, '#111217'), (1, '#0E0F13'))
    c0.rectangle(0, 0, W, FLOOR); c0.set_source(_vgrad(c0, 0, FLOOR, sky)); c0.fill()
    c0.rectangle(0, FLOOR, W, H - FLOOR); c0.set_source(_vgrad(c0, FLOOR, H, ((0, '#0A0B0E'), (0.35, '#060608'), (1, '#030404')))); c0.fill()
    c0.rectangle(0, FLOOR - 2, W, 2); c0.set_source_rgb(*_rgb('#17181D')); c0.fill()
    wall = _arr(s0)
    rng = random.Random(21)
    sf, cf = _layer(); ss, cs = _layer()
    bx = -30
    while bx < W:
        bw = rng.uniform(110, 230); top = rng.uniform(700, 960)
        col = rng.choice(['#1A1D30', '#15182A', '#181B2D'])
        if sunset: col = rng.choice(['#1A1619', '#141317', '#181519'])
        cf.rectangle(bx, top, bw, FLOOR - top); cf.set_source_rgb(*_rgb(col)); cf.fill()
        for k in range(int((FLOOR - 240 - top) / 40)):
            for m in range(int((bw - 20) / 34)):
                if rng.random() < 0.18:
                    cs.rectangle(bx + 14 + m * 34, top + 22 + k * 40, 15, 17)
                    cs.set_source_rgb(*_rgb(rng.choice(['#5A4A3A', '#6A5743', '#4A3E34']))); cs.fill()
        bx += bw + rng.uniform(-10, 24)
    far = _arr(sf); sharp = _soft(_arr(ss), 1.0)
    sm, cm = _layer(); sg, cg = _layer()
    # railing
    ry = FLOOR - 200
    for xx in range(14, W, 56):
        cm.rectangle(xx, ry + 6, 6, 194); cm.set_source_rgb(*_rgb('#1E1B21')); cm.fill()
    vol(cm, (0, ry, W, 9), '#343842', top_k=0.04)
    cm.rectangle(0, ry, W, 2); cm.set_source_rgb(*_rgb('#4A505C')); cm.fill()
    vol(cm, (0, FLOOR - 40, W, 7), '#23262D', top_k=0.03)
    adds = []
    if sunset:
        mx, my, mr = 820, 470, 95
        g = cairo.RadialGradient(mx - 25, my - 25, 0, mx, my, mr)
        g.add_color_stop_rgb(0, *_rgb('#E2B67E')); g.add_color_stop_rgb(1, *_rgb('#C08F5E'))
        cm.arc(mx, my, mr, 0, 7); cm.set_source(g); cm.fill()
        adds.append(_glow(mx, my, 260, 0.22, '#E0A869', 30))
        # string of 10 bulbs across the skyline
        x0, x1, y0, sag = -20, W + 20, 690, 26
        for i in range(10):
            u = (i + 0.5) / 10; xx = lerp(x0, x1, u); yy = y0 + sag * 4 * u * (1 - u) + 10
            col = '#FFE6C0' if i % 3 else '#C9AE90'
            cm.arc(xx, yy, 7, 0, 7); cm.set_source_rgb(*_rgb(col)); cm.fill()
            g = cairo.RadialGradient(xx, yy, 0, xx, yy, 30); g.add_color_stop_rgba(0, 1, 0.88, 0.68, 0.45); g.add_color_stop_rgba(1, 1, 0.88, 0.68, 0)
            cg.set_source(g); cg.arc(xx, yy, 30, 0, 7); cg.fill()
        cm.move_to(x0, y0)
        for i in range(41):
            u = i / 40; cm.line_to(lerp(x0, x1, u), y0 + sag * 4 * u * (1 - u))
        cm.set_source_rgb(*_rgb('#24222A')); cm.set_line_width(2); cm.stroke()
    else:
        # far string lights: tiny bulbs (r 4, no halo) between two poles
        for px in (70, 1010):
            cm.rectangle(px - 3, 620, 6, ry - 620); cm.set_source_rgb(*_rgb('#1A1A20')); cm.fill()
        x0, x1, y0, sag = 70, 1010, 640, 46
        cm.move_to(x0, y0)
        for i in range(41):
            u = i / 40; cm.line_to(lerp(x0, x1, u), y0 + sag * 4 * u * (1 - u))
        cm.set_source_rgb(*_rgb('#1C1B20')); cm.set_line_width(2); cm.stroke()
        for i in range(14):
            u = (i + 0.5) / 14; xx = lerp(x0, x1, u); yy = y0 + sag * 4 * u * (1 - u) + 7
            cm.arc(xx, yy, 4.5, 0, 7); cm.set_source_rgb(*_rgb('#E7CFA4' if i % 5 != 3 else '#3A352E')); cm.fill()
            if i % 5 != 3:
                g = cairo.RadialGradient(xx, yy, 0, xx, yy, 16); g.add_color_stop_rgba(0, 1, 0.88, 0.68, 0.35); g.add_color_stop_rgba(1, 1, 0.88, 0.68, 0)
                cg.set_source(g); cg.arc(xx, yy, 16, 0, 7); cg.fill()
        adds.append(_glow(1080, 1080, 240, 0.20, '#FFD9A0', 30))                     # warm off-screen glow
    adds.append(_soft(_arr(sg), 3))
    adds.append(wall_wash(540, 1250, 520, 0.05))                                        # soft key on the action plane
    return _fin(wall=wall, far=far, far_sigma=2.0, mid=_arr(sm), mid_sigma=1.5, sharp=sharp, adds=adds,
                pools=[dict(cx=540, w=720, k=0.35)])


# ======================================================================= R6 corridor
def corridor_bg(stripe=AMBER, dashes=False):
    """R6 two-light corridor: two wall spots (x 150 / 930) leaning inward, a dark door in the middle,
    ONE saturated accent stripe along the wall at FLOOR-130 (amber), optional platform dashes."""
    wall = _wall(dado_y=None)
    sm, cm = _layer()
    # wall panels behind
    for px in (300, 780):
        cm.rectangle(px, 640, 2, FLOOR - 660); cm.set_source_rgb(*_rgb('#0F1014')); cm.fill()
    cm.rectangle(0, 640, W, 3); cm.set_source_rgb(*_rgb('#101115')); cm.fill()
    # the stripe (drawn before the door so the door interrupts it)
    sy = FLOOR - 130
    cm.rectangle(0, sy, W, 9); cm.set_source_rgb(*[c * 0.82 for c in _rgb(stripe)]); cm.fill()
    cm.rectangle(0, sy, W, 2); cm.set_source_rgb(*_rgb(stripe)); cm.fill()
    door(cm, 455, FLOOR - 430, 170, 430)
    # two wall-mounted spot fixtures
    for x, d in ((120, 1), (960, -1)):
        cm.rectangle(x - 3, 560, 6, 40); cm.set_source_rgb(*_rgb('#24252B')); cm.fill()
        cm.move_to(x - 30, 600); cm.line_to(x + 30, 600); cm.line_to(x + 40, 618); cm.line_to(x - 40, 618); cm.close_path()
        cm.set_source(_vgrad(cm, 600, 618, ((0, '#3F3A37'), (1, '#645749')))); cm.fill()
        cm.save(); cm.translate(x, 619); cm.scale(1, 0.16); cm.arc(0, 0, 38, 0, 7); cm.restore()
        cm.set_source_rgb(*_rgb('#FFEFD4')); cm.fill()
    sh_s, sh_c = _layer()
    if dashes:
        for xx in range(0, W, 76):
            sh_c.rectangle(xx, FLOOR + 15, 38, 5); sh_c.set_source_rgb(*_rgb('#2A2B30')); sh_c.fill()
    adds = []
    for x, d in ((120, 1), (960, -1)):
        adds += [cone2(x, 610, 40, 250, 0.19, lean=d * 140, sigma=20, hot=0.26), pendant_glow(x, 610)]
    s2, c2 = _layer()                                   # stripe glow (tiny)
    c2.rectangle(0, sy - 2, W, 13); c2.set_source_rgba(*_rgb(stripe), 0.35); c2.fill()
    adds.append(_soft(_arr(s2), 8))
    return _fin(wall=wall, mid=_arr(sm), mid_sigma=1.2, sharp=_arr(sh_s), adds=adds,
                pools=[dict(cx=260, w=520, k=0.7), dict(cx=820, w=520, k=0.7)])


# ======================================================================= R2 restaurant
def restaurant_bg(x=540):
    """R2 single-table dinner set: night window centred behind, ONE pendant over the table at x, two dark chair
    backs (x-250 / x+250). Draw dinner_table(ctx, x) in the WORLD layer in front of the seated characters."""
    wall = _wall(dado_y=900)
    sm, cm = _layer()
    night_window(cm, 290, 440, 500, 420, seed=4, moon=(660, 545))
    for cxx, d in ((x - 250, 1), (x + 250, -1)):
        _chair_back_set(cm, cxx, FLOOR, 1.0, d)
    pendant(cm, x, 850)
    adds = [cone_layer(x, 850, 48, 330, 0.26), pendant_glow(x, 850)]
    return _fin(wall=wall, mid=_arr(sm), adds=adds, pools=[dict(cx=x, w=720)])

def _chair_back_set(ctx, x, floor_y, s, d):
    """background chair (MID layer): back posts + top rail + seat, #26221D, behind the sitter (d = sitter facing)."""
    seat = floor_y - 103 * s; bx = x - d * 44 * s
    col = '#1F1C19'
    ctx.set_source_rgb(*_rgb(col))
    ctx.rectangle(bx - 7.5 * s, seat - 190 * s, 15 * s, 190 * s + 103 * s); ctx.fill()       # back post to floor
    ctx.rectangle(x + d * 40 * s - 6 * s, seat, 12 * s, 103 * s); ctx.fill()                 # front leg
    vol(ctx, (min(bx, x + d * 46 * s) - 4 * s, seat - 6 * s, abs(x + d * 46 * s - bx) + 8 * s, 12 * s), '#26221D', top_k=0.05)
    vol(ctx, (bx - 7.5 * s if d > 0 else bx - 16 * s, seat - 190 * s, 24 * s, 12 * s), '#2B2621', top_k=0.05, r=4 * s)


# ======================================================================= world-layer props (character style)
def _stroke_fill(ctx, fill, lw, out=PROP_OUT):
    ctx.set_source_rgb(*_rgb(fill)); ctx.fill_preserve()
    ctx.set_source_rgb(*_rgb(out)); ctx.set_line_width(lw); ctx.stroke()

def chair_back(ctx, x, floor_y=FLOOR, s=1.0, d=1):
    """dark chair (world layer, reflects): seat at floor-103s, back on the side opposite to facing d. Returns seat y."""
    seat = floor_y - 103 * s; bx = x - d * 44 * s
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(*_rgb('#24201C')); ctx.set_line_width(14 * s)
    ctx.move_to(bx, seat - 185 * s); ctx.line_to(bx - d * 6 * s, floor_y - 5 * s); ctx.stroke()          # back post + rear leg
    ctx.move_to(x + d * 40 * s, seat); ctx.line_to(x + d * 44 * s, floor_y - 5 * s); ctx.stroke()       # front leg
    ctx.set_line_width(10 * s); ctx.move_to(bx, seat - 120 * s); ctx.line_to(bx, seat - 60 * s); ctx.stroke()
    x0 = min(bx, x + d * 48 * s) - 6 * s; w = abs(x + d * 48 * s - bx) + 12 * s
    vol(ctx, (x0, seat - 7 * s, w, 13 * s), '#2E2924', top_k=0.06, r=5 * s)                           # seat
    rrect(ctx, bx - 12 * s, seat - 196 * s, 24 * s, 16 * s, 6 * s); ctx.set_source_rgb(*_rgb('#332D27')); ctx.fill()
    return seat

def table_round(ctx, x, floor_y=FLOOR, s=1.0, w=300, apron=14):
    """café pedestal table (R2 numbers): lit top #665542 with a lighter front rim, darker skirt, dark pedestal + foot.
    Top surface at floor-193s; width w*s; apron = depth of the dark front skirt (px*s). Returns the top-surface y (put props there)."""
    ty = floor_y - 193 * s; hw = w * s / 2
    rrect(ctx, x - 75 * s, floor_y - 11 * s, 150 * s, 11 * s, 5 * s); ctx.set_source_rgb(*_rgb('#1E1A16')); ctx.fill()  # foot
    ctx.rectangle(x - 15 * s, ty + 18 * s, 30 * s, floor_y - ty - 26 * s)
    ctx.set_source(_vgrad(ctx, ty, floor_y, ((0, '#2E2822'), (1, '#1C1915')))); ctx.fill()                     # pedestal
    rrect(ctx, x - hw + 8 * s, ty + 8 * s, 2 * hw - 16 * s, apron * s, 5 * s)                                  # apron / skirt
    ctx.set_source(_vgrad(ctx, ty, ty + apron * s, ((0, '#4B4036'), (1, '#2F2924')))); ctx.fill()
    ctx.save(); ctx.translate(x, ty + 1 * s); ctx.scale(1, 0.05); ctx.arc(0, 0, hw, 0, 7); ctx.restore()        # top surface (thin ellipse)
    ctx.set_source_rgb(*_rgb('#5E4F3E')); ctx.fill()
    rrect(ctx, x - hw, ty, 2 * hw, 13 * s, 6 * s)
    ctx.set_source(_vgrad(ctx, ty, ty + 13 * s, ((0, '#75644F'), (0.25, '#6A5946'), (1, '#55473A')))); ctx.fill()
    rrect(ctx, x - hw + 4 * s, ty, 2 * hw - 8 * s, 2.5 * s, 1.2 * s); ctx.set_source_rgb(*_rgb('#85725A')); ctx.fill()
    return ty

def wine_glass(ctx, x, y, s=1.0, drink=AMBER, fill=0.55):
    """wine glass standing on y (71s tall), white glass line + dark outer edge, drink in the lower bowl."""
    bw, bh, st = 15 * s, 30 * s, 32 * s; by = y - st - bh       # bowl top y
    def bowl():
        ctx.move_to(x - bw, by); ctx.line_to(x + bw, by)
        ctx.curve_to(x + bw, by + bh * 0.75, x + bw * 0.6, by + bh, x, by + bh)
        ctx.curve_to(x - bw * 0.6, by + bh, x - bw, by + bh * 0.75, x - bw, by); ctx.close_path()
    # drink
    ctx.save(); bowl(); ctx.clip()
    ctx.rectangle(x - bw - 2, by + bh * (1 - fill), 2 * bw + 4, bh * fill + 2)
    g = _vgrad(ctx, by + bh * (1 - fill), by + bh, ((0, AMBER), (1, '#E08A1E'))) if drink == AMBER else None
    if g: ctx.set_source(g)
    else: ctx.set_source_rgb(*_rgb(drink))
    ctx.fill()
    ctx.rectangle(x - bw - 2, by + bh * (1 - fill), 2 * bw + 4, 2 * s); ctx.set_source_rgba(1, 0.93, 0.78, 0.9); ctx.fill()
    ctx.restore()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, col in ((PROP_LW * s + 3.4 * s, PROP_OUT), (3.4 * s, '#E4E4E8')):
        bowl(); ctx.move_to(x, by + bh); ctx.line_to(x, y - 2 * s)
        ctx.move_to(x - 13 * s, y - 1 * s); ctx.line_to(x + 13 * s, y - 1 * s)
        ctx.set_source_rgb(*_rgb(col)); ctx.set_line_width(lw); ctx.stroke()

def candle(ctx, glow_ctx, x, y, s=1.0):
    """candle standing on y: 23x75 white body, flame 11x19; glow drawn into glow_ctx (may be None)."""
    rrect(ctx, x - 11.5 * s, y - 75 * s, 23 * s, 75 * s, 3 * s); _stroke_fill(ctx, '#F1F3F6', PROP_LW * s)
    ctx.move_to(x, y - 75 * s); ctx.line_to(x, y - 81 * s); ctx.set_source_rgb(*_rgb(PROP_OUT)); ctx.set_line_width(2 * s); ctx.stroke()
    fy = y - 92 * s
    ctx.move_to(x, fy - 10 * s); ctx.curve_to(x + 7 * s, fy - 2 * s, x + 6 * s, fy + 8 * s, x, fy + 9 * s)
    ctx.curve_to(x - 6 * s, fy + 8 * s, x - 7 * s, fy - 2 * s, x, fy - 10 * s); ctx.close_path()
    ctx.set_source_rgb(*_rgb('#FFF3D5')); ctx.fill()
    ctx.arc(x, fy + 3 * s, 3 * s, 0, 7); ctx.set_source_rgb(*_rgb(AMBER)); ctx.fill()
    tgt = glow_ctx if glow_ctx is not None else ctx
    g = cairo.RadialGradient(x, fy, 0, x, fy, 46 * s); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.45); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    tgt.set_source(g); tgt.arc(x, fy, 46 * s, 0, 7); tgt.fill()

def plate(ctx, x, y, s=1.0, food='pasta'):
    """plate on surface y (94x15 ellipse) with food."""
    ctx.save(); ctx.translate(x, y - 6 * s); ctx.scale(1, 0.17); ctx.arc(0, 0, 47 * s, 0, 7); ctx.restore()
    _stroke_fill(ctx, '#DEDCDD', PROP_LW * s)
    if food == 'pasta':
        ctx.move_to(x - 30 * s, y - 9 * s); ctx.curve_to(x - 22 * s, y - 28 * s, x + 22 * s, y - 28 * s, x + 30 * s, y - 9 * s); ctx.close_path()
        _stroke_fill(ctx, '#EFD18B', 2 * s)
        ctx.arc(x + 4 * s, y - 26 * s, 7 * s, 0, 7); _stroke_fill(ctx, '#FF6568', 2 * s)
    elif food == 'steak':
        rrect(ctx, x - 28 * s, y - 22 * s, 46 * s, 15 * s, 7 * s); _stroke_fill(ctx, '#AA7253', 2 * s)
        for dx in (24, 33):
            ctx.arc(x + dx * s, y - 13 * s, 5 * s, 0, 7); _stroke_fill(ctx, '#95B582', 1.5 * s)

def bottle(ctx, x, y, s=1.0):
    """light-grey wine bottle standing on y (26x112) with a label."""
    ctx.move_to(x - 13 * s, y); ctx.line_to(x - 13 * s, y - 62 * s); ctx.curve_to(x - 13 * s, y - 76 * s, x - 5 * s, y - 80 * s, x - 5 * s, y - 88 * s)
    ctx.line_to(x - 5 * s, y - 112 * s); ctx.line_to(x + 5 * s, y - 112 * s); ctx.line_to(x + 5 * s, y - 88 * s)
    ctx.curve_to(x + 5 * s, y - 80 * s, x + 13 * s, y - 76 * s, x + 13 * s, y - 62 * s); ctx.line_to(x + 13 * s, y); ctx.close_path()
    _stroke_fill(ctx, '#2A2B31', PROP_LW * s)
    rrect(ctx, x - 10 * s, y - 50 * s, 20 * s, 26 * s, 2 * s); ctx.set_source_rgb(*_rgb('#E1E1E1')); ctx.fill()
    ctx.rectangle(x - 6 * s, y - 112 * s, 12 * s, 9 * s); ctx.set_source_rgb(*_rgb(AMBER)); ctx.fill()

def dinner_table(ctx, cx=540, floor_y=FLOOR, s=1.0, glow_ctx=None, drink=AMBER, bottle_on=True):
    """R2 dinner table for two with character-style props: plates (pasta / steak), two wine glasses with AMBER drink,
    a candle in the middle (+glow into glow_ctx or ctx), a bottle. Draw AFTER the seated characters. Returns top y."""
    ty = table_round(ctx, cx, floor_y, s, w=478, apron=36)
    plate(ctx, cx - 150 * s, ty, s, 'pasta'); plate(ctx, cx + 150 * s, ty, s, 'steak')
    if bottle_on: bottle(ctx, cx + 38 * s, ty, s)
    wine_glass(ctx, cx - 62 * s, ty, s, drink); wine_glass(ctx, cx + 80 * s, ty, s, drink)
    candle(ctx, glow_ctx, cx - 10 * s, ty, s)
    return ty

def cup2(ctx, x, y, s=1.0, d=1, steam_t=None):
    """white mug STANDING on surface y (bottom centre at x, y), ~44x46*s, dark outline, amber coffee at the rim,
    handle on side d. steam_t: optional time for engine.steam()."""
    lw = PROP_LW * s
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.arc(x + d * 22 * s, y - 25 * s, 10 * s, 0, 7)                                  # handle
    ctx.set_source_rgb(*_rgb(PROP_OUT)); ctx.set_line_width(7 * s + 2 * lw); ctx.stroke()
    ctx.arc(x + d * 22 * s, y - 25 * s, 10 * s, 0, 7); ctx.set_source_rgb(*_rgb(PROP_FILL)); ctx.set_line_width(7 * s); ctx.stroke()
    ctx.move_to(x - 21 * s, y - 44 * s); ctx.line_to(x + 21 * s, y - 44 * s); ctx.line_to(x + 18 * s, y - 6 * s)
    ctx.curve_to(x + 17 * s, y, x - 17 * s, y, x - 18 * s, y - 6 * s); ctx.close_path()
    _stroke_fill(ctx, PROP_FILL, lw)
    ctx.save(); ctx.translate(x, y - 44 * s); ctx.scale(1, 0.26); ctx.arc(0, 0, 21 * s, 0, 7); ctx.restore()
    _stroke_fill(ctx, PROP_FILL, lw)
    ctx.save(); ctx.translate(x, y - 43 * s); ctx.scale(1, 0.22); ctx.arc(0, 0, 16 * s, 0, 7); ctx.restore()
    ctx.set_source_rgb(*_rgb('#C47A2A')); ctx.fill()
    ctx.save(); ctx.translate(x - 3 * s, y - 44 * s); ctx.scale(1, 0.18); ctx.arc(0, 0, 9 * s, 0, 7); ctx.restore()
    ctx.set_source_rgb(*_rgb(AMBER)); ctx.fill()
    if steam_t is not None: steam(ctx, x, y - 52 * s, steam_t, s)

def phone2(ctx, x, y, s=1.0, glow=True, d=1, screen='#9CC3FF'):
    """white outlined phone centred at (x, y), 28x48*s, blue-ish screen; glow = soft radial (sigma ~8, a 0.5)."""
    if glow:
        g = cairo.RadialGradient(x, y, 0, x, y, 70 * s)
        g.add_color_stop_rgba(0, 0.61, 0.76, 1.0, 0.42); g.add_color_stop_rgba(0.4, 0.61, 0.76, 1.0, 0.14); g.add_color_stop_rgba(1, 0.61, 0.76, 1.0, 0)
        ctx.set_source(g); ctx.arc(x, y, 70 * s, 0, 7); ctx.fill()
    rrect(ctx, x - 14 * s, y - 24 * s, 28 * s, 48 * s, 6 * s); _stroke_fill(ctx, PROP_FILL, PROP_LW * s)
    rrect(ctx, x - 10 * s, y - 19 * s, 20 * s, 36 * s, 3 * s)
    g = _vgrad(ctx, y - 19 * s, y + 17 * s, ((0, '#B8D4FF'), (1, '#6F9BEA'))); ctx.set_source(g); ctx.fill()
    ctx.move_to(x - 6 * s, y - 13 * s); ctx.line_to(x + 2 * s, y - 13 * s)
    ctx.set_source_rgba(1, 1, 1, 0.7); ctx.set_line_width(2 * s); ctx.stroke()

def plant2(ctx, x, floor_y=FLOOR, s=1.0):
    """character-style plant (v3 74 s): white/grey spiky leaves with dark outline on a dark tapered pot. Returns top y."""
    lw = PROP_LW * s; pt = floor_y - 56 * s
    leaves = [(-70, 92, 0.30), (-48, 112, 0.36), (-24, 126, 0.40), (0, 132, 0.42), (24, 126, 0.40), (48, 112, 0.36), (70, 92, 0.30),
              (-35, 100, 0.34), (35, 100, 0.34)]
    for ang, ln, wd in sorted(leaves, key=lambda q: -q[1]):
        a = math.radians(ang); tx, ty = x + math.sin(a) * ln * s, pt - math.cos(a) * ln * s
        nx, ny = math.cos(a), math.sin(a); bw = 12 * s * wd / 0.36
        ctx.move_to(x - nx * bw, pt + 2 * s - ny * bw)
        ctx.curve_to(x - nx * bw + (tx - x) * 0.5, pt - ny * bw + (ty - pt) * 0.5, tx, ty, tx, ty)
        ctx.curve_to(tx, ty, x + nx * bw + (tx - x) * 0.5, pt + ny * bw + (ty - pt) * 0.5, x + nx * bw, pt + 2 * s + ny * bw)
        ctx.close_path()
        _stroke_fill(ctx, '#D0D0D5' if abs(ang) > 30 else '#E4E4E8', lw)
    ctx.move_to(x - 30 * s, pt); ctx.line_to(x + 30 * s, pt); ctx.line_to(x + 23 * s, floor_y); ctx.line_to(x - 23 * s, floor_y); ctx.close_path()
    ctx.set_source(_vgrad(ctx, pt, floor_y, ((0, '#2A2C31'), (1, '#1A1B1F')))); ctx.fill_preserve()
    ctx.set_source_rgb(*_rgb(PROP_OUT)); ctx.set_line_width(lw); ctx.stroke()
    rrect(ctx, x - 33 * s, pt - 4 * s, 66 * s, 10 * s, 3 * s); ctx.set_source_rgb(*_rgb('#2E3036')); ctx.fill_preserve()
    ctx.set_source_rgb(*_rgb(PROP_OUT)); ctx.stroke()
    return pt - 132 * s


ALL_SETS = dict(bedroom=bedroom_bg, street=street_bg, rooftop=rooftop_bg, corridor=corridor_bg,
                spotlight=spotlight_bg, closeup=closeup_bg, restaurant=restaurant_bg)
