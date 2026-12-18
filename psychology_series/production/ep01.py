"""EP01 "Why he stares at you when you're not looking": shot list + acting, synced to words.json."""
import json, math, os, sys
import numpy as np, cairo, cv2
sys.path.insert(0, os.path.dirname(__file__))
from engine import *
from sets import cafe_bg, dark_bg, FLOOR
from ui import *
from comp import frame

EP = os.environ.get('EP_DIR', '/tmp/claude-0/s/364516040362/scratchpad/ep1')
WORDS = json.load(open(f'{EP}/words.json'))
CHUNKS = build_chunks(WORDS)
END = WORDS[-1]['t'] + 1.35

def T(word, k=0):
    n = 0
    for w in WORDS:
        if w['w'].lower().strip('.,?!"') == word:
            if n == k: return w['t']
            n += 1
    raise KeyError(word)

CS = 1.2
SEAT = FLOOR - 112 * CS
BG = {}
def bg(name):
    if name not in BG:
        BG[name] = {'cafe': cafe_bg, 'dark': lambda: dark_bg(None),
                    'stage': lambda: dark_bg(540, 1.0),
                    'cafe_dim': lambda: cafe_bg(0.55)}[name]()
    return BG[name]

# ------------------------------------------------------------------ café cast
def cast(t, her_look=-0.6, her_expr=None, her_pose=None, him_look=-0.85, him_expr=None, him_pose=None,
         fr_expr=None, fr_pose=None, fr_look=0.6, him_x=905, him_walk=None, her_held=None, him_held=None, fr_held=None,
         him_stand=0.0):
    fr = Char('friend', 125, SEAT - 6, CS, 1); fr.pose = dict(SIT, **(fr_pose or dict(nu=40, nf=95)))
    fr.look = fr_look; fr.expr = fr_expr or dict(mouth='laugh', happy=1); fr.held = fr_held if fr_held is not None else {'near': 'cup'}
    her = Char('her', 470, SEAT - 6, CS, -1); her.pose = dict(SIT, **(her_pose or dict(nu=55, nf=105, fu=20, ff=40)))
    her.look = her_look; her.expr = her_expr or dict(mouth='grin', happy=1); her.held = her_held or {}
    him = Char('him', him_x, SEAT - 6, CS, -1)
    if him_walk is not None:  # standing / walking
        him.pose = dict(BASE, **(him_pose or {})); him.walk, him.walk_amp = him_walk; him.ground(FLOOR)
    elif him_stand > 0:
        sp = dict(SIT, **(him_pose or {})); st = dict(BASE, **(him_pose or {}))
        him.pose = {k: lerp(sp[k], st[k], him_stand) for k in sp}; him.y = lerp(SEAT - 6, FLOOR - 154 * CS, him_stand)
    else:
        him.pose = dict(SIT, **(him_pose or dict(nu=55, nf=100, tor=6)))
    him.look = him_look; him.expr = him_expr or dict(mouth='soft', blush=0.5, brow=0.3)
    him.held = him_held if him_held is not None else {'near': 'cup'}
    return fr, her, him

def cafe_world(c, t, fr, her, him, him_table=True, extra=None):
    chair(c, 125, FLOOR, CS, 1); chair(c, 470, FLOOR, CS, -1)
    if him.walk_amp == 0 and him.y > FLOOR - 160 * CS + 10: chair(c, 905, FLOOR, CS, -1)
    else: chair(c, 905, FLOOR, CS, -1)
    fr.draw(c, t); her.draw(c, t)
    ty = table(c, 298, FLOOR, CS)
    cup(c, 330, ty - 14, CS); steam(c, 330, ty - 34, t)
    him.draw(c, t)
    if him_table:
        ty2 = table(c, 740, FLOOR, CS)
        if him.held.get('near') != 'cup': cup(c, 760, ty2 - 14, CS); steam(c, 760, ty2 - 34, t + 0.4)
    if extra: extra(c, t)

def sx(p, cam):  # world -> screen
    z, cx, cy = cam; return (W / 2 + z * (p[0] - cx), H / 2 + z * (p[1] - cy))

def head_of(ch, t): return ch.joints(t)['head']

def floaty_hearts(c, t, x, y, t0, n=3, a=1.0):
    for i in range(n):
        u = ((t - t0) * 0.45 + i / n) % 1
        heart(c, x + math.sin((t + i) * 2.2) * 18 + (i - 1) * 26, y - u * 120, 10 + 3 * (i % 2), CORAL, a * math.sin(u * math.pi))

# ------------------------------------------------------------------ scenes
def s01_hook(t, ui=True):
    t_look = T('back'); t_away = T('looks')
    hl = keys(t, [(0, -0.85), (t_away - 0.05, -0.85), (t_away + 0.12, 0.9)])
    him_pose = keys(t, [(0, dict(nu=55, nf=100, tor=8, ht=-6)), (t_away - 0.05, dict(nu=55, nf=100, tor=8, ht=-6)),
                        (t_away + 0.2, dict(nu=100, nf=168, tor=-4, ht=8))])
    him_expr = dict(mouth='soft', blush=0.6, brow=0.3) if t < t_away else dict(mouth='wavy', brow=0.7, blush=0.8, gaze=0.6)
    her_l = keys(t, [(0, -0.6), (t_look - 0.1, -0.6), (t_look + 0.15, 0.8)])
    her_expr = dict(mouth='grin', happy=1) if t < t_look else dict(mouth='soft', lift=0.6)
    fr, her, him = cast(t, her_l, her_expr, None, hl, him_expr, him_pose)
    def extra(c, t):
        hh = head_of(him, t)
        if t < t_away: floaty_hearts(c, t, hh[0], hh[1] - 70, 0, 3, win(t, 0.4, t_away, 0.3, 0.15))
        else:
            sweat(c, hh[0] + 50, hh[1] - 40 + 18 * ease(prog(t, t_away, 0.6)), 11, pop(t, t_away + 0.1))
        if t > t_away + 0.35:
            hr = head_of(her, t); draw_text(c, '?', hr[0] + 6, hr[1] - 92, 60, WHITE, 'Black', scale=pop(t, t_away + 0.35))
    cam = (keys(t, [(0, 1.06), (4.5, 1.16)]), 560, 1060)
    def world(c, t): cafe_world(c, t, fr, her, him, extra=extra)
    def uifn(c, t):
        a = win(t, 0.0, 4.4, 0.01, 0.25)
        draw_text(c, 'HIS MIND, DECODED', 540, 262, 30, '#A6AFD2', 'Bold', alpha=a, track=7)
        draw_text(c, 'WHY HE STARES', 540, 345, 86, WHITE, 'Black', alpha=a, scale=lerp(1.0, 1.03, prog(t, 0, 4.4)))
        draw_text(c, "WHEN YOU'RE NOT LOOKING", 540, 437, 60, AMBER, 'Black', alpha=a)
        c.rectangle(500, 486, 80, 6); c.set_source_rgba(*hexc(AMBER)[:3], a); c.fill()
    return 'cafe', cam, world, (uifn if ui else None)

