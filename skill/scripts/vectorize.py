#!/usr/bin/env python3
"""Bitmap → pixel-style SVG.

Quantises the image to a fixed palette, snaps it to the detected pixel grid and
emits run-length rects grouped by colour. Output is crisp, editable and layered —
the same construction the avatar renderer uses.

  vectorize.py art.png --out art.svg --colors 12
  vectorize.py art.png --out art.svg --colors 8 --grid 16 --background keep
  vectorize.py art.png --out art.svg --colors 10 --json vec.json

`--grid N` forces a cell grid (N cells across); omit it to keep source pixels.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame_to_sprite import detect_pitch  # noqa: E402


def hexc(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def kmeans(px: np.ndarray, k: int, iters: int = 30) -> np.ndarray:
    order = np.argsort(px.sum(1))
    centers = px[order[np.linspace(0, len(px) - 1, k).astype(int)]].astype(float)
    for _ in range(iters):
        d = ((px[:, None, :] - centers[None, :, :]) ** 2).sum(2)
        labels = d.argmin(1)
        for c in range(k):
            if (labels == c).any():
                centers[c] = px[labels == c].mean(0)
    return np.clip(np.round(centers), 0, 255)


def resize_grid(img: Image.Image, grid: int) -> Image.Image:
    """Downsample to `grid` cells across with area averaging, then keep it small."""
    if not grid:
        return img
    w, h = img.size
    cell = max(1, round(w / grid))
    small = img.resize((max(1, w // cell), max(1, h // cell)), Image.BOX)
    return small.resize((small.width * cell, small.height * cell), Image.NEAREST)


def pixel_svg(img: Image.Image, colors: int, keep_bg: bool, grid: int) -> tuple[str, dict]:
    im = resize_grid(img.convert("RGBA"), grid)
    a = np.array(im)
    h, w = a.shape[:2]
    alpha = a[:, :, 3]
    rgb = a[:, :, :3]
    visible = alpha > 16
    px = rgb[visible]
    if len(px) > 250_000:
        px = px[np.linspace(0, len(px) - 1, 250_000).astype(int)]
    k = int(min(colors, max(2, len(np.unique(px // 24, axis=0)))))
    centers = kmeans(px.astype(float), k)
    flat = rgb.reshape(-1, 3).astype(int)
    idx = ((flat[:, None, :] - centers[None, :, :]) ** 2).sum(2).argmin(1).reshape(h, w)

    rows: list[str] = []
    for y in range(h):
        x = 0
        while x < w:
            if not visible[y, x]:
                x += 1
                continue
            c = idx[y, x]
            run = 1
            while x + run < w and visible[y, x + run] and idx[y, x + run] == c:
                run += 1
            rows.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{hexc(centers[c])}"/>')
            x += run

    groups: dict[str, list[str]] = {}
    for line in rows:
        fill = re.search(r'fill="(#[0-9a-f]{6})"', line).group(1)
        groups.setdefault(fill, []).append(line)
    body = []
    for fill in sorted(groups, key=lambda f: -len(groups[f])):
        body.append(f'<g id="c-{fill.lstrip("#")}" fill="{fill}">')
        body.extend(re.sub(r'\sfill="#[0-9a-f]{6}"', "", item) for item in groups[fill])
        body.append("</g>")
    bg = ""
    if keep_bg:
        border = rgb[0:2].reshape(-1, 3).mean(0).astype(int)
        bg = f'<rect id="background" width="{w}" height="{h}" fill="{hexc(border)}"/>'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'shape-rendering="crispEdges"><title>Pixel vector</title>{bg}'
        + "".join(body) + "</svg>"
    )
    report = {
        "size": [w, h],
        "colors": len(groups),
        "rects": len(rows),
        "groups": len(groups),
        "grid": grid or None,
    }
    return svg, report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--colors", type=int, default=12)
    ap.add_argument("--grid", type=int, default=0, help="cells across; 0 = source pixels")
    ap.add_argument("--background", choices=["keep", "none"], default="none")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    img = Image.open(args.input)
    svg, metrics = pixel_svg(img, args.colors, args.background == "keep", args.grid)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    try:
        root = ET.fromstring(svg)
        nodes = len(list(root.iter()))
    except ET.ParseError as exc:
        raise SystemExit(f"vectorizer produced invalid SVG: {exc}")
    report = {"input": str(args.input), "output": str(out), "bytes": len(svg),
              "nodes": nodes, "background": args.background, **metrics}
    print(json.dumps(report, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
