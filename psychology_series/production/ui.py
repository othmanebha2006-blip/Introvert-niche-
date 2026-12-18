"""Screen-space UI pieces: bubbles, pills, cards, captions, overlays."""
import math
import cairo
from engine import *

def pill(ctx, x, y, txt, size=34, color=AMBER, alpha=1.0, scale=1.0, dot=True, solid=False, kicker=None):
    if alpha <= 0 or scale <= 0: return
    tw = text_w(txt, size, 'Black', track=3); w = tw + size * (1.9 if dot else 1.3); h = size * 1.75
    ctx.save(); scale_about(ctx, x, y, scale); ctx.push_group()
    if solid:
        soft_shadow(ctx, x - w / 2, y - h / 2, w, h, h / 2, 18, 0.6, 8)
        rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2)
        g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); c = hexc(color)
        g.add_color_stop_rgb(0, min(1, c[0] + .08), min(1, c[1] + .1), min(1, c[2] + .1)); g.add_color_stop_rgb(1, c[0] * .85, c[1] * .8, c[2] * .8)
        ctx.set_source(g); ctx.fill(); tc = INK
    else:
        glass(ctx, x - w / 2, y - h / 2, w, h, h / 2, 1.0, color, 0.9); tc = WHITE
    if dot:
        ctx.arc(x - w / 2 + size * 0.75, y, size * 0.17, 0, 7); ctx.set_source_rgba(*hexc(INK if solid else color)[:3], 1); ctx.fill()
    draw_text(ctx, txt, x + (size * 0.3 if dot else 0), y + 1, size, tc, 'Black', track=3, shadow=False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()
    if kicker:
        draw_text(ctx, kicker, x, y - h * 0.95, size * 0.6, '#9AA4C8', 'Bold', alpha=alpha, track=5, shadow=False)

def bubble(ctx, x, y, txt, size=40, tail=None, kind='speech', alpha=1.0, scale=1.0, typed=1.0,
           hl=None, color=WHITE, maxw=760):
    """x,y = centre. tail = (tx,ty) point the tail aims at. typed = fraction of text shown."""
    if alpha <= 0 or scale <= 0.01: return
    full_w = text_w(txt, size, 'ExtraBold'); w = min(maxw, full_w + size * 1.4); h = size * 1.9
    ctx.save(); scale_about(ctx, x, y, scale); ctx.push_group()
    soft_shadow(ctx, x - w / 2, y - h / 2, w, h, h / 2, 16, 0.55, 8)
    rrect(ctx, x - w / 2, y - h / 2, w, h, h / 2)
    ctx.set_source_rgb(*hexc(color)[:3]); ctx.fill()
    if tail:
        tx, ty = tail
        if kind == 'speech':
            bx = clamp(tx, x - w / 2 + 40, x + w / 2 - 40); by = y + h / 2 - 4 if ty > y else y - h / 2 + 4
            ctx.move_to(bx - 16, by); ctx.line_to(bx + 16, by); ctx.line_to(lerp(bx, tx, 0.5), lerp(by, ty, 0.55)); ctx.close_path(); ctx.fill()
        else:
            for i, r in enumerate((13, 9, 6)):
                u = (i + 1) / 4.0; px = lerp(x, tx, 0.35 + u * 0.55); py = lerp(y + h / 2, ty, u)
                ctx.arc(px, py, r, 0, 7); ctx.fill()
    n = int(round(len(txt) * clamp(typed)))
    shown = txt[:n]
    if shown:
        # draw full text invisibly for layout: left aligned from start x
        x0 = x - full_w / 2
        if hl:  # highlight words in amber: hl = set of words
            cur = x0
            for word in shown.split(' '):
                col = AMBER_D if word.strip('.,?!"').lower() in hl else INK
                draw_text(ctx, word, cur, y + 1, size, col, 'ExtraBold', 'l', shadow=False)
                cur += text_w(word + ' ', size, 'ExtraBold')
        else:
            draw_text(ctx, shown, x0, y + 1, size, INK, 'ExtraBold', 'l', shadow=False)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha); ctx.restore()

def card(ctx, x, y, w, h, alpha=1.0, scale=1.0, border_a=0.0):
    ctx.save(); scale_about(ctx, x + w / 2, y + h / 2, scale); glass(ctx, x, y, w, h, 34, alpha, AMBER, border_a); ctx.restore()

def caption(ctx, t, chunks, y=1452, size=62):
    """chunks: list of dict(t0,t1,words=[(w,ts)])"""
    for c in chunks:
        if c['t0'] <= t < c['t1']:
            sc = 0.86 + 0.14 * back_out(prog(t, c['t0'], 0.16))
            al = ease(prog(t, c['t0'], 0.08))
            ws = [w for w, _ in c['words']]
            widths = [text_w(w, size, 'Black') for w in ws]; space = size * 0.36
            tot = sum(widths) + space * (len(ws) - 1)
            ctx.save(); scale_about(ctx, W / 2, y, sc)
            x = W / 2 - tot / 2
            spoken = [i for i, (_, s2) in enumerate(c['words']) if t >= s2]
            cur_i = spoken[-1] if spoken else -1
            for i, ((w, ts), ww) in enumerate(zip(c['words'], widths)):
                active = t >= ts
                col = AMBER if i == cur_i else WHITE
                al_w = al * (1.0 if active else 0.5)
                bump = 1.0 + 0.06 * (1 - ease(prog(t, ts, 0.14))) * (t >= ts)
                draw_text(ctx, w, x + ww / 2, y, size, col, 'Black', 'c', al_w, bump, stroke=5)
                x += ww + space
            ctx.restore()