def s02_caught(t):
    t1, t2, tr = T('once'), T('twice'), T('random')
    tov = T('overthinking')
    her_l = keys(t, [(4.4, 0.8), (6.0, 0.8), (6.3, -0.2), (t2 - 0.2, -0.2), (t2, 0.85)])
    shrug = keys(t, [(tr - 0.15, 0.0), (tr + 0.1, 1.0), (t2 - 0.3, 1.0), (t2, 0.0)])
    her_pose = {k: lerp(a, b, shrug) for (k, a), b in zip(dict(nu=55, nf=105, fu=20, ff=40).items(), dict(nu=40, nf=165, fu=-35, ff=-160).values())}
    worry = t >= tov
    her_expr = (dict(mouth='flat', lift=0.5) if t < t2 else dict(mouth='o', lift=1.0)) if not worry else dict(mouth='wavy', brow=0.8)
    him_l = keys(t, [(4.4, 0.9), (t2 - 0.4, 0.9), (t2 - 0.25, -0.8), (t2 + 0.05, -0.8), (t2 + 0.2, 0.9)])
    fr, her, him = cast(t, her_l, her_expr, her_pose, him_l, dict(mouth='wavy', brow=0.7, blush=0.8), dict(nu=100, nf=168, tor=-4, ht=8))
    cam = (keys(t, [(4.45, 1.2), (10.8, 1.42)]), 640, 1040)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        hp = sx(head_of(her, t), cam)
        n = 1 if t < t2 else 2
        sc = pop(t, t1) if t < t2 else 1 + 0.25 * (1 - ease(prog(t, t2, 0.3)))
        pill(c, 540, 300, f'CAUGHT HIM  x{n}', 38, AMBER, win(t, t1, 10.9, 0.15, 0.2), sc)
        scribble(c, hp[0], hp[1] - 190, 95, t, ease(prog(t, tov, 0.7)), win(t, tov, 10.9, 0.1, 0.2))
        for i, ts in enumerate([T('every'), T('single'), T('glance')]):
            ang = -2.4 + i * 0.75
            eye_icon(c, hp[0] + math.cos(ang) * 210, hp[1] - 190 + math.sin(ang) * 130 + 60, 1.2 * pop(t, ts), win(t, ts, 10.9, 0.05, 0.2))
    return 'cafe', cam, world, uifn

def mini_him(c, x, y, s, expr, t, look=0.0):
    h = Char('him', x, y, 2.6, 1); h.pose = dict(BASE); h.look = look; h.expr = expr
    j = h.joints(t); h.y += (y - 150) - j['head'][1]; j = h.joints(t)
    c.save(); c.rectangle(x - 260, y - 420, 520, 420); c.clip()
    h.limb(c, [j['sh'], add(j['sh'], (0, 200))], 78); h.headdraw(c, t, j); c.restore()

def s03_think(t):
    tj, tb = T('judging'), T('bored')
    her_expr = dict(mouth='wavy', brow=0.9) if t < tb else dict(mouth='frown', brow=1.0)
    fr, her, him = cast(t, 0.3, her_expr, dict(nu=150, nf=215, fu=20, ff=40), 0.9, dict(mouth='flat'))
    cam = (keys(t, [(10.85, 1.75), (14.7, 1.9)]), 470, 930)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        hp = sx(head_of(her, t), cam)
        a = win(t, 11.0, 14.65, 0.2, 0.15); sc = pop(t, 11.0, 0.35)
        if a <= 0: return
        bx, by, bw, bh = 280, 250, 560, 500
        c.save(); scale_about(c, bx + bw / 2, by + bh, sc)
        glass(c, bx, by, bw, bh, 60, a)
        for i, r in enumerate((26, 18, 12)):
            c.arc(lerp(bx + 170, hp[0] + 30, (i + 1) / 4), lerp(by + bh + 20, hp[1] - 80, (i + 1) / 4), r, 0, 7)
            c.set_source_rgba(*hexc('#1E2648')[:3], 0.9 * a); c.fill()
        c.restore()
        if t < tj: return
        if t < tb:
            draw_text(c, 'JUDGING ME?', bx + bw / 2, by + 70, 44, AMBER, 'Black', alpha=a * ease(prog(t, tj, 0.2)), track=3)
            c.save(); c.push_group(); mini_him(c, bx + bw / 2, by + bh - 40, 1.25, dict(mouth='frown', squint=0.7, brow=-0.8), t, 0.0); c.pop_group_to_source(); c.paint_with_alpha(a * ease(prog(t, tj, 0.2))); c.restore()
        else:
            draw_text(c, 'BORED OF ME?', bx + bw / 2, by + 70, 44, AMBER, 'Black', alpha=a * ease(prog(t, tb, 0.2)), track=3)
            c.save(); c.push_group(); mini_him(c, bx + bw / 2, by + bh - 40, 1.25, dict(mouth='yawn', closed=1), t, 0.0); c.pop_group_to_source(); c.paint_with_alpha(a * ease(prog(t, tb, 0.2))); c.restore()
            for i in range(3):
                u = ((t - tb) * 0.8 + i / 3) % 1
                draw_text(c, 'z', bx + bw / 2 + 90 + u * 70, by + 230 - u * 110 - i * 8, 30 + i * 8, '#9AA4C8', 'Black', alpha=a * math.sin(u * math.pi))
    return 'cafe', cam, world, uifn

