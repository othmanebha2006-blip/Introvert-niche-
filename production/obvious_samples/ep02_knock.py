"""Episode 2: "How to Knock on a Door" (style A, locked).

Usage: FONTS=<fonts dir> python3 ep02_knock.py <voice.wav> <segs.json> <out.mp4>
       FRAMES=1.0,5.0 ... saves PNG stills instead.
"""
import json, math, os, subprocess, sys
import cairo
import numpy as np
from PIL import Image, ImageDraw
from doodle import *

VOICE, SEGS, OUT = sys.argv[1:4]
_J = json.load(open(SEGS))
segs = _J["segs"] if isinstance(_J, dict) else _J
STEP = _J["steps"]  # times of "close your hand", "tap the door", "wait"
DUR = segs[-1]["end"] + 0.6
SFX = []  # (time, kind) collected while rendering, then mixed under the voice


def sfx(t, kind):
    if all(abs(t - a) > 0.05 or k != kind for a, k in SFX):
        SFX.append((round(t, 3), kind))
NF = int(DUR * FPS)

CAPS = [
    None,
    "If you knock on your child's door while already opening it,",
    "have you considered waiting?",
    "Interestingly, a knock is a question.",
    "Not an announcement.",
    "Knocking and walking in at the same time is not knocking.",
    "It's just a louder way of entering.",
    "And when your child says \"Wait!\",",
    "please understand that this is not the same as \"Come in.\"",
    "Also, if you knock, and your child says \"What?\",",
    "it is not necessary to reply \"Nothing.\"",
    "You knocked. Something is clearly happening.",
    "Opening the door just to say \"Dinner's ready\"",
    "is not an emergency.",
    "The dinner will still be ready in ten seconds.",
    "To knock properly, close your hand.",
    "Tap the door.",
    "And wait for a reply.",
    "Remarkable.",
    "Congratulations. You've discovered privacy.",
    "Follow for more life-changing advice.",
    "Send this to your mum before she \"knocks\" again.",
]
SC = [0, 1, 2, 3, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 15, 15, 18, 19, 20, 21]
CY = 1010
TITLE = ["How to Knock", "on a Door"]
RED = "#E2483D"


def line_at(t):
    li = 0
    for i, s in enumerate(segs):
        if t >= s["start"] - 0.06:
            li = i
    return li


# ---------------------------------------------------------------- props
def door(p, x, floor, k=0.0, w=210, h=430, inside=None, knob_side=1):
    """Front view of a door. k = 0 closed .. 1 wide open. inside(): draws whoever stands in the doorway."""
    c = p.c
    x0, y0 = x - w / 2, floor - h
    p.rrect(x0 - 14, y0 - 14, w + 28, h + 14, 4, fill="#FFFFFF", lw=5.5)  # frame
    if k > 0:
        p.rrect(x0, y0, w, h, 2, fill="#E4DCEC", lw=4)  # hallway behind
        if inside:
            c.save(); c.rectangle(x0, y0, w, h); c.clip(); inside(); c.restore()
    if k < 1:
        lw_ = w * (1 - 0.82 * k)  # door leaf swings in, hinge on the left
        sk = 26 * k
        leaf = [(x0, y0), (x0 + lw_, y0 - sk), (x0 + lw_, floor + sk), (x0, floor)]
        p.shape(leaf, fill="#FBF8F3", lw=5)
        if k < 0.5:
            ph = h * 0.37
            for py in (y0 + h * 0.09, y0 + h * 0.54):
                p.rrect(x0 + w * 0.14 * (1 - k), py, (w - w * 0.28) * (1 - 0.82 * k), ph, 4, stroke="#A58BC2", lw=4)
            kx = x0 + lw_ - 26
            p.circle(kx, floor - h * 0.45, 11, fill="#E8B04B", lw=3.5)
    else:
        p.shape([(x0, y0), (x0 + 0.18 * w, y0 - 26), (x0 + 0.18 * w, floor + 26), (x0, floor)], fill="#FBF8F3", lw=5)


