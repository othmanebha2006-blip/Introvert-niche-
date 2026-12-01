"""v6 'premium finish' layer, built from pixel measurements of the reference videos
(scratchpad/finish/agent_*.md). 1080x1920 coordinates."""
import math, random
from PIL import Image, ImageDraw

W = 1080
OUTLINE_WARM = (30, 20, 16)
SKINS = [(249, 227, 212), (245, 215, 198), (229, 185, 152), (195, 142, 107), (136, 91, 66)]
HAIRS = [((24, 17, 15), .28), ((47, 32, 23), .22), ((92, 59, 40), .25), ((200, 164, 102), .20)]
ROW_Y = [481, 518, 555, 592, 629, 666, 702]          # head centres, back -> front
RAIL_Y0, RAIL_Y1 = 759, 766

def _pick(rnd, items):
    r = rnd.random() * sum(w for _, w in items); a = 0
    for v, w in items:
        a += w
        if r <= a: return v
    return items[-1][0]

class Crowd:
    """7-row overlapping crowd strip; each fan bobs on its own sine (period ~1.4 s, +-1.2..2.2 px)."""
    def __init__(self, team_cols, seed=3, white_share=0.45):
        rnd = random.Random(seed); self.fans = []
        ph1, ph2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
        for r, cy in enumerate(ROW_Y):
            pitch = 27.5 + 1.29 * r; head = 0.85 * pitch; x = -pitch + (pitch / 2 if r % 2 else 0)
            i = 0
            while x < W + pitch:
                # low-frequency clumping of shirt colours (blobs 3-6 fans wide, 2-4 rows tall)
                n = math.sin(x / 140 + ph1 + r * 0.55) + 0.7 * math.sin(x / 63 - r * 0.9 + ph2)
                n += rnd.uniform(-0.9, 0.9)  # per-fan scatter on top of the clumps
                if n > 0.35 - white_share: col = team_cols[int((x / 170 + r * 0.4 + 10) % len(team_cols))]
                else: col = (255, 255, 255)
                skin = rnd.choice(SKINS); hair = _pick(rnd, HAIRS) if rnd.random() < 0.6 else None
                amp = 1.2 + rnd.random() * 1.0; ph = rnd.uniform(0, 6.28)
                self.fans.append((r, x, cy, pitch, head, col, skin, hair, amp, ph)); x += pitch; i += 1

    def draw(self, c, t, ss=2):
        y0, y1 = 440, RAIL_Y1 + 4
        im = Image.new('RGB', (W * ss, (y1 - y0) * ss), (255, 255, 255)); g = ImageDraw.Draw(im)
        ow = int(2.7 * ss)
        def S(v): return v * ss
        for r, x, cy, pitch, head, col, skin, hair, amp, ph in self.fans:
            dy = amp * math.sin(t * 2 * math.pi / 1.4 + ph)
            cyy = cy + dy - y0; bw = 0.96 * pitch; btop = cyy + head * 0.25; bbot = cyy + 1.05 * pitch
            g.rounded_rectangle((S(x - bw / 2), S(btop), S(x + bw / 2), S(bbot)), radius=int(S(bw * 0.4)), fill=col, outline=OUTLINE_WARM, width=ow)
            hr = head / 2
            g.ellipse((S(x - hr), S(cyy - hr), S(x + hr), S(cyy + hr)), fill=skin, outline=OUTLINE_WARM, width=ow)
            if hair:  # flat-bottomed cap over the upper half, no outline on the hairline
                g.pieslice((S(x - hr), S(cyy - hr), S(x + hr), S(cyy + hr)), 180, 360, fill=hair)
                g.arc((S(x - hr), S(cyy - hr), S(x + hr), S(cyy + hr)), 180, 360, fill=OUTLINE_WARM, width=ow)
        # white gap under the front row, then the rail
        g.rectangle((0, S(RAIL_Y0 - 12 - y0), S(W), S(RAIL_Y0 - y0)), fill=(255, 255, 255))
        g.rectangle((0, S(RAIL_Y0 - y0), S(W), S(RAIL_Y1 - y0)), fill=(14, 13, 14))
        strip = im.resize((W, y1 - y0), Image.LANCZOS)
        c.paste(strip, (0, y0))