def s04_opposite(t):
    tp, to = T('psychology'), T('opposite')
    flip = prog(t, to - 0.18, 0.36)
    def world(c, t):
        expr = dict(mouth='flat', lift=0.3) if flip < 0.5 else dict(mouth='smile', blush=0.9, brow=0.3)
        h = Char('him', 540, FLOOR, 1.5, 1); h.pose = dict(BASE, nu=10, fu=-10); h.look = 0; h.expr = expr; h.ground(FLOOR); h.draw(c, t)
        if flip >= 0.5:
            hp = h.joints(t)['head']; floaty_hearts(c, t, hp[0], hp[1] - 90, to, 3, ease(prog(t, to, 0.3)))
    def uifn(c, t):
        a = win(t, 14.6, 17.55, 0.2, 0.15)
        draw_text(c, 'PSYCHOLOGY SAYS', 540, 300, 34, '#A6AFD2', 'Bold', alpha=a * ease(prog(t, tp, 0.25)), track=7)
        sx_ = abs(math.cos(flip * math.pi)) if 0 < flip < 1 else 1.0
        w, h = 720, 250; x, y = 540 - w / 2, 360
        c.save(); c.translate(540, y + h / 2); c.scale(max(sx_, 0.02), 1); c.translate(-540, -(y + h / 2))
        glass(c, x, y, w, h, 40, a, AMBER, 0.9 if flip >= 0.5 else 0.0)
        if flip < 0.5:
            draw_text(c, 'JUDGING YOU', 540, y + 85, 54, '#9AA4C8', 'Black', alpha=a)
            draw_text(c, 'BORED', 540, y + 168, 54, '#9AA4C8', 'Black', alpha=a)
            for yy, ww in ((y + 85, 360), (y + 168, 190)):
                k = ease(prog(t, tp + 0.4, 0.35))
                c.rectangle(540 - ww / 2, yy - 3, ww * k, 7); c.set_source_rgba(*hexc(CORAL)[:3], a); c.fill()
        else:
            draw_text(c, 'THE OPPOSITE', 540, y + 92, 74, AMBER, 'Black', alpha=a)
            draw_text(c, "he's drawn to you", 540, y + 176, 44, WHITE, 'ExtraBold', alpha=a * ease(prog(t, to + 0.2, 0.3)))
        c.restore()
        if flip >= 0.5:
            r = 120 + 500 * ease_out(prog(t, to, 0.6))
            c.arc(540, y + h / 2, r, 0, 7); c.set_source_rgba(*hexc(AMBER)[:3], 0.5 * (1 - prog(t, to, 0.6))); c.set_line_width(6); c.stroke()
    return 'stage', (1.0, 540, 960), world, uifn

def s05_lock(t):
    tl, tw_, tb = T('locks'), T('without'), T('attentional')
    # he tries to look away but snaps back
    wob = 0.0
    for t0 in (tw_ + 0.05, tw_ + 0.75):
        u = prog(t, t0, 0.55)
        if 0 < u < 1: wob = math.sin(u * math.pi) * 1.7
    hl = clamp(-0.85 + wob, -1, 0.9)
    fr, her, him = cast(t, -0.5, dict(mouth='grin', happy=1), None, hl, dict(mouth='soft', blush=0.6, eye=1.15, lift=0.4), dict(nu=55, nf=100, tor=8, ht=-6),
                        fr_expr=dict(mouth='grin', happy=1))
    cam = (keys(t, [(17.5, 1.3), (24.6, 1.42)]), 690, 1050)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
        a = win(t, 17.7, 24.6, 0.3, 0.15)
        # sight line
        k = ease(prog(t, 17.7, 0.6))
        if a > 0:
            c.save(); c.set_dash([18, 14], -t * 60); c.move_to(hh[0] - 20, hh[1]); c.line_to(lerp(hh[0], hr[0] + 30, k), lerp(hh[1], hr[1], k))
            c.set_source_rgba(*hexc(AMBER)[:3], 0.85 * a); c.set_line_width(5); c.stroke(); c.restore()
        r = lerp(260, 88, ease_out(prog(t, tl - 0.25, 0.4)))
        reticle(c, hr[0], hr[1], r, t, win(t, tl - 0.25, 24.6, 0.15, 0.15))
        if t > tl: pill(c, hr[0], hr[1] - 150, 'LOCKED', 30, AMBER, win(t, tl, 24.6, 0.1, 0.15), pop(t, tl), solid=True)
        pill(c, 540, 330, 'ATTENTIONAL BIAS', 44, AMBER, win(t, tb - 0.1, 24.65, 0.12, 0.15), pop(t, tb - 0.1), kicker='RESEARCHERS CALL IT')
        if tw_ < t < tw_ + 1.4:
            draw_text(c, '!', hh[0] + 60, hh[1] - 90, 64, AMBER, 'Black', scale=pop(t, tw_ + 0.1))
    return 'cafe', cam, world, uifn

