#!/usr/bin/env python3
"""
Transformers: Prime Soundwave (S4 Master) — Native 360px Retina (666x720 PNG, Hand-Drawn Sakuga Edition).

Key Engineering Guarantees:
- Approved S4 static master driven directly (`idle[0]` == pixel-identical resized S4 reference).
- Premultiplied-alpha HAMMING scaling everywhere; zero UnsharpMask; zero dirty RGB on alpha==0.
- Row 4 `jumping` (31f pure hand-drawn 16-pose cel sequence, ~17.5 FPS): 16 genuine artist-drawn 3D solid-metal poses
  (S4 Robot -> 7% -> 14% -> 21% -> 28% -> 35% Head-Flip Dive -> 43% Half-Tuck -> 50% Belly-Up 0° Winglets Down ->
  3D-blueprint-calibrated strictly monotonic CW 180° barrel roll: 26° -> 52° -> 78° Knife-Edge -> 105° Over-Top ->
  132° Dorsal Sweep -> 158° Level-Out -> 172° Bay Close -> 180° Stealth UAV Drone, plus exact reverse) —
  ZERO wing flip, ZERO snap-back flicker, ZERO static duplicate frames!
- Row 0 `idle` (48f, ~10.6s): 4-stage hand-drawn Laserbeak chest detach (0% -> 30% hinge unlock -> 60% unfold -> 88% hover)
  -> out-of-frame patrol -> silky 5-stage hand-drawn arm raise (0% -> 25% -> 55% -> 78% -> 100%) -> mid-air landing flare ->
  two-eyed Laserbeak head-tilt with affectionate 02 :) smiley reply -> takeoff -> 5-stage arm lower + smooth mid-air bank-turn
  facing viewer-left into 88% chest hover-align -> 60% fold-in -> 30% hinge close -> pristine S4 neutral.
- Row 8 `review`: Identical to `idle` (matching Shockwave V3.5/V3.6 so Orca never gets stuck in completion pose!).
- Row 1 & 2 `running-right/left` (48f): Crisp unwarped original Stealth UAV Drone (ZERO awkward rotation/skew!)
  with live pulsing 4-layer purple plasma afterburner flame + rich wingtip vortex ribbons, nose airflow arcs,
  and supersonic wind speed lines!
- Row 7 `running` (48f, ~5.9s unhurried loop): Twin bold segmented metallic tentacles writhe out slowly -> probe ->
  reverse retract -> palm raises -> EXACT artist-drawn Image #1 Space Bridge (crisp emerald/lavender center +
  softly blurred translucent cyan outer glare, ZERO black disc!) expands from palm center -> spins serenely -> shrinks to zero.
"""
from __future__ import annotations

import json
import math
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CHAR_DIR = Path(__file__).resolve().parents[1]
LAYER_DIR = CHAR_DIR / "src" / "layers"
RGBA_DIR = CHAR_DIR / "src" / "rgba"
OUT_DIR = CHAR_DIR / "dist" / "orca-360" / "soundwave-tfp-s5-360"
PRE_DIR = CHAR_DIR / "preview" / "native-360"
DIST_DIR = CHAR_DIR / "dist"

W, H = 666, 720
COLS_ORCA = 48
TAU = math.tau

# Uniform projection from 864x1152 full-body S4 space -> 666x720 Retina canvas
SRC_W, SRC_H = 864, 1152
SCALE = 684.0 / 1005.0
SCALED_W = round(SRC_W * SCALE)  # 588
SCALED_H = round(SRC_H * SCALE)  # 784
PROJ_OX = 52
PROJ_OY = 18 - round(120 * SCALE)  # -64


def clean(im: Image.Image) -> Image.Image:
    a = np.array(im.convert("RGBA"))
    a[a[..., 3] == 0, :3] = 0
    return Image.fromarray(a, "RGBA")


def premul_resize(im: Image.Image, size: tuple[int, int]) -> Image.Image:
    arr = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255.0
    al = arr[..., 3:4]
    pm = np.concatenate([arr[..., :3] * al, al], axis=-1)
    chans = [Image.fromarray(pm[..., i], "F").resize(size, Image.Resampling.HAMMING) for i in range(4)]
    out = np.stack([np.asarray(c) for c in chans], axis=-1)
    a = np.clip(out[..., 3:4], 0.0, 1.0)
    rgb = np.where(a > 1e-4, out[..., :3] / np.maximum(a, 1e-4), 0.0)
    rgb = np.where(a > 1e-4, np.clip(rgb, 0.0, 1.0), 0.0)
    res = np.concatenate([rgb, a], axis=-1)
    return Image.fromarray((res * 255.0 + 0.5).astype(np.uint8), "RGBA")


def project_s4(im_864: Image.Image) -> Image.Image:
    scaled = premul_resize(clean(im_864), (SCALED_W, SCALED_H))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(scaled, (PROJ_OX, PROJ_OY))
    return clean(canvas)


def s4_to_hd(x: float, y: float) -> tuple[float, float]:
    return (PROJ_OX + x * SCALE, PROJ_OY + y * SCALE)


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def smooth(x: float) -> float:
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def ease_out(x: float) -> float:
    x = clamp(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in(x: float) -> float:
    x = clamp(x)
    return x ** 2.2


def load_font(size: int, cjk: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    paths = (
        ["/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/PingFang.ttc"]
        if cjk
        else ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Hiragino Sans GB.ttc"]
    )
    for p in paths:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def composite_rotated(
    canvas: Image.Image,
    part: Image.Image,
    pivot_src: tuple[float, float],
    dst_pos: tuple[float, float],
    angle_deg: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float | None = None,
    alpha_mul: float = 1.0,
    flip_x: bool = False,
) -> None:
    if alpha_mul <= 0.005:
        return
    if scale_y is None:
        scale_y = scale_x
    im = part.copy()
    px, py = pivot_src
    if flip_x:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        px = im.width - px
    if abs(scale_x - 1.0) > 1e-3 or abs(scale_y - 1.0) > 1e-3:
        nw = max(2, round(im.width * scale_x))
        nh = max(2, round(im.height * scale_y))
        im = premul_resize(im, (nw, nh))
        px *= scale_x
        py *= scale_y
    if abs(angle_deg) > 1e-3:
        cx0, cy0 = im.width / 2.0, im.height / 2.0
        rx, ry = px - cx0, py - cy0
        im = im.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
        rad = math.radians(-angle_deg)
        px = rx * math.cos(rad) - ry * math.sin(rad) + im.width / 2.0
        py = rx * math.sin(rad) + ry * math.cos(rad) + im.height / 2.0
    if alpha_mul < 0.999:
        a = np.array(im)
        a[..., 3] = np.clip(a[..., 3].astype(np.float32) * alpha_mul + 0.5, 0, 255).astype(np.uint8)
        im = clean(Image.fromarray(a, "RGBA"))
    x0 = int(round(dst_pos[0] - px))
    y0 = int(round(dst_pos[1] - py))
    if x0 + im.width <= 0 or y0 + im.height <= 0 or x0 >= canvas.width or y0 >= canvas.height:
        return
    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    sx1 = min(im.width, canvas.width - x0)
    sy1 = min(im.height, canvas.height - y0)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    crop = im.crop((sx0, sy0, sx1, sy1))
    canvas.alpha_composite(crop, (max(0, x0), max(0, y0)))


def draw_badge(im: Image.Image, text: str, alpha: int = 235, red: bool = False) -> Image.Image:
    out = im.copy()
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = (150, 2, 516, 51)
    edge = (255, 82, 108, alpha) if red else (196, 118, 255, alpha)
    fill = (24, 14, 28, alpha) if red else (17, 22, 38, alpha)
    tcol = (255, 194, 206, alpha) if red else (232, 224, 255, alpha)
    d.rounded_rectangle(box, radius=14, fill=fill, outline=edge, width=2)
    d.text((333, 26), text, font=load_font(26), anchor="mm", fill=tcol)
    out.alpha_composite(layer)
    return clean(out)


# ==============================================================================
# VISOR EFFECTS: Classic 02 Neon Pink-Magenta :) Smiley + Acoustic Glint + Red Crack
# ==============================================================================

def make_visor_mask_hd() -> Image.Image:
    pts = [
        s4_to_hd(284, 344), s4_to_hd(318, 368), s4_to_hd(350, 366), s4_to_hd(424, 318),
        s4_to_hd(448, 326), s4_to_hd(434, 382), s4_to_hd(386, 412), s4_to_hd(370, 464),
        s4_to_hd(348, 462), s4_to_hd(324, 464), s4_to_hd(306, 410), s4_to_hd(284, 380),
    ]
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m.filter(ImageFilter.GaussianBlur(1.8))


VISOR_MASK_HD = make_visor_mask_hd()
VISOR_CENTER_HD = s4_to_hd(345, 400)


def overlay_visor_smiley(
    base_hd: Image.Image,
    intensity: float = 1.0,
    dx: float = 0.0,
    dy: float = 0.0,
    scale: float = 1.0,
    pulse: float = 0.0,
) -> Image.Image:
    if intensity <= 0.01:
        return base_hd.copy()
    S = 4
    box = 160
    cw, ch = box * S, box * S
    glow = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    core = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dg, dc = ImageDraw.Draw(glow), ImageDraw.Draw(core)

    cx, cy = cw // 2, ch // 2
    rx = int(round(21.5 * scale * S))
    ry = int(round(23.0 * scale * S))

    dg.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(255, 65, 225, 255), width=int(4.4 * S))
    dc.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=(255, 222, 252, 255), width=int(2.0 * S))

    ex_l = cx - int(round(7.6 * scale * S))
    ex_r = cx + int(round(7.0 * scale * S))
    ey = cy - int(round(4.8 * scale * S))
    er_g = max(2, int(round(3.6 * scale * S)))
    er_c = max(1, int(round(2.1 * scale * S)))
    for ex in (ex_l, ex_r):
        dg.ellipse((ex - er_g, ey - er_g, ex + er_g, ey + er_g), fill=(255, 60, 220, 255))
        dc.ellipse((ex - er_c, ey - er_c, ex + er_c, ey + er_c), fill=(255, 236, 254, 255))

    srx, sry = int(round(12.5 * scale * S)), int(round(11.0 * scale * S))
    sb = (cx - srx, cy - sry + int(2.2 * scale * S), cx + srx, cy + sry + int(2.2 * scale * S))
    dg.arc(sb, start=18, end=162, fill=(255, 65, 225, 255), width=int(3.8 * S))
    dc.arc(sb, start=18, end=162, fill=(255, 226, 252, 255), width=int(1.8 * S))

    bloom_w = glow.filter(ImageFilter.GaussianBlur((8.0 + 3.0 * pulse) * S))
    bloom_m = glow.filter(ImageFilter.GaussianBlur(3.2 * S))

    comp = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    comp = Image.alpha_composite(comp, bloom_w)
    comp = Image.alpha_composite(comp, bloom_m)
    comp = Image.alpha_composite(comp, glow.filter(ImageFilter.GaussianBlur(1.0 * S)))
    comp = Image.alpha_composite(comp, core)
    comp = comp.resize((box, box), Image.Resampling.LANCZOS).rotate(3.5, resample=Image.Resampling.BICUBIC)

    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = int(round(VISOR_CENTER_HD[0] + dx - box / 2))
    py = int(round(VISOR_CENTER_HD[1] + dy - box / 2))
    fx.paste(comp, (px, py), comp)

    arr = np.array(fx)
    vm = np.array(VISOR_MASK_HD, dtype=np.float32) / 255.0
    arr[..., 3] = np.clip(arr[..., 3].astype(np.float32) * vm * intensity + 0.5, 0, 255).astype(np.uint8)
    out = base_hd.copy()
    out.alpha_composite(clean(Image.fromarray(arr, "RGBA")))
    return clean(out)


