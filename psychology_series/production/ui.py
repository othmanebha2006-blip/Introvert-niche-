"""Screen-space UI kit: glass cards, bubbles, pills, captions, title card, gauges, rings.

Restyled to the reference (@unknown_myths0) kit, see scratchpad/analysis/09_ui_graphics.md + 10_captions_titles.md:
  * neutral charcoal "dark glass" (#1A1B20 -> #121317 @0.92, 2 px border #3B3C40 -> #26272B, blurred black shadow)
  * Inter for UI text, JetBrains Mono for data/timestamps, Montserrat ExtraBold for captions
  * ONE accent (AMBER #FFB547) used as: solid glowing fill (dark text #1A1206 on it) / 3 px outline over a dark
    amber-tinted fill (#2A2216) / accent text (#F2B04A) for the one key word
  * everything appears with an under-damped spring (see `spring`), exits shrink to 0 in ~4 frames (no fade).

Episodes do `from engine import *` then `from ui import *`: the `glass`, `pop`, `spring` defined here replace
the engine versions for episode code.  Coordinates are 1080x1920 canvas px.  Colours are '#RRGGBB' strings.
"""
import math, functools, contextlib, hashlib
import numpy as np, cairo, cv2
from PIL import Image, ImageDraw, ImageFont
from engine import *

# ================================================================ palette (kit tokens)
GLASS_TOP = '#1A1B20'; GLASS_BOT = '#121317'; BORDER_TOP = '#3B3C40'; BORDER_BOT = '#26272B'
TXT = '#F2F2F5'; TXT2 = '#C9CACF'; GREY = '#9A9AA0'; GREY2 = '#8A8B90'; GREY3 = '#6E6F75'; KICK = '#7C7C82'
ROW = '#202127'; ROW_B = '#2C2D33'; DIM = '#3A3A3E'; BTN = '#2A2B30'
BUB = '#F6F7FB'; BUB_TXT = '#141418'; ON_ACCENT = '#1A1206'
AMBER_TXT = '#F2B04A'                       # accent text inside cards (~95 % of AMBER)
AMBER_TINT = '#2A2216'; AMBER_TINT2 = '#1C160C'; AMBER_TINT3 = '#3A2C12'
AMBER_HI = '#FFE3AE'; AMBER_TOP = '#FFC060'; AMBER_BOT = '#F5A63A'; AMBER_RIM = '#A8661A'
AMBER_INK = '#B5701C'                       # accent words inside WHITE bubbles (readable on #F6F7FB)

def _rgb(c):
    return hexc(c)[:3] if isinstance(c, str) else tuple(c[:3])
def _mix(a, b, k):
    a, b = _rgb(a), _rgb(b); return tuple(x + (y - x) * k for x, y in zip(a, b))
def _hex(rgb):
    return '#%02X%02X%02X' % tuple(int(round(clamp(v) * 255)) for v in rgb)
def _lum(c):
    r, g, b = _rgb(c); return 0.2126 * r + 0.7152 * g + 0.0722 * b
def _src(ctx, c, a=1.0):
    r, g, b = _rgb(c); ctx.set_source_rgba(r, g, b, a)
def _accent_set(color):
    """(top, bottom, hilite, rim, tint, tint2, text_on) for a solid / outlined accent of any colour."""
    if isinstance(color, str) and color.upper() == AMBER.upper():
        return AMBER_TOP, AMBER_BOT, AMBER_HI, AMBER_RIM, AMBER_TINT, AMBER_TINT2, ON_ACCENT
    top = _hex(_mix(color, '#FFFFFF', 0.10)); bot = _hex(_mix(color, '#000000', 0.06))
    hi = _hex(_mix(color, '#FFFFFF', 0.55)); rim = _hex(_mix(color, '#000000', 0.38))
    tint = _hex(_mix('#111111', color, 0.13)); tint2 = _hex(_mix('#0B0B0B', color, 0.08))
    return top, bot, hi, rim, tint, tint2, (ON_ACCENT if _lum(color) > 0.55 else '#FFFFFF')

# ================================================================ motion
FPS_REF = 30.0
# kind -> (zeta, damped angular frequency w_d rad/s).  Fitted frame-by-frame on the reference (09 §5.1, 10 §1-2).
SPRINGS = {'small': (0.40, 21.0),     # bubbles, chat, tags, notifications, icons, buttons: +25 % @0.15 s, -8 % @0.30 s
           'card': (0.50, 17.0),      # cards, gauge, lists, phone: +16 % @0.18 s
           'banner': (0.65, 15.7),    # wide banners (> 0.7 W): +6.5 %, -4 %
           'caption': (0.30, 37.2),   # caption words (w 39, z .30): +35 % @0.1 s, -13 % @0.17 s
           'title': (0.52, 14.52)}    # title card group (w 17, z .52): +14 % @0.2 s
EXIT_DUR = 0.12                       # exits: scale 1 -> 0 in ~3.6 frames @30, ease-in, no fade

def spring_curve(u, kind='small'):
    """Spring value at u seconds after start (0 for u<0).  kind: key of SPRINGS or (zeta, w_d)."""
    if u <= 0: return 0.0
    z, wd = SPRINGS[kind] if isinstance(kind, str) else kind
    w = wd / math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * u) * (math.cos(wd * u) + z * w / wd * math.sin(wd * u))

def spring(t, t0, kind='small', omega=None, t_out=None):
    """Pop-in scale: 0 before t0, then an under-damped spring to 1 (kind 'small'|'card'|'banner'|'caption'|'title').
    t_out: optional exit time -> scale shrinks 1 -> 0 over EXIT_DUR (ease-in), 0 afterwards.
    Engine-compatible form also accepted: spring(t, t0, zeta, omega) with omega = natural frequency."""
    if isinstance(kind, (int, float)):
        z = float(kind); om = 17.0 if omega is None else omega
        k = (z, om * math.sqrt(max(1e-6, 1 - z * z)))
    else:
        k = kind
    s = spring_curve(t - t0, k)
    if t_out is not None and t > t_out:
        u = (t - t_out) / EXIT_DUR
        if u >= 1: return 0.0
        s *= 1 - u ** 2.2
    return s

def pop(t, t0, dur=None, kind=None):
    """Back-compat replacement for engine.pop(): the 'small' spring (dur >= 0.33 -> 'card' spring)."""
    if kind is None: kind = 'card' if (dur is not None and dur >= 0.33) else 'small'
    return spring(t, t0, kind)

def pop_alpha(t, t0):
    """Opacity companion of the pop: 0 -> 1 in 2 frames @30 (the pop is carried by scale, not fade)."""
    return clamp((t - t0) / 0.066)

def shrink_out(t, t_out, dur=EXIT_DUR):
    """1 until t_out, then ease-in to 0 over dur (multiply a scale by it)."""
    if t_out is None or t <= t_out: return 1.0
    u = (t - t_out) / dur
    return 0.0 if u >= 1 else 1 - u ** 2.2

# ================================================================ helpers
@contextlib.contextmanager
def _grp(ctx, alpha=1.0):
    """Draw the block as one layer at `alpha` (no group cost when opaque)."""
    ctx.save()
    if alpha >= 0.999:
        yield; ctx.restore(); return
    ctx.push_group(); yield
    ctx.pop_group_to_source(); ctx.paint_with_alpha(max(0.0, alpha)); ctx.restore()

@contextlib.contextmanager
def clip_circle(ctx, x, y, r):
    """`with clip_circle(ctx, x, y, r): ...` -> everything drawn inside is clipped to the circle (avatar faces)."""
    ctx.save(); ctx.new_path(); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.clip(); ctx.new_path()
    try: yield
    finally: ctx.restore()

@functools.lru_cache(maxsize=512)
def _rr_mask(w, h, r, sigma):
    """blurred white rounded-rect mask (ARGB32 surface, pad)."""
    pad = int(3 * sigma) + 2
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w + 2 * pad, h + 2 * pad); c = cairo.Context(s)
    rrect(c, pad, pad, w, h, r); c.set_source_rgba(1, 1, 1, 1); c.fill(); s.flush()
    if sigma > 0:
        a = surf_np(s); b = cv2.GaussianBlur(a, (0, 0), sigma); a[:] = b; s.mark_dirty()
    return s, pad

def soft_rect(ctx, x, y, w, h, r, sigma=12, color='#000000', alpha=0.5, dx=0, dy=0, spread=0):
    """Gaussian-blurred rounded rect (drop shadows, glows, halos). spread grows the shape before blurring."""
    if alpha <= 0: return
    ww, hh = max(1, int(round(w + 2 * spread))), max(1, int(round(h + 2 * spread)))
    s, pad = _rr_mask(ww, hh, int(round(min(r + spread, ww / 2, hh / 2))), int(round(sigma)))
    _src(ctx, color, alpha); ctx.mask_surface(s, x - spread - pad + dx, y - spread - pad + dy)