def s06_spotlight(t):
    tf, tm = T('face'), T('important')
    fr, her, him = cast(t, 0.75, dict(mouth='smile', blush=0.3), None, -0.85, dict(mouth='soft', blush=0.7, brow=0.3), dict(nu=55, nf=100, tor=8, ht=-6),
                        fr_expr=dict(mouth='smile'), fr_look=0.6)
    cam = (keys(t, [(24.6, 1.42), (27.45, 1.55)]), 640, 1050)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        hr = sx(head_of(her, t), cam)
        a = ease(prog(t, tf - 0.1, 0.5))
        dim_overlay(c, hr[0], hr[1] + 40, 190, a)
        c.arc(hr[0], hr[1], 95 + 6 * math.sin(t * 4), 0, 7); c.set_source_rgba(*hexc(AMBER)[:3], 0.9 * a); c.set_line_width(5); c.stroke()
        if t > tm - 0.1:
            pill(c, hr[0], hr[1] - 160, 'No. 1 PRIORITY', 30, AMBER, 1, pop(t, tm - 0.1), solid=True)
        for i, (lab, x, y) in enumerate((('phone', 180, 560), ('menu', 860, 600), ('music', 240, 820), ('people', 830, 830))):
            ts = tf + 0.15 + i * 0.2
            al = win(t, ts, 27.45, 0.15, 0.15) * 0.8
            if al > 0:
                draw_text(c, lab, x, y, 34, '#7D86A8', 'ExtraBold', alpha=al, scale=pop(t, ts))
                k = ease(prog(t, ts + 0.25, 0.25)); ww = text_w(lab, 34, 'ExtraBold')
                c.rectangle(x - ww / 2, y - 2, ww * k, 4); c.set_source_rgba(*hexc('#7D86A8')[:3], al); c.fill()
    return 'cafe', cam, world, uifn

def s07_pupils(t):
    tp, tb, tc = T('pupils'), T('bigger'), T("can't")
    pup = keys(t, [(27.4, 0.15), (tb - 0.1, 0.15), (tb + 0.45, 0.85), (tc, 0.95)], ease_out)
    shake = math.sin(t * 60) * 3 * win(t, tc, 32.2, 0.05, 0.1)
    def world(c, t):
        h = Char('him', 540 + shake, 0, 6.2, 1); h.pose = dict(BASE); h.look = 0
        h.expr = dict(mouth='soft' if t < tc else 'wavy', iris=1, pupil=pup, eye=1.15, noblink=1, blush=keys(t, [(tb, 0.2), (tc + 0.4, 1.0)]),
                      brow=0.2 if t < tc else 0.7)
        j = h.joints(t); h.y += 900 - j['head'][1]; j = h.joints(t)
        hx, hy = j['head']
        # sweater bust
        c.move_to(hx - 420, H + 20); c.curve_to(hx - 400, hy + 330, hx - 260, hy + 280, hx, hy + 280)
        c.curve_to(hx + 260, hy + 280, hx + 400, hy + 330, hx + 420, H + 20); c.close_path()
        g = cairo.LinearGradient(0, hy + 280, 0, H); g.add_color_stop_rgb(0, *hexc('#34407A')[:3]); g.add_color_stop_rgb(1, *hexc('#1A2148')[:3])
        c.set_source(g); c.fill()
        c.move_to(hx - 90, hy + 284); c.curve_to(hx - 60, hy + 340, hx + 60, hy + 340, hx + 90, hy + 284)
        c.set_source_rgba(*hexc(AMBER)[:3], 0.9); c.set_line_width(10); c.stroke()
        h.limb(c, [(hx, hy + 200), (hx, hy + 300)], 120)
        h.headdraw(c, t, j)
        if t > tc:
            hp = h.joints(t)['head']; sweat(c, hp[0] + 220, hp[1] - 120 + 60 * ease(prog(t, tc + 0.1, 0.8)), 34, pop(t, tc + 0.1))
    def uifn(c, t):
        a = win(t, tp - 0.05, 32.2, 0.2, 0.15)
        x, y, w, h = 190, 250, 700, 190
        card(c, x, y, w, h, a, pop(t, tp - 0.05))
        draw_text(c, 'PUPIL SIZE', x + 40, y + 52, 32, '#A6AFD2', 'Black', 'l', a, track=5, shadow=False)
        frac = keys(t, [(tp, 0.28), (tb - 0.1, 0.28), (tb + 0.45, 0.82), (tc, 0.9), (tc + 0.5, 1.12)], ease_out)
        bx, by, bw, bh = x + 40, y + 100, w - 80, 34
        rrect(c, bx, by, bw, bh, bh / 2); c.set_source_rgba(1, 1, 1, 0.12 * a); c.fill()
        fw = bw * min(frac, 1.12)
        rrect(c, bx, by, fw, bh, bh / 2)
        g = cairo.LinearGradient(bx, 0, bx + bw, 0); g.add_color_stop_rgb(0, *hexc('#FFD27A')[:3]); g.add_color_stop_rgb(1, *hexc(AMBER_D)[:3])
        c.set_source(g); c.paint_with_alpha(0) if a <= 0 else c.fill()
        lab = 'NORMAL' if frac < 0.6 else ('BIGGER' if frac < 1.0 else 'OUT OF CONTROL')
        draw_text(c, lab, x + w - 40, y + 52, 32, AMBER if frac >= 0.6 else WHITE, 'Black', 'r', a, track=3, shadow=False)
        if frac > 1.0:
            glow_dot(c, bx + fw, by + bh / 2, 90, AMBER, a * (0.6 + 0.4 * math.sin(t * 20)))
    return 'dark', (1.0, 540, 960), world, uifn

def s08_rewind(t):
    # replay the hook look-away with a VHS look
    u = prog(t, 32.17, T('second', 1) - 32.17 + 0.6)
    src_t = lerp(2.3, 4.3, ease(u))
    key, cam, world, _ = s01_hook(src_t, ui=False)
    def world2(c, tt): world(c, src_t)
    def uifn(c, t):
        a = win(t, 32.17, 34.75, 0.1, 0.1)
        for y in range(0, H, 6):
            c.rectangle(0, y, W, 2); c.set_source_rgba(0, 0, 0, 0.18 * a); c.fill()
        blink = 1 if int(t * 3) % 2 == 0 else 0.4
        pill(c, 540, 300, 'REPLAY', 36, AMBER, a * blink, 1, dot=True)
        draw_text(c, 'why did he look away?', 540, 400, 44, WHITE, 'ExtraBold', alpha=a * ease(prog(t, T('why', 1), 0.3)))
    return 'cafe', cam, world2, uifn