def overlay_visor_glint(base_hd: Image.Image, alpha: float = 0.65, y_off: float = 0.0) -> Image.Image:
    if alpha <= 0.01:
        return base_hd.copy()
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fx)
    cx, cy = VISOR_CENTER_HD[0], VISOR_CENTER_HD[1] + y_off
    pts = [
        (cx - 44, cy), (cx - 26, cy), (cx - 17, cy - 11), (cx - 8, cy + 12),
        (cx + 1, cy - 16), (cx + 10, cy + 10), (cx + 19, cy - 7), (cx + 28, cy), (cx + 46, cy),
    ]
    d.line(pts, fill=(230, 80, 255, int(215 * alpha)), width=5)
    g = fx.filter(ImageFilter.GaussianBlur(4.0))
    ImageDraw.Draw(fx).line(pts, fill=(255, 224, 255, int(245 * alpha)), width=2)
    comp = Image.alpha_composite(g, fx)
    arr = np.array(comp)
    vm = np.array(VISOR_MASK_HD, dtype=np.float32) / 255.0
    arr[..., 3] = np.clip(arr[..., 3].astype(np.float32) * vm + 0.5, 0, 255).astype(np.uint8)
    out = base_hd.copy()
    out.alpha_composite(clean(Image.fromarray(arr, "RGBA")))
    return clean(out)


def overlay_visor_cracked_red(base_hd: Image.Image, phase: float) -> Image.Image:
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(fx)
    cx, cy = VISOR_CENTER_HD
    d.ellipse((cx - 56, cy - 56, cx + 56, cy + 56), fill=(255, 25, 55, int(85 + 35 * math.sin(phase))))
    cracks = [
        [(cx - 2, cy + 2), (cx - 16, cy - 12), (cx - 34, cy - 18), (cx - 48, cy - 30)],
        [(cx - 2, cy + 2), (cx + 14, cy - 10), (cx + 32, cy - 22), (cx + 46, cy - 14)],
        [(cx - 2, cy + 2), (cx + 10, cy + 16), (cx + 26, cy + 28)],
        [(cx - 2, cy + 2), (cx - 14, cy + 18), (cx - 24, cy + 36)],
        [(cx - 16, cy - 12), (cx - 12, cy - 32)],
        [(cx + 14, cy - 10), (cx + 22, cy + 6)],
    ]
    for pts in cracks:
        d.line(pts, fill=(255, 55, 85, 235), width=4)
    g = fx.filter(ImageFilter.GaussianBlur(3.2))
    d2 = ImageDraw.Draw(fx)
    for pts in cracks:
        d2.line(pts, fill=(255, 220, 228, 255), width=2)
    comp = Image.alpha_composite(g, fx)
    arr = np.array(comp)
    vm = np.array(VISOR_MASK_HD, dtype=np.float32) / 255.0
    arr[..., 3] = np.clip(arr[..., 3].astype(np.float32) * vm + 0.5, 0, 255).astype(np.uint8)
    out = base_hd.copy()
    out.alpha_composite(clean(Image.fromarray(arr, "RGBA")))
    return clean(out)


def overlay_palm_cyan_glow(canvas_hd: Image.Image, palm_center_hd: tuple[float, float], strength: float) -> Image.Image:
    if strength <= 0.02:
        return canvas_hd
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx, cy = palm_center_hd
    ImageDraw.Draw(glow).ellipse((cx - 58, cy - 36, cx + 58, cy + 44), fill=(72, 240, 224, int(118 * strength)))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    ca = np.array(canvas_hd)[..., 3].astype(np.float32) / 255.0
    ga = np.array(glow)
    ga[..., 3] = np.clip(ga[..., 3].astype(np.float32) * ca + 0.5, 0, 255).astype(np.uint8)
    out = canvas_hd.copy()
    out.alpha_composite(clean(Image.fromarray(ga, "RGBA")))
    return clean(out)


# ==============================================================================
# PROCEDURAL SEGMENTED METALLIC TENTACLES + ARTIST-DRAWN 3-PRONGED CLAWS
# ==============================================================================

def eval_bezier(p0, p1, p2, p3, t: float) -> tuple[float, float]:
    mt = 1.0 - t
    x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
    y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
    return (x, y)


