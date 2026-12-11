#!/usr/bin/env python3
"""
Automated Pixel-Level & Package Quality Gate Suite for TFP Soundwave (S4) — Orca 360px + Codex v2.
Every single workspace red-line assertion must pass.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = 300_000_000

CHAR_DIR = Path(__file__).resolve().parents[1]
ORCA_DIR = CHAR_DIR / "dist" / "orca-360" / "soundwave-tfp-s5-360"
CODEX_DIR = CHAR_DIR / "dist" / "codex-v2" / "soundwave-tfp-s5"
DIST_DIR = CHAR_DIR / "dist"
PRE_DIR = CHAR_DIR / "preview" / "native-360"
REF_PATH = CHAR_DIR / "src" / "robot_666x720.png"

W, H = 666, 720


def main() -> None:
    # ------------------------------------------------------------------
    # 1. Verify Orca 360px Retina PNG bundle
    # ------------------------------------------------------------------
    pet = json.loads((ORCA_DIR / "pet.json").read_text(encoding="utf-8"))
    assert pet["frame"] == {"width": W, "height": H}, f"Unexpected frame: {pet['frame']}"
    assert pet["defaultAnimation"] == "idle"
    assert pet["spritesheetPath"] == "spritesheet.png"

    png_path = ORCA_DIR / "spritesheet.png"
    png_mib = png_path.stat().st_size / (1024 * 1024)
    assert png_mib <= 64.0, f"Orca PNG exceeds 64 MiB limit: {png_mib:.2f} MiB"

    cols = max(a["frames"] for a in pet["animations"].values())
    sheet = Image.open(png_path).convert("RGBA")
    assert sheet.size == (cols * W, 9 * H), f"Unexpected spritesheet size: {sheet.size}"

    def frame(name: str, col: int) -> np.ndarray:
        row = pet["animations"][name]["row"]
        return np.array(sheet.crop((col * W, row * H, (col + 1) * W, (row + 1) * H)))

    ref = np.array(Image.open(REF_PATH).convert("RGBA"))

    # Red-line 1: Neutral frame pixel-exact identity!
    assert np.array_equal(ref, frame("idle", 0)), "FAIL: idle[0] != approved S4 reference!"

    # Red-line 2: Hover transform endpoints pixel-exact identity!
    j_last = pet["animations"]["jumping"]["frames"] - 1
    assert np.array_equal(ref, frame("jumping", 0)), "FAIL: jumping[0] != S4 reference!"
    assert np.array_equal(ref, frame("jumping", j_last)), f"FAIL: jumping[{j_last}] != S4 reference!"

    # Red-line 3: Strict horizontal mirror on running-left / running-right!
    for i in range(pet["animations"]["running-left"]["frames"]):
        assert np.array_equal(frame("running-left", i), frame("running-right", i)[:, ::-1]), f"FAIL: mirror mismatch at frame {i}"

    # Red-line 4: Waiting body rock-solid below top badge bar (y >= 55)!
    for i in range(pet["animations"]["waiting"]["frames"]):
        assert np.array_equal(frame("waiting", i)[55:], ref[55:]), f"FAIL: waiting body moved at frame {i}"

    # Red-line 5: Orca review strictly matches idle (matches Shockwave V3.5/V3.6 so Orca never gets stuck in completion pose!)
    for i in range(pet["animations"]["idle"]["frames"]):
        assert np.array_equal(frame("review", i), frame("idle", i)), f"FAIL: review[{i}] != idle[{i}]!"

    # Also verify idle[23] shows affectionate neon pink-magenta :) smiley replying to head-tilting Laserbeak!
    idle23 = frame("idle", 23)
    vis_r = idle23[170:255, 240:335]
    vis_0 = ref[170:255, 240:335]
    pink_idle = int(np.sum((vis_r[..., 0] > 210) & (vis_r[..., 2] > 200) & (vis_r[..., 3] > 200)))
    pink_ref = int(np.sum((vis_0[..., 0] > 210) & (vis_0[..., 2] > 200) & (vis_0[..., 3] > 200)))
    assert pink_idle - pink_ref > 150, f"FAIL: idle[23] affectionate smiley missing ({pink_idle} vs {pink_ref})"

    # Red-line 6: Running artist Space Bridge has luminous translucent cyan-green pixels above palm (NO new black opaque blob!)
    run_spb = frame("running", 38)
    spb_roi = run_spb[145:335, 25:215]
    ref_roi = ref[145:335, 25:215]
    cyan_px = int(np.sum((spb_roi[..., 1] > 160) & (spb_roi[..., 2] > 160) & (spb_roi[..., 3] > 40)))
    # Count ONLY newly introduced opaque dark pixels where reference was empty background (not Soundwave's own shoulder blade!)
    new_dark_blob_px = int(np.sum(
        (ref_roi[..., 3] < 20) & (spb_roi[..., 3] > 200) & (spb_roi[..., 0] < 45) & (spb_roi[..., 1] < 50) & (spb_roi[..., 2] < 60)
    ))
    assert cyan_px > 2500, f"FAIL: Space Bridge cyan glare too small ({cyan_px})"
    assert new_dark_blob_px < 100, f"FAIL: Space Bridge new dark opaque disc detected ({new_dark_blob_px} px)"

    # Red-line 7: Running tentacles extend beyond neutral silhouette on both sides at frame 14!
    run_tnt = frame("running", 14)
    diff_left_tnt = int(np.sum((run_tnt[250:500, 10:120, 3] > 120) & (ref[250:500, 10:120, 3] < 20)))
    diff_right_tnt = int(np.sum((run_tnt[400:670, 500:640, 3] > 120) & (ref[400:670, 500:640, 3] < 20)))
    assert diff_left_tnt > 1200 and diff_right_tnt > 1200, f"FAIL: tentacles too weak (L={diff_left_tnt}, R={diff_right_tnt})"

    # Red-line 8: Idle Laserbeak leaves chest & perches with head tilt at frame 23!
    idle_perch = frame("idle", 23)
    perch_diff = int(np.sum((idle_perch[140:320, 60:220, 3] > 120) & (ref[140:320, 60:220, 3] < 20)))
    assert perch_diff > 1800, f"FAIL: perched Laserbeak missing at idle[23] ({perch_diff})"

    # Red-line 8b: Collar spike rock-solid during Laserbeak landing/takeoff flare (idle[17] & idle[28] == idle[10] on collar ROI!)
    collar_emp = frame("idle", 10)[165:275, 360:445]
    for f_chk in (17, 28):
        collar_diff = float(np.abs(frame("idle", f_chk)[165:275, 360:445].astype(float) - collar_emp.astype(float)).mean())
        assert collar_diff < 0.05, f"FAIL: collar spike twitched at idle[{f_chk}] (MAE={collar_diff:.2f})"

    # Red-line 9: Zero non-zero RGB on fully transparent pixels (spot check all rows!)
    for name, meta in pet["animations"].items():
        fr = frame(name, min(6, meta["frames"] - 1))
        trans = fr[..., 3] == 0
        assert not np.any(fr[trans, :3] != 0), f"FAIL: dirty transparent RGB in {name}"

    orca_zip = DIST_DIR / "soundwave-tfp-s5-360.codex-pet"
    with zipfile.ZipFile(orca_zip) as zf:
        assert zf.testzip() is None, "FAIL: Orca .codex-pet zip corrupted!"

    # ------------------------------------------------------------------
    # 2. Verify Codex Desktop / codex-pets.net v2 bundle
    # ------------------------------------------------------------------
    c_pet = json.loads((CODEX_DIR / "pet.json").read_text(encoding="utf-8"))
    assert c_pet.get("spriteVersionNumber") == 2, "FAIL: spriteVersionNumber != 2"
    assert c_pet.get("spritesheetPath") == "spritesheet.webp"
    webp_path = CODEX_DIR / "spritesheet.webp"
    c_sheet = Image.open(webp_path).convert("RGBA")
    assert c_sheet.size == (1536, 2288), f"FAIL: Codex v2 size {c_sheet.size} != (1536, 2288)"

    # Row 0 Col 6 must match Row 0 Col 0 (neutral look frame)
    c_idle0 = np.array(c_sheet.crop((0, 0, 192, 208)))
    c_look_neutral = np.array(c_sheet.crop((6 * 192, 0, 7 * 192, 208)))
    assert np.array_equal(c_idle0, c_look_neutral), "FAIL: Codex v2 Row 0 Col 6 != neutral idle[0]"

    # Verify 16-direction visor tracking moves centroid horizontally (East=4 vs West=12) and vertically (North=0 vs South=8)
    def track_centroid(k: int) -> tuple[float, float]:
        r = 9 + k // 8
        c = k % 8
        cell_a = np.array(c_sheet.crop((c * 192, r * 208, (c + 1) * 192, (r + 1) * 208)))
        diff = np.linalg.norm(cell_a[..., :3].astype(float) - c_idle0[..., :3].astype(float), axis=-1)
        ys, xs = np.where((diff > 45) & (cell_a[..., 3] > 100))
        return (float(xs.mean()), float(ys.mean()))

    n_xy, e_xy, s_xy, w_xy = track_centroid(0), track_centroid(4), track_centroid(8), track_centroid(12)
    assert e_xy[0] - w_xy[0] > 4.0, f"FAIL: Codex v2 E-W tracking delta too small: E={e_xy}, W={w_xy}"
    assert s_xy[1] - n_xy[1] > 4.0, f"FAIL: Codex v2 S-N tracking delta too small: S={s_xy}, N={n_xy}"

    codex_zip = DIST_DIR / "soundwave-tfp-s5-codex-v2.codex-pet"
    with zipfile.ZipFile(codex_zip) as zf:
        assert zf.testzip() is None, "FAIL: Codex v2 .codex-pet zip corrupted!"

    # ------------------------------------------------------------------
    # 3. Generate interactive local HTML preview loading the real spritesheet.png
    # ------------------------------------------------------------------
    rel_url = "../../dist/orca-360/soundwave-tfp-s5-360/spritesheet.png"
    html = (
        "<!doctype html><meta charset='utf-8'><title>Soundwave (TFP · S5 · 360px)</title>"
        "<style>body{background:#232733;color:#eef;font:15px system-ui;padding:24px;margin:0}"
        "main{display:flex;flex-wrap:wrap;gap:20px}"
        ".pet{width:333px;height:360px;background-image:url(" + rel_url + ");background-size:" + str(cols * 333) + "px 3240px;image-rendering:auto}"
        "article{padding:12px;border:1px solid #445;border-radius:12px;background:#1b1f29}"
        "h2{margin:0 0 8px 0;font-size:15px}</style>"
        "<h1>TFP Soundwave (S4 · 360px Retina) · 全状态原生图集实测</h1><main>"
    )
    for name, a in pet["animations"].items():
        total = sum(a["frameDurationsMs"])
        elapsed = 0
        keys = []
        for col, ms in enumerate(a["frameDurationsMs"]):
            keys.append(f"{elapsed / total * 100:.4f}%{{background-position:{-col * 333}px {-a['row'] * 360}px;}}")
            elapsed += ms
        keys.append(f"100%{{background-position:{-(a['frames'] - 1) * 333}px {-a['row'] * 360}px;}}")
        html += (
            f"<article><h2>{name} ({a['frames']}f · {total/1000:.2f}s)</h2>"
            f"<style>@keyframes pet-{name}{{{''.join(keys)}}}</style>"
            f"<div class='pet' style='animation:pet-{name} {total/1000:.3f}s step-end infinite'></div></article>"
        )
    html += f"</main><script>window.sheetProbe=new Image();sheetProbe.src={json.dumps(rel_url)};</script>"
    (PRE_DIR / "index.html").write_text(html, encoding="utf-8")

    report = {
        "character": "TFP Soundwave (S5 Final · S4 Approved Master)",
        "orca360": {
            "frame": [W, H],
            "spritesheetSize": list(sheet.size),
            "pngMiB": round(png_mib, 2),
            "bundleMiB": round(orca_zip.stat().st_size / 1048576, 2),
            "neutralFramePixelIdentical": True,
            "hoverEndpointsMatchIdle0": True,
            "leftRightStrictlyMirrored": True,
            "waitingBodyRockSolid": True,
            "reviewMatchesIdle": True,
            "idleAffectionateSmileyAddedPixels": pink_idle - pink_ref,
            "spaceBridgeCyanGlarePixels": cyan_px,
            "spaceBridgeDarkBlobPixels": new_dark_blob_px,
            "tentaclesLeftRightPixels": [diff_left_tnt, diff_right_tnt],
            "idlePerchedLaserbeakPixels": perch_diff,
            "zipIntegrityOk": True,
        },
        "codexV2": {
            "spritesheetSize": list(c_sheet.size),
            "spriteVersionNumber": 2,
            "webpKB": round(webp_path.stat().st_size / 1024, 1),
            "bundleKB": round(codex_zip.stat().st_size / 1024, 1),
            "row0Col6MatchesNeutral": True,
            "trackingCentroids": {"N": n_xy, "E": e_xy, "S": s_xy, "W": w_xy},
            "zipIntegrityOk": True,
        },
        "sourceRobotSHA256": hashlib.sha256(REF_PATH.read_bytes()).hexdigest(),
    }
    (PRE_DIR / "validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