def s09_exposed(t):
    tc, te = T('caught'), T('exposed')
    bright = 0.25 + 0.75 * ease(prog(t, tc - 0.05, 0.12))
    raise_ = ease(prog(t, tc, 0.2))
    def world(c, t):
        h = Char('him', 540, FLOOR, 1.7, 1)
        h.pose = dict(BASE, nu=lerp(8, 140, raise_), nf=lerp(4, 170, raise_), fu=lerp(-6, -140, raise_), ff=lerp(-2, -170, raise_))
        h.look = 0; h.expr = dict(mouth='o', lift=1, eye=1.2, blush=0.6) if t > tc else dict(mouth='flat', brow=0.4)
        h.ground(FLOOR); h.draw(c, t)
        if t > tc: hp = h.joints(t)['head']; sweat(c, hp[0] + 95, hp[1] - 60, 16, pop(t, tc + 0.15))
    def uifn(c, t):
        # spotlight snap
        dim_overlay(c, 540, 1050, 260 + 60 * bright, 1.0 - 0.45 * bright)
        draw_text(c, 'IN HIS HEAD', 540, 300, 34, '#A6AFD2', 'Bold', alpha=win(t, 34.8, 37.2, 0.2, 0.2), track=7)
        stamp(c, 540, 470, 'EXPOSED', te - 0.06, t)
    sh = 10 * (1 - prog(t, te + 0.1, 0.3)) * (t > te + 0.1)
    return 'stage', (1.0, 540 + math.sin(t * 70) * sh, 960), world, uifn

def s10_voice(t):
    l1, l2, l3 = T("don't", 0), T('what', 0), T('just')
    cool = ease(prog(t, l3 + 0.3, 0.35))
    def world(c, t):
        h = Char('him', 540, FLOOR, 1.7, 1)
        if t < l2:
            look = math.sin((t - l1) * 5) * 0.8; pose = dict(BASE, nu=20, nf=60); expr = dict(mouth='wavy', brow=0.6)
        elif t < l3:
            look = 0.2; pose = dict(BASE, nu=150, nf=230, ht=8); expr = dict(mouth='frown', brow=1.0)
        else:
            look = 0.4; pose = dict(BASE, nu=lerp(150, -25, cool), nf=lerp(230, 50, cool), tor=lerp(0, -6, cool), ht=lerp(8, -6, cool), nlu=lerp(5, 18, cool), nll=lerp(1, -10, cool))
            expr = dict(mouth='smirk', lift=0.0, brow=-0.3) if cool > 0.5 else dict(mouth='flat')
        h.pose = pose; h.look = look; h.expr = expr; h.ground(FLOOR); h.draw(c, t)
        if t > l3 + 0.4: sparkle(c, 640, 760, 16 * pop(t, l3 + 0.4), 1)
    def uifn(c, t):
        a = win(t, 38.1, 41.75, 0.1, 0.15)
        for i, (ts, txt, y) in enumerate(((l1, "Don't make it obvious.", 330), (l2, "What if she's not into me?", 470), (l3, 'Just play it cool.', 610))):
            if t < ts - 0.05: continue
            cur = (i == 2) or (t < [l2, l3, 99][i])
            typed = prog(t, ts, 0.5)
            bubble(c, 540, y, txt, 44, (540, 760), 'thought', a * (1.0 if cur else 0.45), pop(t, ts - 0.05) * (1.0 if cur else 0.92), typed)
    return 'stage', (1.0, 540, 960), world, uifn

def s11_dontcare(t):
    th, te = T('hide'), T('either')
    tg, ti = T('gaze'), T('ignores')
    split = ease(prog(t, te - 0.15, 0.35))
    def world(c, t):
        if split < 1:
            for kind, x, d in (('guyB', 380, 1), ('guyC', 700, -1)):
                g = Char(kind, x, FLOOR, 1.5, d); g.pose = dict(BASE, nu=35, nf=160, fu=-35, ff=-160) if t > th - 0.2 else dict(BASE)
                g.look = 0; g.expr = dict(mouth='flat', lift=0.4); g.ground(FLOOR)
                c.save(); c.push_group(); g.draw(c, t); c.pop_group_to_source(); c.paint_with_alpha(1 - split); c.restore()
    def uifn(c, t):
        a = win(t, 41.8, 47.2, 0.15, 0.15) * (1 - split)
        draw_text(c, "A MAN WHO DOESN'T CARE", 540, 320, 50, WHITE, 'Black', alpha=a)
        pill(c, 540, 430, 'NOTHING TO HIDE', 40, AMBER, a * ease(prog(t, th - 0.4, 0.2)), pop(t, th - 0.4))
        if split > 0:
            for half, kind, (lab, ts) in ((0, 'guyB', ('HOLDS YOUR GAZE', tg)), (1, 'guyC', ('IGNORES YOU', ti))):
                y0 = half * H / 2
                off = (1 - split) * (-W if half == 0 else W)
                c.save(); c.translate(off, 0); c.rectangle(0, y0, W, H / 2); c.clip()
                gg = cairo.LinearGradient(0, y0, 0, y0 + H / 2); gg.add_color_stop_rgb(0, *hexc('#10162E' if half == 0 else '#160F24')[:3]); gg.add_color_stop_rgb(1, *hexc('#1D2648' if half == 0 else '#2A1B38')[:3])
                c.set_source(gg); c.paint()
                g = Char(kind, 540, 0, 1.45, 1 if half == 0 else -1)
                if half == 0: g.pose = dict(BASE); g.look = 0; g.expr = dict(mouth='flat', noblink=1, eye=1.1)
                else: g.pose = dict(BASE, nu=60, nf=150); g.look = -0.4; g.expr = dict(mouth='flat', closed=0, gaze=-0.5); g.held = {'near': 'phone'}
                g.ground(y0 + H / 2 - 120); g.draw(c, t)
                pill(c, 540, y0 + 150, lab, 36, AMBER, ease(prog(t, ts - 0.2, 0.2)), pop(t, ts - 0.2))
                c.restore()
            c.rectangle(0, H / 2 - 3, W, 6); c.set_source_rgba(*hexc(AMBER)[:3], split); c.fill()
    return 'stage', (1.0, 540, 960), world, uifn