def bed(p, x, top, w=330):
    p.rrect(x - w / 2 - 16, top - 120, 34, 230, 10, fill="#E9DCC9", lw=5)  # headboard
    p.rrect(x - w / 2, top, w, 56, 14, fill="#FFFFFF", lw=5)
    p.rrect(x - w / 2 + 70, top - 12, w - 80, 66, 18, fill="#B9A3D6", lw=5)  # blanket
    p.line([(x - w / 2 + 6, top + 56), (x - w / 2 + 6, top + 104)]); p.line([(x + w / 2 - 6, top + 56), (x + w / 2 - 6, top + 104)])
    p.rrect(x - w / 2 + 10, top - 30, 70, 36, 14, fill="#FFFFFF", lw=4.5)  # pillow


def knock_marks(p, x, y, t, side=-1):
    if int(t * 6) % 2 == 0:
        for i, r in enumerate((26, 44)):
            a0, a1 = (140, 220) if side < 0 else (-40, 40)
            p.arc(x, y, r, a0, a1, lw=5, color=STY["accent"])


def fist(p, x, y, s=1.0):
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    smooth(p, [(-40, -30), (-20, -48), (20, -48), (44, -26), (46, 18), (24, 44), (-24, 44), (-44, 14)], "#FFFFFF", INK, 6)
    for fx in (-18, 2, 22):
        smooth(p, [(fx, -46), (fx + 2, -30), (fx, -14)], None, INK, 4, False)
    smooth(p, [(-44, 0), (-16, -2), (4, 12)], None, INK, 4.5, False)  # thumb
    p.line([(-24, 44), (-30, 110)], lw=5.5); p.line([(24, 44), (30, 110)], lw=5.5)
    c.restore()


def clock(p, x, y, r, t, label_txt=None, speed=1.0):
    p.circle(x, y, r, fill="#FFFFFF", lw=5.5)
    for i in range(12):
        a = i * math.pi / 6
        p.line([(x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a)), (x + r * 0.9 * math.cos(a), y + r * 0.9 * math.sin(a))], lw=3)
    a = -math.pi / 2 + t * speed * 2 * math.pi / 3
    p.line([(x, y), (x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a))], lw=5, color=STY["accent"])
    p.line([(x, y), (x, y - r * 0.45)], lw=5.5)
    p.dot(x, y, 6)
    if label_txt:
        label(p, x, y + r + 34, label_txt, "Inter-ExtraBold.ttf", 28)


def siren(p, x, y, t):
    on = int(t * 4) % 2 == 0
    if on:
        for i in range(7):
            a = math.pi + i * math.pi / 6
            p.line([(x + 95 * math.cos(a), y - 40 + 95 * math.sin(a)), (x + 130 * math.cos(a), y - 40 + 130 * math.sin(a))], lw=6, color=RED)
    p.c.save(); p.c.translate(x, y)
    smooth(p, [(-60, 0), (-56, -56), (-30, -90), (0, -98), (30, -90), (56, -56), (60, 0)], "#F27D72" if on else "#E2A49D", INK, 6)
    smooth(p, [(-26, -60), (-14, -78), (4, -84)], None, "#FFFFFF", 6, False)
    p.rrect(-86, 0, 172, 40, 8, fill="#5B5F6B", lw=5.5)
    p.c.restore()


def plate(p, x, y, s=1.0, t=0.0, steam=True):
    c = p.c
    c.save(); c.translate(x, y); c.scale(s, s)
    p.ellipse(0, 0, 110, 34, fill="#FFFFFF", lw=5.5)
    p.ellipse(0, -2, 70, 20, fill="#F3F3F3", lw=3.5)
    smooth(p, [(-52, -6), (-36, -34), (-6, -44), (26, -38), (50, -14), (30, -2), (-20, -2)], "#E9A45B", INK, 5)
    smooth(p, [(-14, -26), (0, -32), (16, -28)], None, "#B5732F", 3.5, False)
    if steam:
        for i, sx in enumerate((-30, 0, 30)):
            ph = t * 3 + i
            pts = [(sx + 8 * math.sin(ph + j), -58 - j * 18) for j in range(5)]
            smooth(p, pts, None, "#B7B7C2", 4.5, False)
    c.restore()


def neq(p, x, y):
    p.line([(x - 30, y - 12), (x + 30, y - 12)], lw=7); p.line([(x - 30, y + 12), (x + 30, y + 12)], lw=7)
    p.line([(x + 18, y - 36), (x - 18, y + 36)], lw=7, color=RED)


def burst(p, x, y, t, n=10, r0=80, r1=130):
    for i in range(n):
        a = i * 2 * math.pi / n + 0.2
        p.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], lw=6, color=RED)


