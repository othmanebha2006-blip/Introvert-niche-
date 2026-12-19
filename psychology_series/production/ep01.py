"""EP01 "Why he stares at you when you're not looking" (v2, reference-matched style).

26 shots (~2.8 s median) over 9 sets, cut on words from words.json. Run through build.py:
    python3 build.py ep01 $EP_DIR
"""
import math, os, sys
import numpy as np, cairo, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from sets import cafe_bg, void_bg, FLOOR
from sets_more import (spotlight_bg, bedroom_bg, street_bg, rooftop_bg, corridor_bg, restaurant_bg, closeup_bg,
                       dinner_table, table_round, chair_back, cup2, phone2, door_glow_layer)
from ui import *
import episode
from episode import Shot, ShotOut, drift_zoom, hook_zoom, impact_shake

EP_DIR = os.environ.get('EP_DIR', '/tmp/claude-0/s/364516040362/scratchpad/ep1')
WORDS = episode.load_words(EP_DIR)
T = episode.make_T(WORDS)
CHUNKS = build_chunks(WORDS)
END = WORDS[-1]['t'] + 1.35

def W_IDX(word, k=0):
    n = 0
    for i, w in enumerate(WORDS):
        if w['w'].lower().strip('.,?!"') == word:
            if n == k: return i
            n += 1
    raise KeyError(word)
# max one amber keyword per sentence
ACCENT = {W_IDX(w, k) for w, k in [('staring', 0), ('away', 0), ('random', 0), ('overthinking', 0), ('bored', 0), ('opposite', 0),
                                   ('locks', 0), ('bias', 0), ('important', 0), ('bigger', 0), ('exposed', 0), ('hide', 0),
                                   ('protect', 0), ('test', 0), ('two', 0), ('answer', 0), ('like', 1), ('sure', 0), ('caught', 1)]}

def TI(i): return WORDS[i]['t']

def CAPTION(c, t): caption(c, t, CHUNKS, ACCENT)

# ------------------------------------------------------------------ café layout (world coords)
CS = 1.2                       # character scale (head D = 106 px)
CH_S = 0.86                    # chair scale -> seat at FLOOR - 89
SEAT = FLOOR - 103 * CH_S
TAB_S = 0.88
X_FR, X_HER, X_HIM = 165, 445, 925
X_T1, X_T2 = 300, 790

def seated(kind, x, d, pose=None, look=0.0, expr=None, held=None, s=CS):
    ch = Char(kind, x, SEAT - 2, s, d); ch.pose = dict(SIT, **(pose or {})); ch.look = look
    ch.expr = expr or dict(mouth='smile'); ch.held = held or {}; return ch

def standing(kind, x, d, pose=None, look=0.0, expr=None, held=None, s=CS, floor=FLOOR):
    ch = Char(kind, x, 0, s, d); ch.pose = dict(BASE, **(pose or {})); ch.look = look
    ch.expr = expr or dict(mouth='smile'); ch.held = held or {}; ch.ground(floor); return ch

def cast(t, her_look=-0.6, her_expr=None, her_pose=None, him_look=-0.85, him_expr=None, him_pose=None,
         fr_expr=None, fr_pose=None, fr_look=0.6, him_x=X_HIM, him_walk=None, her_held=None, him_held=None, him_stand=0.0):
    fr = seated('friend', X_FR, 1, fr_pose or dict(nu=55, nf=100), fr_look, fr_expr or dict(mouth='laugh', happy=1),
                {} if fr_pose and fr_pose.get('nu', 0) > 120 else {'near': 'cup'})
    her = seated('her', X_HER, -1, her_pose or dict(nu=60, nf=100, fu=20, ff=40), her_look, her_expr or dict(mouth='grin', happy=1), her_held or {})
    him = Char('him', him_x, SEAT - 2, CS, -1)
    if him_walk is not None:
        him.pose = dict(BASE, **(him_pose or {})); him.walk, him.walk_amp = him_walk; him.ground(FLOOR)
    elif him_stand > 0:
        sp = dict(SIT, **(him_pose or {})); st = dict(BASE, **(him_pose or {}))
        him.pose = {k: lerp(sp[k], st[k], him_stand) for k in sp}
        stand_y = standing('him', him_x, -1).y
        him.y = lerp(SEAT - 2, stand_y, him_stand)
    else:
        him.pose = dict(SIT, **(him_pose or dict(nu=60, nf=100, tor=6)))
    him.look = him_look; him.expr = him_expr or dict(mouth='soft', brow=0.3)
    him.held = him_held if him_held is not None else {}
    return fr, her, him

def cafe_world(c, t, fr, her, him, cups=True, him_seat=True):
    chair_back(c, X_FR, FLOOR, CH_S, 1); chair_back(c, X_HER, FLOOR, CH_S, -1)
    if him_seat: chair_back(c, X_HIM, FLOOR, CH_S, -1)
    fr.draw(c, t); her.draw(c, t)
    ty = table_round(c, X_T1, FLOOR, TAB_S, 330)
    if cups: cup2(c, X_T1 - 60, ty, 1.0, 1, t); cup2(c, X_T1 + 55, ty, 1.0, -1)
    him.draw(c, t)
    ty2 = table_round(c, X_T2, FLOOR, TAB_S, 300)
    if cups and not him.held: cup2(c, X_T2 + 40, ty2, 1.0, -1, t + 0.4)