def soft_circle(ctx, x, y, r, sigma=10, color=AMBER, alpha=0.4):
    """Blurred disc (glow behind dots, hubs, buttons)."""
    soft_rect(ctx, x - r, y - r, 2 * r, 2 * r, r, sigma, color, alpha)

def _vgrad(y0, y1, c0, c1, a0=1.0, a1=None):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *_rgb(c0), a0); g.add_color_stop_rgba(1, *_rgb(c1), a0 if a1 is None else a1)
    return g

# ================================================================ text (own renderer: tight metrics, shadow, glow, falloff)
_FONTS = {}
def _font(font, px, weight):
    key = (font, px, weight)
    f = _FONTS.get(key)
    if f is None:
        fp = font_path(font); f = ImageFont.truetype(fp, px)
        if '[wght]' in fp:
            try:
                if isinstance(weight, (int, float)): f.set_variation_by_axes([float(weight)])
                elif weight: f.set_variation_by_name(weight)
            except Exception: pass
        _FONTS[key] = f
    return f

def _default_weight(font, weight):
    if weight is not None: return weight
    return 830 if font == 'Montserrat' else 'Bold'

@functools.lru_cache(maxsize=8192)
def text_width(txt, size, font='Inter-Bold', track=0.0, weight=None):
    """Advance width (px) of txt.  track is in em (0.2 = +0.2 em between letters)."""
    f = _font(font, max(1, int(round(size))), _default_weight(font, weight))
    if not track: return f.getlength(txt) * size / max(1, int(round(size)))
    return (sum(f.getlength(ch) for ch in txt) + track * size * (len(txt) - 1)) * size / max(1, int(round(size)))

@functools.lru_cache(maxsize=4096)
def _text_layer(txt, size, color, font, weight, track, shadow, glow, falloff, ss):
    S = max(1, int(round(size * ss))); f = _font(font, S, weight)
    trk = track * S
    if trk: adv_list = [f.getlength(ch) for ch in txt]; adv = sum(adv_list) + trk * (len(txt) - 1)
    else: adv = f.getlength(txt)
    asc, desc = f.getmetrics()
    cap = -f.getbbox('H', anchor='ls')[1]; xh = -f.getbbox('x', anchor='ls')[1]
    blur_m = 0
    if shadow: blur_m = max(blur_m, 3 * shadow[3] * ss + abs(shadow[2]) * ss)
    if glow: blur_m = max(blur_m, 3 * glow[1] * ss)
    pad = int(S * 0.3 + blur_m + 4)
    Wd, Ht = int(adv + 2 * pad), int(asc + desc + 2 * pad)
    bx, by = pad, pad + asc
    m = Image.new('L', (Wd, Ht), 0); d = ImageDraw.Draw(m)
    if trk:
        xx = bx
        for ch, a in zip(txt, adv_list): d.text((xx, by), ch, font=f, fill=255, anchor='ls'); xx += a + trk
    else:
        d.text((bx, by), txt, font=f, fill=255, anchor='ls')
    m = np.asarray(m, np.float32) / 255.0
    col = np.array(_rgb(color), np.float32)[::-1]                    # BGR
    rgb = np.broadcast_to(col, (Ht, Wd, 3)).copy()
    if falloff:  # horizontal "spotlight": mult = clamp(1 - .28 ((x-c)/337)^2, .68, 1), c = text centre
        xs = (np.arange(Wd, dtype=np.float32) - (bx + adv / 2)) / (337.0 * ss)
        rgb *= np.clip(1 - 0.28 * xs * xs, 0.68, 1.0)[None, :, None]
    pm = rgb * m[..., None]; al = m.copy()
    if glow:  # (colour, sigma px, alpha): blurred glyph mask in colour, under the text
        g = cv2.GaussianBlur(m, (0, 0), glow[1] * ss) * glow[2]
        gc = np.array(_rgb(glow[0]), np.float32)[::-1]
        pm = pm + gc * g[..., None] * (1 - al[..., None]); al = al + g * (1 - al)
    if shadow:  # (alpha, dx, dy, sigma): black, under everything
        sm = cv2.GaussianBlur(m, (0, 0), shadow[3] * ss)
        M = np.float32([[1, 0, shadow[1] * ss], [0, 1, shadow[2] * ss]])
        sm = cv2.warpAffine(sm, M, (Wd, Ht)) * shadow[0]
        al = al + sm * (1 - al)
    out = np.dstack([pm * 255, al[..., None] * 255]).clip(0, 255).astype(np.uint8)
    out = np.ascontiguousarray(out)
    surf = cairo.ImageSurface.create_for_data(out, cairo.FORMAT_ARGB32, Wd, Ht)
    return out, surf, bx, by, cap, xh, adv

CAPTION_SHADOW = (0.80, 1.0, 4.0, 3.5)        # black 0.8, dx +1, dy +4, sigma 3.5
UI_SHADOW = (0.55, 0.0, 2.0, 2.5)              # subtle shadow for text sitting on busy art

def utext(ctx, txt, x, y, size, color=TXT, font='Inter-Bold', weight=None, track=0.0, align='c', anchor='cap',
          alpha=1.0, scale=1.0, rot=0.0, shadow=None, glow=None, falloff=False, ss=1.0):
    """Draw text with exact metrics.  Returns the advance width at scale 1.
    font: 'Inter-Medium|SemiBold|Bold|ExtraBold|Black', 'JetBrainsMono-Medium|Bold|ExtraBold', 'Montserrat', 'Nunito'
          (variable fonts take weight = name or number, e.g. 830).  track in em.
    align 'l'|'c'|'r' (x = left / centre / right).  anchor: y is the 'cap' centre (caps text), the 'x' centre
    (x-height band, lowercase), or the 'base'line.  shadow=(alpha,dx,dy,sigma), glow=(colour,sigma,alpha),
    falloff=True: horizontal spotlight around the text centre.  ss: supersample (use >1 when scale overshoots)."""
    if not txt or alpha <= 0.003 or scale <= 0.005: return text_width(txt, size, font, track, weight) if txt else 0
    weight = _default_weight(font, weight)
    _, surf, bx, by, cap, xh, adv = _text_layer(txt, float(size), color, font, weight, float(track),
                                                shadow, glow, bool(falloff), float(ss))
    ax = {'l': 0, 'c': adv / 2, 'r': adv}[align]
    ay = {'cap': cap / 2, 'x': xh / 2, 'base': 0}[anchor]
    ctx.save(); ctx.translate(x, y)
    if rot: ctx.rotate(rot)
    ctx.scale(scale / ss, scale / ss)
    ctx.set_source_surface(surf, -(bx + ax), -(by - ay))
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint_with_alpha(min(1.0, alpha)); ctx.restore()
    return adv / ss

def fit_size(txt, size, maxw, font='Inter-Bold', track=0.0, weight=None):
    """Largest size <= `size` so the text fits in maxw px."""
    w = text_width(txt, size, font, track, weight)
    return size if w <= maxw else size * maxw / w

# ================================================================ glass
def glass(ctx, x, y, w, h, r=40, alpha=1.0, border=AMBER, border_a=0.0, fill_a=0.92, shadow=True):
    """Charcoal dark-glass panel (replaces engine.glass, same signature).  x,y = top-left.
    border_a > 0: accent outline (3 px `border` colour at that alpha) + accent-tinted fill + soft glow.
    Radius rule: 22 for small cards (notifications, date), 40 for big cards."""
    if alpha <= 0 or w <= 1 or h <= 1: return
    r = min(r, w / 2, h / 2)
    with _grp(ctx, alpha):
        if shadow: soft_rect(ctx, x, y, w, h, r, 12, '#000000', 0.55, dy=10, spread=4)
        if border_a > 0:
            soft_rect(ctx, x, y, w, h, r, 9, border, 0.28 * border_a, spread=2)
            _, _, _, _, t1, t2, _ = _accent_set(border)
            fill = _vgrad(y, y + h, _mix(GLASS_TOP, t1, border_a * 0.8), _mix(GLASS_BOT, t2, border_a * 0.8), fill_a)
        else:
            fill = _vgrad(y, y + h, GLASS_TOP, GLASS_BOT, fill_a)
        rrect(ctx, x, y, w, h, r); ctx.set_source(fill); ctx.fill()
        # inner top highlight line (1 px white 6 %)
        rrect(ctx, x + 1.5, y + 1.5, w - 3, h - 3, max(0, r - 1.5))
        g = cairo.LinearGradient(0, y, 0, y + min(h, 3 * r + 8))
        g.add_color_stop_rgba(0, 1, 1, 1, 0.07); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.set_source(g); ctx.set_line_width(1); ctx.stroke()
        rrect(ctx, x, y, w, h, r)
        if border_a > 0:
            _src(ctx, border, 0.85 * border_a); ctx.set_line_width(3)
        else:
            ctx.set_source(_vgrad(y, y + h, BORDER_TOP, BORDER_BOT)); ctx.set_line_width(2)
        ctx.stroke()