def draw_segmented_tentacle(
    canvas_864: Image.Image,
    ctrl_pts: list[tuple[float, float]],
    ext: float,
    wave_phase: float,
    wave_amp: float,
    claw_im: Image.Image,
    claw_pivot: tuple[float, float],
    claw_base_angle_deg: float,
    pulse_phase: float,
    tile_pm: np.ndarray,
    flip_normal: bool = False,
) -> None:
    """
    Drive the REAL artist-painted cylindrical gunmetal-silver + recessed glowing purple tentacle
    texture (`artist_tentacle_tile.png`, extracted directly from kf04_work_tentacles.png!) along
    a live writhing/extending cubic Bezier spline via exact sub-pixel premultiplied-alpha texture mapping!
    - 100% genuine artist brushwork, cylindrical steel shading, and dark ink contours (ZERO cheap flat polygons!).
    - 100% opaque solid hose (ZERO hollow spring gaps!).
    - Rings anchored to the claw tip so they physically slither out of Soundwave's waist and retract back in!
    """
    if ext <= 0.03:
        return
    p0, p1, p2, p3 = ctrl_pts
    n_dense = max(24, int(round(88 * ext)))
    raw_pts = np.zeros((n_dense, 2), dtype=np.float32)
    for i in range(n_dense):
        u = (i / max(1, n_dense - 1)) * ext
        bx, by = eval_bezier(p0, p1, p2, p3, u)
        du = 0.012
        bx2, by2 = eval_bezier(p0, p1, p2, p3, min(1.0, u + du))
        bx1, by1 = eval_bezier(p0, p1, p2, p3, max(0.0, u - du))
        tx, ty = bx2 - bx1, by2 - by1
        mag = math.hypot(tx, ty) + 1e-6
        nx, ny = -ty / mag, tx / mag
        env = smooth(u / max(0.25, ext)) * (0.25 + 0.75 * smooth(u)) * (1.0 - 0.18 * (u ** 3))
        wiggle = wave_amp * env * math.sin(wave_phase - u * 2.85)
        raw_pts[i, 0] = bx + nx * wiggle
        raw_pts[i, 1] = by + ny * wiggle

    seg_vec = np.diff(raw_pts, axis=0)
    seg_len = np.hypot(seg_vec[:, 0], seg_vec[:, 1])
    cum_s = np.concatenate([[0.0], np.cumsum(seg_len)]).astype(np.float32)
    total_len = float(cum_s[-1])
    if total_len < 2.0:
        return

    # Tight canvas ROI enclosing the entire tentacle (+30px margin)
    H_c, W_c = canvas_864.height, canvas_864.width
    x_min = max(0, int(math.floor(float(raw_pts[:, 0].min()) - 30)))
    x_max = min(W_c, int(math.ceil(float(raw_pts[:, 0].max()) + 30)))
    y_min = max(0, int(math.floor(float(raw_pts[:, 1].min()) - 30)))
    y_max = min(H_c, int(math.ceil(float(raw_pts[:, 1].max()) + 30)))
    if x_max <= x_min or y_max <= y_min:
        return

    rw, rh = x_max - x_min, y_max - y_min
    best_d2 = np.full((rh, rw), 1e9, dtype=np.float32)
    best_s = np.zeros((rh, rw), dtype=np.float32)
    best_r = np.zeros((rh, rw), dtype=np.float32)

    R_MAX = 26.0
    r_pad = 28.0
    for k in range(n_dense - 1):
        sl = float(seg_len[k])
        if sl < 1e-4:
            continue
        ax, ay = float(raw_pts[k, 0]), float(raw_pts[k, 1])
        bx, by = float(raw_pts[k + 1, 0]), float(raw_pts[k + 1, 1])
        tx_k, ty_k = (bx - ax) / sl, (by - ay) / sl
        nx_k, ny_k = -ty_k, tx_k

        lx0 = max(x_min, int(math.floor(min(ax, bx) - r_pad))) - x_min
        lx1 = min(x_max, int(math.ceil(max(ax, bx) + r_pad))) - x_min
        ly0 = max(y_min, int(math.floor(min(ay, by) - r_pad))) - y_min
        ly1 = min(y_max, int(math.ceil(max(ay, by) + r_pad))) - y_min
        if lx1 <= lx0 or ly1 <= ly0:
            continue

        xs = np.arange(x_min + lx0, x_min + lx1, dtype=np.float32)[None, :]
        ys = np.arange(y_min + ly0, y_min + ly1, dtype=np.float32)[:, None]
        dx = xs - ax
        dy = ys - ay
        proj = dx * tx_k + dy * ty_k
        proj_c = np.clip(proj, 0.0, sl)
        # Signed perpendicular distance from spline
        perp = dx * nx_k + dy * ny_k
        # True Euclidean squared distance to segment (handles bends cleanly without corner gaps!)
        ex = dx - proj_c * tx_k
        ey = dy - proj_c * ty_k
        d2 = ex * ex + ey * ey

        sub_best = best_d2[ly0:ly1, lx0:lx1]
        better = (d2 < sub_best) & (d2 <= R_MAX * R_MAX)
        if np.any(better):
            sub_best[better] = d2[better]
            best_s[ly0:ly1, lx0:lx1][better] = cum_s[k] + proj_c[better]
            # Preserve smooth sign even around rounded segment joints
            signed_r = np.where(perp >= 0.0, np.sqrt(d2), -np.sqrt(d2))
            best_r[ly0:ly1, lx0:lx1][better] = signed_r[better]

    valid = best_d2 < (R_MAX * R_MAX)
    if not np.any(valid):
        return

    # Sample seamless 2x supersampled artist_tentacle_tile (105x105 px -> step=0.5px, r in [-26..+26])!
    th, tw, _ = tile_pm.shape
    vy, vx = np.where(valid)
    s_v = best_s[vy, vx]
    r_v = best_r[vy, vx]
    if flip_normal:
        r_v = -r_v

    # Subtle natural waist-to-tip taper matching kf04_work_tentacles.png (~1.04 at waist -> ~0.92 at claw)
    frac_v = s_v / max(1.0, total_len)
    rad_scale = 1.04 - 0.12 * frac_v * ext
    r_norm = r_v / rad_scale

    # Anchor tile texture to the CLAW TIP so rings physically slither out of Soundwave's waist!
    u_tex = ((total_len - s_v) * 2.0) % float(tw)
    v_tex = (th - 1) * 0.5 + r_norm * 2.0

    in_v = (v_tex >= 0.0) & (v_tex <= th - 1.001)
    if np.any(in_v):
        vy_i, vx_i = vy[in_v], vx[in_v]
        ui, vi = u_tex[in_v], v_tex[in_v]
        x0 = np.floor(ui).astype(np.int32)
        x1 = (x0 + 1) % tw  # cyclic seamless wrap!
        y0 = np.floor(vi).astype(np.int32)
        y1 = np.clip(y0 + 1, 0, th - 1)
        fx = (ui - x0)[:, None]
        fy = (vi - y0)[:, None]
        c00 = tile_pm[y0, x0]
        c10 = tile_pm[y0, x1]
        c01 = tile_pm[y1, x0]
        c11 = tile_pm[y1, x1]
        samp = (c00 * (1.0 - fx) + c10 * fx) * (1.0 - fy) + (c01 * (1.0 - fx) + c11 * fx) * fy

        # Subtle living energon breathing pulse strictly on the artist's recessed purple seam pixels!
        a_s = np.clip(samp[:, 3:4], 0.0, 1.0)
        rgb_s = np.where(a_s > 1e-4, np.clip(samp[:, :3] / np.maximum(a_s, 1e-4), 0.0, 1.0), 0.0)
        purple_w = np.clip((rgb_s[:, 0] - rgb_s[:, 1]) * 1.4 + (rgb_s[:, 2] - rgb_s[:, 1]) * 1.1 - 0.18, 0.0, 1.0)
        pulse_v = 0.14 * math.sin(pulse_phase - float(frac_v[in_v].mean()) * 3.0) + 0.14 * np.sin(pulse_phase - frac_v[in_v] * 6.5)
        boost = (1.0 + purple_w * pulse_v)[:, None]
        rgb_s = np.clip(rgb_s * boost, 0.0, 1.0)

        out_roi = np.zeros((rh, rw, 4), dtype=np.uint8)
        out_roi[vy_i, vx_i, :3] = np.clip(rgb_s * 255.0 + 0.5, 0, 255).astype(np.uint8)
        out_roi[vy_i, vx_i, 3] = np.clip(a_s[:, 0] * 255.0 + 0.5, 0, 255).astype(np.uint8)
        out_roi[out_roi[..., 3] == 0, :3] = 0
        canvas_864.alpha_composite(Image.fromarray(out_roi, "RGBA"), (x_min, y_min))

    # Composite artist-drawn 3-pronged metallic claw COAXIALLY socketed onto the spline tip!
    tip_x, tip_y = float(raw_pts[-1, 0]), float(raw_pts[-1, 1])
    k_back = max(0, len(raw_pts) - 5)
    tx_e = float(raw_pts[-1, 0] - raw_pts[k_back, 0])
    ty_e = float(raw_pts[-1, 1] - raw_pts[k_back, 1])
    tmag_e = math.hypot(tx_e, ty_e) + 1e-6
    tx_u, ty_u = tx_e / tmag_e, ty_e / tmag_e
    live_angle_deg = -math.degrees(math.atan2(ty_u, tx_u))
    rot_deg = live_angle_deg - claw_base_angle_deg
    claw_scale = 0.62 + 0.38 * smooth(ext)
    composite_rotated(
        canvas_864,
        claw_im,
        pivot_src=claw_pivot,
        dst_pos=(tip_x - tx_u * 4.0, tip_y - ty_u * 4.0),
        angle_deg=rot_deg,
        scale_x=claw_scale,
        alpha_mul=min(1.0, ext * 3.0),
    )


# ==============================================================================
# UAV STEALTH DRONE: Crisp Unwarped Master + Live Purple Jet + Supersonic Airflow!
# ==============================================================================

def prepare_uav_master(uav_raw: Image.Image) -> tuple[Image.Image, dict[str, tuple[float, float]], float, float, float]:
    """Scale uav_drone cleanly into 666x720 with generous margin for purple exhaust & airflow streaks!"""
    bbox = uav_raw.getbbox()
    crop = uav_raw.crop(bbox)
    sc = min(475.0 / crop.width, 420.0 / crop.height)
    nw, nh = round(crop.width * sc), round(crop.height * sc)
    uav_s = premul_resize(crop, (nw, nh))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ox = 72
    oy = (H - nh) // 2 + 12
    canvas.alpha_composite(uav_s, (ox, oy))

    def map_pt(x: float, y: float) -> tuple[float, float]:
        return (ox + (x - bbox[0]) * sc, oy + (y - bbox[1]) * sc)

    anchors = {
        "nozzle": map_pt(728, 468),
        "wingtip_far": map_pt(190, 348),
        "wingtip_near": map_pt(815, 706),
        "tail_far": map_pt(555, 268),
        "tail_near": map_pt(770, 344),
        "nose": map_pt(85, 756),
        "center": (ox + nw / 2.0, oy + nh / 2.0),
    }
    ox_full = ox - bbox[0] * sc
    oy_full = oy - bbox[1] * sc
    return clean(canvas), anchors, sc, ox_full, oy_full


def project_uav_space(im_864: Image.Image, sc: float, ox_full: float, oy_full: float) -> Image.Image:
    """Apply the EXACT constant rigid UAV projection so the aircraft barrel-rolls around a pinned 3D axis!"""
    nw, nh = round(im_864.width * sc), round(im_864.height * sc)
    im_s = premul_resize(clean(im_864), (nw, nh))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    x0, y0 = round(ox_full), round(oy_full)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = min(nw, W - x0), min(nh, H - y0)
    if sx1 > sx0 and sy1 > sy0:
        canvas.alpha_composite(im_s.crop((sx0, sy0, sx1, sy1)), (max(0, x0), max(0, y0)))
    return clean(canvas)


def project_by_com(im_864: Image.Image, sc: float, target_com: tuple[float, float]) -> Image.Image:
    """Project an 864x1152 mid-air transformation frame by alpha center-of-mass for zero-jump scale/position continuity."""
    arr = np.asarray(im_864)
    ys, xs = np.where(arr[..., 3] > 128)
    cx_src, cy_src = float(xs.mean()), float(ys.mean())
    nw, nh = round(im_864.width * sc), round(im_864.height * sc)
    im_s = premul_resize(clean(im_864), (nw, nh))
    x0 = round(target_com[0] - cx_src * sc)
    y0 = round(target_com[1] - cy_src * sc)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    sx1, sy1 = min(nw, W - x0), min(nh, H - y0)
    if sx1 > sx0 and sy1 > sy0:
        canvas.alpha_composite(im_s.crop((sx0, sy0, sx1, sy1)), (max(0, x0), max(0, y0)))
    return clean(canvas)


