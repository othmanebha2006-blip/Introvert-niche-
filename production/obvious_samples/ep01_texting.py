"""Episode 1: "How to Ask Who Your Child Is Texting" (style A, locked).

Usage: FONTS=<fonts dir> python3 ep01_texting.py <voice.wav> <segs.json> <out.mp4>
       FRAMES=1.0,5.0 ... saves PNG stills instead.
"""
import json, math, os, subprocess, sys
import cairo
import numpy as np
from PIL import Image, ImageDraw
from doodle import *

VOICE, SEGS, OUT = sys.argv[1:4]
segs = json.load(open(SEGS))
DUR = segs[-1]["end"] + 0.6
NF = int(DUR * FPS)

CAPS = [
    None,
    "If you lean over your child's shoulder to read their phone,",
    "have you considered simply asking?",
    "Interestingly, your child can see your reflection in the screen.",
    "Reading over someone's shoulder is not a secret skill.",
    "Neither is asking \"Who's that?\" every time their phone buzzes.",
    "And when your child says \"Nobody\",",
    "please understand that \"Nobody\" is usually the group chat.",
    "It contains twelve people discussing a video of a cat.",
    "Also, if your child smiles at their phone,",
    "this does not mean they have a secret relationship.",
    "Sometimes a meme is just a meme.",
    "To find out who your child is texting,",
    "look at your child, open your mouth,",
    "and ask.",
    "Remarkable.",
    "Congratulations. You've discovered trust.",
    "Follow for more life-changing advice.",
    "Send this to your parents. They're probably reading it over your shoulder anyway.",
]
SC = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 12, 12, 15, 16, 17, 18]
CY = 1010


def line_at(t):
    li = 0
    for i, s in enumerate(segs):
        if t >= s["start"] - 0.06:
            li = i
    return li