def marker_circle(p, cx, cy, rx, ry, k):
    pts = [(cx + (rx + 6 * math.sin(a * 3)) * math.cos(a), cy + (ry + 5 * math.cos(a * 2)) * math.sin(a))
           for a in np.linspace(-2.2, -2.2 + 6.9 * k, max(2, int(70 * k)))]
    p.line(pts, lw=8, color=RED)


def split_room(p, t, mum_face="neutral", mum_pose="down", kid_face="neutral", kid_pose="phone", knock=False, mum_talk=False, blink=False):
    """Cut-away: hallway on the left (mum), bedroom on the right (kid on the bed), wall + door in the middle."""
    c = p.c
    c.set_source_rgba(*hexc("#E4DCEC", 0.55)); c.rectangle(80, 560, 440, 450); c.fill()
    p.line([(80, CY), (1000, CY)], lw=5)
    p.rrect(505, 560, 40, 450, 4, fill="#FFFFFF", lw=5.5)  # wall with the door edge-on
    p.rrect(512, 585, 26, 425, 3, fill="#FBF8F3", lw=4)
    p.circle(500, 800, 9, fill="#E8B04B", lw=3)
    label(p, 300, 1045, "HALLWAY", "CourierPrime-Bold.ttf", 26, "#6B6476")
    label(p, 790, 1045, "BEDROOM", "CourierPrime-Bold.ttf", 26, "#6B6476")
    mum(p, 330, CY, 0.95, mum_face, mum_pose, blink, look=(1, 0), talk=mum_talk)
    if knock:
        knock_marks(p, 495, 760, t, side=-1)
    bed(p, 800, 880, 300)
    kid(p, 790, 870, 0.95, kid_face, kid_pose, blink, (-1, 0), t=t)


def bedroom(p, t, k, mum_face="neutral", mum_pose="down", kid_face="neutral", kid_look=(1, 0), mum_talk=False, blink=False, extra=None):
    bed(p, 330, 880, 330)
    kid(p, 340, 870, 1.0, kid_face, "phone", blink, kid_look, t=t)
    door(p, 790, CY, k, inside=lambda: (mum(p, 800, CY + 10, 0.95, mum_face, mum_pose, False, look=(-1, 0), talk=mum_talk), extra and extra()))


