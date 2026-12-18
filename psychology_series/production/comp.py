"""Frame compositor: background (camera-warped) + world layer with floor reflection + glow + UI + post."""
import numpy as np, cairo, cv2
from engine import *

VIG = None
GRAIN = None

def cam_matrix(zoom, cx, cy):
    # world point (cx,cy) goes to screen centre-ish (W/2, H*0.5)
    return np.float32([[zoom, 0, W / 2 - zoom * cx], [0, zoom, H / 2 - zoom * cy]])

def warp(img, M):
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def frame(t, bg, cam, world_fn, ui_fn=None, floor=1340, refl=0.30, glow_fn=None, grade=None, fi=0):
    global VIG, GRAIN
    if VIG is None:
        VIG = make_vignette()
        rng = np.random.default_rng(7); GRAIN = [rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    zoom, cx, cy = cam
    M = cam_matrix(zoom, cx, cy)
    out = warp(bg, M) if not (zoom == 1 and cx == W / 2 and cy == H / 2) else bg.copy()
    # world layer
    ws = new_surface(); wc = cairo.Context(ws)
    wc.set_matrix(cairo.Matrix(zoom, 0, 0, zoom, M[0, 2], M[1, 2]))
    world_fn(wc, t)
    wl = surf_np(ws).astype(np.float32)
    # reflection about floor line
    fy = int(round(zoom * floor + M[1, 2]))
    if 0 < fy < H and refl > 0:
        n = min(fy, H - fy)
        src = wl[fy - n:fy][::-1]
        src = cv2.GaussianBlur(src, (0, 0), 2.2)
        fade = np.linspace(refl, 0, n, dtype=np.float32) ** 1.2
        ref = src * fade[:, None, None] / max(refl, 1e-6) * refl
        seg = out[fy:fy + n]
        out[fy:fy + n] = over(seg, ref)
    # glow from world bright parts
    out = over(out, wl)
    if glow_fn is not None:
        gs = new_surface(); gc = cairo.Context(gs); gc.set_matrix(cairo.Matrix(zoom, 0, 0, zoom, M[0, 2], M[1, 2]))
        glow_fn(gc, t); out = add_glow(out, surf_np(gs).astype(np.float32), 1.0, 0.25, 14)
    if grade is not None: out[..., :3] *= np.float32(grade)
    # post: vignette + grain (before UI so UI stays crisp)
    out[..., :3] *= VIG
    g = cv2.resize(GRAIN[fi % 6], (W, H), interpolation=cv2.INTER_NEAREST)
    out[..., :3] += g[..., None] * 3.0
    if ui_fn is not None:
        us = new_surface(); uc = cairo.Context(us); ui_fn(uc, t)
        ul = surf_np(us).astype(np.float32)
        out = over(out, ul)
    return np.clip(out[..., :3], 0, 255).astype(np.uint8)