def s12_protect(t):
    ta, tp = T('away', 2), T('protect')
    hl = keys(t, [(47.2, -0.85), (ta - 0.05, -0.85), (ta + 0.1, 0.9)])
    reveal = ease(prog(t, tp - 0.25, 0.4))
    pose = dict(nu=55, nf=100, tor=8, ht=-6, fu=lerp(20, -40, reveal), ff=lerp(40, -10, reveal))
    fr, her, him = cast(t, 0.7, dict(mouth='smile'), None, hl, dict(mouth='wavy' if t > ta else 'soft', blush=0.8, brow=0.5), pose,
                        him_held={'near': 'cup', 'far': 'heart'} if reveal > 0 else {'near': 'cup'})
    cam = (keys(t, [(47.2, 1.3), (tp - 0.3, 1.55), (50.6, 1.85)]), keys(t, [(47.2, 690), (tp - 0.3, 820), (50.6, 870)]), 1040)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        if reveal > 0:
            hp = sx(him.joints(t)['far_h'], cam)
            r = 70 + 14 * math.sin(t * 5)
            c.arc(hp[0], hp[1] - 10, r, 0, 7); c.set_source_rgba(*hexc(AMBER)[:3], 0.8 * reveal); c.set_line_width(5); c.stroke()
            hh = sx(head_of(him, t), cam); pill(c, min(hh[0], 820), hh[1] - 170, 'PROTECTING THIS', 32, CORAL, reveal, pop(t, tp), solid=True)
    return 'cafe', cam, world, uifn

def s13_test(t):
    tt, tc, td, ts, t2 = T('test'), T('catch', 3), T("don't", 1), T('smile'), T('two')
    hl = keys(t, [(50.5, 0.9), (tc, 0.9), (tc + 0.2, -0.85)])
    smile = t >= ts
    fr, her, him = cast(t, 0.85, dict(mouth='grin' if smile else 'soft', blush=0.4 if smile else 0, happy=0), None, hl,
                        dict(mouth='o' if t > tc + 0.2 else 'flat', lift=0.8, blush=0.5), dict(nu=55, nf=100, tor=4),
                        fr_expr=dict(mouth='smile'), fr_look=0.6)
    cam = (keys(t, [(50.6, 1.25), (55.9, 1.38)]), 690, 1050)
    def world(c, t): cafe_world(c, t, fr, her, him)
    def uifn(c, t):
        a = win(t, 50.6, 56.0, 0.1, 0.15)
        pill(c, 540, 300, 'THE 2-SECOND TEST', 42, AMBER, a, pop(t, tt - 0.2), solid=True)
        hh = sx(head_of(him, t), cam); hr = sx(head_of(her, t), cam)
        la = win(t, td, 56.0, 0.2, 0.15)
        if la > 0:
            c.save(); c.set_dash([16, 12], t * 50); c.move_to(hr[0] + 40, hr[1]); c.line_to(hh[0] - 40, hh[1])
            c.set_source_rgba(*hexc(AMBER)[:3], la); c.set_line_width(5 + 2 * math.sin(t * 8)); c.stroke(); c.restore()
            draw_text(c, "DON'T LOOK AWAY", (hr[0] + hh[0]) / 2, (hr[1] + hh[1]) / 2 - 60, 30, AMBER, 'Black', alpha=la * win(t, td, ts + 0.2, 0.1, 0.2), track=3)
        frac = prog(t, t2 - 0.1, 0.85)
        timer_ring(c, 540, 470, 78, frac, f'{min(2, 2 * frac):.1f}s' if frac < 1 else '2s', win(t, ts, 56.0, 0.15, 0.15) * pop(t, ts))
    return 'cafe', cam, world, uifn