def card(ctx, x, y, w, h, alpha=1.0, scale=1.0, border_a=0.0):
    """Dark glass card, x,y = top-left, scaled about its centre (pass spring(t, t0, 'card') as scale)."""
    if alpha <= 0 or scale <= 0.005: return
    ctx.save(); scale_about(ctx, x + w / 2, y + h / 2, scale)
    glass(ctx, x, y, w, h, 22 if min(w, h) < 180 else 40, alpha, AMBER, border_a); ctx.restore()

def kicker_text(ctx, txt, x, y, size=24, color=GREY, alpha=1.0, align='c', track=0.20):
    """Grey wide-tracked small-caps card title ('SEND TO', 'HIS INTEREST?')."""
    return utext(ctx, txt.upper(), x, y, size, color, 'Inter-SemiBold', track=track, align=align, alpha=alpha)

# ================================================================ pills / banners / tags
def _accent_dot(ctx, x, y, r, color, a=1.0, glow=True):
    if glow: soft_circle(ctx, x, y, r * 1.6, r * 1.4, color, 0.55 * a)
    ctx.arc(x, y, r, 0, 2 * math.pi); _src(ctx, color, a); ctx.fill()

def accent_banner(ctx, x, y, txt, size=48, color=AMBER, alpha=1.0, scale=1.0, dot=True, maxw=1000):
    """SOLID accent banner centred at x,y (the 'COMPARTMENTALIZATION' pill): rounded rect r=.23h, gradient with 1 px
    hilite / dark rim, glowing halo, dark text (#1A1206 on amber) Montserrat Bold +0.10 em.  Use spring(...,'banner')."""
    if alpha <= 0 or scale <= 0.005: return
    top, bot, hi, rim, _, _, tc = _accent_set(color)
    size = fit_size(txt, size, maxw - size * (2.2 if dot else 1.3), 'Montserrat', 0.10, 'Bold')
    tw = text_width(txt, size, 'Montserrat', 0.10, 'Bold')
    w = tw + size * (2.2 if dot else 1.3); h = size * 1.71; r = 0.23 * h
    x0, y0 = x - w / 2, y - h / 2
    ctx.save(); scale_about(ctx, x, y, scale)
    with _grp(ctx, alpha):
        soft_rect(ctx, x0, y0, w, h, r, 26, '#000000', 0.45, spread=14)           # bg darkens around it
        soft_rect(ctx, x0, y0, w, h, r, 11, color, 0.50, spread=3)               # halo
        rrect(ctx, x0, y0, w, h, r); ctx.set_source(_vgrad(y0, y0 + h, top, bot)); ctx.fill()
        ctx.save(); rrect(ctx, x0, y0, w, h, r); ctx.clip()
        _src(ctx, hi, 0.95); ctx.rectangle(x0, y0, w, 1.6); ctx.fill()
        _src(ctx, rim, 1.0); ctx.rectangle(x0, y0 + h - 2, w, 2); ctx.fill()
        ctx.restore()
        tx = x + (size * 0.45 if dot else 0)
        if dot: _accent_dot(ctx, tx - tw / 2 - size * 0.55, y, size * 0.13, tc, 1, glow=False)
        utext(ctx, txt, tx, y, size, tc, 'Montserrat', 'Bold', 0.10)
    ctx.restore()

def accent_outline(ctx, x, y, txt, size=36, color=AMBER, alpha=1.0, scale=1.0, dot=True, rot=0.0, r=None,
                   font='Inter-Bold', maxw=1000, text_color='#FFFFFF'):
    """OUTLINED accent pill centred at x,y: dark accent-tinted fill, 3 px accent stroke + glow, white Inter Bold
    caps +0.10 em, glowing accent dot.  rot in radians.  Returns (w, h)."""
    _, _, _, _, t1, t2, _ = _accent_set(color)
    size = fit_size(txt, size, maxw - size * (2.0 if dot else 1.4), font, 0.10)
    tw = text_width(txt, size, font, 0.10)
    w = tw + size * (2.0 if dot else 1.4); h = size * 1.95; r = 0.28 * h if r is None else r
    if alpha <= 0 or scale <= 0.005: return w, h
    x0, y0 = -w / 2, -h / 2
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(max(scale, 1e-3), max(scale, 1e-3))
    with _grp(ctx, alpha):
        soft_rect(ctx, x0, y0, w, h, r, 10, '#000000', 0.5, dy=6, spread=2)
        soft_rect(ctx, x0, y0, w, h, r, 7, color, 0.32, spread=1)
        rrect(ctx, x0, y0, w, h, r); ctx.set_source(_vgrad(y0, y0 + h, t1, t2, 0.96)); ctx.fill_preserve()
        _src(ctx, color, 0.88); ctx.set_line_width(3); ctx.stroke()
        tx = size * 0.3 if dot else 0
        if dot: _accent_dot(ctx, tx - tw / 2 - size * 0.55, 0, size * 0.14, color)
        utext(ctx, txt, tx, 0, size, text_color, font, track=0.10)
    ctx.restore()
    return w, h

def pill(ctx, x, y, txt, size=34, color=AMBER, alpha=1.0, scale=1.0, dot=True, solid=False, kicker=None):
    """Label pill centred at x,y.  solid=True -> glowing solid accent banner (dark text), else outlined accent pill.
    kicker: optional grey tracked label above it.  (Sizes are bumped ~15 % to the reference scale.)"""
    if alpha <= 0 or scale <= 0.005: return
    size *= 1.15
    if solid:
        accent_banner(ctx, x, y, txt, size, color, alpha, scale, dot)
        h = size * 1.71
    else:
        _, h = accent_outline(ctx, x, y, txt, size, color, alpha, scale, dot)
    if kicker:
        ctx.save(); scale_about(ctx, x, y, scale)
        kicker_text(ctx, kicker, x, y - h * 0.5 - max(24, size * 0.55) * 1.15, max(24, size * 0.55), GREY, alpha)
        ctx.restore()