def scene(p, sc, t, lt, li):
    blink = (int(t * 10) % 31) == 0
    c = p.c
    if sc == 0:  # HOOK: knock and the door flies open at the same time
        k = min(1, max(0, (t - 0.3) / 0.16)) ** 0.6
        if t > 0.3:
            sfx(0.3, "knock"); sfx(0.34, "bang")
        bedroom(p, t, k, "happy", "point", "shock" if t > 0.45 else "neutral", (1, 0) if t > 0.45 else (0, 1), mum_talk=t > 0.4)
        if 0.3 < t < 0.7:
            burst(p, 790, 800, t, 12, 250, 300)
        if t > 0.42:
            bubble(p, 700, 560, "*knock knock*", tail=(60, 60), k=(t - 0.42) / 0.18)
        km = min(1, max(0, (t - 1.0) / 0.4))
        if km > 0:
            sfx(1.0, "scribble")
            marker_circle(p, 795, 760, 150, 250, km)
    elif sc == 1:
        bedroom(p, t, 1.0, "happy", "point", "shock", (1, 0), mum_talk=int(lt * 6) % 2 == 0 and lt < 1.5, blink=blink)
        knock_marks(p, 700, 700, t, side=-1)
        sfx(t0_of(1) + 0.2, "knock")
        bubble(p, 660, 560, "*knock knock*", tail=(70, 70), k=(lt - 0.2) / 0.18)
    elif sc == 2:
        door(p, 640, CY, 0.0)
        mum(p, 340, CY, 1.0, "neutral", "back", blink, look=(1, 0))
        clock(p, 340, 520, 52, lt, None, 1.5)
        if lt > 0.9:
            sfx(t0_of(2) + 0.9, "tick")
        tick(p, 870, 600, 30, k=(lt - 0.9) / 0.2)
    elif sc == 3:
        p.rrect(110, 560, 860, 420, 22, fill="#FFFFFF", lw=5)
        p.line([(540, 590), (540, 950)], lw=4)
        door(p, 325, 900, 0.0, w=140, h=280)
        bubble(p, 420, 640, "?", tail=(-40, 50), size=40, k=(lt - 0.1) / 0.2)
        door(p, 755, 900, 1.0, w=140, h=280,
             inside=lambda: mum_head(p, 760, 760, 0.7, "talk", talk=True))
        burst(p, 755, 760, t, 10, 120, 150)
        bubble(p, 860, 640, "!", tail=(-40, 50), size=40, k=(lt - 0.3) / 0.2)
        if lt > 0.1:
            tick(p, 325, 1035 - 60, 24, k=(lt - 0.3) / 0.2)
        if t > segs[4]["start"] - 0.06:
            sfx(t0_of(4), "wrong"); tick(p, 755, 975, 24, k=(t - t0_of(4)) / 0.2, ok=False)
        if lt > 0.3:
            sfx(t0_of(3) + 0.3, "tick")
    elif sc == 5:
        door(p, 640, CY, 1.0)
        knock_marks(p, 560, 720, t, side=-1)
        mum(p, 420, CY, 1.0, "happy", "point", blink, look=(-1, 0), lean=4)
        smooth(p, [(470, 1004), (500, 990), (530, 1004)], None, "#B7B7C2", 4, False)  # step
        if lt > 1.4:
            sfx(t0_of(5) + 1.4, "wrong")
        tick(p, 880, 560, 30, k=(lt - 1.4) / 0.2, ok=False)
    elif sc == 6:
        door(p, 600, CY, 1.0, inside=lambda: mum(p, 610, CY + 10, 1.0, "happy", "point", False, look=(1, 0), talk=True))
        sfx(t0_of(6) + 0.05, "bang")
        if lt < 1.2 or int(t * 4) % 2 == 0:
            burst(p, 600, 790, t, 14, 240, 290)
        label(p, 600, 470, "LOUD ENTRANCE", "Inter-ExtraBold.ttf", 36, RED)
    elif sc == 7:
        split_room(p, t, "neutral", "point", "shock", "phone", knock=False, blink=blink)
        if lt > 0.25:
            sfx(t0_of(7) + 0.25, "pop")
        bubble(p, 820, 560, "Wait!", tail=(-20, 60), size=38, k=(lt - 0.25) / 0.2)
    elif sc == 8:
        bubble(p, 290, 760, "Wait!", tail=(-20, 70), size=54, k=(lt - 0.05) / 0.2)
        if lt > 0.5:
            sfx(t0_of(8) + 0.5, "pop")
            neq(p, 540, 770)
        bubble(p, 790, 760, "Come in.", tail=(20, 70), size=54, k=(lt - 0.9) / 0.2)
    elif sc == 9:
        split_room(p, t, "neutral", "point", "flat", "phone", knock=lt < 1.6, blink=blink)
        sfx(t0_of(9) + 0.1, "knock")
        if lt > 1.8:
            sfx(t0_of(9) + 1.8, "pop")
        bubble(p, 820, 560, "What?", tail=(-20, 60), size=38, k=(lt - 1.8) / 0.2)
    elif sc == 10:
        split_room(p, t, "happy", "back", "flat", "phone", mum_talk=lt < 1.0)
        if lt > 0.3:
            sfx(t0_of(10) + 0.3, "pop")
        bubble(p, 320, 560, "Nothing.", tail=(10, 60), size=38, k=(lt - 0.3) / 0.2)
    elif sc == 11:
        split_room(p, t, "panic", "back", "suspicious", "phone")
        bubble(p, 820, 560, "...?", tail=(-20, 60), size=38, k=(lt - 0.2) / 0.2)
        knock_marks(p, 495, 760, t, side=-1)
    elif sc == 12:
        bedroom(p, t, 1.0, "happy", "cert", "shock", (1, 0), mum_talk=True, blink=blink,
                extra=lambda: plate(p, 815, 835, 0.55, t, True))
        sfx(t0_of(12) + 0.05, "bang")
        bubble(p, 650, 560, "Dinner's ready!", tail=(90, 70), k=(lt - 0.2) / 0.18)
    elif sc == 13:
        c.save(); c.translate(540, 900); c.scale(1.9, 1.9); c.translate(-540, -900)
        siren(p, 540, 900, t); c.restore()
        sfx(t0_of(13) + 0.05, "siren")
        tick(p, 790, 600, 40, k=(lt - 0.6) / 0.2, ok=False)
        if lt > 0.6:
            sfx(t0_of(13) + 0.6, "wrong")
    elif sc == 14:
        plate(p, 400, 900, 1.6, t, True)
        clock(p, 800, 760, 100, lt, "10 seconds", 1.0)
    elif sc == 15:
        T1, T2, T3 = STEP
        for i, (cx, txt) in enumerate(((270, "Close hand"), (540, "Tap"), (810, "Wait"))):
            p.rrect(cx - 120, 590, 240, 330, 18, fill="#FFFFFF", lw=4.5)
            if i == 0:
                fist(p, cx, 730, 0.95)
            elif i == 1:
                door(p, cx, 840, 0.0, w=120, h=210)
                knock_marks(p, cx - 66, 760, t, side=-1)
            else:
                clock(p, cx, 735, 62, t, None, 1.0)
            label(p, cx, 885, txt, "Inter-ExtraBold.ttf", 26)
        for cx_, tt in ((270, T1), (540, T2), (810, T3)):
            if t >= tt:
                sfx(tt, "tick"); tick(p, cx_, 960, 22, k=(t - tt) / 0.2)
    elif sc == 18:
        mum(p, 330, CY, 1.0, "neutral", "point", blink, look=(1, -1), glasses=True)
        p.line([(560, 760), (530, 1010)]); p.line([(820, 760), (850, 1010)])
        p.rrect(480, 560, 400, 230, 10, fill="#FFFFFF", lw=5)
        label(p, 680, 640, "Remarkable", "Gelasio-Bold.ttf", 54)
        if lt > 0.2:
            sfx(t0_of(18) + 0.2, "tick")
        tick(p, 680, 720, 22, k=(lt - 0.2) / 0.2)
    elif sc == 19:
        kid(p, 770, CY, 1.0, "happy", "cert", blink, seated=False)
        mum(p, 330, CY, 1.0, "happy", "cert", blink)
        sfx(t0_of(19) + 0.1, "tada")
        certificate(p, 550, 790, "Privacy", 300, 170)
        sparkles(p, 545, 760, t, 1.25)
    elif sc == 20:
        mum(p, 760, CY, 1.0, "neutral", "down", blink)
        label(p, 400, 760, ["The Introvert", "Manual"], "Gelasio-Bold.ttf", 64)
    elif sc == 21:
        k = min(0.35, max(0, (lt - 0.8) / 1.2) * 0.35)
        bedroom(p, t, k, "suspicious", "down", "happy", (0, 1), blink=blink)
        if lt > 1.6:
            sfx(t0_of(21) + 1.6, "knock")
            bubble(p, 680, 560, "*knock knock*", tail=(70, 70), k=(lt - 1.6) / 0.18)