def s14_answer(t):
    t1, t2, t3, ta = T('smiles'), T('awkward'), T('reason'), T('answer')
    walk_t0, walk_t1 = T('suddenly') + 0.1, T('you', 13) if False else T('talk') + 0.35
    stand = ease(prog(t, walk_t0 - 0.45, 0.4))
    walking = t >= walk_t0
    if t < t2: hexpr = dict(mouth='grin', blush=0.6) if t >= t1 else dict(mouth='flat', lift=0.6)
    elif t < walk_t0: hexpr = dict(mouth='wavy', blush=1.0, brow=0.6)
    else: hexpr = dict(mouth='smile', blush=0.8)
    scratch = win(t, t2 - 0.05, walk_t0 - 0.4, 0.15, 0.15)
    if walking:
        u = prog(t, walk_t0, walk_t1 - walk_t0)
        hx = lerp(905, 640, ease(u)); stepping = 1.0 if u < 1 else 0.0
        fr, her, him = cast(t, 0.8, dict(mouth='grin', happy=1 if t > ta else 0, blush=0.5), None, -0.85, hexpr, dict(nu=70, nf=110),
                            him_x=hx, him_walk=((905 - hx) / 150.0, stepping * (1 - 0.3 * (u > 0.95))), him_held={'near': 'coffees'}, fr_look=0.6, fr_expr=dict(mouth='smile'))
    else:
        pose = dict(nu=lerp(55, 155, scratch), nf=lerp(100, 245, scratch), tor=4, ht=6 * scratch)
        fr, her, him = cast(t, 0.8, dict(mouth='smile', blush=0.3), None, -0.85, hexpr, pose, him_stand=stand,
                            him_held={} if scratch > 0.2 else {'near': 'cup'}, fr_look=0.6, fr_expr=dict(mouth='smile'))
    cam = (keys(t, [(56.0, 1.22), (61.2, 1.3)]), 680, 1050)
    def world(c, t):
        cafe_world(c, t, fr, her, him, him_table=True)
        if t > ta:
            hr = head_of(her, t); hh = head_of(him, t)
            heart(c, (hr[0] + hh[0]) / 2, min(hr[1], hh[1]) - 110 - 20 * ease(prog(t, ta, 1)), 26 * pop(t, ta, 0.35))
    def uifn(c, t):
        a = win(t, 56.0, 61.25, 0.15, 0.15)
        x, y, w, h = 210, 250, 660, 290
        card(c, x, y, w, h, a, pop(t, 56.02))
        draw_text(c, 'IF HE...', x + 40, y + 50, 30, '#A6AFD2', 'Black', 'l', a, track=5, shadow=False)
        for i, (ts, lab) in enumerate(((t1, 'smiles back'), (t2, 'gets awkward'), (t3, 'finds a reason to talk'))):
            check_row(c, x + 70, y + 112 + i * 62, lab, prog(t, ts, 0.3) if t >= ts else 0, a, 36)
        if t > ta:
            pill(c, 540, 620, "THAT'S YOUR ANSWER", 38, AMBER, a, pop(t, ta), solid=True)
    return 'cafe', cam, world, uifn

def s15_share(t):
    tf, tb = T('friend'), T('but', 2)
    fr = Char('friend', 540, FLOOR, 1.55, 1); fr.pose = dict(BASE, nu=60, nf=150); fr.look = -0.1
    fr.expr = dict(mouth='wavy', brow=0.8) if t > tb else dict(mouth='flat', brow=0.3)
    fr.held = {'near': 'phone'}; fr.ground(FLOOR)
    def world(c, t):
        fr.draw(c, t)
    def uifn(c, t):
        a = win(t, 61.25, 64.45, 0.15, 0.15)
        x, y, w, h = 160, 250, 760, 330
        card(c, x, y, w, h, a, pop(t, 61.25))
        draw_text(c, 'SEND TO', x + 44, y + 52, 30, '#A6AFD2', 'Black', 'l', a, track=5, shadow=False)
        names = ['bestie', 'mia', 'sis', 'chloe']
        for i, n in enumerate(names):
            cx, cy = x + 120 + i * 175, y + 165
            hl_ = (i == 0) and t > tf
            c.arc(cx, cy, 52, 0, 7); c.set_source_rgba(*hexc('#2E3866')[:3], a); c.fill()
            mini = Char('friend' if i in (0, 3) else 'her', cx, cy, 0.62, 1); mini.look = 0; mini.expr = dict(mouth='smile')
            mini.y = cy + 70; c.save(); c.arc(cx, cy, 52, 0, 7); c.clip(); c.push_group(); mini.headdraw(c, t, mini.joints(t)); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
            if hl_:
                c.arc(cx, cy, 60, 0, 7); c.set_source_rgba(*hexc(AMBER)[:3], a * pop(t, tf)); c.set_line_width(6); c.stroke()
            draw_text(c, n, cx, cy + 82, 28, AMBER if hl_ else '#C9D0E8', 'ExtraBold', alpha=a, shadow=False)
        sent = t > tf + 0.55
        rrect(c, x + w - 210, y + 26, 170, 56, 28); c.set_source_rgba(*hexc(AMBER if sent else '#2E3866')[:3], a); c.fill()
        draw_text(c, 'SENT' if sent else 'SEND', x + w - 125, y + 55, 28, INK if sent else WHITE, 'Black', alpha=a, shadow=False)
        if sent:  # paper plane flies
            u = prog(t, tf + 0.55, 0.9); px, py = lerp(x + w - 125, 900, u), lerp(y + 55, 120, u)
            c.move_to(px - 24, py + 10); c.line_to(px + 26, py - 14); c.line_to(px - 6, py + 22); c.close_path(); c.set_source_rgba(1, 1, 1, a * (1 - u)); c.fill()
        if t > tb - 0.1:
            bubble(c, 540, 700, 'but does he like me??', 46, (540, 900), 'speech', a, pop(t, tb - 0.1), prog(t, tb - 0.05, 0.5), hl={'like'})
    return 'cafe_dim', (1.0, 540, 960), world, uifn

def s16_closer(t):
    ts = T('sure')
    def world(c, t):
        chair(c, 380, FLOOR, CS, 1); chair(c, 700, FLOOR, CS, -1)
        laugh = int(t * 2.2) % 3 != 0
        him = Char('him', 380, SEAT - 6, CS, 1); him.pose = dict(SIT, nu=60, nf=110); him.look = 0.7
        him.expr = dict(mouth='laugh' if laugh else 'grin', happy=1 if laugh else 0, blush=0.6); him.held = {'near': 'cup'}
        her = Char('her', 700, SEAT - 6, CS, -1); her.pose = dict(SIT, nu=55, nf=105); her.look = -0.7
        her.expr = dict(mouth='laugh', happy=1, blush=0.5); her.held = {'near': 'cup'}
        him.draw(c, t); her.draw(c, t); table(c, 540, FLOOR, CS)
        floaty_hearts(c, t, 540, 960, 64.4, 4, 0.9)
        if t > ts:
            glow_dot(c, 540, 1000, 600 * ease_out(prog(t, ts, 0.8)), AMBER, 0.6 * (1 - prog(t, ts + 0.3, 0.8)))
    cam = (keys(t, [(64.4, 1.55), (68.8, 1.12)]), 540, 1070)
    def uifn(c, t):
        a = win(t, 64.4, 68.85, 0.2, 0.2)
        draw_text(c, "HE'S NOT CONFUSED", 540, 310, 58, WHITE, 'Black', alpha=a * ease(prog(t, T('confused'), 0.3)))
        draw_text(c, "HE'S SURE.", 540, 400, 86, AMBER, 'Black', alpha=a * ease(prog(t, ts - 0.1, 0.25)), scale=pop(t, ts - 0.1, 0.35) if t > ts - 0.1 else 0)
    return 'cafe', cam, world, uifn

