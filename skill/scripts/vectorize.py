#!/usr/bin/env python3
"""Bitmap → SVG vectorizer with two engines.

  trace : vtracer (real spline/polygon paths) for photos, flat art, logos
  pixel : colour quantise + run-length rects on the detected grid (crisp pixel art)

  vectorize.py art.png --out art.svg --mode trace --colors 12
  vectorize.py sprite.png --out sprite.svg --mode pixel --colors 10
  vectorize.py logo.png --out logo.svg --mode trace --preset logo --background none

Output is layered by colour (`<g id="c-xxxxxx">`), every shape carrying a fill,
no embedded raster. `--json` writes a QA report.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

PRESETS = {
    "art": dict(max_colors=16, color_precision=8, filter_speckle=6, corner_threshold=60,
                length_threshold=3.0, path_precision=2, mode="spline"),
    "logo": dict(max_colors=8, color_precision=8, filter_speckle=2, corner_threshold=90,
                 length_threshold=1.0, path_precision=2, mode="polygon"),
    "portrait": dict(max_colors=12, color_precision=8, filter_speckle=4, corner_threshold=55,
                     length_threshold=2.5, path_precision=2, mode="spline"),
    "pixel": dict(max_colors=12, color_precision=8, filter_speckle=0, corner_threshold=60,
                  length_threshold=4.0, path_precision=2, mode="pixel"),
}


def hexc(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def kmeans(px: np.ndarray, k: int, iters: int = 30) -> tuple[np.ndarray, np.ndarray]:
    order = np.argsort(px.sum(1))
    centers = px[order[np.linspace(0, len(px) - 1, k).astype(int)]].astype(float)
    labels = np.zeros(len(px), int)
    for _ in range(iters):
        d = ((px[:, None, :] - centers[None, :, :]) ** 2).sum(2)
        labels = d.argmin(1)
        for c in range(k):
            if (labels == c).any():
                centers[c] = px[labels == c].mean(0)
    return centers, labels


def trace(img: Image.Image, preset: str, colors: int) -> str:
    try:
        import vtracer
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("trace mode needs vtracer: pip install vtracer") from exc
    spec = {**PRESETS[preset], "max_colors": colors}
    cfg = vtracer.Config()
    cfg.mode = spec.pop("mode")
    for key, value in spec.items():
        setattr(cfg, key, value)
    rgba = np.array(img.convert("RGBA"))
    svg = vtracer.convert_pixels(rgba.tobytes(), rgba.shape[1], rgba.shape[0], cfg)
    return svg.decode() if isinstance(svg, bytes) else svg


def pixel_svg(img: Image.Image, colors: int, keep_bg: bool) -> str:
    im = img.convert("RGBA")
    a = np.array(im)
    h, w = a.shape[:2]
    alpha = a[:, :, 3]
    rgb = a[:, :, :3]
    visible = alpha > 16
    px = rgb[visible]
    if len(px) > 250_000:
        px = px[np.linspace(0, len(px) - 1, 250_000).astype(int)]
    centers, _ = kmeans(px.astype(float), int(min(colors, max(2, len(np.unique(px // 24, axis=0))))))
    centers = np.clip(np.round(centers), 0, 255).astype(int)
    flat = rgb.reshape(-1, 3).astype(int)
    idx = ((flat[:, None, :] - centers[None, :, :]) ** 2).sum(2).argmin(1).reshape(h, w)

    colors_used = {}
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
            hexv = hexc(centers[c])
            key = hexv
            if key not in colors_used:
                colors_used[key] = f"c-{hexv.lstrip('#')}"
            rows.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{hexv}"/>')
            x += run

    groups: dict[str, list[str]] = {}
    for line in rows:
        fill = re.search(r'fill="(#[0-9a-f]{6})"', line).group(1)
        groups.setdefault(fill, []).append(line)
    body = []
    for n, (fill, items) in enumerate(sorted(groups.items(), key=lambda kv: -len(kv[1]))):
        body.append(f'<g id="c-{fill.lstrip("#")}" fill="{fill}">')
        body.extend(re.sub(r'\sfill="#[0-9a-f]{6}"', "", item) for item in items)
        body.append("</g>")
    bg = ""
    if keep_bg:
        border = rgb[0:2].reshape(-1, 3).mean(0).astype(int)
        bg = f'<rect id="background" width="{w}" height="{h}" fill="{hexc(border)}"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'shape-rendering="crispEdges"><title>Pixel vector</title>{bg}'
        + "".join(body) + "</svg>"
    )


def layer_by_colour(svg_text: str) -> str:
    """Group consecutive same-fill paths into colour layers, preserving z-order."""
    m = re.search(r"<svg[^>]*>", svg_text)
    if not m:
        return svg_text
    header = m.group(0)
    if "viewBox" not in header:
        wm = re.search(r'width="([\d.]+)"', header)
        hm = re.search(r'height="([\d.]+)"', header)
        if wm and hm:
            header = header[:-1] + f' viewBox="0 0 {wm.group(1)} {hm.group(1)}">'
    body = svg_text[m.end():].replace("</svg>", "")
    paths = re.findall(r"<path\b[^>]*/>", body)
    groups: list[tuple[str, list[str]]] = []
    for p in paths:
        fill = re.search(r'fill="([^"]+)"', p)
        key = fill.group(1) if fill else "none"
        cleaned = re.sub(r'\sfill="[^"]+"', "", p)
        if groups and groups[-1][0] == key:
            groups[-1][1].append(cleaned)
        else:
            groups.append((key, [cleaned]))
    out = ["<defs><style>.layer{isolation:isolate}</style></defs>"]
    for n, (fill, items) in enumerate(groups):
        gid = re.sub(r"[^0-9a-zA-Z]+", "", fill) or f"none{n}"
        fill_attr = "" if fill == "none" else f' fill="{fill}"'
        out.append(f'<g id="layer{n}-{gid}" class="layer"{fill_attr}>' + "".join(items) + "</g>")
    title = '\n  <title>Vectorised artwork</title>'
    return header + title + "".join(out) + "</svg>"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["trace", "pixel"], default="trace")
    ap.add_argument("--preset", choices=sorted(PRESETS), default="art")
    ap.add_argument("--colors", type=int, default=0)
    ap.add_argument("--background", choices=["keep", "none"], default="none")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    img = Image.open(args.input)
    colors = args.colors or PRESETS[args.preset]["max_colors"]
    if args.mode == "pixel":
        svg = pixel_svg(img, colors, args.background == "keep")
    else:
        svg = layer_by_colour(trace(img, args.preset, colors))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    try:
        root = ET.fromstring(svg)
        nodes = len(list(root.iter()))
        paths = sum(1 for el in root.iter() if el.tag.endswith("path"))
        rects = sum(1 for el in root.iter() if el.tag.endswith("rect"))
        groups = sum(1 for el in root.iter() if el.tag.endswith("g"))
    except ET.ParseError as exc:
        raise SystemExit(f"vectorizer produced invalid SVG: {exc}")
    report = {
        "input": str(args.input),
        "output": str(out),
        "mode": args.mode,
        "preset": args.preset,
        "colors": colors,
        "bytes": len(svg),
        "nodes": nodes,
        "paths": paths,
        "rects": rects,
        "groups": groups,
        "background": args.background,
    }
    print(json.dumps(report, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
