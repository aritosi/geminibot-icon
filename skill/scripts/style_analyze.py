#!/usr/bin/env python3
"""Analyse a reference image (or SVG) into a design brief for vector work.

Outputs: palette with shares, background, saturation/value stats, edge density,
symmetry, pixel-grid detection, and a recommended style + starting tokens.

  style_analyze.py ref.png --json ref.json --preview ref_palette.png
  style_analyze.py diagram.svg --json diagram.json
"""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame_to_sprite import detect_pitch  # noqa: E402


def hexc(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(round(max(0, min(255, v)))) for v in rgb)


def rgb_arr(hexv: str) -> np.ndarray:
    h = hexv.strip().lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def kmeans(px: np.ndarray, k: int, iters: int = 30) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(px.sum(1))
    centers = px[order[np.linspace(0, len(px) - 1, k).astype(int)]].astype(float)
    labels = np.zeros(len(px), dtype=int)
    for _ in range(iters):
        d = ((px[:, None, :] - centers[None, :, :]) ** 2).sum(2)
        labels = d.argmin(1)
        for c in range(k):
            if (labels == c).any():
                centers[c] = px[labels == c].mean(0)
    return centers, labels


def svg_palette(path: Path) -> dict:
    tree = ET.parse(path)
    root = tree.getroot()
    counts: dict[str, int] = {}
    total_paths = 0
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in {"path", "rect", "circle", "ellipse", "polygon", "polyline"}:
            total_paths += 1
            fill = el.get("fill") or el.get("style", "")
            if fill.startswith("#") and len(fill) in (4, 7):
                counts[fill.lower()] = counts.get(fill.lower(), 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: -kv[1])
    return {
        "kind": "svg",
        "shapes": total_paths,
        "palette": [{"hex": h, "shapes": n} for h, n in ranked[:16]],
        "viewBox": root.get("viewBox"),
    }


def analyze_image(path: Path, colors: int) -> dict:
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    arr = np.asarray(im).astype(float)
    rgb, alpha = arr[:, :, :3], arr[:, :, 3]

    transparent = float((alpha < 250).mean())
    visible = alpha > 16
    border = np.concatenate([
        rgb[:3].reshape(-1, 3), rgb[-3:].reshape(-1, 3),
        rgb[:, :3].reshape(-1, 3), rgb[:, -3:].reshape(-1, 3),
    ])
    bg = np.median(border, 0)
    px = rgb[visible]
    if len(px) > 400_000:
        px = px[np.linspace(0, len(px) - 1, 400_000).astype(int)]
    k = int(min(colors, max(2, len(np.unique(np.round(px / 16), axis=0)))))
    centers, labels = kmeans(px, k)
    counts = np.bincount(labels, minlength=k)
    palette = []
    for idx in counts.argsort()[::-1]:
        c = np.clip(centers[idx], 0, 255)
        hsv = Image.new("RGB", (1, 1), tuple(int(v) for v in c)).convert("HSV").getpixel((0, 0))
        palette.append({
            "hex": hexc(c),
            "share": round(float(counts[idx]) / len(px), 3),
            "h": hsv[0], "s": hsv[1], "v": hsv[2],
        })

    mx, mn = rgb.max(2), rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    gray = rgb.mean(2)
    gx = np.abs(np.diff(gray, axis=1)).mean() / 255
    gy = np.abs(np.diff(gray, axis=0)).mean() / 255
    edge_density = round(float((gx + gy) / 2), 5)

    # horizontal mirror symmetry on the visible mask
    mask = visible.astype(float)
    sym = float(np.mean(np.abs(mask - mask[:, ::-1]))) if w else 1.0
    color_sym = float(np.mean(np.abs(gray[:, ::-1] - gray))) / 255

    unique_ratio = float(len(np.unique(np.round(px / 8), axis=0)) / max(1, len(px)))

    grid_pitch = None
    grid_pct = None
    try:
        if max(w, h) >= 200:
            p = detect_pitch(arr[:, :, :3])
            if p:
                grid_pitch = p
                grid_pct = round(p / w * 100, 2)
    except Exception:
        pass

    palette_sizes = [4, 6, 8, 10, 12]
    color_count = len([c for c in palette if c["share"] > 0.005])
    suggested_colors = min([n for n in palette_sizes if n >= color_count] or [12])
    if grid_pct and grid_pct < 6 and color_count <= 12:
        readiness = "native pixel source — sample the existing grid"
        suggested_grid = max(12, int(round(w / grid_pitch))) if grid_pitch else 16
    elif color_count <= 8:
        readiness = "flat source — quantise, then downscale to a sprite grid"
        suggested_grid = 16
    else:
        readiness = "detailed source — reduce to 8-12 colours before downscaling"
        suggested_grid = 16

    sat_mean = float(sat[visible].mean())
    mood = "vivid" if sat_mean > 0.55 else ("muted" if sat_mean < 0.18 else "balanced")

    def far_from_bg(c: dict) -> bool:
        rgbc = rgb_arr(c["hex"])
        return float(np.abs(rgbc - bg).max()) > 24

    foreground = [c for c in palette if far_from_bg(c)] or palette
    tokens = {
        "background": hexc(bg),
        "primary": foreground[0]["hex"] if foreground else "#000000",
        "secondary": foreground[1]["hex"] if len(foreground) > 1 else "#ffffff",
        "accent": max(foreground, key=lambda c: c["s"] * c["v"])["hex"] if foreground else "#ffffff",
    }
    return {
        "kind": "image",
        "file": str(path),
        "size": [w, h],
        "aspect": round(w / h, 3) if h else None,
        "transparent_share": round(transparent, 3),
        "background": hexc(bg),
        "palette": palette,
        "stats": {
            "edge_density": edge_density,
            "saturation_mean": round(float(sat[visible].mean()), 3),
            "value_mean": round(float(gray[visible].mean()), 3),
            "symmetry_mask": round(sym, 3),
            "symmetry_luma": round(color_sym, 3),
            "unique_color_ratio": round(unique_ratio, 3),
        },
        "grid": {"pitch_px": grid_pitch, "pitch_pct_width": grid_pct},
        "assessment": {
            "pixel_readiness": readiness,
            "mood": mood,
            "suggested_colors": suggested_colors,
            "suggested_sprite_grid": suggested_grid,
            "flat": edge_density < 0.02,
        },
        "tokens": tokens,
    }


def preview(report: dict, out: Path) -> None:
    size, pad = 320, 16
    pal = report["palette"][:12]
    row = 44
    canvas = Image.new("RGB", (size, pad * 2 + size + len(pal) * row), (18, 21, 27))
    d = ImageDraw.Draw(canvas)
    block = (size - pad * 2) // max(1, len(pal))
    for i, c in enumerate(pal):
        x0 = pad + i * block
        d.rectangle([x0, pad, x0 + block - 4, pad + 48], fill=c["hex"])
        d.text((x0, pad + 54), c["hex"], fill=(200, 205, 215))
    y = pad + 78
    for c in pal:
        wpx = int(c["share"] * (size - pad * 2))
        d.rectangle([pad, y, pad + wpx, y + 14], fill=c["hex"])
        y += 22
    canvas.save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--json", default="")
    ap.add_argument("--colors", type=int, default=8)
    ap.add_argument("--preview", default="")
    args = ap.parse_args()
    path = Path(args.input)
    if path.suffix.lower() == ".svg":
        report = svg_palette(path)
    else:
        report = analyze_image(path, args.colors)
    print(json.dumps(report, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n")
    if args.preview:
        preview(report, Path(args.preview))


if __name__ == "__main__":
    main()