def s17_cta(t):
    tc = T('comment')
    def world(c, t):
        chair(c, 380, FLOOR, CS, 1); chair(c, 700, FLOOR, CS, -1)
        him = Char('him', 380, SEAT - 6, CS, 1); him.pose = dict(SIT, nu=60, nf=110); him.look = 0.7; him.expr = dict(mouth='grin', blush=0.6); him.held = {'near': 'cup'}
        her = Char('her', 700, SEAT - 6, CS, -1); her.pose = dict(SIT, nu=55, nf=105); her.look = -0.7; her.expr = dict(mouth='laugh', happy=1, blush=0.5); her.held = {'near': 'cup'}
        him.draw(c, t); her.draw(c, t); table(c, 540, FLOOR, CS)
    cam = (keys(t, [(68.8, 1.12), (END, 1.05)]), 540, 1070)
    def uifn(c, t):
        a = win(t, 68.8, END + 1, 0.15, 0.01)
        x, y, w, h = 150, 300, 780, 120
        card(c, x, y, w, h, a, pop(t, tc - 0.1), border_a=0.6)
        typed = prog(t, T('caught', 1) - 0.05, 0.6); txt = 'caught him'[:int(10 * typed)]
        eye_icon(c, x + 62, y + h / 2, 1.1, a)
        draw_text(c, (txt + ('|' if int(t * 3) % 2 == 0 else '')) if txt else 'Add a comment...', x + 110, y + h / 2 + 2, 44,
                  WHITE if txt else '#7D86A8', 'ExtraBold', 'l', a, shadow=False)
        sent = t > T('caught', 1) + 0.75
        c.arc(x + w - 62, y + h / 2, 36, 0, 7); c.set_source_rgba(*hexc(AMBER if sent else '#2E3866')[:3], a); c.fill()
        c.move_to(x + w - 76, y + h / 2 + 10); c.line_to(x + w - 46, y + h / 2); c.line_to(x + w - 76, y + h / 2 - 10); c.set_source_rgba(1, 1, 1, a); c.set_line_width(4); c.stroke()
        if sent:
            for i in range(5):
                ts_ = T('caught', 1) + 0.85 + i * 0.28
                bx = [270, 790, 360, 720, 540][i]; by = [520, 560, 650, 680, 760][i]
                bubble(c, bx, by, 'caught him', 30, None, 'speech', 0.92 * win(t, ts_, END + 2, 0.1, 0.01), pop(t, ts_), color='#E9EDFA')
            likes = int(12400 * ease_out(prog(t, T('caught', 1) + 0.8, 1.6)))
            heart(c, 470, 470, 16, CORAL, a * ease(prog(t, T('caught', 1) + 0.8, 0.2)), glow=False)
            draw_text(c, f'{likes / 1000:.1f}K' if likes >= 1000 else str(likes), 500, 470, 34, WHITE, 'Black', 'l', a * ease(prog(t, T('caught', 1) + 0.8, 0.2)), shadow=False)
    return 'cafe', cam, world, uifn

SCENES = [(0.0, s01_hook), (4.45, s02_caught), (10.85, s03_think), (14.6, s04_opposite), (17.5, s05_lock), (24.62, s06_spotlight),
          (27.42, s07_pupils), (32.17, s08_rewind), (34.73, s09_exposed), (38.08, s10_voice), (41.77, s11_dontcare),
          (47.22, s12_protect), (50.58, s13_test), (56.02, s14_answer), (61.22, s15_share), (64.40, s16_closer), (68.80, s17_cta)]

def scene_at(t):
    k = 0
    for i, (st, _) in enumerate(SCENES):
        if t >= st: k = i
    return k

def render_scene(k, t, fi):
    key, cam, world, uifn = SCENES[k][1](t)
    def ui_all(c, tt):
        if uifn: uifn(c, tt)
        caption(c, tt, CHUNKS)
    return frame(t, bg(key), cam, world, ui_all, FLOOR, 0.30, fi=fi).astype(np.float32)

XF = 0.12
def render(t, fi=0):
    k = scene_at(t)
    img = render_scene(k, t, fi)
    if k + 1 < len(SCENES):
        nb = SCENES[k + 1][0]
        if t > nb - XF:
            u = ease((t - (nb - XF)) / (2 * XF)); img = img * (1 - u) + render_scene(k + 1, max(t, nb), fi) * u
    if k > 0:
        st = SCENES[k][0]
        if t < st + XF:
            u = ease((t - (st - XF)) / (2 * XF)); img = render_scene(k - 1, min(t, st - 0.001), fi) * (1 - u) + img * u
    return np.clip(img, 0, 255).astype(np.uint8)

if __name__ == '__main__':
    import subprocess, time; cv2.setNumThreads(1)
    fps = int(os.environ.get('FPS', 60)); part, parts = int(sys.argv[1]), int(sys.argv[2])
    n = int(END * fps); a0, a1 = n * part // parts, n * (part + 1) // parts
    out = f'{EP}/part{part}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(a0, a1):
        p.stdin.write(render(i / fps, i).tobytes())
        if (i - a0) % 300 == 0: print(part, i - a0, '/', a1 - a0, round(time.time() - t0), flush=True)
    p.stdin.close(); p.wait(); print('done', part, round(time.time() - t0))