def render_uav_airflow_flight(
    uav_hd: Image.Image,
    anchors: dict[str, tuple[float, float]],
    u: float,
) -> Image.Image:
    """
    Crisp UNWARPED Stealth UAV flight frame (facing viewer-left):
    - ZERO awkward rotation or mesh skew! Only ultra-clean gentle supersonic hover bob (+/-2.4px).
    - Live pulsing 4-layer neon purple plasma afterburner flame + animated Mach shock-diamonds.
    - High-speed aerodynamic airflow effects: undulating wingtip/tail vortex vapor ribbons,
      translucent curved nose/leading-edge air-compression wisps, and streaking wind speed lines!
    """
    # Exact tail/airflow unit vector along fuselage heading (24.5 deg up-right!)
    flame_angle = 24.5
    rad = math.radians(-flame_angle)
    tx_v, ty_v = math.cos(rad), math.sin(rad)  # (+0.910, -0.415) rearward along airflow
    px_v, py_v = -ty_v, tx_v                   # (+0.415, +0.910) perpendicular to airflow

    # Subtle clean hover bob (pure crisp translation, zero pixel distortion!)
    bob = 2.4 * math.sin(TAU * u * 2.0)
    dx_b = round(px_v * bob)
    dy_b = round(py_v * bob)

    # 1. Back-layer airflow streaks + wingtip vortex vapor ribbons behind jet
    air_back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dab = ImageDraw.Draw(air_back)

    # Undulating translucent wingtip & V-tail vortex vapor ribbons peeling off tips!
    for key, base_len, base_w, col in [
        ("wingtip_far", 195.0, 4, (198, 224, 255)),
        ("wingtip_near", 165.0, 4, (198, 224, 255)),
        ("tail_far", 130.0, 3, (210, 178, 255)),
        ("tail_near", 115.0, 3, (210, 178, 255)),
    ]:
        ox, oy = anchors[key][0] + dx_b, anchors[key][1] + dy_b
        segs = 14
        prev = None
        for s in range(segs):
            frac = s / (segs - 1)
            dist = frac * base_len
            wave = (2.5 + 7.5 * frac) * math.sin(TAU * (u * 3.0 - frac * 1.4) + (0.0 if "far" in key else 1.8))
            cx = ox + tx_v * dist + px_v * wave
            cy = oy + ty_v * dist + py_v * wave
            if prev is not None:
                al = int(145 * ((1.0 - frac) ** 1.25) * (0.75 + 0.25 * math.sin(TAU * u * 2.0 + frac * 4.0)))
                w_line = max(1, round(base_w * (1.0 - 0.6 * frac)))
                dab.line([prev, (cx, cy)], fill=(col[0], col[1], col[2], al), width=w_line)
            prev = (cx, cy)

    # Fast-streaking translucent aerodynamic wind lines whipping past the fuselage!
    wind_lanes = [
        (-185, 0.00, 145, (190, 225, 255), 2),
        (-132, 0.28, 175, (218, 200, 255), 3),
        (-86,  0.61, 130, (175, 232, 255), 2),
        (-36,  0.14, 160, (220, 236, 255), 2),
        (+48,  0.77, 150, (196, 228, 255), 2),
        (+102, 0.42, 180, (216, 195, 255), 3),
        (+148, 0.09, 135, (180, 234, 255), 2),
        (+192, 0.55, 160, (215, 230, 255), 2),
    ]
    c_u = anchors["center"]
    for lane_off, phase0, slen, col, lw in wind_lanes:
        age = (u * 2.0 + phase0) % 1.0
        al = int(155 * (math.sin(math.pi * age) ** 1.15))
        along = -280.0 + age * 580.0
        x0 = c_u[0] + tx_v * along + px_v * lane_off
        y0 = c_u[1] + ty_v * along + py_v * lane_off
        x1 = x0 + tx_v * slen
        y1 = y0 + ty_v * slen
        dab.line([(x0, y0), (x1, y1)], fill=(col[0], col[1], col[2], al), width=lw)

    air_back_soft = air_back.filter(ImageFilter.GaussianBlur(1.4))
    air_back = Image.alpha_composite(air_back_soft, air_back)

    # 2. Live pulsing 4-layer neon violet-magenta afterburner jet flame + trailing plasma sparks!
    nx = anchors["nozzle"][0] + dx_b
    ny = anchors["nozzle"][1] + dy_b
    flicker_len = 1.0 + 0.30 * math.sin(TAU * u * 6.0) + 0.14 * math.sin(TAU * u * 11.0 + 0.8)
    flicker_wid = 1.0 + 0.16 * math.cos(TAU * u * 8.0 + 0.4)
    fw, fh = 230, 132
    fl_o = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    fl_m = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    fl_c = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    fcy = fh // 2
    L = 138.0 * flicker_len
    W0 = 24.5 * flicker_wid

    ImageDraw.Draw(fl_o).polygon([
        (16, fcy - W0), (16 + L * 0.36, fcy - W0 * 1.15), (16 + L * 0.68, fcy - W0 * 0.52),
        (16 + L, fcy + 3.0 * math.sin(TAU * u * 8.0)),
        (16 + L * 0.68, fcy + W0 * 0.58), (16 + L * 0.36, fcy + W0 * 1.12), (16, fcy + W0)
    ], fill=(168, 36, 255, 228))
    ImageDraw.Draw(fl_m).polygon([
        (16, fcy - W0 * 0.68), (16 + L * 0.34, fcy - W0 * 0.66), (16 + L * 0.65, fcy - W0 * 0.28),
        (16 + L * 0.88, fcy), (16 + L * 0.65, fcy + W0 * 0.28), (16 + L * 0.34, fcy + W0 * 0.66), (16, fcy + W0 * 0.68)
    ], fill=(234, 88, 255, 244))
    ImageDraw.Draw(fl_c).polygon([
        (18, fcy - W0 * 0.38), (16 + L * 0.36, fcy - W0 * 0.28), (16 + L * 0.64, fcy),
        (16 + L * 0.36, fcy + W0 * 0.28), (18, fcy + W0 * 0.38)
    ], fill=(255, 234, 255, 255))
    for k in range(3):
        age = (u * 4.0 + k / 3.0) % 1.0
        dx_d = 34.0 + age * L * 0.68
        al_d = int(248 * (math.sin(math.pi * age) ** 0.8))
        sz = (1.0 - 0.45 * age) * 11.5
        ImageDraw.Draw(fl_c).polygon([
            (dx_d - sz * 1.3, fcy), (dx_d, fcy - sz * 0.55), (dx_d + sz * 1.3, fcy), (dx_d, fcy + sz * 0.55)
        ], fill=(255, 224, 255, al_d))

    flame = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
    flame = Image.alpha_composite(flame, fl_o.filter(ImageFilter.GaussianBlur(11)))
    flame = Image.alpha_composite(flame, fl_o.filter(ImageFilter.GaussianBlur(3.5)))
    flame = Image.alpha_composite(flame, fl_m.filter(ImageFilter.GaussianBlur(2.0)))
    flame = Image.alpha_composite(flame, fl_c.filter(ImageFilter.GaussianBlur(0.8)))
    flame = Image.alpha_composite(flame, fl_c)

    # Trailing purple plasma sparks behind exhaust
    sparks = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sparks)
    for k in range(9):
        age = (u * 2.0 + k / 9.0) % 1.0
        al_p = int(205 * (math.sin(math.pi * age) ** 1.25))
        dist = 52.0 + age * 165.0
        spread = ((k % 5) - 2) * (6.0 + age * 12.0)
        sx = nx + tx_v * dist + px_v * spread
        sy = ny + ty_v * dist + py_v * spread
        r_p = 2.0 + (1.0 - age) * 4.5
        ds.ellipse((sx - r_p, sy - r_p, sx + r_p, sy + r_p), fill=(214, 118, 255, al_p))

    # 3. Foreground subtle supersonic nose compression shock-cone & leading-edge slipstream wisps!
    air_front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    daf = ImageDraw.Draw(air_front)
    nose_x, nose_y = anchors["nose"][0] + dx_b, anchors["nose"][1] + dy_b
    pulse_a = 0.65 + 0.35 * math.sin(TAU * u * 4.0)
    # Curved supersonic air compression ribbon hugging the pointed nose
    bow_pts = []
    for k in range(-6, 7):
        s = k / 6.0
        # Parabolic bow wave wrapping slightly in front of nose and sweeping back along sides!
        along = -12.0 + 78.0 * (s * s)
        lat = s * 68.0
        bow_pts.append((nose_x + tx_v * along + px_v * lat, nose_y + ty_v * along + py_v * lat))
    daf.line(bow_pts, fill=(195, 238, 255, int(118 * pulse_a)), width=3)
    # 2 foreground bright speed lines whipping cleanly over top
    for lane_off, phase0, slen in [(-62, 0.33, 125), (+76, 0.84, 115)]:
        age = (u * 2.0 + phase0) % 1.0
        al = int(125 * (math.sin(math.pi * age) ** 1.3))
        along = -240.0 + age * 520.0
        x0 = c_u[0] + tx_v * along + px_v * lane_off
        y0 = c_u[1] + ty_v * along + py_v * lane_off
        daf.line([(x0, y0), (x0 + tx_v * slen, y0 + ty_v * slen)], fill=(215, 242, 255, al), width=2)
    air_front = Image.alpha_composite(air_front.filter(ImageFilter.GaussianBlur(2.2)), air_front)

    # Compose cleanly: back airflow + sparks + purple jet flame -> CRISP UNWARPED UAV -> front supersonic wisps!
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame.alpha_composite(air_back)
    frame.alpha_composite(sparks)
    composite_rotated(frame, flame, pivot_src=(18.0, fcy), dst_pos=(nx - tx_v * 8, ny - ty_v * 8), angle_deg=flame_angle)
    frame.alpha_composite(uav_hd, (dx_b, dy_b))
    frame.alpha_composite(air_front)
    return clean(frame)


# ==============================================================================
# LASERBEAK WING-FLAP MESH WARP (For Mid-Flight Patrol Loop!)
# ==============================================================================

def warp_flying_bird(bird_im: Image.Image, flap: float) -> Image.Image:
    bw, bh = bird_im.size
    cx, cy = bw * 0.46, bh * 0.56
    step = 32
    cells = []
    for y in range(0, bh, step):
        for x in range(0, bw, step):
            x1, y1 = min(bw, x + step), min(bh, y + step)
            pts = []
            for px, py in [(x, y), (x, y1), (x1, y1), (x1, y)]:
                dx_c = abs(px - cx) / (bw * 0.45)
                wing_w = smooth((dx_c - 0.22) / 0.65)
                dy = flap * 48.0 * wing_w
                dx = -abs(flap) * 14.0 * wing_w * (1.0 if px > cx else -1.0)
                pts.extend([px - dx, py - dy])
            cells.append(((x, y, x1, y1), tuple(pts)))
    return clean(bird_im.transform((bw, bh), Image.Transform.MESH, cells, Image.Resampling.BICUBIC))


# ==============================================================================
# MAIN BUILD PIPELINE
# ==============================================================================

