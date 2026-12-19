"""Frame compositor, tuned to the measured reference (analysis/05, 06, 08).

layers, back to front:
  background (static set, camera-warped)
  floor reflection of the WORLD layer (alpha 0.155*exp(-d/281), blur 5.5, sink 36 px, no tint)
  world layer (characters, floor-standing furniture, props)         -- sharp
  glow layer (optional additive bloom from glow_fn)
  vignette (radial + top/bottom ramps) + very low, slowly changing grain
  UI layer (cards/bubbles; can follow the camera push-in via ui_follow)
  caption layer (never scaled)
"""
import numpy as np, cairo, cv2
from engine import *

REFL_A0, REFL_LEN, REFL_SIGMA, REFL_SINK = 0.11, 190.0, 9.0, 36
VIG = None
GRAIN = None

def make_vignette2():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt((xx - 540) ** 2 + ((yy - 1150) * 0.82) ** 2)
    u = np.clip((r - 380) / (1250 - 380), 0, 1); u = u * u * (3 - 2 * u)
    v = 1 - 0.58 * u                                       # corners ~0.42
    top = np.clip(yy / (0.18 * H), 0, 1); top = 0.55 + 0.45 * top * top * (3 - 2 * top)
    bot = np.clip((H - yy) / (0.18 * H), 0, 1); bot = 0.62 + 0.38 * bot * bot * (3 - 2 * bot)
    return (v * top * bot)[..., None].astype(np.float32)

def cam_matrix(zoom, cx, cy):
    return np.float32([[zoom, 0, W / 2 - zoom * cx], [0, zoom, H / 2 - zoom * cy]])

def warp(img, M):
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def floor_reflection(out, wl, fy, zoom=1.0):
    if not (0 < fy < H - 4): return out
    sink = int(round(REFL_SINK * zoom)); n = H - fy
    d = np.arange(n)
    src_rows = fy - 1 - sink - d
    ok = src_rows >= 0
    if not ok.any(): return out
    ref = np.zeros((n, W, 4), np.float32)
    ref[ok] = wl[src_rows[ok]]
    s = REFL_SIGMA * zoom * 0.5
    small = cv2.resize(ref, (W // 2, max(1, n // 2)), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), s)
    ref = cv2.resize(small, (W, n), interpolation=cv2.INTER_LINEAR)
    a = (REFL_A0 * np.exp(-d / (REFL_LEN * zoom))).astype(np.float32)
    ref *= a[:, None, None]
    seg = out[fy:]
    seg[..., :3] = ref[..., :3] + seg[..., :3] * (1 - ref[..., 3:4] / 255.0)
    return out

def _layer_np(fn, t, matrix=None):
    s = new_surface(); c = cairo.Context(s)
    if matrix is not None: c.set_matrix(matrix)
    fn(c, t)
    return surf_np(s).astype(np.float32)

def frame(t, bg, cam, world_fn, ui_fn=None, floor=1390, refl=1.0, glow_fn=None, grade=None, fi=0,
          cap_fn=None, ui_follow=None, shake=(0, 0)):
    """cam = (zoom, cx, cy): world point (cx, cy) maps to screen centre.
    ui_follow: (zoom_now / zoom_at_shot_start) -> UI layer is scaled about the screen centre by this (world-space UI feel)."""
    global VIG, GRAIN
    if VIG is None:
        VIG = make_vignette2()
        rng = np.random.default_rng(7); GRAIN = [cv2.GaussianBlur(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 0.6) for _ in range(4)]
    zoom, cx, cy = cam
    M = cam_matrix(zoom, cx, cy); M[0, 2] += shake[0]; M[1, 2] += shake[1]
    out = warp(bg, M) if not (zoom == 1 and cx == W / 2 and cy == H / 2 and shake == (0, 0)) else bg.copy()
    mat = cairo.Matrix(zoom, 0, 0, zoom, float(M[0, 2]), float(M[1, 2]))
    wl = _layer_np(world_fn, t, mat)
    fy = int(round(zoom * floor + M[1, 2]))
    if refl > 0: out = floor_reflection(out, wl, fy, zoom)
    out = over(out, wl)
    if glow_fn is not None:
        gl = _layer_np(glow_fn, t, mat); out = add_glow(out, gl, 1.0, 0.25, 14)
    if grade is not None: out[..., :3] *= np.float32(grade)
    out[..., :3] *= VIG
    g = cv2.resize(GRAIN[(fi // 3) % 4], (W, H), interpolation=cv2.INTER_LINEAR)
    out[..., :3] += g[..., None] * 1.6
    if ui_fn is not None:
        if ui_follow and abs(ui_follow - 1) > 1e-4:
            k = ui_follow; m = cairo.Matrix(k, 0, 0, k, W / 2 * (1 - k), H / 2 * (1 - k))
            out = over(out, _layer_np(ui_fn, t, m))
        else:
            out = over(out, _layer_np(ui_fn, t))
    if cap_fn is not None: out = over(out, _layer_np(cap_fn, t))
    return np.clip(out[..., :3], 0, 255).astype(np.uint8)