def t0_of(li):
    return max(0.0, segs[li]["start"] - 0.06)


def render(fi):
    t = fi / FPS
    li = line_at(t)
    sc = SC[li]
    first = SC.index(sc)
    t0 = segs[first]["start"] - 0.06 if first else 0
    lt = t - t0
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    c.set_source_rgba(*hexc(STY["bg"][first % 4])); c.paint()
    p = Pen(c)
    c.save()
    if sc != 0:  # slow push-in keeps every picture alive
        z = 1 + 0.03 * min(1, lt / 4)
        c.translate(540, 780); c.scale(z, z); c.translate(-540, -780)
    else:  # hook: punch-in on the first frames
        z = 1 + 0.10 * (1 - min(1, t / 0.35)) ** 2
        c.translate(540, 760); c.scale(z, z); c.translate(-540, -760)
    scene(p, sc, t, lt, li); c.restore()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    img = Image.fromarray(arr[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    if sc == 0:
        text_center(d, 250, [BRAND], font("CourierPrime-Bold.ttf", 26), "#222222")
        text_center(d, 295, TITLE, font("Gelasio-Bold.ttf", 80), "#1A1A1A", 1.1)
    cap = CAPS[li]
    if cap:
        f = font("Inter-ExtraBold.ttf", 46)
        text_center(d, 1150, wrap(d, cap, f, 800), f, "#141414", 1.22)
    return img


if os.environ.get("FRAMES"):
    for tt in os.environ["FRAMES"].split(","):
        render(int(float(tt) * FPS)).resize((540, 960)).save(f"{OUT}_{tt}.png")
    sys.exit()
TMPV = OUT + ".noaudio.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", TMPV], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(render(fi).tobytes())
ff.stdin.close(); ff.wait()

# ---- sound effects (synthesised, quiet, under the voice)
import soundfile as sf
SR = 44100


def env(n, decay):
    return np.exp(-np.arange(n) / (SR * decay))


def tone(f, dur, decay, amp):
    n = int(SR * dur); tt = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * tt) * env(n, decay) * np.minimum(1, np.arange(n) / 80)