def head_of(ch, t): return ch.joints(t)['head']
def sx(p, cam):
    z, cx, cy = cam; return (W / 2 + z * (p[0] - cx), H / 2 + z * (p[1] - cy))

def floaty_hearts(c, t, x, y, t0, n=3, a=1.0):
    for i in range(n):
        u = ((t - t0) * 0.45 + i / n) % 1
        heart(c, x + math.sin((t + i) * 2.2) * 16 + (i - 1) * 24, y - u * 110, 9 + 3 * (i % 2), CORAL, a * math.sin(u * math.pi), glow=False)

def title(c, t):
    title_card(c, t, 'HIS MIND, DECODED', 'WHY HE STARES', 'THEN LOOKS AWAY', t_in=0.067, t_out=T('away') + 0.35)

# ------------------------------------------------------------------ shots
def s01_hook(t):
    t_end = T('but')
    him_pose = dict(nu=60, nf=100, tor=8, ht=-6)
    fr, her, him = cast(t, -0.6, dict(mouth='laugh', happy=1), None, -0.85, dict(mouth='soft', blush=0.5, brow=0.2), him_pose,
                        fr_expr=dict(mouth='laugh', happy=1), him_held={'near': 'cup'})
    def world(c, t):
        cafe_world(c, t, fr, her, him)
        hh = head_of(him, t); floaty_hearts(c, t, hh[0] - 20, hh[1] - 80, 0, 3, win(t, 0.3, 3, 0.3, 0.2))
    def ui(c, t):
        title(c, t)
        hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
        k = ease(prog(t, T('staring') - 0.1, 0.5))
        if k > 0:
            c.save(); c.set_dash([18, 14], -t * 60); c.move_to(hh[0] - 50, hh[1]); c.line_to(lerp(hh[0] - 50, hr[0] + 50, k), lerp(hh[1], hr[1], k))
            c.set_source_rgba(*hexc(AMBER)[:3], 0.8); c.set_line_width(4); c.stroke(); c.restore()
    cam = (hook_zoom(t, 1.0, 0.015), 545, 950)
    return ShotOut('cafe', cam, world, ui)

def s02_lookback(t):
    tl, ta = T('look'), T('looks')
    her_l = keys(t, [(2.0, -0.6), (tl - 0.08, -0.6), (tl + 0.05, 0.85)], snap)
    her_e = dict(mouth='grin', happy=1) if t < tl - 0.05 else dict(mouth='soft', lift=0.4)
    away = snap(prog(t, ta - 0.03, 0.12))
    him_l = lerp(-0.85, 0.9, away)
    him_pose = keys(t, [(2.0, dict(nu=60, nf=100, tor=8, ht=-6)), (ta - 0.03, dict(nu=60, nf=100, tor=8, ht=-6)),
                        (ta + 0.17, dict(nu=100, nf=168, tor=-4, ht=10))], snap)
    him_e = dict(mouth='soft', blush=0.5, brow=0.2) if t < ta - 0.03 else dict(mouth='wavy', brow=0.8, blush=0.8)
    fr, her, him = cast(t, her_l, her_e, None, him_l, him_e, him_pose, him_held={'near': 'cup'})
    def world(c, t):
        cafe_world(c, t, fr, her, him)
        hh = head_of(him, t)
        if t > ta: sweat(c, hh[0] + 46, hh[1] - 44 + 16 * ease(prog(t, ta + 0.1, 0.6)), 10, pop(t, ta + 0.1))
        if t > ta + 0.3:
            hr = head_of(her, t); utext(c, '?', hr[0] + 8, hr[1] - 95, 64, '#F2F2F5', 'Inter-Black', scale=spring(t, ta + 0.3, 'small'))
    def ui(c, t): title(c, t)
    cam = (drift_zoom(t, 2.0, 1.38, 0.018), 700, 1060)
    return ShotOut('cafe', cam, world, ui)