def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PRE_DIR.mkdir(parents=True, exist_ok=True)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Load clean decomposed layers + all 7 genuine hand-drawn breakdown RGBA frames!
    robot_864 = clean(Image.open(LAYER_DIR / "robot.png"))
    empty_chest_864 = clean(Image.open(LAYER_DIR / "empty_chest_body.png"))
    empty_no_larm_864 = clean(Image.open(LAYER_DIR / "empty_chest_no_left_arm.png"))
    robot_no_larm_864 = clean(Image.open(LAYER_DIR / "robot_no_left_arm.png"))
    left_arm_hang_864 = clean(Image.open(LAYER_DIR / "left_arm_hanging.png"))
    perch_arm_864 = clean(Image.open(LAYER_DIR / "perch_arm_only.png"))
    arm_mid_55_864 = clean(Image.open(LAYER_DIR / "arm_mid_55.png"))
    arm_perch_clean_864 = clean(Image.open(LAYER_DIR / "arm_perch_clean.png"))
    spb_arm_864 = clean(Image.open(LAYER_DIR / "spacebridge_arm_clean.png"))
    perched_body_864 = clean(Image.open(LAYER_DIR / "perched_bird_body.png"))
    perched_head_864 = clean(Image.open(LAYER_DIR / "perched_bird_head.png"))
    claw_left_864 = clean(Image.open(LAYER_DIR / "tentacle_claw_left.png"))
    claw_right_864 = clean(Image.open(LAYER_DIR / "tentacle_claw_right.png"))
    tnt_tile_arr = np.asarray(clean(Image.open(LAYER_DIR / "artist_tentacle_tile.png")), dtype=np.float32) / 255.0
    tnt_tile_pm = np.concatenate([tnt_tile_arr[..., :3] * tnt_tile_arr[..., 3:4], tnt_tile_arr[..., 3:4]], axis=-1)
    uav_raw = clean(Image.open(LAYER_DIR / "uav_drone.png"))
    bird_fly_raw = clean(Image.open(LAYER_DIR / "laserbeak_flying.png"))
    artist_portal_raw = clean(Image.open(LAYER_DIR / "spacebridge_artist_portal.png"))

    # Hand-drawn Laserbeak mechanical transition frames (ZERO glow ball cheat!)
    lb_unlock30_hd = project_s4(clean(Image.open(RGBA_DIR / "lb_chest_01_unlock.png")))
    lb_unfold60_hd = project_s4(clean(Image.open(RGBA_DIR / "lb_01_chest_unfold.png")))
    lb_flare_hd = project_s4(clean(Image.open(RGBA_DIR / "lb_02_landing_flare.png")))

    # Project S4 master onto 666x720 (HARD QUALITY GATE REFERENCE!)
    robot_hd = project_s4(robot_864)
    robot_hd.save(PRE_DIR / "idle-360-retina.png")
    premul_resize(robot_hd, (333, 360)).save(PRE_DIR / "idle-360px.png")
    robot_hd.save(CHAR_DIR / "src" / "robot_666x720.png")

    uav_hd, uav_anchors, uav_sc, uav_ox, uav_oy = prepare_uav_master(uav_raw)
    uav_hd.save(PRE_DIR / "uav-360-retina.png")

    # Project ALL 16 genuine hand-drawn 3D transformation poses with pinned spine continuity!
    # 00..02: exact standing S4 projection (feet locked on ground)
    # 03..06: smooth COM & physical-scale bridge from standing robot -> horizontal belly-up aircraft
    # 07..15: CONSTANT rigid UAV projection with 3D-blueprint-calibrated strictly monotonic CW 180° barrel roll!
    def load_rgba(fn: str) -> Image.Image:
        return clean(Image.open(RGBA_DIR / fn))

    tf_poses_16: list[Image.Image] = [
        robot_hd.copy(),                                                         # 00: S4 Neutral Master (0%)
        project_s4(load_rgba("tf_00b_07pct.png")),                               # 01: Panel Unlock (7%)
        project_s4(load_rgba("tf_01_unlock.png")),                               # 02: Hydraulic Unlock (14%)
        project_by_com(load_rgba("tf_01b_21pct.png"), 0.640, (340.0, 358.0)),    # 03: Tilt Back & Liftoff (21%)
        project_by_com(load_rgba("tf_01c_28pct.png"), 0.720, (334.0, 372.0)),    # 04: 26° Recline & Leg Swing (28%)
        project_by_com(load_rgba("tf_02_flip_dive.png"), 0.685, (326.0, 386.0)), # 05: Head-Flip 45° Dive (35%)
        project_by_com(load_rgba("tf_02b_43pct.png"), 0.645, (320.0, 400.0)),    # 06: 65° Half-Tuck Inverted Wings (43%)
        project_uav_space(load_rgba("tf_03_belly_up.png"), uav_sc, uav_ox, uav_oy),     # 07: Belly-Up 0° (Winglets Down!)
        project_uav_space(load_rgba("tf_roll_026.png"), uav_sc, uav_ox, uav_oy),        # 08: CW Barrel Roll 26° (Winglets Down-Left!)
        project_uav_space(load_rgba("tf_roll_052.png"), uav_sc, uav_ox, uav_oy),        # 09: CW Barrel Roll 52° (Belly 52° Right!)
        project_uav_space(load_rgba("tf_roll_078.png"), uav_sc, uav_ox, uav_oy),        # 10: CW Knife-Edge 78° (Canopy Sideways!)
        project_uav_space(load_rgba("tf_roll_105_tuned.png"), uav_sc, uav_ox, uav_oy),        # 11: CW Over-Top 105° (Tuned Sleek 42% Canopy!)
        project_uav_space(load_rgba("tf_roll_132_tuned.png"), uav_sc, uav_ox, uav_oy),        # 12: CW Dorsal Sweep 132° (Pinned 58% Canopy!)
        project_uav_space(load_rgba("tf_roll_158_tuned.png"), uav_sc, uav_ox, uav_oy),        # 13: CW Level-Out 158° (Pinned 84% Canopy!)
        project_uav_space(load_rgba("tf_05_roll180_tuck_tuned.png"), uav_sc, uav_ox, uav_oy), # 14: Level 172° (Pinned 92% Canopy!)
        uav_hd.copy(),                                                                  # 15: Pristine Stealth UAV Drone (180°)
    ]

    # Pre-scale flying bird & artist Space Bridge portal
    bird_fly_crop = bird_fly_raw.crop(bird_fly_raw.getbbox())
    bird_fly_base = premul_resize(bird_fly_crop, (340, round(340 * bird_fly_crop.height / bird_fly_crop.width)))
    portal_hd_base = premul_resize(artist_portal_raw, (176, 176))

    def compose_arm_body(empty_chest: bool, target_arm: Image.Image, raise_t: float) -> Image.Image:
        t = clamp(raise_t)
        if t <= 0.06:
            return (empty_chest_864 if empty_chest else robot_864).copy()
        body = (empty_no_larm_864 if empty_chest else robot_no_larm_864).copy()
        if target_arm is perch_arm_864:
            # Silky 5-stage hand-drawn arm articulation (ZERO hard-swap jump!):
            # 0% Hanging -> 25% Swing -> 55% Hand-Drawn Bent Mid-Arm -> 78% Rising Clean Forearm -> 100% Perch Arm!
            if t < 0.38:
                k = smooth((t - 0.06) / 0.32)
                composite_rotated(body, left_arm_hang_864, (168.0, 560.0), (168.0 + 4.0 * k, 560.0 - 6.0 * k), angle_deg=20.0 * k)
            elif t < 0.66:
                # Hand-drawn bent elbow at waist height (subtle +8 -> -6 deg lift across the beat)
                k = (t - 0.38) / 0.28
                composite_rotated(body, arm_mid_55_864, (168.0, 560.0), (168.0, 560.0 - 12.0 * k), angle_deg=lerp(5.0, -7.0, k))
            elif t < 0.90:
                # Clean bird-free raised forearm smoothly lifting from lower chest to horizontal perch height
                k = (t - 0.66) / 0.24
                composite_rotated(
                    body,
                    arm_perch_clean_864,
                    (162.0, 560.0),
                    (lerp(160.0, 152.0, k), lerp(586.0, 560.0, k)),
                    angle_deg=lerp(14.0, 2.0, k),
                )
            else:
                # Final locked perch forearm aligned cleanly to perched Laserbeak!
                composite_rotated(body, arm_perch_clean_864, (162.0, 560.0), (150.0, 557.0), angle_deg=0.0)
            return clean(body)
        # Space Bridge raised palm arm (for Row 7 running & Row 3 waving)
        ts = smooth(t)
        if ts >= 0.86:
            body.alpha_composite(target_arm)
            return clean(body)
        if ts < 0.48:
            k = ts / 0.48
            composite_rotated(body, left_arm_hang_864, (168.0, 595.0), (168.0, 595.0 - 12.0 * k), angle_deg=-32.0 * k)
        else:
            k = (ts - 0.48) / 0.38
            composite_rotated(body, target_arm, (182.0, 592.0), (182.0, 592.0 + 14.0 * (1.0 - k)), angle_deg=18.0 * (1.0 - k))
        return clean(body)

    def compose_perch_with_head_tilt(head_deg: float, eye_boost: float = 0.0) -> Image.Image:
        c = empty_no_larm_864.copy()
        c.alpha_composite(perch_arm_864)
        c.alpha_composite(perched_body_864)
        composite_rotated(c, perched_head_864, pivot_src=(210.0, 408.0), dst_pos=(210.0, 408.0), angle_deg=head_deg)
        if eye_boost > 0.05:
            gl = Image.new("RGBA", (SRC_W, SRC_H), (0, 0, 0, 0))
            ex, ey = 216, 386
            rad = math.radians(-head_deg)
            rx, ry = ex - 210, ey - 408
            gx = 210 + rx * math.cos(rad) - ry * math.sin(rad)
            gy = 408 + rx * math.sin(rad) + ry * math.cos(rad)
            ImageDraw.Draw(gl).ellipse((gx - 18, gy - 12, gx + 18, gy + 12), fill=(255, 165, 255, int(130 * eye_boost)))
            c.alpha_composite(gl.filter(ImageFilter.GaussianBlur(6)))
        return clean(c)

    # ==========================================================================
    # ROW 0: IDLE (48f — 4-Stage Hand-Drawn Chest Detach/Dock + 5-Stage Silky Arm Raise/Lower + :) Smiley Reply!)
    # ==========================================================================
    idle_frames: list[Image.Image] = []
    idle_durs: list[int] = []
    chest_c_hd = s4_to_hd(356, 566)
    perch_c_hd = s4_to_hd(162, 445)
    empty_hd = project_s4(empty_chest_864)

    for i in range(COLS_ORCA):
        dur = 68
        if i == 0:
            # HARD GATE: pixel-identical approved S4 master!
            fr = robot_hd.copy()
            dur = 2300
        elif i == 1:
            # Stage 1 (30%): Hand-drawn chest hinge unlock — twin eyes flare, X-wings hinge 30° forward!
            fr = lb_unlock30_hd.copy()
            dur = 52
        elif i == 2:
            # Stage 2 (60%): Exact-head-size Laserbeak detaches off chest socket, wings sweeping open! (ZERO giant-head pop!)
            fr = empty_hd.copy()
            bf = warp_flying_bird(bird_fly_base, flap=+0.52)
            composite_rotated(fr, bf, (bf.width / 2, bf.height / 2), (chest_c_hd[0] - 8, chest_c_hd[1] - 18), angle_deg=6, scale_x=0.80)
            dur = 48
        elif i == 3:
            # Stage 3 (88%): Two-eyed Laserbeak clears chest in crisp wide downstroke right in front of empty bay!
            fr = empty_hd.copy()
            bf = warp_flying_bird(bird_fly_base, flap=-0.35)
            composite_rotated(fr, bf, (bf.width / 2, bf.height / 2), (chest_c_hd[0] - 28, chest_c_hd[1] - 34), angle_deg=12, scale_x=0.84)
            dur = 50
        elif 4 <= i <= 9:
            # 6 silky frames of two-eyed Laserbeak flapping & climbing OUT OF FRAME on patrol!
            k = (i - 3) / 6.0
            fr = empty_hd.copy()
            bx = lerp(chest_c_hd[0] - 58, -110.0, k ** 1.08)
            by = lerp(chest_c_hd[1] - 58, -85.0, k ** 0.96)
            flap = math.sin(k * math.pi * 3.5)
            bf = warp_flying_bird(bird_fly_base, flap=flap)
            sc = 0.84 + 0.08 * math.sin(k * math.pi)
            composite_rotated(fr, bf, (bf.width / 2, bf.height / 2), (bx, by), angle_deg=18 + 14 * k, scale_x=sc)
            dur = 56
        elif i == 10:
            # Laserbeak completely OUT OF FRAME patrolling! Soundwave stands calmly with glowing purple empty chest bay.
            fr = empty_hd.copy()
            dur = 850
        elif 11 <= i <= 16:
            # 6 silky frames: 5-stage hand-drawn arm raise (0% -> 25% -> 55% -> 78% -> 95% -> 100%) as Laserbeak swoops back IN!
            arm_curve = [0.00, 0.25, 0.52, 0.76, 0.95, 1.00]
            k = (i - 11) / 5.0
            fr = project_s4(compose_arm_body(True, perch_arm_864, arm_curve[i - 11]))
            bx = lerp(740.0, perch_c_hd[0] + 22.0, k)
            by = lerp(42.0, perch_c_hd[1] - 54.0, k) + 34.0 * math.sin(k * math.pi)
            flap = math.cos(k * math.pi * 3.0) * (1.0 - 0.38 * k)
            bf = warp_flying_bird(bird_fly_base, flap=flap)
            sc = 0.60 + 0.24 * k
            composite_rotated(fr, bf, (bf.width / 2, bf.height / 2), (bx, by), angle_deg=lerp(-18.0, 12.0, k), scale_x=sc)
            dur = 66
        elif i == 17:
            # Hand-drawn mid-air braking flare right above Soundwave's raised forearm!
            fr = lb_flare_hd.copy()
            dur = 110
        elif i == 18:
            # Perched cleanly upright (two-eyed Laserbeak!)
            fr = project_s4(compose_perch_with_head_tilt(0.0))
            dur = 380
        elif 19 <= i <= 23:
            # Silky 5-frame head-tilt looking curiously up at Soundwave; Soundwave replies with iconic 02 :) smiley (peak at i=23)!
            k = (i - 18) / 5.0
            ang = lerp(0.0, -16.5, smooth(k))
            fr = project_s4(compose_perch_with_head_tilt(ang, eye_boost=k))
            if i >= 21:
                sm_int = {21: 0.35, 22: 0.75, 23: 1.00}[i]
                fr = overlay_visor_smiley(fr, intensity=sm_int, pulse=0.5 if i == 23 else 0.0)
            dur = 1100 if i == 23 else 82
        elif 24 <= i <= 26:
            # Smiley softly fades out as Laserbeak playfully dips opposite side & returns upright
            ang_seq = [-9.0, +6.0, +2.0]
            ang = ang_seq[i - 24]
            fr = project_s4(compose_perch_with_head_tilt(ang, eye_boost=0.4 if i == 24 else 0.15))
            if i == 24:
                fr = overlay_visor_smiley(fr, intensity=0.55)
            elif i == 25:
                fr = overlay_visor_smiley(fr, intensity=0.18)
            dur = 380 if i == 25 else 90
        elif i == 27:
            fr = project_s4(compose_perch_with_head_tilt(0.0))
            dur = 280
        elif i == 28:
            # Hand-drawn takeoff flare: Laserbeak pushes cleanly UP off Soundwave's forearm!
            fr = lb_flare_hd.copy()
            dur = 100
        elif 29 <= i <= 37:
            # SILKY EXACT-HEAD-SIZE RETURN-TO-CHEST ARC (9 crisp frames @ 40-54ms = 19-25 FPS!):
            # - Arm lowers smoothly in reverse 5 hand-drawn stages (100% -> 78% -> 54% -> 26% -> 0%)!
            # - Laserbeak climbs up-right (29..30), banks cleanly at apex facing VIEWER-LEFT (31..32),
            #   glides straight onto the glowing chest bay crosshair (33..35), and folds its wings smoothly
            #   through TWO exact-head-size intermediate fold beats (36..37) right into hand-drawn 30% lock (38) -> S4 (39)!
            arm_down = [0.96, 0.78, 0.54, 0.26, 0.00, 0.00, 0.00, 0.00, 0.00]
            fr = project_s4(compose_arm_body(True, perch_arm_864, arm_down[i - 29]))
            path_specs = [
                # (bx, by, scale_x, scale_y, angle_deg, flip_x, flap, dur_ms)
                (perch_c_hd[0] + 55,  perch_c_hd[1] - 72,  0.70, 0.70, +18.0, True,  +0.65, 56),  # 29: climbs up-right
                (perch_c_hd[0] + 150, perch_c_hd[1] - 128, 0.68, 0.68, +8.0,  True,  -0.55, 54),  # 30: crosses high front
                (chest_c_hd[0] + 105, chest_c_hd[1] - 188, 0.46, 0.66, -10.0, True,  +0.35, 52),  # 31: mid-air bank turn (right)
                (chest_c_hd[0] + 120, chest_c_hd[1] - 156, 0.46, 0.68, +20.0, False, +0.45, 50),  # 32: completes 180° bank facing LEFT!
                (chest_c_hd[0] + 72,  chest_c_hd[1] - 106, 0.68, 0.72, +14.0, False, -0.45, 48),  # 33: glides down-left toward bay
                (chest_c_hd[0] + 24,  chest_c_hd[1] - 64,  0.76, 0.76, +10.0, False, +0.15, 46),  # 34: crisp approach above bay
                (chest_c_hd[0] - 6,   chest_c_hd[1] - 36,  0.82, 0.82, +8.0,  False, -0.35, 44),  # 35: braking hover aligned to bay!
                (chest_c_hd[0] - 10,  chest_c_hd[1] - 22,  0.80, 0.78, +4.0,  False, +0.35, 42),  # 36: wings folding halfway inward (EXACT head size!)
                (chest_c_hd[0] - 8,   chest_c_hd[1] - 12,  0.76, 0.72, +1.0,  False, +0.72, 40),  # 37: wings swept tight into X-plate silhouette!
            ]
            bx, by, sx_b, sy_b, ang_b, flp_b, flp_w, d_step = path_specs[i - 29]
            bf = warp_flying_bird(bird_fly_base, flap=flp_w)
            composite_rotated(fr, bf, (bf.width / 2, bf.height / 2), (bx, by), angle_deg=ang_b, scale_x=sx_b, scale_y=sy_b, flip_x=flp_b)
            dur = d_step
        elif i == 38:
            # Stage 1 Reverse (30%): Hand-drawn chest hinge close — seated flush in slot, plates snapping shut!
            fr = lb_unlock30_hd.copy()
            dur = 48
        elif i == 39:
            # Stage 0 Reverse (0%): CLACK! Locked completely flush back into pristine S4 chestplate!
            fr = robot_hd.copy()
            dur = 180
        elif 40 <= i <= 46:
            # Calm poised standby frames
            fr = robot_hd.copy()
            dur = 130
        else:  # i == 47
            fr = robot_hd.copy()
            dur = 1400

        idle_frames.append(clean(fr))
        idle_durs.append(dur)

    # ==========================================================================
    # ROW 1 & 2: RUNNING-RIGHT & RUNNING-LEFT (48f — Crisp Unwarped UAV + Purple Flame + Airflow!)
    # ==========================================================================
    drive_left = [render_uav_airflow_flight(uav_hd, uav_anchors, i / COLS_ORCA) for i in range(COLS_ORCA)]
    drive_right = [f.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for f in drive_left]

    # ==========================================================================
    # ROW 4: JUMPING (31f PURE HAND-DRAWN 16-POSE SAKUGA TRANSFORMATION — APPROVED OPTION C!)
    # Slow-in (40ms) -> 33 FPS Fast-Whip 180° Barrel Roll (30ms) + crisp wingtip speed-arcs -> Crisp Lock (40ms)!
    # Strictly monotonic 3D-blueprint-calibrated CW 180° barrel roll with pinned nose/canopy axis!
    # ==========================================================================
    def add_roll_speed_arc(im_hd: Image.Image, roll_stage: int, reverse: bool = False) -> Image.Image:
        """Draw crisp subtle silver-violet circular wingtip airflow arcs strictly BEHIND peak-roll frames (52°..158°)."""
        fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        cx, cy = 325.0, 392.0
        upper_arcs = [(-165, -118), (-145, -88), (-118, -56), (-86, -22), (-52, +10)]
        lower_arcs = [(+15, +56), (+38, +86), (+64, +118), (+94, +148), (+126, +176)]

        def draw_tapered_arc(a0_deg: float, a1_deg: float, rx: float, ry: float, col: tuple[int, int, int], max_w: int, peak_a: int) -> None:
            steps = 18
            pts = []
            tilt = math.radians(-14.0)
            ct, st = math.cos(tilt), math.sin(tilt)
            for s in range(steps + 1):
                t = s / steps
                ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
                x0, y0 = rx * math.cos(ang), ry * math.sin(ang)
                pts.append((cx + x0 * ct - y0 * st, cy + x0 * st + y0 * ct))
            for s in range(steps):
                t = (s + 0.5) / steps
                env = ((1.0 - t) if reverse else t) ** 1.35 * math.sin(math.pi * min(1.0, t * 1.05))
                al = int(peak_a * env)
                lw = max(1, round(max_w * (0.35 + 0.65 * env)))
                if al > 4:
                    d.line([pts[s], pts[s + 1]], fill=(col[0], col[1], col[2], al), width=lw)

        u0, u1 = upper_arcs[roll_stage]
        l0, l1 = lower_arcs[roll_stage]
        draw_tapered_arc(u0, u1, 198, 228, (186, 118, 255), 7, 135)
        draw_tapered_arc(u0 + 6, u1, 186, 214, (220, 236, 255), 3, 175)
        draw_tapered_arc(l0, l1, 182, 208, (175, 110, 255), 6, 110)
        draw_tapered_arc(l0 + 6, l1, 172, 196, (215, 232, 255), 3, 145)

        fx_comp = Image.alpha_composite(fx.filter(ImageFilter.GaussianBlur(2.2)), fx)
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        out.alpha_composite(fx_comp)
        out.alpha_composite(im_hd)
        return clean(out)

    # Forward 16 poses (00..15): 550ms snappy transform (33 FPS core barrel roll) + 1.8s UAV hold
    fwd_durs = [50, 40, 40, 40, 40, 40, 40, 40, 30, 30, 30, 30, 30, 30, 40, 1800]
    # Reverse 15 poses (14..00): 500ms snappy reverse transform + 6.0s S4 hold (matching Shockwave V3.5/V3.6)
    rev_durs = [40, 30, 30, 30, 30, 30, 30, 40, 40, 40, 40, 40, 40, 40, 6000]
    jumping_frames = [im.copy() for im in tf_poses_16] + [im.copy() for im in reversed(tf_poses_16[:-1])]
    for stg, f_idx in enumerate([9, 10, 11, 12, 13]):
        jumping_frames[f_idx] = add_roll_speed_arc(jumping_frames[f_idx], stg, reverse=False)
    for stg, f_idx in enumerate([21, 20, 19, 18, 17]):
        jumping_frames[f_idx] = add_roll_speed_arc(jumping_frames[f_idx], stg, reverse=True)
    jumping_durs = fwd_durs + rev_durs
    assert len(jumping_frames) == 31 and len(jumping_durs) == 31

    # ==========================================================================
    # ROW 7: RUNNING (48 SILKY UNHURRIED FRAMES — Slow Tentacles Writhe Out/Retract <-> Artist Space Bridge!)
    # ==========================================================================
    tnt_left_ctrl = [(302.0, 682.0), (156.0, 774.0), (38.0, 704.0), (76.0, 594.0)]
    tnt_right_ctrl = [(492.0, 662.0), (676.0, 720.0), (812.0, 818.0), (748.0, 912.0)]
    claw_l_piv, claw_l_base_ang = (49.0, 123.0), 63.4
    claw_r_piv, claw_r_base_ang = (126.0, 44.0), -139.8

    spb_center_hd = s4_to_hd(106, 434)
    spb_palm_hd = s4_to_hd(92, 572)

    running_frames: list[Image.Image] = []
    running_durs: list[int] = []

    for i in range(COLS_ORCA):
        dur = 95
        if i <= 26:
            if i <= 10:
                ext = ease_out(i / 10.0)
                wave_p = i * 0.42
                dur = 95
            elif i <= 17:
                ext = 1.0
                wave_p = 10 * 0.42 + (i - 10) * 0.56
                dur = 125
            else:
                k_rev = (26 - i) / 8.0
                ext = ease_out(k_rev)
                wave_p = 10 * 0.42 + 7 * 0.56 - (i - 17) * 0.46
                dur = 95

            if ext <= 0.01:
                fr = robot_hd.copy()
                dur = 300 if i == 26 else 105
            else:
                bg_tnt = Image.new("RGBA", (SRC_W, SRC_H), (0, 0, 0, 0))
                draw_segmented_tentacle(
                    bg_tnt, tnt_left_ctrl, ext=ext, wave_phase=wave_p, wave_amp=15.0,
                    claw_im=claw_left_864, claw_pivot=claw_l_piv, claw_base_angle_deg=claw_l_base_ang,
                    pulse_phase=i * 0.65, tile_pm=tnt_tile_pm, flip_normal=True,
                )
                draw_segmented_tentacle(
                    bg_tnt, tnt_right_ctrl, ext=ext, wave_phase=wave_p + 1.85, wave_amp=16.0,
                    claw_im=claw_right_864, claw_pivot=claw_r_piv, claw_base_angle_deg=claw_r_base_ang,
                    pulse_phase=i * 0.65 + 1.4, tile_pm=tnt_tile_pm, flip_normal=False,
                )
                comp864 = bg_tnt.copy()
                comp864.alpha_composite(robot_864)
                fr = project_s4(comp864)
                if 2 <= i <= 24:
                    fr = overlay_visor_glint(fr, alpha=0.38 + 0.24 * math.sin(i * 0.7), y_off=4 * math.sin(i * 0.6))
        else:
            if i in (27, 28, 29):
                arm_t = [0.35, 0.72, 1.0][i - 27]
                openness = 0.0
                spin_deg = 0.0
                dur = 95
            elif 30 <= i <= 35:
                arm_t = 1.0
                k = (i - 29) / 6.0
                openness = 0.10 + 0.90 * ease_out(k)
                spin_deg = -(i - 29) * 18.0
                dur = 100
            elif 36 <= i <= 41:
                arm_t = 1.0
                openness = 1.0 + 0.035 * math.sin((i - 36) * 1.15)
                spin_deg = -(i - 29) * 20.0
                dur = 185  # serene unhurried spin linger!
            elif 42 <= i <= 45:
                arm_t = 1.0
                k = (46 - i) / 4.0
                openness = ease_in(k) * 0.92 if i < 45 else 0.10
                spin_deg = -(i - 29) * 24.0
                dur = 100
            else:
                arm_t = 0.52 if i == 46 else 0.0
                openness = 0.0
                spin_deg = 0.0
                dur = 100 if i == 46 else 280

            body_864 = compose_arm_body(False, spb_arm_864, arm_t)
            fr = project_s4(body_864)
            if openness > 0.01:
                fr = overlay_palm_cyan_glow(fr, spb_palm_hd, min(1.0, openness))
                lift = 46.0 * (1.0 - min(1.0, openness))
                p_alpha = min(1.0, openness * 1.35)
                composite_rotated(
                    fr,
                    portal_hd_base,
                    pivot_src=(portal_hd_base.width / 2.0, portal_hd_base.height / 2.0),
                    dst_pos=(spb_center_hd[0], spb_center_hd[1] + lift),
                    angle_deg=spin_deg,
                    scale_x=openness,
                    alpha_mul=p_alpha,
                )
                if openness < 0.35:
                    st = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    sx, sy = spb_center_hd[0], spb_center_hd[1] + lift
                    r_st = 14.0 * (1.0 - openness / 0.35) + 5.0
                    ImageDraw.Draw(st).ellipse((sx - r_st, sy - r_st, sx + r_st, sy + r_st), fill=(220, 255, 250, 235))
                    fr.alpha_composite(st.filter(ImageFilter.GaussianBlur(4.0)))

        running_frames.append(clean(fr))
        running_durs.append(dur)

    # ==========================================================================
    # ROW 8: REVIEW (Orca Rule — IDENTICAL TO IDLE so Orca never gets stuck in completion pose!)
    # ==========================================================================
    review_frames = idle_frames
    review_durs = idle_durs

    # ==========================================================================
    # ROW 3: WAVING (32f Greeting for Codex — Raised Palm + Iconic 02 :) Smiley + SUPERIOR.)
    # ==========================================================================
    wave_arm_hd = project_s4(compose_arm_body(False, spb_arm_864, 1.0))
    waving_frames: list[Image.Image] = []
    for i in range(32):
        u_w = i / 32.0
        pulse = 0.5 + 0.5 * math.sin(TAU * u_w)
        fr = overlay_visor_smiley(wave_arm_hd, intensity=1.0, scale=1.0 + 0.02 * math.sin(TAU * u_w), pulse=pulse)
        fr = draw_badge(fr, "SUPERIOR.", alpha=round(215 + 32 * pulse))
        waving_frames.append(fr)

    # ==========================================================================
    # ROW 5: FAILED (16f Cracked Red Visor + Sparks)
    # ==========================================================================
    failed_frames: list[Image.Image] = []
    for i in range(16):
        fr = overlay_visor_cracked_red(robot_hd, phase=TAU * i / 16.0)
        fr = draw_badge(fr, "INFERIOR!", alpha=240, red=True)
        spark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(spark)
        for k in range(5):
            sx = 105 + k * 112
            sy = 215 + (k % 2) * 145
            off = math.sin(TAU * i / 16.0 + k * 1.4) * 7
            ds.line([(sx, sy), (sx + 10, sy - 16), (sx + off, sy - 22), (sx + 14, sy - 42)], fill=(255, 70 + int(40 * math.sin(i)), 112, 225), width=2)
        fr.alpha_composite(spark)
        failed_frames.append(clean(fr))

    # ==========================================================================
    # ROW 6: WAITING (32f Rock-Solid S4 + Breathing ? Badge)
    # ==========================================================================
    waiting_frames = [
        draw_badge(robot_hd, "?", alpha=round(190 + 52 * (1.0 - math.cos(TAU * i / 32.0)) / 2.0))
        for i in range(32)
    ]

    # ==========================================================================
    # ASSEMBLE 48x9 RETINA SPRITESHEET PNG + PET.JSON + .CODEX-PET + PREVIEWS
    # ==========================================================================
    rows_data = {
        "idle": (0, idle_frames, idle_durs),
        "running-right": (1, drive_right, [50] * COLS_ORCA),
        "running-left": (2, drive_left, [50] * COLS_ORCA),
        "waving": (3, waving_frames, [100] * 32),
        "jumping": (4, jumping_frames, jumping_durs),
        "failed": (5, failed_frames, [70] * 16),
        "waiting": (6, waiting_frames, [100] * 32),
        "running": (7, running_frames, running_durs),
        "review": (8, review_frames, review_durs),
    }

    sheet = Image.new("RGBA", (COLS_ORCA * W, 9 * H), (0, 0, 0, 0))
    animations_meta = {}

    for name, (row_idx, frames, durs) in rows_data.items():
        assert len(frames) == len(durs)
        animations_meta[name] = {
            "row": row_idx,
            "frames": len(frames),
            "frameDurationsMs": durs,
        }
        gif_frames = []
        for col_idx, fr in enumerate(frames):
            sheet.paste(fr, (col_idx * W, row_idx * H))
            bg = Image.new("RGBA", (333, 360), (35, 39, 51, 255))
            bg.alpha_composite(premul_resize(fr, (333, 360)))
            gif_frames.append(bg.convert("RGB"))
        gif_frames[0].save(
            PRE_DIR / f"{name}.gif",
            save_all=True,
            append_images=gif_frames[1:],
            duration=durs,
            loop=0,
            disposal=2,
        )
        if name == "jumping":
            # Also export a brisk showcase loop (1.3s S4 / 1.4s UAV holds) for instant chat inspection!
            demo_durs = [1400 if d == 1800 else (1300 if d == 6000 else d) for d in durs]
            gif_frames[0].save(
                PRE_DIR / "jumping_loop_demo.gif",
                save_all=True,
                append_images=gif_frames[1:],
                duration=demo_durs,
                loop=0,
                disposal=2,
            )
        print(f"Rendered {name}: {len(frames)} frames, cycle={sum(durs)}ms", flush=True)

    sheet_path = OUT_DIR / "spritesheet.png"
    sheet.save(sheet_path, "PNG", compress_level=9)
    png_mib = sheet_path.stat().st_size / (1024 * 1024)
    print(f"Saved {sheet_path} ({sheet.size[0]}x{sheet.size[1]}, {png_mib:.2f} MiB)", flush=True)
    assert png_mib <= 64.0, f"PNG exceeds Orca 64 MiB limit: {png_mib:.2f} MiB"

    pet_json = {
        "id": "soundwave-tfp-s5-360",
        "displayName": "Soundwave (TFP · S5 · 360px)",
        "description": (
            "Transformers: Prime Soundwave (Approved S4 Master, 360px Retina Hand-Drawn Edition). "
            "Idle & Review: hand-drawn two-eyed Laserbeak chest-unfold (zero glow cheat), out-of-frame patrol, "
            "mid-air landing flare onto raised arm, cute head-tilt with affectionate :) smiley visor reply, and return dock. "
            "Running: unhurried 48f twin writhing mechanical tentacles alternating with artist-exact soft-edge blue-green TFP Space Bridge. "
            "Hover: 16-pose pure hand-drawn 3D sakuga transformation (0.55s snappy eased tempo, 33 FPS core 180-deg barrel roll with subtle wingtip airflow arcs, pinned nose/canopy axis). "
            "Drag: crisp unwarped Stealth UAV Drone with live pulsing purple plasma thruster and high-speed aerodynamic airflow trails."
        ),
        "spritesheetPath": "spritesheet.png",
        "frame": {"width": W, "height": H},
        "fps": 25,
        "defaultAnimation": "idle",
        "animations": animations_meta,
    }
    (OUT_DIR / "pet.json").write_text(json.dumps(pet_json, ensure_ascii=False, indent=2), encoding="utf-8")

    bundle_path = DIST_DIR / "soundwave-tfp-s5-360.codex-pet"
    with zipfile.ZipFile(bundle_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT_DIR / "pet.json", "pet.json")
        zf.write(OUT_DIR / "spritesheet.png", "spritesheet.png")
    print(f"Packaged Orca bundle: {bundle_path} ({bundle_path.stat().st_size / 1048576:.2f} MiB)", flush=True)

    # Save 4x4 complete 16-pose verification matrix for jumping transformation!
    tf_labels_16 = [
        "00:S4基准原图", "01:7%初解锁", "02:14%肩甲展", "03:21%仰头离地",
        "04:28%后仰摆腿", "05:35%头翻俯冲", "06:43%半隐头展翼", "07:0°仰面翼脚下",
        "08:26°顺时针启滚", "09:52°侧倾翻身", "10:78°刀锋侧机盖", "11:105°越顶翻越",
        "12:132°机翼掠背", "13:158°展开压平", "14:172°腹舱收拢", "15:180°无人侦察机",
    ]
    cw_m, ch_m = 222, 240
    mat_im = Image.new("RGB", (cw_m * 4, (ch_m + 28) * 4), (35, 39, 51))
    dm = ImageDraw.Draw(mat_im)
    font_m = load_font(15, cjk=True)
    for idx_m, (fr_m, lbl_m) in enumerate(zip(jumping_frames[:16], tf_labels_16)):
        rm, cm = divmod(idx_m, 4)
        x_m, y_m = cm * cw_m, rm * (ch_m + 28)
        bg = Image.new("RGBA", (cw_m, ch_m), (35, 39, 51, 255))
        bg.alpha_composite(premul_resize(fr_m, (cw_m, ch_m)))
        mat_im.paste(bg.convert("RGB"), (x_m, y_m))
        dm.rectangle([x_m, y_m + ch_m, x_m + cw_m - 1, y_m + ch_m + 27], fill=(22, 26, 34))
        dm.text((x_m + 6, y_m + ch_m + 5), lbl_m, fill=(235, 238, 248), font=font_m)
    mat_im.save(PRE_DIR / "strip_jumping_tf.png")
    print("Saved 16-pose verification matrix: strip_jumping_tf.png", flush=True)

    # Save 2x6 detailed idle arm-raise & chest-return-dock verification matrix!
    idle_detail_spec = [
        (0, "0:S4贴胸原图"), (1, "1:30%胸甲前掀"), (2, "2:60%等大展翼"), (3, "3:88%胸前离舱"), (12, "12:抬臂25%"), (13, "13:抬臂55%屈肘"),
        (14, "14:抬臂78%"), (15, "15:抬臂100%接鸟"), (35, "35:88%胸前悬停"), (36, "36:65%半收翼"), (37, "37:45%紧收对槽"), (38, "38:30%压平锁扣"),
    ]
    im_id = Image.new("RGB", (cw_m * 6, (ch_m + 28) * 2), (35, 39, 51))
    did = ImageDraw.Draw(im_id)
    for j_i, (f_idx, lbl_i) in enumerate(idle_detail_spec):
        ri, ci = divmod(j_i, 6)
        xi, yi = ci * cw_m, ri * (ch_m + 28)
        bg = Image.new("RGBA", (cw_m, ch_m), (35, 39, 51, 255))
        bg.alpha_composite(premul_resize(idle_frames[f_idx], (cw_m, ch_m)))
        im_id.paste(bg.convert("RGB"), (xi, yi))
        did.rectangle([xi, yi + ch_m, xi + cw_m - 1, yi + ch_m + 27], fill=(22, 26, 34))
        did.text((xi + 6, yi + ch_m + 5), lbl_i, fill=(235, 238, 248), font=font_m)
    im_id.save(PRE_DIR / "strip_idle_patrol.png")
    print("Saved 12-pose idle arm & chest-dock matrix: strip_idle_patrol.png", flush=True)

    # Save crisp multi-stage verification filmstrips for other rows!
    strips = [
        ("strip_uav_dodge.png", "running-left", [0, 8, 16, 24, 32, 40],
         ["0:稳固平飞+气流", "8:紫焰脉冲", "16:翼尖涡流", "24:机头激波", "32:尾迹加速", "40:循环衔接"]),
        ("strip_running_work.png", "running", [0, 5, 11, 15, 22, 29, 32, 36, 40, 44],
         ["0:待机起点", "5:触手慢伸", "11:触手全展", "15:扭动探测", "22:倒放收回", "29:抬手翻掌", "32:掌心展开", "36:原画太空桥", "40:旋涡停留", "44:缩小消失"]),
    ]

    for fname, anim_name, indices, labels in strips:
        _, frames, _ = rows_data[anim_name]
        samples = [(frames[idx], lbl) for idx, lbl in zip(indices, labels)]
        cw_s, ch_s = 222, 240
        strip_im = Image.new("RGB", (cw_s * len(samples), ch_s + 30), (35, 39, 51))
        ds = ImageDraw.Draw(strip_im)
        font_s = load_font(15, cjk=True)
        for j, (fr, lbl) in enumerate(samples):
            bg = Image.new("RGBA", (cw_s, ch_s), (35, 39, 51, 255))
            bg.alpha_composite(premul_resize(fr, (cw_s, ch_s)))
            strip_im.paste(bg.convert("RGB"), (j * cw_s, 0))
            ds.rectangle([j * cw_s, ch_s, (j + 1) * cw_s - 1, ch_s + 29], fill=(22, 26, 34))
            ds.text((j * cw_s + 6, ch_s + 6), lbl, fill=(235, 238, 248), font=font_s)
        strip_im.save(PRE_DIR / fname)
        print(f"Saved verification strip: {fname}", flush=True)

    assert np.array_equal(np.array(idle_frames[0]), np.array(robot_hd)), "CRITICAL: idle[0] != robot_hd!"
    assert np.array_equal(np.array(jumping_frames[0]), np.array(robot_hd)), "CRITICAL: jumping[0] != robot_hd!"
    assert np.array_equal(np.array(jumping_frames[-1]), np.array(robot_hd)), "CRITICAL: jumping[-1] != robot_hd!"
    for idx in range(len(idle_frames)):
        assert np.array_equal(np.array(review_frames[idx]), np.array(idle_frames[idx])), "CRITICAL: review != idle!"
    print("ALL IN-BUILD HAND-DRAWN PIXEL ASSERTIONS PASSED!", flush=True)


if __name__ == "__main__":
    main()