def make(kind):
    if kind == "ding":
        a = tone(1318.5, 0.5, 0.12, 0.5); b = tone(1760, 0.6, 0.16, 0.45)
        out = np.zeros(int(SR * 0.75)); out[:len(a)] += a; out[int(SR * 0.11):int(SR * 0.11) + len(b)] += b; return out
    if kind == "buzz":
        n = int(SR * 0.7); tt = np.arange(n) / SR
        gate = ((tt % 0.35) < 0.22).astype(float)
        return 0.35 * np.sign(np.sin(2 * np.pi * 150 * tt)) * gate * np.minimum(1, np.arange(n) / 200) * 0.6
    if kind == "pop":
        n = int(SR * 0.09); tt = np.arange(n) / SR
        f = 700 - 4500 * tt
        return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.03)
    if kind == "rise":
        n = int(SR * 0.4); tt = np.arange(n) / SR
        f = 300 + 900 * tt / 0.4
        return 0.22 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.4)
    if kind == "scribble":
        n = int(SR * 0.4); rng = np.random.default_rng(1)
        noise = rng.standard_normal(n); noise = np.convolve(noise, np.ones(6) / 6, "same")
        tt = np.arange(n) / SR
        return 0.25 * noise * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt)) * np.sin(np.pi * tt / 0.4)
    if kind == "wrong":
        return tone(220, 0.35, 0.12, 0.4) + tone(207, 0.35, 0.12, 0.3)
    if kind == "tick":
        a = tone(1046.5, 0.4, 0.1, 0.35); b = tone(1568, 0.4, 0.1, 0.3)
        out = np.zeros(int(SR * 0.5)); out[:len(a)] += a; out[int(SR * 0.07):int(SR * 0.07) + len(b)] += b; return out
    if kind == "knock":  # two wooden knocks
        out = np.zeros(int(SR * 0.45)); rng = np.random.default_rng(3)
        for s0 in (0.0, 0.17):
            n = int(SR * 0.12); tt = np.arange(n) / SR
            x = (0.9 * np.sin(2 * np.pi * 170 * tt) + 0.5 * np.sin(2 * np.pi * 340 * tt) + 0.4 * rng.standard_normal(n)) * env(n, 0.018)
            i0 = int(SR * s0); out[i0:i0 + n] += x
        return 0.9 * out
    if kind == "bang":  # door flying open
        n = int(SR * 0.5); rng = np.random.default_rng(4); tt = np.arange(n) / SR
        x = rng.standard_normal(n); x = np.convolve(x, np.ones(30) / 30, "same")
        return (1.6 * x * env(n, 0.06) + 0.6 * np.sin(2 * np.pi * 90 * tt) * env(n, 0.1))
    if kind == "siren":
        n = int(SR * 1.2); tt = np.arange(n) / SR
        f = 750 + 250 * np.sign(np.sin(2 * np.pi * 2.5 * tt))
        return 0.25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, (1.2 - tt) * 4)
    if kind == "tada":
        out = np.zeros(int(SR * 1.2))
        for i, f in enumerate((523.3, 659.3, 784, 1046.5)):
            a = tone(f, 0.8, 0.25, 0.3); s0 = int(SR * 0.09 * i); out[s0:s0 + len(a)] += a
        return out
    return np.zeros(10)


mix = np.zeros(int(SR * (DUR + 1.5)))
for t_, k in SFX:
    x = make(k); s0 = int(t_ * SR); mix[s0:s0 + len(x)] += x[:len(mix) - s0]
mix *= 0.16  # keep effects well under the voice
sfxwav = OUT + ".sfx.wav"; sf.write(sfxwav, mix.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", TMPV, "-i", VOICE, "-i", sfxwav, "-filter_complex",
                "[1:a]aresample=44100,volume=1.0[v];[2:a]volume=1.0[s];[v][s]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR:.2f}", OUT], check=True)
os.remove(TMPV); os.remove(sfxwav)
print("sfx", sorted(SFX))
print("done", OUT, NF)