def s03_once(t):
    t1, tr = T('once'), T('random')
    shrug = sine_io(prog(t, tr - 0.1, 0.25))
    her_pose = {k: lerp(a, b, shrug) for (k, a), b in zip(dict(nu=60, nf=100, fu=20, ff=40).items(), dict(nu=40, nf=165, fu=-35, ff=-160).values())}
    her_l = keys(t, [(4.5, 0.85), (t1 + 0.4, 0.85), (t1 + 0.45, -0.3)], snap)
    fr, her, him = cast(t, her_l, dict(mouth='flat', lift=0.5) if t < tr - 0.1 else dict(mouth='smirk', lift=1.0), her_pose,
                        0.9, dict(mouth='wavy', brow=0.7, blush=0.8), dict(nu=100, nf=168, tor=-4, ht=10), him_held={'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        accent_outline(c, 540, 300, 'CAUGHT HIM  ×1', 40, AMBER, 1, spring(t, t1, 'small'))
        hh = sx(head_of(him, t), cam)
        pulse_rings(c, hh[0], hh[1], t, t1, r0=60, r1=220, sep=40)
        if t > tr - 0.1: white_tag(c, 300, 470, 'RANDOM?', t, tr - 0.1, rot=-3)
    cam = (drift_zoom(t, 4.5, 1.12, 0.015), 600, 1000)
    return ShotOut('cafe', cam, world, ui)

def s04_twice(t):
    t2 = T('twice')
    away = snap(prog(t, t2 + 0.1, 0.12))
    fr, her, him = cast(t, 0.85, dict(mouth='flat', lift=0.8), None, lerp(-0.85, 0.9, away),
                        dict(mouth='soft', blush=0.6) if away < 0.5 else dict(mouth='wavy', brow=0.9, blush=1.0),
                        keys(t, [(6.7, dict(nu=60, nf=100, tor=8, ht=-6)), (t2 + 0.1, dict(nu=60, nf=100, tor=8, ht=-6)), (t2 + 0.3, dict(nu=100, nf=168, tor=-4, ht=10))], snap),
                        him_held={'near': 'cup'})
    def world(c, t):
        cafe_world(c, t, fr, her, him)
        hh = head_of(him, t)
        if away > 0.5: sweat(c, hh[0] + 46, hh[1] - 44, 10, pop(t, t2 + 0.25)); sweat(c, hh[0] - 50, hh[1] - 30, 8, pop(t, t2 + 0.4))
    def ui(c, t):
        sc = 1 + 0.25 * math.exp(-(t - t2) / 0.12) * (t > t2)
        accent_outline(c, 540, 300, 'CAUGHT HIM  ×2' if t > t2 else 'CAUGHT HIM  ×1', 40, AMBER, 1, sc)
        hh = sx(head_of(him, t), cam); pulse_rings(c, hh[0], hh[1], t, t2 + 0.1, r0=60, r1=240, sep=40)
    cam = (drift_zoom(t, 6.75, 1.75, 0.02), 860, 1080)
    return ShotOut('cafe', cam, world, ui)

def s05_overthink(t):
    tov, tev, tsi, tgl = T('overthinking'), T('every'), T('single'), T('glance')
    def world(c, t):
        her = standing('her', 540, 1, dict(nu=150, nf=215, fu=-20, ff=-40, ht=8), 0.2, dict(mouth='wavy', brow=0.9, eye=1.05))
        her.draw(c, t)
    def ui(c, t):
        scribble(c, 540, 520, 120, t, ease(prog(t, tov, 0.8)), 1.0)
        for i, ts in enumerate((tev, tsi, tgl)):
            ang = -2.5 + i * 0.95
            eye_icon(c, 540 + math.cos(ang) * 300, 640 + math.sin(ang) * 210 + 120, 1.6 * spring(t, ts, 'small'), 1)
    cam = (drift_zoom(t, 8.5, 1.0, 0.02), 540, 960)
    return ShotOut('spot', cam, world, ui)

def s06_think(t):
    tj, tb = T('judging'), T('bored')
    def world(c, t):
        her = Char('her', 600, 0, CS, -1); her.pose = dict(SIT, nu=35, nf=150, fu=20, ff=40, ht=8); her.look = -0.3
        her.expr = dict(mouth='flat', brow=0.6) if t < tj else (dict(mouth='wavy', brow=0.9) if t < tb else dict(mouth='frown', brow=1.0))
        her.held = {'near': 'phone'}; her.y = FLOOR - 108; her.draw(c, t)
    def ui(c, t):
        bubble(c, 540, 470, 'is he judging me?', 46, (580, 760), 'thought', 1.0 if t < tb else 0.45, spring(t, tj - 0.1, 'card'), prog(t, tj - 0.05, 0.35), hl={'judging'})
        if t > T('worse') - 0.1:
            bubble(c, 540, 300, '...or bored of me?', 46, (580, 760), 'thought', 1.0, spring(t, T('worse') - 0.1, 'card'), prog(t, T('worse'), 0.6), hl={'bored'})
    cam = (drift_zoom(t, 10.9, 1.05, 0.015), 560, 960)
    return ShotOut('bedroom', cam, world, ui)

def s07_opposite(t):
    tp, to = T('psychology'), T('opposite')
    flip = prog(t, to - 0.12, 0.24)
    def world(c, t):
        expr = dict(mouth='flat', lift=0.3) if flip < 0.5 else dict(mouth='smile', blush=0.8, brow=0.3)
        h = standing('him', 540, 1, dict(nu=10, fu=-10), 0, expr, s=1.3); h.draw(c, t)
        if flip >= 0.5:
            hp = head_of(h, t); floaty_hearts(c, t, hp[0], hp[1] - 90, to, 3, ease(prog(t, to, 0.3)))
    def ui(c, t):
        kicker_text(c, 'PSYCHOLOGY SAYS', 540, 250, 26, alpha=pop_alpha(t, tp))
        if flip < 0.5:
            card(c, 240, 310, 600, 200, 1.0, spring(t, tp, 'card'))
            utext(c, 'JUDGING YOU', 540, 375, 50, '#8A8B90', 'Inter-ExtraBold', scale=spring(t, tp, 'card'))
            utext(c, 'BORED', 540, 450, 50, '#8A8B90', 'Inter-ExtraBold', scale=spring(t, tp, 'card'))
            for yy, ww in ((375, 340), (450, 170)):
                k = ease(prog(t, tp + 0.5, 0.3)); c.rectangle(540 - ww / 2, yy - 3, ww * k, 7); c.set_source_rgb(*hexc(AMBER)[:3]); c.fill()
        else:
            accent_banner(c, 540, 400, 'THE OPPOSITE', 64, AMBER, 1, spring(t, to, 'banner'))
            pulse_rings(c, 540, 400, t, to)
    cam = (drift_zoom(t, 14.7, 1.0, 0.012, beats=((to - 0.1, 0.28, 0.45),)), 540, 900)
    return ShotOut('spot', cam, world, ui, ui_follow=None)

def s08_drawn(t):
    td = T('drawn')
    fr, her, him = cast(t, -0.6, dict(mouth='laugh', happy=1), None, -0.85, dict(mouth='soft', blush=0.6, eye=1.1), dict(nu=60, nf=100, tor=8, ht=-6),
                        fr_expr=dict(mouth='grin', happy=1), him_held={'near': 'cup'})
    def world(c, t):
        cafe_world(c, t, fr, her, him)
        hh = head_of(him, t); floaty_hearts(c, t, hh[0], hh[1] - 80, td, 3, ease(prog(t, td, 0.3)))
    cam = (drift_zoom(t, 17.55, 1.0, 0.018), 545, 950)
    return ShotOut('cafe', cam, world, None)

def s09_locks(t):
    tl, tw = T('locks'), T('without')
    wob = 0.0
    for t0 in (tw + 0.05, tw + 0.7):
        u = prog(t, t0, 0.45)
        if 0 < u < 1: wob = math.sin(u * math.pi) * 1.75
    fr, her, him = cast(t, -0.55, dict(mouth='grin', happy=1), None, clamp(-0.85 + wob, -1, 0.9),
                        dict(mouth='soft', blush=0.6, eye=1.12, lift=0.3) if wob < 0.8 else dict(mouth='wavy', brow=0.8, blush=0.8),
                        dict(nu=60, nf=100, tor=8, ht=-6), fr_expr=dict(mouth='grin', happy=1), him_held={'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
        c.save(); c.set_dash([18, 14], -t * 60); c.move_to(hh[0] - 50, hh[1]); c.line_to(hr[0] + 50, hr[1])
        c.set_source_rgba(*hexc(AMBER)[:3], 0.85); c.set_line_width(4); c.stroke(); c.restore()
        r = lerp(240, 95, ease_out(prog(t, tl - 0.2, 0.35)))
        if t > tl - 0.2: reticle(c, hr[0], hr[1], r, t, 1.0)
        if t > tl: accent_banner(c, hr[0], hr[1] - 165, 'LOCKED', 34, AMBER, 1, spring(t, tl, 'small')); pulse_rings(c, hr[0], hr[1], t, tl, r0=90, r1=260, sep=50)
        if tw < t < tw + 1.3: utext(c, '!', hh[0] + 70, hh[1] - 100, 70, AMBER, 'Inter-Black', scale=spring(t, tw + 0.05, 'small'))
    cam = (drift_zoom(t, 19.6, 1.42, 0.02), 690, 1060)
    return ShotOut('cafe', cam, world, ui)

def s10_bias(t):
    tr, tb = T('researchers'), T('attentional')
    def world(c, t):
        h = Char('him', 0, 0, 1, 1); h.expr = dict(mouth='soft', blush=0.4, eye=1.05); h.look = -0.25
        h.bust(c, t, 540, 1240, 300)
    def ui(c, t):
        kicker_text(c, 'RESEARCHERS CALL IT', 540, 300, 26, alpha=pop_alpha(t, tr))
        accent_banner(c, 540, 390, 'ATTENTIONAL BIAS', 56, AMBER, 1, spring(t, tb - 0.05, 'banner'))
        if t > tb: pulse_rings(c, 540, 390, t, tb)
        progress_bar(c, 540, 520, 720, 0.97, 'FOCUS ON HER', t, tb + 0.25, status='EYE-TRACKING  ·  LOCKED')
    cam = (drift_zoom(t, 22.3, 1.0, 0.02), 540, 960)
    return ShotOut('closeup', cam, world, ui, refl=0)

def s11_face(t):
    tf, tm = T('face'), T('important')
    fr, her, him = cast(t, 0.75, dict(mouth='smile', blush=0.3), None, -0.85, dict(mouth='soft', blush=0.7, brow=0.2), dict(nu=60, nf=100, tor=8, ht=-6),
                        fr_expr=dict(mouth='smile'), fr_look=0.6, him_held={'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        hr = sx(head_of(her, t), cam)
        dim_overlay(c, hr[0], hr[1] + 30, 170, 0.75 * ease(prog(t, tf - 0.1, 0.35)))
        if t > tf: hl_ring(c, hr[0], hr[1], 92, t, 1.0)
        list_card(c, 540, 230, 640, 'HIS ATTENTION', [('your face', '97%'), ('his coffee', '2%'), ('the menu', '1%')], t, tf, hl=0, t_hl=tm, row_h=88)
    cam = (drift_zoom(t, 24.7, 1.22, 0.015), 600, 1040)
    return ShotOut('cafe', cam, world, ui)

def bust_pupils(t, pup, expr_extra=None):
    h = Char('him', 0, 0, 1, 1); h.look = 0
    e = dict(mouth='soft', iris=1, pupil=pup, eye=1.15, noblink=1, blush=0.3); e.update(expr_extra or {}); h.expr = e
    return h

def s12_pupils(t):
    tp, tb = T('pupils'), T('bigger')
    pup = keys(t, [(27.5, 0.12), (tb - 0.1, 0.12), (tb + 0.4, 0.85)], ease_out)
    def world(c, t): bust_pupils(t, pup).bust(c, t, 540, 860, 470)
    def ui(c, t):
        v = keys(t, [(tp, 0.25), (tb - 0.1, 0.25), (tb + 0.4, 0.85)], ease_out)
        progress_bar(c, 540, 200, 720, v, 'PUPIL SIZE', t, tp - 0.05, status='NORMAL' if v < 0.5 else 'DILATING…')
    cam = (drift_zoom(t, 27.5, 1.0, 0.012, beats=((tb - 0.05, 0.14, 0.45),)), 540, 900)
    return ShotOut('closeup', cam, world, ui, refl=0)

def s13_control(t):
    tc = T("can't")
    def world(c, t):
        h = bust_pupils(t, 0.95, dict(mouth='wavy', brow=0.8, blush=1.0)); h.bust(c, t, 540, 860, 470)
        sweat(c, 540 + 190, 860 - 150 + 50 * ease(prog(t, tc + 0.1, 0.8)), 30, pop(t, tc + 0.1))
    def ui(c, t):
        progress_bar(c, 540, 200, 720, 1.0, 'PUPIL SIZE', t, 30.4, status='OUT OF CONTROL', count_dur=0.01)
        if t > T('control'): accent_tag(c, 540, 1500, "CAN'T CONTROL IT", t, T('control') - 0.1, rot=-3)
    cam = (drift_zoom(t, 30.45, 1.2, 0.02), 540, 860)
    return ShotOut('closeup', cam, world, ui, refl=0)

def s14_replay(t):
    t0, t1 = 32.25, 34.8
    src = lerp(2.15, 4.4, ease(prog(t, t0 + 0.25, t1 - t0 - 0.4)))
    if t < t0 + 0.25: src = lerp(4.4, 2.15, prog(t, t0, 0.25))   # quick rewind
    o = s02_lookback(src)
    def world(c, tt): o.world(c, src)
    def ui(c, t):
        for y in range(0, H, 6):
            c.rectangle(0, y, W, 2); c.set_source_rgba(0, 0, 0, 0.16); c.fill()
        label_pill(c, 540, 230, 'REPLAY  02' if t > t0 + 0.25 else '◀◀ REWIND', t, t0, mono=True)
        utext(c, f'00:0{int(src)}:{int((src % 1) * 30):02d}', 1000, 1880, 24, '#8A8B90', 'JetBrainsMono-Bold', align='r')
        if t > T('why', 1):
            bubble(c, 540, 380, 'why did he look away?', 44, None, 'speech', 1.0, spring(t, T('why', 1), 'card'), prog(t, T('why', 1), 0.5), color='#1A1B20', hl={'away'})
    return ShotOut('cafe', o.cam, world, ui, grade=(0.92, 0.95, 1.05))

def s15_exposed(t):
    tc, te = T('caught'), T('exposed')
    bright = 0.35 + 0.65 * ease(prog(t, tc - 0.05, 0.1))
    raise_ = snap(prog(t, tc, 0.12))
    def world(c, t):
        h = standing('him', 540, 1, dict(nu=lerp(8, 140, raise_), nf=lerp(4, 170, raise_), fu=lerp(-6, -140, raise_), ff=lerp(-2, -170, raise_)), 0,
                     dict(mouth='o', lift=1, eye=1.2, blush=0.6) if t > tc else dict(mouth='flat', brow=0.4), s=1.3)
        h.draw(c, t)
        if t > tc: hp = head_of(h, t); sweat(c, hp[0] + 70, hp[1] - 50, 13, pop(t, tc + 0.15))
    def ui(c, t):
        dim_overlay(c, 540, 1150, 330, 0.85 * (1 - bright))
        label_pill(c, 540, 230, 'IN HIS HEAD', t, 34.85)
        stamp(c, 540, 470, 'EXPOSED', te - 0.06, t)
    cam = (drift_zoom(t, 34.8, 1.0, 0.012), 540, 930)
    return ShotOut('spot', cam, world, ui, shake=impact_shake(t, te - 0.02, 7))

def s16_voice(t):
    l1, l2, l3 = T("don't", 0), T('what', 0), T('just')
    cool = ease(prog(t, l3 + 0.3, 0.35))
    walk_t0 = 38.1
    x = min(780, 260 + 300 * (t - walk_t0))
    def world(c, t):
        stepping = x < 780
        h = Char('him', x, 0, CS, 1)
        if t < l3:
            h.pose = dict(BASE, nu=8, nf=20, ht=8); h.look = 0.6; h.expr = dict(mouth='wavy', brow=0.7) if t < l2 else dict(mouth='frown', brow=1.0)
            h.walk, h.walk_amp = ((x - 260) / 210.0, 1.0 if stepping else 0.0)
        else:
            h.pose = dict(BASE, nu=lerp(8, -25, cool), nf=lerp(20, 50, cool), tor=lerp(0, -6, cool), ht=lerp(8, -6, cool))
            h.look = 0.4; h.expr = dict(mouth='smirk', brow=-0.3) if cool > 0.5 else dict(mouth='flat')
        h.ground(FLOOR); h.draw(c, t)
        if t > l3 + 0.4: sparkle(c, x + 110, 980, 16 * pop(t, l3 + 0.4), 1)
    def ui(c, t):
        for i, (ts, txt, y) in enumerate(((l1, "Don't make it obvious.", 300), (l2, "What if she's not into me?", 440), (l3, 'Just play it cool.', 580))):
            if t < ts - 0.05: continue
            cur = (i == 2) or (t < [l2, l3, 99][i])
            bubble(c, 540, y, txt, 42, None, 'thought', 1.0 if cur else 0.4, spring(t, ts - 0.05, 'card'), prog(t, ts, 0.45), color='#1A1B20' if not cur else WHITE)
    cam = (drift_zoom(t, 38.1, 1.0, 0.012), 540 + 0.25 * (x - 540), 950)
    return ShotOut('street', cam, world, ui)

def s17_nothing(t):
    th = T('hide')
    def world(c, t):
        g = standing('him', 540, 1, dict(nu=35, nf=160, fu=-35, ff=-160) if t > th - 0.2 else dict(), 0, dict(mouth='smile', lift=0.3), s=1.3)
        g.draw(c, t)
    def ui(c, t):
        kicker_text(c, "A MAN WHO DOESN'T CARE", 540, 250, 26, alpha=pop_alpha(t, 41.9))
        accent_outline(c, 540, 340, 'NOTHING TO HIDE', 44, AMBER, 1, spring(t, th - 0.35, 'small'))
    cam = (drift_zoom(t, 41.85, 1.0, 0.015), 540, 930)
    return ShotOut('rooftop', cam, world, ui)

def s18_gaze(t):
    tg, ti = T('gaze'), T('ignores')
    def world(c, t):
        a = standing('him', 330, 1, dict(), 0, dict(mouth='flat', noblink=1, eye=1.1), s=1.15); a.draw(c, t)
        b = standing('him', 760, -1, dict(nu=60, nf=150), -0.5, dict(mouth='flat', gaze=-0.5), {'near': 'phone'}, s=1.15)
        b.d = -1; b.draw(c, t)
    def ui(c, t):
        accent_outline(c, 330, 520, 'HOLDS YOUR GAZE', 30, AMBER, 1, spring(t, tg - 0.15, 'small'))
        accent_outline(c, 760, 520, 'IGNORES YOU', 30, AMBER, 1, spring(t, ti - 0.1, 'small'))
        eye_icon(c, 330, 650, 1.3 * spring(t, tg, 'small'), 1)
    cam = (drift_zoom(t, 44.3, 1.0, 0.012), 545, 930)
    return ShotOut('corridor', cam, world, ui)

def s19_protect(t):
    ta, tp = T('away', 2), T('protect')
    away = snap(prog(t, ta - 0.03, 0.12))
    reveal = ease(prog(t, tp - 0.2, 0.3))
    pose = keys(t, [(47.3, dict(nu=60, nf=100, tor=8, ht=-6, fu=20, ff=40)), (ta - 0.03, dict(nu=60, nf=100, tor=8, ht=-6, fu=20, ff=40)),
                    (ta + 0.17, dict(nu=100, nf=168, tor=-4, ht=10, fu=20, ff=40)), (tp - 0.2, dict(nu=100, nf=168, tor=-4, ht=10, fu=20, ff=40)),
                    (tp + 0.15, dict(nu=100, nf=168, tor=-4, ht=10, fu=-30, ff=-5))], snap)
    fr, her, him = cast(t, 0.8, dict(mouth='smile'), None, lerp(-0.85, 0.9, away),
                        dict(mouth='soft', blush=0.6) if away < 0.5 else dict(mouth='wavy', brow=0.8, blush=0.9), pose,
                        him_held={'near': 'cup', 'far': 'heart'} if reveal > 0 else {'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        if reveal > 0:
            hp = sx(him.joints(t)['far_h'], cam)
            hl_ring(c, hp[0], hp[1] - 10, 80, t, reveal)
            accent_banner(c, 640, 330, 'PROTECTING THIS', 40, AMBER, 1, spring(t, tp, 'banner'))
            pulse_rings(c, hp[0], hp[1], t, tp + 0.05, r0=80, r1=300, sep=50)
    cam = (drift_zoom(t, 47.3, 1.35, 0.015, beats=((tp - 0.25, 0.25, 0.45),)), 820, 1060)
    return ShotOut('cafe', cam, world, ui)

def s20_test(t):
    tt, tc, td = T('test'), T('catch', 3), T("don't", 1)
    hl = keys(t, [(50.6, 0.9), (tc, 0.9), (tc + 0.15, -0.85)], snap)
    fr, her, him = cast(t, 0.85, dict(mouth='smirk', brow=-0.4) if t > tt else dict(mouth='soft'), None, hl,
                        dict(mouth='o' if t > tc + 0.2 else 'flat', lift=0.8, blush=0.5), dict(nu=60, nf=100, tor=4),
                        fr_expr=dict(mouth='smile'), fr_look=0.6, him_held={'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        accent_banner(c, 540, 300, 'THE 2-SECOND TEST', 46, AMBER, 1, spring(t, tt - 0.15, 'banner'))
        if t > td:
            hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
            c.save(); c.set_dash([16, 12], t * 50); c.move_to(hr[0] + 50, hr[1]); c.line_to(hh[0] - 50, hh[1])
            c.set_source_rgba(*hexc(AMBER)[:3], 1); c.set_line_width(5); c.stroke(); c.restore()
            accent_tag(c, (hr[0] + hh[0]) / 2, (hr[1] + hh[1]) / 2 - 90, "DON'T LOOK AWAY", t, td, rot=2)
    cam = (drift_zoom(t, 50.65, 1.12, 0.012), 650, 1010)
    return ShotOut('cafe', cam, world, ui)

def s21_hold(t):
    ts, t2 = T('smile'), T('two')
    fr, her, him = cast(t, 0.85, dict(mouth='grin', blush=0.4), None, -0.85, dict(mouth='flat', lift=0.9, blush=0.9, eye=1.1, noblink=1),
                        dict(nu=60, nf=100, tor=4), fr_expr=dict(mouth='smile'), fr_look=0.6, him_held={'near': 'cup'})
    def world(c, t): cafe_world(c, t, fr, her, him)
    def ui(c, t):
        hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
        c.save(); c.set_dash([16, 12], t * 50); c.move_to(hr[0] + 50, hr[1]); c.line_to(hh[0] - 50, hh[1])
        c.set_source_rgba(*hexc(AMBER)[:3], 1); c.set_line_width(5 + 2 * math.sin(t * 8)); c.stroke(); c.restore()
        frac = prog(t, t2 - 0.3, 1.0)
        timer_ring(c, 540, 420, 90, frac, f'{min(2, 2 * frac):.1f}s', spring(t, ts, 'small'))
    cam = (drift_zoom(t, 53.85, 1.42, 0.02), 690, 1060)
    return ShotOut('cafe', cam, world, ui)

def s22_ifhe(t):
    t1, t2 = T('smiles'), T('awkward')
    if t < t2: hexpr = dict(mouth='grin', blush=0.6) if t >= t1 else dict(mouth='flat', lift=0.6)
    else: hexpr = dict(mouth='wavy', blush=1.0, brow=0.6)
    scratch = sine_io(prog(t, t2 - 0.05, 0.23))
    pose = dict(nu=lerp(60, 155, scratch), nf=lerp(100, 245, scratch), tor=4, ht=6 * scratch)
    fr, her, him = cast(t, 0.8, dict(mouth='smile', blush=0.3), None, -0.85, hexpr, pose,
                        him_held={} if scratch > 0.2 else {'near': 'cup'}, fr_look=0.6, fr_expr=dict(mouth='smile'))
    def world(c, t):
        cafe_world(c, t, fr, her, him)
        if t > t2: hh = head_of(him, t); sweat(c, hh[0] + 48, hh[1] - 40, 10, pop(t, t2 + 0.1))
    def ui(c, t):
        card(c, 230, 230, 620, 300, 1.0, spring(t, 56.1, 'card'))
        kicker_text(c, 'IF HE…', 290, 285, 24, align='l')
        for i, (ts, lab) in enumerate(((t1, 'smiles back'), (t2, 'gets awkward'), (T('suddenly'), 'finds a reason to talk'))):
            check_row(c, 300, 350 + i * 64, lab, prog(t, ts, 0.25) if t >= ts else 0, 1.0, 36)
    cam = (drift_zoom(t, 56.1, 1.2, 0.015), 700, 1020)
    return ShotOut('cafe', cam, world, ui)

def s23_answer(t):
    tr, ta = T('reason'), T('answer')
    stand = ease(prog(t, 58.7, 0.3))
    v = 330.0; x0, x1 = X_HIM, 640
    walk_t0 = 59.0
    x = max(x1, x0 - v * max(0, t - walk_t0))
    walking = walk_t0 <= t and x > x1
    if t < walk_t0:
        fr, her, him = cast(t, 0.8, dict(mouth='soft', lift=0.5), None, -0.85, dict(mouth='smile', blush=0.8), dict(nu=70, nf=110), him_stand=stand,
                            him_held={'near': 'coffees'}, fr_look=0.6, fr_expr=dict(mouth='smile'))
    else:
        fr, her, him = cast(t, 0.8, dict(mouth='grin', happy=1 if t > ta else 0, blush=0.5), None, -0.85, dict(mouth='smile', blush=0.8), dict(nu=70, nf=110),
                            him_x=x, him_walk=((x0 - x) / 200.0, 1.0 if walking else 0.0), him_held={'near': 'coffees'}, fr_look=0.6, fr_expr=dict(mouth='smile'))
    def world(c, t):
        cafe_world(c, t, fr, her, him, him_seat=True)
        if t > ta:
            hr = head_of(her, t); hh = head_of(him, t)
            heart(c, (hr[0] + hh[0]) / 2, min(hr[1], hh[1]) - 110 - 20 * ease(prog(t, ta, 1)), 26 * pop(t, ta, 0.35))
    def ui(c, t):
        if t > ta: accent_banner(c, 540, 330, "THAT'S YOUR ANSWER", 46, AMBER, 1, spring(t, ta - 0.05, 'banner')); pulse_rings(c, 540, 330, t, ta)
    cam = (drift_zoom(t, 58.7, 1.15, 0.012), 640 + 0.3 * (x - 640), 1010)
    return ShotOut('cafe', cam, world, ui)

def s24_send(t):
    tf, tb = T('friend'), T('but', 2)
    def world(c, t):
        fr = Char('friend', 560, 0, CS, -1); fr.pose = dict(SIT, nu=35, nf=150, fu=20, ff=40, ht=8); fr.look = -0.2
        fr.expr = dict(mouth='wavy', brow=0.8) if t > tb else dict(mouth='flat', brow=0.3)
        fr.held = {'near': 'phone'}; fr.y = FLOOR - 108; fr.draw(c, t)
    def ui(c, t):
        sent = t > tf + 0.4
        list_card(c, 540, 220, 680, 'SEND TO', [('bestie', 'Sent' if sent else 'Send'), ('mia', 'Send'), ('chloe', 'Send')], t, 61.35,
                  hl=0, t_hl=tf, kind='avatar', row_h=92)
        if t > tb - 0.1:
            bubble(c, 540, 760, 'but does he like me??', 44, (560, 1000), 'speech', 1.0, spring(t, tb - 0.1, 'card'), prog(t, tb - 0.05, 0.45), hl={'like'})
    cam = (drift_zoom(t, 61.3, 1.0, 0.015), 560, 960)
    return ShotOut('bedroom', cam, world, ui)

def dinner_world(c, t, laugh_rate=2.2):
    laugh = int(t * laugh_rate) % 3 != 0
    him = seated('him', 400, 1, dict(nu=62, nf=105), 0.7, dict(mouth='laugh' if laugh else 'grin', happy=1 if laugh else 0, blush=0.5))
    her = seated('her', 680, -1, dict(nu=58, nf=100), -0.7, dict(mouth='laugh', happy=1, blush=0.4))
    him.draw(c, t); her.draw(c, t)
    dinner_table(c, 540, FLOOR, 0.92)
    return him, her

def s25_sure(t):
    tc, ts = T('confused'), T('sure')
    def world(c, t):
        dinner_world(c, t)
        floaty_hearts(c, t, 540, 1000, 64.5, 3, 0.9)
    def ui(c, t):
        if t > tc - 0.1:
            if t < ts - 0.12: label_pill(c, 540, 830, "HE'S NOT CONFUSED", t, tc - 0.1)
        if t > ts - 0.12:
            title_card(c, t, '', "HE'S SURE.", '', t_in=ts - 0.12)
            pulse_rings(c, 540, 300, t, ts)
    cam = (drift_zoom(t, 64.45, 1.3, 0.012, beats=((T('looking') - 0.1, -0.2, 0.8),)), 540, 1060)
    return ShotOut('restaurant', cam, world, ui)

def s26_cta(t):
    tc, tk = T('comment'), T('caught', 1)
    def world(c, t): dinner_world(c, t, 1.6)
    def ui(c, t):
        comment_bar(c, 540, 330, t, tc - 0.1, 'caught him', t_type=tk - 0.05, cps=14, t_send=tk + 0.75)
        for i in range(5):
            ts_ = tk + 0.9 + i * 0.16
            chip(c, [270, 800, 330, 760, 540][i], [500, 540, 640, 680, 770][i], ['caught him', 'felt this', 'caught him', 'so true', 'caught him'][i], t, ts_)
    cam = (drift_zoom(t, 68.85, 1.04, 0.01), 540, 1000)
    return ShotOut('restaurant', cam, world, ui)

SHOTS = [Shot(0.0, s01_hook), Shot(T('but'), s02_lookback), Shot(TI(17) - 0.06, s03_once), Shot(TI(26) - 0.06, s04_twice, xf=0),
         Shot(T('overthinking') - 0.12, s05_overthink), Shot(T('most') - 0.1, s06_think), Shot(T('but', 1) - 0.06, s07_opposite),
         Shot(T('when') - 0.06, s08_drawn), Shot(T('his') - 0.05, s09_locks, xf=0), Shot(T('researchers') - 0.06, s10_bias),
         Shot(TI(77) - 0.06, s11_face), Shot(TI(87) - 0.04, s12_pupils), Shot(TI(98) - 0.04, s13_control, xf=0),
         Shot(T('so') - 0.06, s14_replay), Shot(T('because') - 0.06, s15_exposed), Shot(T("don't") - 0.1, s16_voice),
         Shot(TI(139) - 0.06, s17_nothing), Shot(TI(148) - 0.06, s18_gaze), Shot(T("it's", 2) - 0.06, s19_protect),
         Shot(T('wanna') - 0.06, s20_test), Shot(T('smile') - 0.06, s21_hold), Shot(TI(187) - 0.06, s22_ifhe),
         Shot(T('reason') - 0.5, s23_answer), Shot(T('send') - 0.06, s24_send), Shot(TI(218) - 0.06, s25_sure),
         Shot(T('comment') - 0.06, s26_cta)]

BGS = {'cafe': cafe_bg, 'spot': lambda: spotlight_bg(540), 'bedroom': bedroom_bg, 'street': street_bg, 'rooftop': rooftop_bg,
       'corridor': corridor_bg, 'restaurant': restaurant_bg, 'closeup': closeup_bg}
EP = episode.Episode(SHOTS, BGS, CAPTION, FLOOR, END)
render = EP.render

if __name__ == '__main__':
    episode.main(EP, END, EP_DIR, sys.argv)
