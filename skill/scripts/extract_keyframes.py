#!/usr/bin/env python3
"""Extract keyframes + measurable style statistics from a showcase video.

Produces, under --outdir:
  keyframes/kf_0001.png ...   scene-change keyframes (full resolution)
  contact_sheet.jpg           timeline overview of the sampled frames
  style-report.json           probe data, per-frame palette, pixel-grid pitch

Usage:
  extract_keyframes.py --video showcase.mp4 --outdir analysis
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame_to_sprite import detect_pitch  # noqa: E402


def find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:  # pragma: no cover
        raise SystemExit("ffmpeg not found: brew install ffmpeg  (or pip install imageio-ffmpeg)") from exc


def probe(ffmpeg: str, video: Path) -> dict:
    proc = subprocess.run([ffmpeg, "-hide_banner", "-i", str(video)], capture_output=True, text=True)
    text = proc.stderr
    info = {"duration_s": None, "width": None, "height": None, "fps": None, "video_codec": None}
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", text)
    if m:
        h, mi, s = m.groups()
        info["duration_s"] = round(int(h) * 3600 + int(mi) * 60 + float(s), 3)
    m = re.search(r"Video: (\w+).*?, (\d+)x(\d+)", text)
    if m:
        info["video_codec"] = m.group(1)
        info["width"], info["height"] = int(m.group(2)), int(m.group(3))
    m = re.search(r"(\d+(?:\.\d+)?) fps", text)
    if m:
        info["fps"] = float(m.group(1))
    info["has_audio"] = "Audio:" in text
    return info


def run(ffmpeg: str, args: list[str]) -> None:
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def hexc(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in rgb)


def kmeans(px: np.ndarray, k: int, iters: int = 25) -> list[dict]:
    if len(px) < k:
        return []
    idx = np.linspace(0, len(px) - 1, k).astype(int)
    centers = px[np.argsort(px.sum(1))][idx].astype(float)
    for _ in range(iters):
        d = ((px[:, None, :] - centers[None, :, :]) ** 2).sum(2)
        lab = d.argmin(1)
        for c in range(k):
            if (lab == c).any():
                centers[c] = px[lab == c].mean(0)
    counts = np.bincount(lab, minlength=k)
    out = []
    for c in counts.argsort()[::-1]:
        center = np.clip(np.round(centers[c]), 0, 255)
        hx = hexc(center)
        if any(o["hex"] == hx for o in out):
            continue
        hsv = Image.new("RGB", (1, 1), tuple(int(v) for v in center)).convert("HSV").getpixel((0, 0))
        out.append({
            "hex": hx,
            "share": round(float(counts[c]) / len(px), 3),
            "h": hsv[0], "s": hsv[1], "v": hsv[2],
        })
    return out


def frame_stats(path: Path) -> dict:
    img = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    h, w, _ = img.shape
    border = np.concatenate([img[:4].reshape(-1, 3), img[-4:].reshape(-1, 3),
                             img[:, :4].reshape(-1, 3), img[:, -4:].reshape(-1, 3)])
    bg = np.median(border, 0)
    mx, mn = img.max(2), img.min(2)
    ink = img[(mx > 90) & ((mx - mn) > 40)]
    pal = kmeans(ink, 8) if len(ink) > 2000 else []
    pitch = detect_pitch(img)
    return {
        "file": path.name,
        "size": [w, h],
        "bg": hexc(bg),
        "grid_pitch_px": pitch,
        "grid_pitch_pct_width": round(pitch / w * 100, 2),
        "ink_palette": pal,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--scene", type=float, default=0.12, help="scene-change threshold 0..1")
    ap.add_argument("--fps", type=float, default=1.0, help="sampling rate for the contact sheet")
    ap.add_argument("--max-keyframes", type=int, default=60)
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    video = Path(args.video)
    out = Path(args.outdir)
    kf = out / "keyframes"
    kf.mkdir(parents=True, exist_ok=True)

    info = probe(ffmpeg, video)
    run(ffmpeg, ["-i", str(video),
                 "-vf", f"select='gt(scene,{args.scene})'",
                 "-vsync", "vfr", "-q:v", "2", str(kf / "kf_%04d.jpg")])
    frames = sorted(kf.glob("kf_*.jpg"))[: args.max_keyframes]
    sheet = out / "contact_sheet.jpg"
    run(ffmpeg, ["-i", str(video), "-vf",
                 f"fps={args.fps},scale=360:-1,tile=8x5:padding=6:margin=6",
                 "-frames:v", "1", str(sheet)])

    stats = [frame_stats(p) for p in frames]
    pitches = [s["grid_pitch_px"] for s in stats]
    report = {
        "video": {"name": video.name, **info},
        "extraction": {
            "scene_threshold": args.scene,
            "keyframe_files": len(list(kf.glob("kf_*.jpg"))),
            "analyzed_keyframes": len(frames),
            "contact_sheet_fps": args.fps,
        },
        "summary": {
            "grid_pitch_px_median": round(float(np.median(pitches)), 2) if pitches else None,
            "grid_pitch_pct_width": round(float(np.median(pitches)) / info["width"] * 100, 2)
            if pitches and info["width"] else None,
            "bg_frame_edge_median": hexc(np.median(
                [np.array([int(s["bg"][i:i + 2], 16) for i in (1, 3, 5)]) for s in stats], 0))
            if stats else None,
        },
        "frames": stats,
    }
    (out / "style-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report["summary"], indent=2))
    print(f"keyframes: {len(frames)}  report: {out / 'style-report.json'}")


if __name__ == "__main__":
    main()
