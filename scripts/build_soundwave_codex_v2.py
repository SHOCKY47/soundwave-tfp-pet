#!/usr/bin/env python3
"""
Generate standard Codex Desktop / codex-pets.net v2 bundle (1536x2288, 8 cols x 11 rows,
192x208/cell, lossless spritesheet.webp, spriteVersionNumber: 2) directly from the verified
360px Retina PNG spritesheet of Transformers: Prime Soundwave (S4).
"""
from __future__ import annotations

import json
import math
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CHAR_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = CHAR_DIR / "dist" / "orca-360" / "soundwave-tfp-s5-360"
OUT_DIR = CHAR_DIR / "dist" / "codex-v2" / "soundwave-tfp-s5"
DIST_DIR = CHAR_DIR / "dist"

CW, CH = 192, 208
COLS, ROWS = 8, 11
W_SRC, H_SRC = 666, 720
Image.MAX_IMAGE_PIXELS = 300_000_000

# Import exact helpers from native builder
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_soundwave_native_360 as native


def sample_indices(total: int, count: int) -> list[int]:
    if count <= 1:
        return [0]
    return [int(round(i * (total - 1) / (count - 1))) for i in range(count)]


def render_visor_tracker_hd(robot_hd: Image.Image, dx: float, dy: float) -> Image.Image:
    """
    For Codex Desktop 16-direction 360-deg cursor tracking (Rows 9-10):
    Projects a crisp glowing neon magenta-violet acoustic target reticle + subtle pulse line
    inside Soundwave's glossy dark visor that smoothly shifts toward the cursor direction (dx, dy)!
    """
    cx = native.VISOR_CENTER_HD[0] + dx * 20.0
    cy = native.VISOR_CENTER_HD[1] + dy * 17.0

    fx = Image.new("RGBA", (W_SRC, H_SRC), (0, 0, 0, 0))
    dg = ImageDraw.Draw(fx)
    # Outer glowing sonar ring + crosshair ticks + bright central optic dot
    r_out = 18.0
    r_in = 6.5
    dg.ellipse((cx - r_out, cy - r_out, cx + r_out, cy + r_out), outline=(255, 72, 232, 240), width=4)
    dg.line((cx - r_out - 8, cy, cx - r_out + 4, cy), fill=(240, 82, 255, 225), width=3)
    dg.line((cx + r_out - 4, cy, cx + r_out + 8, cy), fill=(240, 82, 255, 225), width=3)
    dg.line((cx, cy - r_out - 8, cx, cy - r_out + 4), fill=(240, 82, 255, 225), width=3)
    dg.line((cx, cy + r_out - 4, cx, cy + r_out + 8), fill=(240, 82, 255, 225), width=3)
    dg.ellipse((cx - r_in, cy - r_in, cx + r_in, cy + r_in), fill=(255, 110, 245, 255))

    bloom = fx.filter(ImageFilter.GaussianBlur(5.0))
    core = Image.new("RGBA", (W_SRC, H_SRC), (0, 0, 0, 0))
    dc = ImageDraw.Draw(core)
    dc.ellipse((cx - r_out, cy - r_out, cx + r_out, cy + r_out), outline=(255, 224, 252, 255), width=2)
    dc.ellipse((cx - 4.0, cy - 4.0, cx + 4.0, cy + 4.0), fill=(255, 242, 255, 255))

    comp = Image.alpha_composite(bloom, fx)
    comp = Image.alpha_composite(comp, core)
    arr = np.array(comp)
    vm = np.array(native.VISOR_MASK_HD, dtype=np.float32) / 255.0
    arr[..., 3] = np.clip(arr[..., 3].astype(np.float32) * vm + 0.5, 0, 255).astype(np.uint8)
    out = robot_hd.copy()
    out.alpha_composite(native.clean(Image.fromarray(arr, "RGBA")))
    return native.clean(out)