def accent_tag(ctx, x, y, text, t, t0, t1=None, rot=None, size=34, alpha=1.0, color=AMBER):
    """Tilted outline tag ('WE NEED TO TALK.') centred at x,y: dark tinted fill, 3 px accent stroke, r 11,
    white Inter Bold caps, white dot inside top-left.  rot in DEGREES (default: stable random -3..+3 from text).
    Pops with the small spring at t0, shrinks out at t1."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    if rot is None: rot = (int(hashlib.md5(text.encode()).hexdigest()[:4], 16) / 65535.0) * 6 - 3
    w, h = accent_outline(ctx, x, y, text.upper(), size, color, alpha * pop_alpha(t, t0), sc, dot=False,
                          rot=math.radians(rot), r=11)
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(rot)); ctx.scale(sc, sc)
    ctx.arc(-w / 2 + 17, -h / 2 + 16, 3.5, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.95 * alpha); ctx.fill()
    ctx.restore()

def white_tag(ctx, x, y, text, t, t0, t1=None, rot=None, size=36, alpha=1.0):
    """White label tag ('PLAN A', '$2,400'): #F2F2F5 rect r 8, dark Inter ExtraBold caps, rotated +-3 deg."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    if rot is None: rot = (int(hashlib.md5(text.encode()).hexdigest()[4:8], 16) / 65535.0) * 6 - 3
    tw = text_width(text.upper(), size, 'Inter-ExtraBold', 0.04); w, h = tw + size * 1.2, size * 1.8
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(rot)); ctx.scale(sc, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        soft_rect(ctx, -w / 2, -h / 2, w, h, 8, 10, '#000000', 0.55, dy=6)
        rrect(ctx, -w / 2, -h / 2, w, h, 8); _src(ctx, TXT); ctx.fill()
        utext(ctx, text.upper(), 0, 0, size, BUB_TXT, 'Inter-ExtraBold', track=0.04)
    ctx.restore()

def label_pill(ctx, x, y, text, t, t0, t1=None, alpha=1.0, mono=False, size=None, color=AMBER):
    """Time/location label ('THE DAY HE LEFT', '3 MONTHS AGO'), centred at x,y (reference: top-centre y~230).
    Dark glass full pill, glowing accent dot left, Inter SemiBold caps +0.2 em #C9CACF (mono=True: JetBrains Mono
    Bold +0.28 em #DBDAD8, the '3 MONTHS AGO' look).  Small spring in at t0, shrink out at t1."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    if mono: font, trk, col, size = 'JetBrainsMono-Bold', 0.22, '#DBDAD8', size or 36
    else: font, trk, col, size = 'Inter-SemiBold', 0.20, TXT2, size or 30
    txt = text.upper(); tw = text_width(txt, size, font, trk)
    h = size * 2.4; w = tw + size * 3.0
    ctx.save(); scale_about(ctx, x, y, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        glass(ctx, x - w / 2, y - h / 2, w, h, h / 2)
        _accent_dot(ctx, x - w / 2 + size * 1.05, y, size * 0.2, color)
        utext(ctx, txt, x + size * 0.45, y, size, col, font, track=trk)
    ctx.restore()

# ================================================================ bubbles
def _wrap(txt, size, font, maxw):
    lines, cur = [], ''
    for wd in txt.split(' '):
        cand = (cur + ' ' + wd) if cur else wd
        if cur and text_width(cand, size, font) > maxw: lines.append(cur); cur = wd
        else: cur = cand
    lines.append(cur); return lines

def bubble(ctx, x, y, txt, size=40, tail=None, kind='speech', alpha=1.0, scale=1.0, typed=1.0,
           hl=None, color=WHITE, maxw=760):
    """Speech / thought bubble centred at x,y.  tail = (tx,ty) the point it aims at (speaker's head).
    kind 'speech' (wedge tail at 70 % of the width toward the speaker, scales about the tail tip) or 'thought'
    (2 trailing circles).  typed = fraction of text shown (type on at ~90 chars/s).  hl = set of lowercase words in
    accent.  color: default white (#F6F7FB, dark Inter Bold text); a dark colour (e.g. '#1A1B20') gives the dark
    glass variant with white text.  Wraps to maxw."""
    if alpha <= 0 or scale <= 0.01: return
    dark = _lum(color) < 0.35
    fill = color if dark else (BUB if color in (WHITE, '#FFFFFF') else color)
    tcol = TXT if dark else BUB_TXT
    font = 'Inter-Bold'; padx = size * 0.8
    lines = _wrap(txt, size, font, maxw - 2 * padx)
    lw = [text_width(l, size, font) for l in lines]
    w = max(lw) + 2 * padx; lh = size * 1.22; h = size * 1.1 + lh * len(lines) + size * 0.0
    h = max(h, size * 2.3) if len(lines) == 1 else h + size * 0.5
    r = min(0.36 * size * 2.3, h / 2); x0, y0 = x - w / 2, y - h / 2
    # tail geometry
    tail_poly = None; circles = []; pivot = (x, y)
    if tail:
        tx, ty = tail; below = ty > y; ey = y0 + h if below else y0
        if kind == 'speech':
            side = 0 if abs(tx - x) < 0.06 * w else (1 if tx > x else -1)
            bxc = x + side * 0.2 * w
            ang = math.atan2(tx - bxc, abs(ty - ey) + 1e-3); ang = clamp(ang, -0.61, 0.61)
            L = size * 0.9; sgn = 1 if below else -1
            tip = (bxc + math.sin(ang) * L, ey + sgn * math.cos(ang) * L)
            hb = size * 0.45; inset = -sgn * 3
            tail_poly = [(bxc - hb, ey + inset), (bxc + hb, ey + inset), tip]
            pivot = tip
        else:
            dx, dy = tx - x, ty - ey; dl = math.hypot(dx, dy) + 1e-3; ux, uy = dx / dl, dy / dl
            r1, r2 = size * 0.37, size * 0.23
            d1 = size * 0.35 + r1; d2 = d1 + r1 + r2 + size * 0.5
            sx_ = x + ux * w * 0.15
            circles = [(sx_ + ux * d1, ey + uy * d1, r1), (sx_ + ux * d2, ey + uy * d2, r2)]
    ctx.save(); scale_about(ctx, pivot[0], pivot[1], scale)
    with _grp(ctx, alpha):
        soft_rect(ctx, x0, y0, w, h, r, 10, '#000000', 0.5, dy=4, spread=2)
        for cx, cy, rr in circles: soft_circle(ctx, cx, cy + 3, rr + 2, 6, '#000000', 0.45)
        def shapes():
            rrect(ctx, x0, y0, w, h, r)
            if tail_poly:
                ctx.move_to(*tail_poly[0]); ctx.line_to(*tail_poly[1]); ctx.line_to(*tail_poly[2]); ctx.close_path()
            for cx, cy, rr in circles: ctx.new_sub_path(); ctx.arc(cx, cy, rr, 0, 2 * math.pi)
        if dark:
            shapes(); ctx.set_source(_vgrad(y0, y0 + h, GLASS_TOP, GLASS_BOT, 0.95)); ctx.fill_preserve()
            ctx.set_source(_vgrad(y0, y0 + h, '#38393D', BORDER_BOT)); ctx.set_line_width(2); ctx.stroke()
        else:
            shapes(); _src(ctx, '#030406'); ctx.set_line_width(3); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
            shapes(); _src(ctx, fill); ctx.fill()
        n = int(round(len(txt) * clamp(typed))); shown_left = n
        ty0 = y - (len(lines) - 1) * lh / 2
        for li, (line, lwid) in enumerate(zip(lines, lw)):
            if shown_left <= 0: break
            seg = line[:shown_left]; shown_left -= len(line) + 1
            lx = x - lwid / 2; ly = ty0 + li * lh
            if hl:
                cur = lx
                for word in seg.split(' '):
                    key = word.strip('.,?!"\'').lower()
                    col = (AMBER_TXT if dark else AMBER_INK) if key in hl else tcol
                    if word: utext(ctx, word, cur, ly, size, col, font, align='l', anchor='x')
                    cur += text_width(word + ' ', size, font)
            else:
                utext(ctx, seg, lx, ly, size, tcol, font, align='l', anchor='x')
    ctx.restore()

def typing_dots(ctx, x, y, t, alpha=1.0, scale=1.0):
    """Typing indicator pill 131x56 centred at x,y: 3 dots in a brightness wave (period 0.32 s)."""
    if alpha <= 0 or scale <= 0.005: return
    w, h = 131, 56
    ctx.save(); scale_about(ctx, x, y, scale)
    with _grp(ctx, alpha):
        rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2); _src(ctx, BTN); ctx.fill()
        k = int(t / 0.107) % 3
        for i in range(3):
            ctx.arc(x + (i - 1) * 30, y, 5.5, 0, 2 * math.pi); _src(ctx, '#8A8B90' if i == k else '#E6E6EA'); ctx.fill()
    ctx.restore()

# ================================================================ avatars
AVATAR_TINTS = ['#2A2B30', '#3A3530', '#2E3A35', '#35303A', '#3A2F2C']
def avatar(ctx, x, y, d, tint='#2A2B30', alpha=1.0, glyph='#F2F2F5', ring=None, draw=None):
    """Circular avatar (diameter d) centred at x,y with a white bust glyph CLIPPED to the circle.
    draw: optional callable(ctx) to draw a custom face instead of the bust (it is clipped too).
    ring: accent colour for a 4 px highlight ring (None = no ring)."""
    if alpha <= 0 or d <= 1: return
    rr = d / 2
    with _grp(ctx, alpha):
        ctx.arc(x, y, rr, 0, 2 * math.pi); _src(ctx, tint); ctx.fill()
        with clip_circle(ctx, x, y, rr):
            if draw: draw(ctx)
            else:
                ctx.arc(x, y - 0.10 * d, 0.17 * d, 0, 2 * math.pi); _src(ctx, glyph, 0.92); ctx.fill()
                ctx.save(); ctx.translate(x, y + 0.43 * d); ctx.scale(0.36 * d, 0.30 * d)
                ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); _src(ctx, glyph, 0.92); ctx.fill()
        ctx.arc(x, y, rr - 0.75, 0, 2 * math.pi); _src(ctx, '#FFFFFF', 0.08); ctx.set_line_width(1.5); ctx.stroke()
        if ring:
            ctx.arc(x, y, rr + 7, 0, 2 * math.pi); _src(ctx, ring, 0.35); ctx.set_line_width(10); ctx.stroke()
            ctx.arc(x, y, rr + 7, 0, 2 * math.pi); _src(ctx, ring); ctx.set_line_width(4); ctx.stroke()

# ================================================================ rings / highlights
def pulse_rings(ctx, x, y, t, t0, r0=270, r1=700, life=0.27, waves=2, gap=0.1, sep=150, color=AMBER, width=4):
    """Accent pulse rings fired at t0 around (x,y): each wave = a pair of rings (r and r+sep) expanding r0->r1 with
    ease-out over `life` s, alpha 0.9 -> 0.  `waves` pairs, `gap` s apart.  For a small target use e.g. r0=60, r1=220,
    sep=40.  Fire on every 'verdict' moment."""
    if t < t0: return
    for k in range(waves):
        u = prog(t, t0 + k * gap, life)
        if 0 < u < 1:
            r = lerp(r0, r1, ease_out(u)); a = 0.9 * (1 - u)
            for dr in (0, sep):
                ctx.new_path(); ctx.arc(x, y, r + dr, 0, 2 * math.pi)
                _src(ctx, color, a * 0.25); ctx.set_line_width(width * 3.5); ctx.stroke_preserve()
                _src(ctx, color, a); ctx.set_line_width(width); ctx.stroke()

def burst_ring(ctx, x, y, t, t0, r=120, color=AMBER, ticks=14):
    """Dismissal burst at t0: ring + `ticks` radial ticks outside it, rotating ~10 deg/frame, expanding 0.5x -> 1.4x r
    over 0.2 s, fading over the last 0.1 s.  Pair it with spring(..., t_out=t0) on the dismissed item."""
    u = prog(t, t0, 0.2)
    if t < t0 or u >= 1: return
    rr = r * lerp(0.5, 1.4, ease_out(u)); a = 1.0 if u < 0.5 else 1 - (u - 0.5) / 0.5
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(300 * (t - t0)))
    ctx.new_path(); ctx.arc(0, 0, rr, 0, 2 * math.pi); _src(ctx, color, a); ctx.set_line_width(4); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(ticks):
        th = 2 * math.pi * i / ticks
        ctx.move_to(math.cos(th) * (rr + 10), math.sin(th) * (rr + 10)); ctx.line_to(math.cos(th) * (rr + 25), math.sin(th) * (rr + 25))
    ctx.set_line_width(4); ctx.stroke(); ctx.restore()

def hl_ring(ctx, x, y, r, t, alpha=1.0, color=AMBER):
    """Static highlight ring: 6 px accent circle + inner radial glow, breathing +-4 % at 1 Hz."""
    if alpha <= 0: return
    rr = r * (1 + 0.04 * math.sin(2 * math.pi * t))
    g = cairo.RadialGradient(x, y, rr * 0.4, x, y, rr)
    c = _rgb(color); g.add_color_stop_rgba(0, *c, 0); g.add_color_stop_rgba(1, *c, 0.25 * alpha)
    ctx.new_path(); ctx.arc(x, y, rr, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()
    ctx.arc(x, y, rr, 0, 2 * math.pi); _src(ctx, color, 0.3 * alpha); ctx.set_line_width(14); ctx.stroke()
    ctx.arc(x, y, rr, 0, 2 * math.pi); _src(ctx, color, alpha); ctx.set_line_width(6); ctx.stroke()

def chevron(ctx, x, y, t, w=64, alpha=1.0, color=AMBER):
    """Accent 'V' arrow pointing down (CTA 'below'), 7 px round stroke, bobbing 11 px at 1.5 Hz."""
    if alpha <= 0: return
    yy = y + 11 * math.sin(2 * math.pi * 1.5 * t)
    ctx.move_to(x - w / 2, yy - w * 0.25); ctx.line_to(x, yy + w * 0.25); ctx.line_to(x + w / 2, yy - w * 0.25)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    _src(ctx, color, 0.3 * alpha); ctx.set_line_width(18); ctx.stroke_preserve()
    _src(ctx, color, alpha); ctx.set_line_width(7); ctx.stroke()

# ================================================================ cards: gauge / list / notification / comment / bar
def gauge(ctx, cx, cy, w, value, t, t0=None, title='HIS INTEREST?', alpha=1.0, lo='LOW', hi='MAX', t_max=None,
          scale=None, hot=0.8):
    """'HIS INTEREST?' dial card centred at (cx,cy), width w (ref 788 = 0.73 W, height 0.695 w).
    value 0..1 (animate it yourself, e.g. lerp(v0, v1, cubic_io(prog(t, ts, 0.37))) = 11-frame swing).
    21 ticks every 9 deg (majors every 45 deg), lit #F2F2F5 / unlit #3A3A3E; at value >= hot the last 5 ticks,
    the needle and the MAX label turn accent, an accent glow sits under the hub, and the needle jitters +-2 deg @6 Hz.
    t0: card pop (card spring) + a scan line sweeping down over 0.5 s.  t_max: moment the needle lands at max ->
    +4 % punch, pulse rings from the hub."""
    sc = spring(t, t0, 'card') if t0 is not None else 1.0
    if scale is not None: sc *= scale
    if alpha <= 0 or sc <= 0.005: return
    k = w / 788.0; h = 0.695 * w; x0, y0 = cx - w / 2, cy - h / 2
    if t_max is not None and t > t_max:
        u = (t - t_max) * FPS_REF; sc *= 1 + 0.04 * (u / 2 if u < 2 else max(0, 1 - (u - 2) / 4))
    isHot = value >= hot
    ctx.save(); scale_about(ctx, cx, cy, sc)
    with _grp(ctx, alpha * (pop_alpha(t, t0) if t0 is not None else 1)):
        glass(ctx, x0, y0, w, h, 40 * k)
        kicker_text(ctx, title, cx, y0 + 62 * k, 26 * k)
        R = 0.33 * w; hx, hy = cx, y0 + 0.71 * h
        if isHot:
            g = cairo.RadialGradient(hx, hy, 0, hx, hy, 0.35 * w); c = _rgb(AMBER)
            g.add_color_stop_rgba(0, *c, 0.35); g.add_color_stop_rgba(1, *c, 0)
            ctx.save(); rrect(ctx, x0, y0, w, h, 40 * k); ctx.clip()
            ctx.arc(hx, hy, 0.35 * w, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in range(21):
            th = math.pi - i * math.pi / 20; major = i % 5 == 0
            ln = (30 if major else 19) * k; lw = (7 if major else 5) * k
            if i in (0, 20): ln = 34 * k
            lit = i / 20.0 <= value + 1e-6
            col = (AMBER if (isHot and i >= 16) else TXT) if lit else DIM
            ca, sa = math.cos(th), -math.sin(th)
            if isHot and lit and i >= 16:
                ctx.move_to(hx + ca * R, hy + sa * R); ctx.line_to(hx + ca * (R - ln), hy + sa * (R - ln))
                _src(ctx, AMBER, 0.3); ctx.set_line_width(lw * 3); ctx.stroke()
            ctx.move_to(hx + ca * R, hy + sa * R); ctx.line_to(hx + ca * (R - ln), hy + sa * (R - ln))
            _src(ctx, col); ctx.set_line_width(lw); ctx.stroke()
        v = value
        if isHot: v += math.radians(2) / math.pi * (math.sin(t * 2 * math.pi * 6) * 0.7 + math.sin(t * 23.7) * 0.3)
        th = math.pi * (1 - clamp(v, -0.02, 1.02)); L = 0.92 * (R - 34 * k)
        ncol = AMBER if isHot else TXT
        ctx.move_to(hx, hy); ctx.line_to(hx + math.cos(th) * L, hy - math.sin(th) * L)
        if isHot: _src(ctx, AMBER, 0.35); ctx.set_line_width(18 * k); ctx.stroke_preserve()
        _src(ctx, ncol); ctx.set_line_width(7 * k); ctx.stroke()
        ctx.arc(hx, hy, 13 * k, 0, 2 * math.pi); _src(ctx, BTN); ctx.fill_preserve(); _src(ctx, ncol); ctx.set_line_width(4 * k); ctx.stroke()
        ly = hy + 44 * k
        utext(ctx, lo, hx - R + 17 * k, ly, 24 * k, GREY, 'JetBrainsMono-Bold', track=0.12)
        utext(ctx, hi, hx + R - 17 * k, ly, 24 * k, AMBER_TXT if isHot else GREY, 'JetBrainsMono-Bold', track=0.12)
        if t0 is not None and 0 < t - t0 < 0.5:  # scan line
            sy = y0 + h * ease((t - t0) / 0.5)
            with clip_circle(ctx, cx, cy, 2 * w):
                ctx.save(); rrect(ctx, x0, y0, w, h, 40 * k); ctx.clip()
                ctx.rectangle(x0, sy - 6, w, 12); _src(ctx, '#FFFFFF', 0.10); ctx.fill()
                ctx.rectangle(x0, sy - 1, w, 2); _src(ctx, '#FFFFFF', 0.6); ctx.fill(); ctx.restore()
    ctx.restore()
    if t_max is not None:
        pulse_rings(ctx, cx, cy + (0.71 * h - h / 2) * sc, t, t_max + 0.03, r0=0.32 * w, r1=0.85 * w, sep=0.1 * w)

def list_card(ctx, x, y, w, title, rows, t, t0, hl=None, t_hl=None, alpha=1.0, kind='num', stagger=0.15,
              row_h=96, t1=None, avatar_draw=None):
    """Ranked / send-to list card.  x = CENTRE x, y = TOP.  rows: list of 'label' or ('label', 'right mono text').
    kind 'num' (mono rank numbers) or 'avatar' (clipped bust avatars; avatar_draw(ctx, i, cx, cy, d) may draw custom
    faces, already clipped).  Card pops (card spring) at t0, rows pop one by one `stagger` s apart.
    hl = index of the highlighted row (lights up at t_hl, default t0): accent stroke + tinted fill + accent number +
    breathing ring around its avatar/number + pulse rings.  t1: shrink-out time.  Returns the card height."""
    pad = 36; gap = 22; head = 96
    H_ = head + len(rows) * row_h + (len(rows) - 1) * gap + pad
    sc = spring(t, t0, 'card', t_out=t1)
    if alpha <= 0 or sc <= 0.005: return H_
    x0 = x - w / 2
    ctx.save(); scale_about(ctx, x, y + H_ / 2, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        glass(ctx, x0, y, w, H_, 40)
        kicker_text(ctx, title, x, y + 54, 24)
        for i, row in enumerate(rows):
            lab, right = (row, None) if isinstance(row, str) else row
            ts = t0 + 0.12 + i * stagger; rs = spring(t, ts, 'small')
            if rs <= 0.005: continue
            ry = y + head + i * (row_h + gap); rx = x0 + pad; rw = w - 2 * pad
            on = hl == i and t >= (t0 if t_hl is None else t_hl)
            ctx.save(); scale_about(ctx, rx + rw / 2, ry + row_h / 2, rs)
            if on:
                soft_rect(ctx, rx, ry, rw, row_h, 19, 9, AMBER, 0.3, spread=2)
                rrect(ctx, rx, ry, rw, row_h, 19); ctx.set_source(_vgrad(ry, ry + row_h, AMBER_TINT, AMBER_TINT3)); ctx.fill_preserve()
                _src(ctx, AMBER, 0.9); ctx.set_line_width(2.5); ctx.stroke()
            else:
                rrect(ctx, rx, ry, rw, row_h, 19); _src(ctx, ROW); ctx.fill_preserve(); _src(ctx, ROW_B); ctx.set_line_width(1.2); ctx.stroke()
            mx = rx + 30 + row_h * 0.36; my = ry + row_h / 2
            if kind == 'avatar':
                d = row_h * 0.72
                if avatar_draw: avatar(ctx, mx, my, d, AVATAR_TINTS[i % len(AVATAR_TINTS)], draw=lambda c, i=i: avatar_draw(c, i, mx, my, d))
                else: avatar(ctx, mx, my, d, AVATAR_TINTS[i % len(AVATAR_TINTS)])
                if on: hl_ring(ctx, mx, my, d / 2 + 8, t)
            else:
                utext(ctx, str(i + 1), mx, my, 38, AMBER_TXT if on else GREY3, 'JetBrainsMono-Bold')
            utext(ctx, lab, mx + row_h * 0.36 + 28, my, 36, TXT, 'Inter-Bold', align='l', anchor='x')
            if right:
                if on and kind == 'avatar':
                    bw_, bh_ = 128, 58; bx_ = rx + rw - 24 - bw_
                    rrect(ctx, bx_, my - bh_ / 2, bw_, bh_, bh_ / 2); _src(ctx, AMBER); ctx.fill()
                    utext(ctx, right, bx_ + bw_ / 2, my, 28, ON_ACCENT, 'Inter-Bold')
                elif kind == 'avatar':
                    bw_, bh_ = 128, 58; bx_ = rx + rw - 24 - bw_
                    rrect(ctx, bx_, my - bh_ / 2, bw_, bh_, bh_ / 2); _src(ctx, BTN); ctx.fill()
                    utext(ctx, right, bx_ + bw_ / 2, my, 28, TXT2, 'Inter-Bold')
                else:
                    utext(ctx, right, rx + rw - 28, my, 26, AMBER_TXT if on else GREY3, 'JetBrainsMono-Medium', align='r')
            ctx.restore()
    ctx.restore()
    if hl is not None:
        th_ = t0 if t_hl is None else t_hl
        ry = y + head + hl * (row_h + gap)
        pulse_rings(ctx, x0 + pad + 30 + row_h * 0.36, ry + row_h / 2, t, th_, r0=row_h * 0.45, r1=row_h * 1.6, sep=30, waves=1)
    return H_

def notif(ctx, x, y, sender, msg, t, t0, t1=None, w=660, when='now', avatar_tint='#3A3530', badge=True,
          alpha=1.0, sub=None, color=AMBER):
    """Message notification card centred at x,y ('Jake / you up?'): dark glass r 28, avatar left, sender Inter
    SemiBold grey + mono timestamp, message Inter Bold white, glowing accent badge dot top-right (blinks/breathes).
    sub: optional grey sub-caption under the card.  Small spring in at t0, shrink out at t1."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    h = 150; x0, y0 = x - w / 2, y - h / 2
    msz = fit_size(msg, 40, w - 190 - 30, 'Inter-Bold')
    ctx.save(); scale_about(ctx, x, y, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        glass(ctx, x0, y0, w, h, 28)
        avatar(ctx, x0 + 32 + 43, y, 86, avatar_tint)
        tx = x0 + 32 + 86 + 26
        utext(ctx, sender, tx, y - 26, 27, GREY2, 'Inter-SemiBold', align='l')
        utext(ctx, when.upper(), x0 + w - 34, y - 26, 20, GREY3, 'JetBrainsMono-Medium', track=0.08, align='r')
        utext(ctx, msg, tx, y + 24, msz, '#FFFFFF', 'Inter-Bold', align='l', anchor='x')
        if badge:
            br = 0.55 + 0.45 * (0.5 + 0.5 * math.cos(2 * math.pi * (t - t0)))
            soft_circle(ctx, x0 + w - 6, y0 + 6, 22, 12, color, 0.6 * br)
            ctx.arc(x0 + w - 6, y0 + 6, 9.5, 0, 2 * math.pi); _src(ctx, color); ctx.fill()
    if sub: utext(ctx, sub, x, y + h / 2 + 44, 26, GREY2, 'Inter-Medium', alpha=alpha * pop_alpha(t, t0))
    ctx.restore()

def comment_bar(ctx, x, y, t, t0, text, t_type=None, cps=9.0, t_send=None, w=684, kicker='ADD A COMMENT',
                alpha=1.0, t1=None, avatar_tint='#3A3530'):
    """CTA comment input bar centred at x,y (684x108 full pill): avatar left, mono kicker 'ADD A COMMENT' over the
    typed text (Inter Bold 40 white, keystrokes at `cps` chars/s from t_type, blinking caret), round send button
    right (dim until typing is done, then solid accent with a dark arrow + glow; at t_send it punches + pulses).
    Pops (small spring) at t0, shrinks out at t1."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    h = 108; x0, y0 = x - w / 2, y - h / 2
    if t_type is None: t_type = t0 + 0.35
    n = int(clamp((t - t_type) * cps, 0, len(text))) if t >= t_type else 0
    done = n >= len(text) and len(text) > 0
    ctx.save(); scale_about(ctx, x, y, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        soft_rect(ctx, x0, y0, w, h, h / 2, 12, '#000000', 0.55, dy=10, spread=4)
        rrect(ctx, x0, y0, w, h, h / 2); _src(ctx, '#141519', 0.95); ctx.fill_preserve()
        _src(ctx, '#2E2F34'); ctx.set_line_width(2); ctx.stroke()
        avatar(ctx, x0 + 24 + 30, y, 60, avatar_tint)
        tx = x0 + 24 + 60 + 24
        utext(ctx, kicker.upper(), tx, y - 21, 19, GREY3, 'JetBrainsMono-Medium', track=0.15, align='l')
        shown = text[:n]
        adv = utext(ctx, shown, tx, y + 19, 40, '#FFFFFF', 'Inter-Bold', align='l', anchor='x') if shown else 0
        if not done or int((t - t_type) * 2.2) % 2 == 0:
            if t >= t_type and (not done or t_send is None or t < t_send):
                ctx.rectangle(tx + adv + 4, y + 2, 3.5, 36); _src(ctx, AMBER); ctx.fill()
        bx, by = x0 + w - 14 - 35.5, y
        bs = 1.0 if (t_send is None or t < t_send) else 0.75 + 0.25 * spring(t, t_send, 'small')   # punch on send
        ctx.save(); scale_about(ctx, bx, by, bs)
        if done:
            soft_circle(ctx, bx, by, 40, 12, AMBER, 0.55)
            ctx.arc(bx, by, 35.5, 0, 2 * math.pi); ctx.set_source(_vgrad(by - 36, by + 36, AMBER_TOP, AMBER_BOT)); ctx.fill()
            ac = ON_ACCENT
        else:
            ctx.arc(bx, by, 35.5, 0, 2 * math.pi); _src(ctx, BTN); ctx.fill(); ac = '#8A8B90'
        ctx.move_to(bx - 13, by + 1); ctx.line_to(bx + 13, by + 1); ctx.move_to(bx + 2, by - 11); ctx.line_to(bx + 14, by + 1); ctx.line_to(bx + 2, by + 13)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); _src(ctx, ac); ctx.set_line_width(5); ctx.stroke()
        ctx.restore()
    ctx.restore()
    if t_send is not None:
        pulse_rings(ctx, x0 + w - 49.5, y, t, t_send, r0=40, r1=170, sep=36, waves=1, life=0.3)

def chip(ctx, x, y, text, t, t0, t1=None, alpha=1.0, avatar_tint='#2E3A35'):
    """Small comment chip (pill ~250x75, dark glass, avatar glyph + text e.g. 'felt this'), small spring at t0."""
    sc = spring(t, t0, 'small', t_out=t1)
    if sc <= 0.005 or alpha <= 0: return
    tw = text_width(text, 30, 'Inter-Bold'); h = 75; w = tw + 75 + 40
    ctx.save(); scale_about(ctx, x, y, sc)
    with _grp(ctx, alpha * pop_alpha(t, t0)):
        glass(ctx, x - w / 2, y - h / 2, w, h, h / 2)
        avatar(ctx, x - w / 2 + 14 + 23, y, 46, avatar_tint)
        utext(ctx, text, x - w / 2 + 14 + 46 + 16, y, 30, TXT, 'Inter-Bold', align='l', anchor='x')
    ctx.restore()

def progress_bar(ctx, cx, y, w, value, label, t, t0=None, alpha=1.0, status=None, count_dur=0.6):
    """THREAT-style meter card centred at cx, top y, width w: accent-tinted glass, '● LABEL' left, mono % right,
    26 px track with glowing accent fill (value 0..1, counts up with ease-out over count_dur from t0), optional
    mono status line ('FIXING…').  Card spring at t0."""
    sc = spring(t, t0, 'card') if t0 is not None else 1.0
    if alpha <= 0 or sc <= 0.005: return
    v = value * (ease_out(prog(t, t0 + 0.15, count_dur)) if t0 is not None else 1.0)
    h = 190 if status else 150; x0 = cx - w / 2
    ctx.save(); scale_about(ctx, cx, y + h / 2, sc)
    with _grp(ctx, alpha * (pop_alpha(t, t0) if t0 is not None else 1)):
        glass(ctx, x0, y, w, h, 30, border_a=0.6)
        _accent_dot(ctx, x0 + 42, y + 48, 6, AMBER)
        utext(ctx, label.upper(), x0 + 62, y + 48, 26, TXT, 'Inter-Bold', track=0.18, align='l')
        utext(ctx, f'{int(round(v * 100))}%', x0 + w - 36, y + 48, 30, AMBER_TXT, 'JetBrainsMono-Bold', align='r')
        tx, ty, tw_, th_ = x0 + 36, y + 86, w - 72, 26
        rrect(ctx, tx, ty, tw_, th_, th_ / 2); _src(ctx, '#0A0B0E'); ctx.fill()
        if v > 0.005:
            fw = max(th_, tw_ * v)
            soft_rect(ctx, tx, ty, fw, th_, th_ / 2, 7, AMBER, 0.5)
            rrect(ctx, tx, ty, fw, th_, th_ / 2); ctx.set_source(_vgrad(ty, ty + th_, AMBER_TOP, AMBER_BOT)); ctx.fill()
        if status: utext(ctx, status.upper(), x0 + 36, y + 150, 19, '#7A7B80', 'JetBrainsMono-Medium', track=0.2, align='l')
    ctx.restore()

# ================================================================ captions (one word at a time)
def _cap_clean(w):
    s = w.strip().strip('.,;:"“”()').replace('"', '').replace('“', '').replace('”', '')
    s = s.rstrip('.,;:')
    low = s.lower()
    # keep the pronoun I (and I'm, I'll, I'd, I've) capitalised; everything else lowercase as spoken
    if low == 'i' or low.startswith(("i'", "i’")): return 'I' + s[1:].lower()
    return low

def build_chunks(words, maxw=1, maxc=99):
    """words: list of {'w': text, 't': start s, 'end': end s} (words.json).  Returns one chunk per displayed word:
    {'t0': onset (start - 0.04), 't1': next onset (last: end + 0.6), 'w': display text, 'i': word index,
     'key': lowercase word without punctuation, 'words': [(text, start)]}.  Hyphenated words show as separate words
    (time split by letters).  Lowercase, strips . , ; : and quotes, keeps ' ? !.  (maxw/maxc kept for back-compat:
    captions are always ONE word, like the reference.)"""
    out = []
    for i, w in enumerate(words):
        t0 = float(w['t']); te = float(w.get('end', w.get('e', t0 + 0.3)))
        parts = [p for p in w['w'].replace('—', '-').split('-') if _cap_clean(p)]
        if not parts: continue
        tot = sum(len(p) for p in parts); acc = 0
        for p in parts:
            ts = t0 + (te - t0) * acc / tot; acc += len(p)
            txt = _cap_clean(p)
            out.append(dict(t0=ts - 0.04, w=txt, i=i, key=txt.lower().strip("?!'’"), words=[(txt, ts)], end=te))
    for a, b in zip(out, out[1:]): a['t1'] = b['t0']
    if out: out[-1]['t1'] = out[-1]['end'] + 0.6
    return out

CAP_Y = 1571; CAP_SIZE = 50
def caption(ctx, t, chunks, accent_words=None, y=CAP_Y, size=CAP_SIZE, color='#FFFFFF', accent=AMBER):
    """Draw the current caption word: Montserrat ExtraBold (wght 830) 50 px, pure white, no outline, soft black
    shadow (0.8, +1/+4, sigma 3.5), centred at x 540, x-height centre y 1571, spring pop per word (w39 z.30),
    hard cut to the next word, holds through pauses.  accent_words: optional set of word indices (int, index into
    words.json) and/or lowercase words to draw in `accent` (use sparingly: <= 1 emotional keyword per sentence)."""
    c = None
    for ch in chunks:
        if ch['t0'] <= t < ch['t1']: c = ch; break
    if c is None: return
    if 'w' not in c:  # legacy chunk dict from an older build_chunks
        c = dict(c, w=' '.join(w for w, _ in c['words']), i=-1, key='')
    sc = spring_curve(t - c['t0'], 'caption')
    if sc <= 0.01: return
    col = color
    if accent_words and (c.get('i') in accent_words or c.get('key') in accent_words): col = accent
    sz = fit_size(c['w'], size, 1000, 'Montserrat', 0, 830)
    utext(ctx, c['w'], W / 2, y, sz, col, 'Montserrat', 830, anchor='x', scale=sc, shadow=CAPTION_SHADOW, ss=1.4)

# ================================================================ title card (hook)
TITLE_BAND = (100, 560)
def title_card(ctx, t, kicker, line1, line2, t_in=0.067, t_out=None, accent=AMBER, darken=0.0):
    """Hook title (fixed reference template): kicker Inter SemiBold 26 #7C7C82 +0.29 em at y 228; line1 (white) and
    line2 (accent, with glow sigma 8.5 @0.5) Inter ExtraBold 78 caps +2 px, cap centres y 291 / 379, horizontal
    spotlight falloff; underline bar 120x6 at y 442 (accent x0.78 + glow).  The group springs in from 0 about
    (540, 296) at t_in (w17 z.52, full opacity); exit at t_out = 0.27 s linear fade + 19 px rise + vertical blur.
    Copy should be <= 14-15 chars per line: if a line is wider than 1000 px its size is reduced to fit 1000 px.
    darken: 0..1 optional black band (y 150-480, feathered) behind the title to keep it on near-black."""
    if t < t_in: return
    p = prog(t, t_out, 0.27) if t_out is not None else 0.0
    if p >= 1: return
    sc = spring_curve(t - t_in, 'title')
    if sc <= 0.005: return
    a = 1 - p; dy = -19 * p * p; blur = 4 * p
    if darken > 0:
        g = cairo.LinearGradient(0, 30, 0, 600)
        for s_, v in ((0, 0), (0.21, 1), (0.79, 1), (1, 0)): g.add_color_stop_rgba(s_, 0, 0, 0, 0.85 * darken * v * a)
        ctx.rectangle(0, 30, W, 570); ctx.set_source(g); ctx.fill()
    b0, b1 = TITLE_BAND
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, b1 - b0); c2 = cairo.Context(surf)
    c2.translate(0, -b0 + dy); scale_about(c2, 540, 296, sc)
    utext(c2, kicker.upper(), 540, 228, 26, KICK, 'Inter-SemiBold', track=0.29)
    l1, l2 = line1.upper(), line2.upper(); tr = 2 / 78
    s1 = fit_size(l1, 78, 1000, 'Inter-ExtraBold', tr); s2 = fit_size(l2, 78, 1000, 'Inter-ExtraBold', tr)
    utext(c2, l1, 540, 291, s1, '#FFFFFF', 'Inter-ExtraBold', track=tr, falloff=True, ss=1.25)
    utext(c2, l2, 540, 379, s2, accent, 'Inter-ExtraBold', track=tr, falloff=True, glow=(accent, 8.5, 0.5), ss=1.25)
    bar = _hex(tuple(v * 0.78 for v in _rgb(accent)))
    soft_rect(c2, 480, 439, 120, 6, 0, 6, accent, 0.35)
    c2.rectangle(480, 439, 120, 6); _src(c2, bar); c2.fill()
    surf.flush()
    if blur > 0.05:
        arr = surf_np(surf); arr[:] = cv2.GaussianBlur(arr, (1, 0), sigmaX=0.01, sigmaY=blur); surf.mark_dirty()
    ctx.save(); ctx.set_source_surface(surf, 0, b0); ctx.paint_with_alpha(a); ctx.restore()

# ================================================================ misc overlays / icons (restyled originals)
def dim_overlay(ctx, hole_x, hole_y, r, a):
    """Darken everything except a soft spotlight hole at (hole_x, hole_y) radius r (a = strength 0..1)."""
    if a <= 0: return
    g = cairo.RadialGradient(hole_x, hole_y, r * 0.55, hole_x, hole_y, r * 1.5)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.01, 0.01, 0.012, 0.75 * a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def reticle(ctx, x, y, r, t, a=1.0, color=AMBER):
    """Rotating 4-arc targeting reticle with glow, radius r."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def path():
        ctx.new_path()
        for i in range(4):
            a0 = i * math.pi / 2 + 0.25; ctx.new_sub_path(); ctx.arc(0, 0, r, a0, a0 + math.pi / 2 - 0.5)
        for i in range(4):
            th = i * math.pi / 2; ctx.move_to(math.cos(th) * (r - 14), math.sin(th) * (r - 14)); ctx.line_to(math.cos(th) * (r + 14), math.sin(th) * (r + 14))
    path(); _src(ctx, color, 0.25 * a); ctx.set_line_width(13); ctx.stroke()
    path(); _src(ctx, color, a); ctx.set_line_width(4.5); ctx.stroke()
    ctx.restore()

def scribble(ctx, x, y, r, t, prog_=1.0, a=1.0, color=WHITE):
    """Messy overthinking tangle (draws on with prog_)."""
    if a <= 0 or prog_ <= 0: return
    n = int(140 * prog_)
    ctx.new_path(); ctx.move_to(x + r, y)
    for i in range(1, n):
        u = i / 140 * 9 * math.pi
        rr = r * (0.55 + 0.45 * math.sin(u * 1.7 + 1.3) * math.cos(u * 0.6))
        ctx.line_to(x + rr * math.cos(u + t * 0.6) * 1.25, y + rr * math.sin(u * 1.1 + t * 0.6) * 0.8)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    _src(ctx, '#000000', 0.5 * a); ctx.set_line_width(9); ctx.stroke_preserve()
    _src(ctx, color, a); ctx.set_line_width(4.5); ctx.stroke()

def eye_icon(ctx, x, y, s, a=1.0):
    """Flat white eye glyph (scale s, ~44 px wide at s=1)."""
    if a <= 0 or s <= 0.005: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-22, 0); ctx.curve_to(-10, -16, 10, -16, 22, 0); ctx.curve_to(10, 16, -10, 16, -22, 0); ctx.close_path()
    ctx.set_source_rgba(0.95, 0.95, 0.96, a); ctx.fill()
    ctx.arc(0, 0, 8, 0, 7); _src(ctx, BUB_TXT, a); ctx.fill()
    ctx.arc(-2.5, -2.5, 2.4, 0, 7); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
    ctx.restore()

def check_row(ctx, x, y, txt, on, a=1.0, size=36):
    """Checklist row: circle at x,y, label to its right.  on = 0..1 progress (prog(t, ts, 0.3)); the check pops with
    the small spring, circle turns solid accent with glow, label turns white."""
    if a <= 0: return
    r = max(20, size * 0.6)
    if on > 0:
        soft_circle(ctx, x, y, r + 4, 9, AMBER, 0.5 * a)
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(_vgrad(y - r, y + r, AMBER_TOP, AMBER_BOT)); ctx.fill()
        k = spring_curve(on * 0.3, 'small')
        ctx.save(); scale_about(ctx, x, y, k)
        ctx.move_to(x - r * 0.42, y + r * 0.02); ctx.line_to(x - r * 0.1, y + r * 0.36); ctx.line_to(x + r * 0.48, y - r * 0.38)
        _src(ctx, ON_ACCENT, a); ctx.set_line_width(r * 0.24); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke(); ctx.restore()
    else:
        ctx.arc(x, y, r - 1.5, 0, 2 * math.pi); _src(ctx, '#121317', 0.8 * a); ctx.fill_preserve()
        _src(ctx, '#4A4B50', a); ctx.set_line_width(3); ctx.stroke()
    utext(ctx, txt, x + r + 22, y, size, '#FFFFFF' if on > 0 else GREY2, 'Inter-Bold', align='l', anchor='x', alpha=a)

def timer_ring(ctx, x, y, r, frac, label, a=1.0):
    """Circular countdown: charcoal disc, dark track, glowing accent arc (frac 0..1 from 12 o'clock), mono label."""
    if a <= 0: return
    with _grp(ctx, a):
        soft_circle(ctx, x, y + 8, r + 4, 14, '#000000', 0.55)
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source(_vgrad(y - r, y + r, GLASS_TOP, GLASS_BOT, 0.95)); ctx.fill_preserve()
        ctx.set_source(_vgrad(y - r, y + r, BORDER_TOP, BORDER_BOT)); ctx.set_line_width(2); ctx.stroke()
        ctx.arc(x, y, r - 14, 0, 2 * math.pi); _src(ctx, BTN); ctx.set_line_width(10); ctx.stroke()
        if frac > 0:
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.arc(x, y, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(frac, 1)); _src(ctx, AMBER, 0.3); ctx.set_line_width(22); ctx.stroke()
            ctx.arc(x, y, r - 14, -math.pi / 2, -math.pi / 2 + 2 * math.pi * min(frac, 1)); _src(ctx, AMBER); ctx.set_line_width(10); ctx.stroke()
        utext(ctx, label, x, y, fit_size(label, r * 0.5, r * 1.3, 'JetBrainsMono-Bold'), TXT, 'JetBrainsMono-Bold')

def stamp(ctx, x, y, txt, t0, t, size=92):
    """Verdict stamp: slams in from 2.2x to 1x in 0.22 s (rotated -7 deg): accent outline box on a dark tinted fill,
    Inter Black accent text with glow, then a pulse ring burst on impact."""
    if t < t0: return
    u = prog(t, t0, 0.22); sc = lerp(2.2, 1.0, ease_in(u)) if u < 1 else 1.0
    if u >= 1: sc *= 1 + 0.05 * math.exp(-(t - t0 - 0.22) * 18) * math.cos((t - t0 - 0.22) * 40)
    a = ease(u * 1.5)
    tw = text_width(txt, size, 'Inter-Black', 0.06); w, h = tw + 80, size * 1.55
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.12); ctx.scale(sc, sc)
    with _grp(ctx, a):
        soft_rect(ctx, -w / 2, -h / 2, w, h, 16, 14, AMBER, 0.35, spread=2)
        rrect(ctx, -w / 2, -h / 2, w, h, 16); ctx.set_source(_vgrad(-h / 2, h / 2, AMBER_TINT, AMBER_TINT2, 0.85)); ctx.fill_preserve()
        _src(ctx, AMBER); ctx.set_line_width(8); ctx.stroke()
        utext(ctx, txt, 0, 0, size, AMBER, 'Inter-Black', track=0.06, glow=(AMBER, 7, 0.45))
    ctx.restore()
    pulse_rings(ctx, x, y, t, t0 + 0.22, r0=w * 0.45, r1=w * 0.9, sep=60, waves=1)