def stroke_text_surface(lines, size, fill="#FFFFFF"):
    f = font("Inter-ExtraBold.ttf", size)
    w = 360
    im = Image.new("RGBA", (w, int(size * 1.2 * len(lines)) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        d.text(((w - d.textlength(ln, font=f)) / 2, 6 + i * size * 1.2), ln, font=f, fill=fill, stroke_width=5, stroke_fill="#111111")
    a = np.array(im).astype(np.float32); al = a[:, :, 3:4] / 255
    data = bytearray(np.concatenate([a[:, :, [2, 1, 0]] * al, a[:, :, 3:4]], 2).astype(np.uint8).tobytes())
    return cairo.ImageSurface.create_for_data(data, cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4), data


_MEME = {}


# ---------------------------------------------------------------- recurring compositions
def spy(p, t, kid_face="neutral", kid_look=(0, 1), mum_face="neutral", mum_look=(-1, 1), sight=False, screen_fn=None, blink=False):
    """Kid on the sofa with a phone, mum behind the sofa leaning over his shoulder."""
    mum(p, 700, 985, 1.0, mum_face, "back", blink, lean=-16, look=mum_look)
    sofa(p, 540, 880)
    kid(p, 470, 880, 1.0, kid_face, "phone", False, kid_look, t=t, screen_fn=screen_fn)
    if sight:
        c = p.c
        c.save(); c.set_dash([3, 14]); p.line([(633, 668), (480, 800)], lw=5, color="#8A8F9C"); c.restore()


def scene(p, sc, t, lt, li):
    blink = (int(t * 10) % 31) == 0
    c = p.c
    if sc == 0:
        c.save(); c.translate(0, 40); spy(p, t, blink=blink); c.restore()
    elif sc == 1:
        c.save(); c.translate(540, 820); c.scale(1.15, 1.15); c.translate(-540, -820)
        spy(p, t, sight=True, blink=blink); c.restore()
    elif sc == 2:
        sofa(p, 680, 880, 360)
        kid(p, 680, 880, 1.0, "neutral", "phone", blink, (-1, 0), t=t)
        mum(p, 330, CY, 1.0, "neutral", "down", False, look=(1, 0), talk=(int(lt * 6) % 2 == 0 and lt < 1.4))
        bubble(p, 420, 560, "Who are you texting?", tail=(-40, 70), k=lt / 0.22)
    elif sc == 3:
        sx, sy, sw, sh = big_phone(p, 540, 740)
        p.rrect(sx, sy, sw, 70, 0, fill="#E8ECF2", stroke=False)
        label(p, 540, sy + 36, "Jake", "Inter-ExtraBold.ttf", 26)
        for i, (w_, mine) in enumerate(((200, False), (150, True), (230, False), (120, True))):
            chat_bubble(p, sx + 22 if not mine else sx + sw - 22 - w_, sy + 110 + i * 78, w_, mine, k=(lt - i * 0.25) / 0.2)
        # mum's reflection fades in at the bottom of the screen
        ra = min(0.38, max(0, (lt - 0.9) / 0.6) * 0.38)
        if ra > 0:
            c.save(); c.rectangle(sx + 4, sy + 4, sw - 8, sh - 8); c.clip()
            mum_head(p, 540, sy + sh - 78, 1.1, look=(0, 1), alpha=ra)
            c.restore()
        k = min(1, max(0, (lt - 1.6) / 0.3))
        if k > 0:
            ax, ay = sx + sw + 70, sy + sh - 110
            p.line([(ax + 40, ay - 40), (ax - 10, ay + 30)], lw=6, color=STY["accent"])
            p.line([(ax - 10, ay + 30), (ax + 22, ay + 18)], lw=6, color=STY["accent"])
            p.line([(ax - 10, ay + 30), (ax - 6, ay - 4)], lw=6, color=STY["accent"])
    elif sc == 4:
        spy(p, t, kid_face="flat", kid_look=(1, -1), mum_face="shock", mum_look=(-1, 0))
        tick(p, 840, 560, 26, k=(lt - 0.6) / 0.2, ok=False)
    elif sc == 5:
        sofa(p, 720, 880, 340)
        kid(p, 720, 880, 1.0, "flat", "phone", blink, (-1, 0), t=t)
        buzz(p, 720, 880 - 79, t)
        mum(p, 300, CY, 1.0, "neutral", "hips", False, look=(1, 0), talk=(int(lt * 6) % 2 == 0))
        for i, (bx, by) in enumerate(((300, 520), (470, 600), (220, 640))):
            if lt > i * 1.1:
                bubble(p, bx, by, "Who's that?", tail=(-10 if i != 2 else 30, 60), k=(lt - i * 1.1) / 0.2)
    elif sc == 6:
        sofa(p, 540, 880, 380)
        kid(p, 540, 880, 1.05, "flat", "phone", blink, (0, 0), t=t)
        bubble(p, 650, 560, "Nobody.", tail=(-60, 70), size=36, k=(lt - 0.35) / 0.2)
    elif sc == 7:
        sx, sy, sw, sh = big_phone(p, 540, 740)
        p.rrect(sx, sy, sw, 80, 0, fill="#E8ECF2", stroke=False)
        label(p, 540, sy + 40, "Group chat (12)", "Inter-ExtraBold.ttf", 26)
        cols = ["#F2B5A7", "#A7C7F2", "#BFE3B4", "#F2DFA7", "#D9C2F0", "#F7C6DA"]
        for i in range(6):
            k = (lt - 0.1 - i * 0.35) / 0.2
            if k > 0:
                y0 = sy + 105 + i * 74
                pop(p, sx + 40, y0 + 22, k); p.circle(sx + 40, y0 + 22, 17, fill=cols[i], lw=3); c.restore()
                chat_bubble(p, sx + 70, y0, [150, 210, 120, 190, 170, 140][i], k=k)
    elif sc == 8:
        sx, sy, sw, sh = big_phone(p, 540, 740)
        p.rrect(sx + 20, sy + 30, sw - 40, 240, 14, fill="#2D3140", lw=4)
        cat_face(p, 540, sy + 160, 70)
        p.line([(sx + 40, sy + 250), (sx + sw - 40, sy + 250)], lw=5, color="#6B7080")
        prog = min(1, lt / 3.2)
        p.line([(sx + 40, sy + 250), (sx + 40 + (sw - 80) * prog, sy + 250)], lw=5, color=STY["accent"])
        for i, (txt, mine) in enumerate((("haha", False), ("LOL", True), ("again", False), ("the cat", True))):
            w_ = 140 if len(txt) < 5 else 160
            chat_bubble(p, sx + 22 if not mine else sx + sw - 22 - w_, sy + 300 + i * 66, w_, mine, h=48, k=(lt - 0.3 - i * 0.4) / 0.2, text=txt)
        label(p, 540, sy + sh + 90, "12 people", "Inter-ExtraBold.ttf", 30, "#6B7080")
    elif sc == 9:
        sofa(p, 620, 880, 380)
        kid(p, 620, 880, 1.05, "happy", "phone", blink, (0, 1), t=t)
        mum(p, 250, CY, 1.0, "suspicious", "back", False, lean=8, look=(1, 0))
        for i, (hx, hy) in enumerate(((740, 600), (790, 540))):
            if int(t * 3 + i) % 2 == 0:
                heart(p, hx, hy, 16)
    elif sc == 10:
        mum(p, 380, CY, 1.05, "suspicious", "hips", blink, look=(1, -1))
        pop(p, 560, 690, lt / 0.25)
        p.ellipse(720, 560, 150, 115, fill="#FFFFFF", lw=4.5)
        p.circle(590, 680, 14, fill="#FFFFFF", lw=4); p.circle(545, 715, 8, fill="#FFFFFF", lw=3.5)
        c.restore()
        if lt > 0.15:
            pop(p, 720, 560, (lt - 0.15) / 0.25); heart(p, 720, 560, 55); c.restore()
        tick(p, 790, 615, 34, k=(lt - 1.2) / 0.2, ok=False)
    elif sc == 11:
        sx, sy, sw, sh = big_phone(p, 540, 740)
        p.rrect(sx + 20, sy + 60, sw - 40, 360, 12, fill="#F5E6CF", lw=4)
        cat_face(p, 540, sy + 250, 95)
        if "s" not in _MEME:
            _MEME["s"] = stroke_text_surface(["TOP TEXT"], 40)
            _MEME["b"] = stroke_text_surface(["BOTTOM TEXT"], 40)
        for key, yy in (("s", sy + 72), ("b", sy + 360)):
            surf = _MEME[key][0]; c.set_source_surface(surf, 540 - surf.get_width() / 2, yy); c.paint()
        for i in range(3):
            chat_bubble(p, sx + 22 if i % 2 == 0 else sx + sw - 162, sy + 450 + i * 60, 140, i % 2 == 1, h=44, k=(lt - 0.3 - i * 0.3) / 0.2,
                        text=["haha", "haha", "LOL"][i])
    elif sc == 12:
        sub = li - 12  # 0, 1, 2
        lt2 = t - segs[li]["start"]
        for i, (cx, txt) in enumerate(((270, "Look"), (540, "Open mouth"), (810, "Ask"))):
            p.rrect(cx - 120, 590, 240, 330, 18, fill="#FFFFFF", lw=4.5)
            if i == 0:
                mum_head(p, cx, 720, 0.95, look=(1, 0))
                p.line([(cx + 62, 708), (cx + 100, 708)], lw=4, color="#8A8F9C")
            elif i == 1:
                mum_head(p, cx, 720, 0.95, "talk", talk=True)
            else:
                mum_head(p, cx - 10, 740, 0.8, talk=True)
                bubble(p, cx + 55, 640, "?", tail=(-25, 35), size=30)
            label(p, cx, 875, txt, "Inter-ExtraBold.ttf", 26)
        # ticks: card 1 & 2 during "look… open your mouth", card 3 on "and ask"
        if sub >= 1:
            tick(p, 270, 960, 22, k=(t - segs[13]["start"]) / 0.2)
            tick(p, 540, 960, 22, k=(t - segs[13]["start"] - 1.0) / 0.2)
        if sub >= 2:
            tick(p, 810, 960, 22, k=lt2 / 0.2)
    elif sc == 15:
        mum(p, 330, CY, 1.0, "neutral", "point", blink, look=(1, -1), glasses=True)
        p.line([(560, 760), (530, 1010)]); p.line([(820, 760), (850, 1010)])
        p.rrect(480, 560, 400, 230, 10, fill="#FFFFFF", lw=5)
        label(p, 680, 640, "Remarkable", "Gelasio-Bold.ttf", 54)
        tick(p, 680, 720, 22, k=(lt - 0.2) / 0.2)
    elif sc == 16:
        kid(p, 770, CY, 1.0, "happy", "cert", blink, seated=False)
        mum(p, 330, CY, 1.0, "happy", "cert", blink)
        certificate(p, 550, 790, "Trust", 300, 170)
        sparkles(p, 545, 760, t, 1.25)
    elif sc == 17:
        mum(p, 760, CY, 1.0, "neutral", "down", blink)
        label(p, 400, 760, ["The Introvert", "Manual"], "Gelasio-Bold.ttf", 64)
    elif sc == 18:
        def tiny_screen():
            p.rrect(-14, -105, 28, 50, 4, fill="#F7EEF0", lw=2.5)
            p.line([(-8, -93), (8, -93)], lw=3); p.line([(-6, -85), (6, -85)], lw=3)
            p.dot(-2, -70, 4); p.dot(4, -70, 4)
        spy(p, t, kid_face="happy", kid_look=(0, 1), mum_face="neutral", mum_look=(-1, 1), sight=True, screen_fn=tiny_screen, blink=blink)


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
    c.save(); scene(p, sc, t, lt, li); c.restore()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    img = Image.fromarray(arr[:, :, [2, 1, 0]].copy())
    d = ImageDraw.Draw(img)
    if sc == 0:
        text_center(d, 250, [BRAND], font("CourierPrime-Bold.ttf", 26), "#222222")
        text_center(d, 295, ["How to Ask Who Your", "Child Is Texting"], font("Gelasio-Bold.ttf", 72), "#1A1A1A", 1.12)
    cap = CAPS[li]
    if cap:
        f = font("Inter-ExtraBold.ttf", 46)
        text_center(d, 1150, wrap(d, cap, f, 800), f, "#141414", 1.22)
    return img


if os.environ.get("FRAMES"):
    for tt in os.environ["FRAMES"].split(","):
        render(int(float(tt) * FPS)).resize((540, 960)).save(f"{OUT}_{tt}.png")
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", VOICE, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
for fi in range(NF):
    ff.stdin.write(render(fi).tobytes())
ff.stdin.close(); ff.wait()
print("done", OUT, NF)