def build_chunks(words, maxw=3, maxc=17):
    chunks = []; cur = []
    def flush():
        if cur: chunks.append(dict(t0=cur[0][1], words=list(cur))); cur.clear()
    for w in words:
        txt = w['w']
        clean = txt.upper().replace(',', '').replace('.', '') if False else txt
        cur.append((clean.strip(), w['t']))
        L = sum(len(a) for a, _ in cur)
        if txt[-1] in '.,?!' or len(cur) >= maxw or L >= maxc: flush()
    flush()
    for a, b in zip(chunks, chunks[1:]): a['t1'] = b['t0']
    chunks[-1]['t1'] = chunks[-1]['t0'] + 2.2
    # display words without trailing commas/periods for a cleaner look (keep ? and !)
    for c in chunks:
        c['words'] = [(w.rstrip('.,'), ts) for w, ts in c['words']]
    return chunks

def dim_overlay(ctx, hole_x, hole_y, r, a):
    if a <= 0: return
    g = cairo.RadialGradient(hole_x, hole_y, r * 0.55, hole_x, hole_y, r * 1.5)
    g.add_color_stop_rgba(0, 0, 0, 0.02, 0); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.72 * a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def reticle(ctx, x, y, r, t, a=1.0, color=AMBER):
    if a <= 0: return
    c = hexc(color)
    ctx.save(); ctx.translate(x, y); ctx.rotate(t * 0.8)
    ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(4):
        a0 = i * math.pi / 2 + 0.25; ctx.arc(0, 0, r, a0, a0 + math.pi / 2 - 0.5); ctx.new_sub_path()
    ctx.stroke()
    for i in range(4):
        ctx.save(); ctx.rotate(i * math.pi / 2); ctx.move_to(r - 14, 0); ctx.line_to(r + 14, 0); ctx.stroke(); ctx.restore()
    ctx.restore()

def scribble(ctx, x, y, r, t, prog_=1.0, a=1.0, color=WHITE):
    """messy overthinking tangle"""
    if a <= 0 or prog_ <= 0: return
    n = int(140 * prog_)
    ctx.move_to(x + r, y)
    for i in range(1, n):
        u = i / 140 * 9 * math.pi
        rr = r * (0.55 + 0.45 * math.sin(u * 1.7 + 1.3) * math.cos(u * 0.6))
        ctx.line_to(x + rr * math.cos(u + t * 0.6) * 1.25, y + rr * math.sin(u * 1.1 + t * 0.6) * 0.8)
    ctx.set_source_rgba(*hexc(color)[:3], a); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def eye_icon(ctx, x, y, s, a=1.0):
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(-22, 0); ctx.curve_to(-10, -16, 10, -16, 22, 0); ctx.curve_to(10, 16, -10, 16, -22, 0); ctx.close_path()
    ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
    ctx.arc(0, 0, 8, 0, 7); ctx.set_source_rgba(*hexc(INK)[:3], a); ctx.fill()
    ctx.arc(-2.5, -2.5, 2.4, 0, 7); ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
    ctx.restore()

def check_row(ctx, x, y, txt, on, a=1.0, size=36):
    if a <= 0: return
    ctx.arc(x, y, 20, 0, 7)
    if on > 0:
        ctx.set_source_rgba(*hexc(AMBER)[:3], a); ctx.fill()
        ctx.save(); scale_about(ctx, x, y, back_out(on))
        ctx.move_to(x - 9, y); ctx.line_to(x - 2, y + 8); ctx.line_to(x + 11, y - 9)
        ctx.set_source_rgba(*hexc(INK)[:3], a); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.restore()
    else:
        ctx.set_source_rgba(1, 1, 1, 0.35 * a); ctx.set_line_width(3); ctx.stroke()
    draw_text(ctx, txt, x + 40, y + 1, size, WHITE if on > 0 else '#9AA4C8', 'ExtraBold', 'l', a, shadow=False)

def timer_ring(ctx, x, y, r, frac, label, a=1.0):
    if a <= 0: return
    ctx.arc(x, y, r, 0, 7); ctx.set_source_rgba(*hexc('#141A33')[:3], 0.85 * a); ctx.fill()
    ctx.arc(x, y, r - 8, 0, 7); ctx.set_source_rgba(1, 1, 1, 0.12 * a); ctx.set_line_width(10); ctx.stroke()
    if frac > 0:
        ctx.arc(x, y, r - 8, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); ctx.set_source_rgba(*hexc(AMBER)[:3], a); ctx.set_line_width(10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    draw_text(ctx, label, x, y + 2, r * 0.62, WHITE, 'Black', alpha=a, shadow=False)

def stamp(ctx, x, y, txt, t0, t, size=92):
    if t < t0: return
    u = prog(t, t0, 0.22); sc = lerp(2.2, 1.0, ease_in(u)) if u < 1 else 1.0
    a = ease(u * 1.5)
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.12); ctx.scale(sc, sc)
    tw = text_w(txt, size, 'Black', track=6); w, h = tw + 70, size * 1.55
    rrect(ctx, -w / 2, -h / 2, w, h, 16); ctx.set_source_rgba(*hexc(AMBER)[:3], a); ctx.set_line_width(9); ctx.stroke()
    draw_text(ctx, txt, 0, 2, size, AMBER, 'Black', alpha=a, track=6, shadow=False)
    ctx.restore()