def draw_codex_badge_192(im_192: Image.Image, text: str, alpha: int = 238, red: bool = False) -> Image.Image:
    """Draw a razor-sharp native 192x208 badge directly at target resolution so full TFP quotes read crisply!"""
    out = im_192.copy()
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    box = (3, 1, CW - 4, 19)
    edge = (255, 82, 108, alpha) if red else (196, 118, 255, alpha)
    fill = (24, 14, 28, alpha) if red else (17, 22, 38, alpha)
    tcol = (255, 205, 214, alpha) if red else (238, 230, 255, alpha)
    d.rounded_rectangle(box, radius=5, fill=fill, outline=edge, width=1)
    # Pick crisp bold font sized to fit cleanly inside 184px pill
    font = native.load_font(11)
    for sz in (11, 10, 9):
        f_try = native.load_font(sz)
        tb = d.textbbox((0, 0), text, font=f_try)
        if (tb[2] - tb[0]) <= (CW - 14):
            font = f_try
            break
    d.text((CW // 2, 10), text, font=font, anchor="mm", fill=tcol)
    out.alpha_composite(layer)
    return native.clean(out)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    src_sheet = Image.open(SRC_DIR / "spritesheet.png").convert("RGBA")

    def crop_hd(row: int, col: int) -> Image.Image:
        return src_sheet.crop((col * W_SRC, row * H_SRC, (col + 1) * W_SRC, (row + 1) * H_SRC))

    def cell(row: int, col: int) -> Image.Image:
        return native.premul_resize(crop_hd(row, col), (CW, CH))

    robot_hd = crop_hd(0, 0)
    # Clean raised-palm body for Codex Row 3 waving (without Orca's old badge)
    robot_no_larm_864 = native.clean(Image.open(CHAR_DIR / "src" / "layers" / "robot_no_left_arm.png"))
    spb_arm_864 = native.clean(Image.open(CHAR_DIR / "src" / "layers" / "spacebridge_arm_clean.png"))
    wave_base_864 = robot_no_larm_864.copy()
    wave_base_864.alpha_composite(spb_arm_864)
    wave_arm_hd = native.project_s4(native.clean(wave_base_864))

    sheet = Image.new("RGBA", (COLS * CW, ROWS * CH), (0, 0, 0, 0))

    def put_row(row_idx: int, frames: list[Image.Image]) -> None:
        for c, fr in enumerate(frames):
            sheet.paste(fr, (c * CW, row_idx * CH))

    # Row 0: Idle (6 frames from 48f hand-drawn patrol cycle) + Col 6 neutral look!
    put_row(0, [cell(0, c) for c in [0, 2, 13, 17, 23, 36, 0]])

    # Row 1: running-right (8 frames from 48f crisp UAV airflow flight + purple flame)
    put_row(1, [cell(1, i * 6) for i in range(8)])

    # Row 2: running-left (8 frames from 48f crisp UAV airflow flight + purple flame)
    put_row(2, [cell(2, i * 6) for i in range(8)])

    # Row 3: waving (4 frames — Codex exclusive: Raised Palm + Iconic 02 :) Smiley + "SOUNDWAVE SUPERIOR.")
    waving_codex: list[Image.Image] = []
    for k in range(4):
        u_w = k / 4.0
        pulse = 0.5 + 0.5 * math.sin(math.tau * u_w)
        fr_hd = native.overlay_visor_smiley(wave_arm_hd, intensity=1.0, scale=1.0 + 0.025 * math.sin(math.tau * u_w), pulse=pulse)
        fr_192 = draw_codex_badge_192(native.premul_resize(fr_hd, (CW, CH)), "SOUNDWAVE SUPERIOR.", alpha=round(220 + 28 * pulse))
        waving_codex.append(fr_192)
    put_row(3, waving_codex)

    # Row 4: jumping (5 frames sampled from 16-pose calibrated 3D barrel-roll transform: S4 -> Dive -> Belly-Up -> 78° Knife-Edge -> Stealth UAV!)
    put_row(4, [cell(4, c) for c in [0, 5, 7, 10, 15]])

    # Row 5: failed (8 frames — Codex exclusive: Cracked Red Visor + Sparks + "AUTOBOTS INFERIOR.")
    failed_codex: list[Image.Image] = []
    for k in range(8):
        phase = math.tau * k / 8.0
        fr_hd = native.overlay_visor_cracked_red(robot_hd, phase=phase)
        spark = Image.new("RGBA", (W_SRC, H_SRC), (0, 0, 0, 0))
        ds = ImageDraw.Draw(spark)
        for s_i in range(5):
            sx = 105 + s_i * 112
            sy = 215 + (s_i % 2) * 145
            off = math.sin(phase + s_i * 1.4) * 7
            ds.line([(sx, sy), (sx + 10, sy - 16), (sx + off, sy - 22), (sx + 14, sy - 42)], fill=(255, 70 + int(40 * math.sin(k)), 112, 225), width=2)
        fr_hd.alpha_composite(spark)
        fr_192 = draw_codex_badge_192(native.premul_resize(native.clean(fr_hd), (CW, CH)), "AUTOBOTS INFERIOR.", alpha=242, red=True)
        failed_codex.append(fr_192)
    put_row(5, failed_codex)

    # Row 6: waiting (6 frames from 32f ? breathing badge)
    put_row(6, [cell(6, c) for c in [0, 5, 11, 16, 21, 27]])

    # Row 7: running (6 frames: tentacles out -> writhe -> retract -> Space Bridge expand -> full -> shrink)
    put_row(7, [cell(7, c) for c in [5, 14, 24, 32, 38, 43]])

    # Row 8: review / task completed (6 frames — Codex exclusive: Iconic 02 :) Smiley + "SOUNDWAVE SUPERIOR.")
    review_codex: list[Image.Image] = []
    for k in range(6):
        u_r = k / 6.0
        pulse = 0.5 + 0.5 * math.sin(math.tau * u_r)
        fr_hd = native.overlay_visor_smiley(robot_hd, intensity=1.0, scale=1.0 + 0.03 * math.sin(math.tau * u_r), pulse=pulse)
        fr_192 = draw_codex_badge_192(native.premul_resize(fr_hd, (CW, CH)), "SOUNDWAVE SUPERIOR.", alpha=round(220 + 28 * pulse))
        review_codex.append(fr_192)
    put_row(8, review_codex)

    # Rows 9 & 10: 16-direction 360-deg look-around (0=Up, clockwise every 22.5 deg!)
    look_frames: list[Image.Image] = []
    for k in range(16):
        rad = math.radians(k * 22.5 - 90.0)
        dx, dy = math.cos(rad), math.sin(rad)
        fr_hd = render_visor_tracker_hd(robot_hd, dx, dy)
        look_frames.append(native.premul_resize(fr_hd, (CW, CH)))
    put_row(9, look_frames[:8])
    put_row(10, look_frames[8:16])

    webp_path = OUT_DIR / "spritesheet.webp"
    sheet.save(webp_path, format="WEBP", lossless=True, exact=True, method=6)

    pet_json = {
        "id": "soundwave-tfp-s5",
        "displayName": "Soundwave (TFP · S5)",
        "description": (
            "Transformers: Prime Soundwave — S5 Edition. Features Laserbeak patrol, "
            "writhing mechanical tentacles, TFP Space Bridge, supersonic Stealth UAV flight, "
            "16-pose 3D barrel-roll transform, SOUNDWAVE SUPERIOR. quotes, and 16-direction "
            "360° visor tracking."
        ),
        "spritesheetPath": "spritesheet.webp",
        "spriteVersionNumber": 2,
    }
    (OUT_DIR / "pet.json").write_text(json.dumps(pet_json, ensure_ascii=False, indent=2), encoding="utf-8")

    # Package Codex v2 .codex-pet archive
    bundle_path = DIST_DIR / "soundwave-tfp-s5-codex-v2.codex-pet"
    with zipfile.ZipFile(bundle_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT_DIR / "pet.json", "pet.json")
        zf.write(webp_path, "spritesheet.webp")

    # Save 16-direction verification strip for QA
    strip = Image.new("RGB", (CW * 8, CH * 2), (35, 39, 51))
    for k, fr in enumerate(look_frames):
        r, c = divmod(k, 8)
        bg = Image.new("RGBA", (CW, CH), (35, 39, 51, 255))
        bg.alpha_composite(fr)
        strip.paste(bg.convert("RGB"), (c * CW, r * CH))
    strip.save(CHAR_DIR / "preview" / "codex_v2_look16_qa.png")

    # Save QA strip of Codex v2 quote badges (Row 8 review, Row 3 waving, Row 5 failed) at 2x zoom!
    qa_quotes = Image.new("RGB", (CW * 2 * 3, CH * 2 + 28), (35, 39, 51))
    dq = ImageDraw.Draw(qa_quotes)
    for idx_q, (lbl_q, fr_q) in enumerate([
        ("Row 8 review (Task Done): SOUNDWAVE SUPERIOR.", review_codex[1]),
        ("Row 3 waving (Greeting): SOUNDWAVE SUPERIOR.", waving_codex[1]),
        ("Row 5 failed (Task Failed): AUTOBOTS INFERIOR.", failed_codex[1]),
    ]):
        bg = Image.new("RGBA", (CW, CH), (35, 39, 51, 255))
        bg.alpha_composite(fr_q)
        qa_quotes.paste(bg.convert("RGB").resize((CW * 2, CH * 2), Image.Resampling.NEAREST), (idx_q * CW * 2, 0))
        dq.rectangle([idx_q * CW * 2, CH * 2, (idx_q + 1) * CW * 2 - 1, CH * 2 + 27], fill=(18, 22, 30))
        dq.text((idx_q * CW * 2 + 8, CH * 2 + 6), lbl_q, fill=(238, 242, 255))
    qa_quotes.save(CHAR_DIR / "preview" / "codex_v2_quotes_qa.png")

    print(
        f"Built Codex v2: {webp_path} ({sheet.size[0]}x{sheet.size[1]}, "
        f"{webp_path.stat().st_size / 1024:.1f} KB) | bundle: {bundle_path.stat().st_size / 1024:.1f} KB",
        flush=True,
    )


if __name__ == "__main__":
    main()
