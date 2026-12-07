#!/usr/bin/env python3
"""Acceptance check for generated SVG: structure, safety, render, likeness, budget.

  qa_check.py out.svg
  qa_check.py out.svg --reference ref.png --palette tokens.json --strict
  qa_check.py out.svg --max-bytes 60000 --fix

Exit codes: 0 pass, 1 fail (only with --strict), 2 cannot render.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import svg_lint  # noqa: E402
import svg_optimize  # noqa: E402
import svg_export  # noqa: E402


def render(svg: Path, size: int = 512) -> Image.Image:
    raster = svg_export.find_rasterizer()
    if not raster:
        raise SystemExit("no rasterizer available")
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "render.png"
        svg_export.rasterize(svg, png, size, raster)
        return Image.open(png).convert("RGBA")


def likeness(svg_img: Image.Image, ref: Image.Image) -> dict:
    a = np.asarray(svg_img.convert("RGB").resize((128, 128))).astype(float)
    b = np.asarray(ref.convert("RGB").resize((128, 128))).astype(float)
    pa = a.reshape(-1, 3)
    pb = b.reshape(-1, 3)
    # foreground masks: pixels far from each image's border colour
    def fg(arr):
        border = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]])
        bg = np.median(border, 0)
        return np.abs(arr - bg).max(2) > 28

    ma, mb = fg(a), fg(b)
    inter = np.logical_and(ma, mb).sum()
    union = np.logical_or(ma, mb).sum() or 1
    iou = float(inter / union)
    # palette distance: mean nearest-colour delta between fg pixels
    fa = a[ma] if ma.any() else pa
    fb = b[mb] if mb.any() else pb
    if len(fa) > 4000:
        fa = fa[np.linspace(0, len(fa) - 1, 4000).astype(int)]
    if len(fb) > 4000:
        fb = fb[np.linspace(0, len(fb) - 1, 4000).astype(int)]
    d = np.sqrt(((fa[:, None, :] - fb[None, :, :]) ** 2).sum(2))
    palette_delta = float(d.min(1).mean())
    return {"silhouette_iou": round(iou, 3), "palette_delta": round(palette_delta, 1)}


def animation_audit(svg_text: str) -> dict:
    durations = [float(x) for x in re.findall(r"(\d*\.?\d+)\s*(?:s|ms)\b", svg_text)]
    css_anim = bool(re.search(r"@keyframes", svg_text))
    reduced = "prefers-reduced-motion" in svg_text
    loops = svg_text.count("infinite")
    issues = []
    if css_anim and not reduced:
        issues.append("CSS animation without prefers-reduced-motion guard")
    if any(d > 30 for d in durations):
        issues.append("animation duration over 30s")
    if "javascript:" in svg_text.lower():
        issues.append("javascript: URI")
    return {"animated": css_anim, "infinite_loops": loops, "reduced_motion": reduced,
            "durations": sorted(durations)[:10], "issues": issues}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--reference", default="")
    ap.add_argument("--palette", default="", help="JSON with tokens.primary/secondary/accent")
    ap.add_argument("--max-bytes", type=int, default=250_000)
    ap.add_argument("--max-paths", type=int, default=3000)
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--min-iou", type=float, default=0.35)
    ap.add_argument("--fix", action="store_true", help="run the optimizer when the byte budget fails")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    path = Path(args.svg)
    text = path.read_text()
    lint = svg_lint.lint(path, allow_script=False)
    failures: list[str] = []
    warnings: list[str] = list(lint["errors"]) + list(lint["warnings"])

    try:
        img = render(path, args.size)
    except Exception as exc:
        print(f"FAIL render: {exc}")
        sys.exit(2)
    arr = np.asarray(img.convert("RGB")).astype(float)
    variance = float(arr.std())
    if variance < 4:
        failures.append(f"render is nearly blank (std={variance:.2f})")
    coverage = float((np.abs(arr - np.median(arr.reshape(-1, 3), 0)).max(2) > 20).mean())
    if coverage < 0.02:
        failures.append("visible ink covers under 2% of the canvas")

    checks = lint["checks"]
    if checks.get("paths", 0) > args.max_paths:
        failures.append(f"path count {checks['paths']} over budget {args.max_paths}")
    if lint["bytes"] > args.max_bytes:
        if args.fix:
            optimized, rep = svg_optimize.optimize(text, 2)
            path.write_text(optimized)
            lint = svg_lint.lint(path, allow_script=False)
            text = optimized
            warnings.append(f"optimized in place: {rep}")
            if rep["bytes_after"] > args.max_bytes:
                failures.append(f"still {rep['bytes_after']} bytes over budget {args.max_bytes}")
        else:
            failures.append(f"{lint['bytes']} bytes over budget {args.max_bytes}")

    anim = animation_audit(text)
    failures.extend(anim["issues"])

    palette_report = None
    if args.palette:
        tokens = json.loads(Path(args.palette).read_text())
        palette_report = {k: tokens.get(k) for k in ("primary", "secondary", "accent") if tokens.get(k)}

    like = None
    if args.reference:
        like = likeness(img, Image.open(args.reference))
        if like["silhouette_iou"] < args.min_iou:
            failures.append(
                f"silhouette IoU {like['silhouette_iou']} below {args.min_iou} — likeness too low"
            )
        if like["palette_delta"] > 90:
            warnings.append(f"palette delta {like['palette_delta']} — colours drift from reference")

    report = {
        "file": str(path),
        "bytes": lint["bytes"],
        "nodes": checks.get("nodes"),
        "paths": checks.get("paths"),
        "coverage": round(coverage, 3),
        "render_std": round(variance, 2),
        "animation": anim,
        "likeness": like,
        "palette": palette_report,
        "failures": failures,
        "warnings": warnings,
        "pass": not failures,
    }
    print(json.dumps(report, indent=2))
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2) + "\n")
    sys.exit(1 if (args.strict and failures) else 0)


if __name__ == "__main__":
    main()
