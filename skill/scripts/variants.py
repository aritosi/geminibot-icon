#!/usr/bin/env python3
"""Generate multiple design directions from one SVG or one avatar spec.

  variants.py --spec avatar.json --moods ember,ice,aura --outdir variants
  variants.py --svg brand.svg --palette-map swaps.json --outdir variants
  variants.py --spec avatar.json --moods ice --recolor palettes.json --outdir variants --sheet sheet.png

`--recolor` takes a JSON list of {letter|hex: hex} maps; each map is applied to
the source (spec palette or SVG fills) to produce an extra direction.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixel_avatar_svg  # noqa: E402
import svg_export  # noqa: E402


def pixel_variant(spec: dict, mood: str, recolor: dict, tokens: dict) -> str:
    variant = json.loads(json.dumps(spec))
    variant["mood"] = mood
    if recolor:
        variant["palette"] = {k: recolor.get(v, v) for k, v in variant["palette"].items()}
    return pixel_avatar_svg.render(variant, tokens)


def recolor_svg(text: str, mapping: dict) -> str:
    for src, dst in mapping.items():
        text = re.sub(re.escape(src), dst, text, flags=re.I)
    return text


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default="", help="pixel avatar JSON")
    ap.add_argument("--svg", default="", help="existing SVG")
    ap.add_argument("--moods", default="ember,ice,aura,aurora")
    ap.add_argument("--recolor", default="", help="JSON list of hex/letter swap maps")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--sheet", default="")
    args = ap.parse_args()
    if bool(args.spec) == bool(args.svg):
        raise SystemExit("pass exactly one of --spec / --svg")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    swaps = json.loads(Path(args.recolor).read_text()) if args.recolor else [{}]
    made: list[Path] = []
    tokens = json.loads(pixel_avatar_svg.TOKENS_PATH.read_text())

    if args.spec:
        spec = json.loads(Path(args.spec).read_text())
        name = spec.get("name", "variant").lower().replace(" ", "-")
        for mood, swap in itertools.product(args.moods.split(","), swaps):
            svg = pixel_variant(spec, mood.strip(), swap, tokens)
            suffix = "base" if not swap else "swap-" + str(swaps.index(swap) + 1)
            out = outdir / f"{name}-{mood.strip()}-{suffix}.svg"
            out.write_text(svg)
            made.append(out)
    else:
        text = Path(args.svg).read_text()
        stem = Path(args.svg).stem
        for i, swap in enumerate(swaps):
            svg = recolor_svg(text, swap) if swap else text
            out = outdir / f"{stem}-v{i + 1}.svg"
            out.write_text(svg)
            made.append(out)

    print(f"{len(made)} variants -> {outdir}")
    if args.sheet:
        raster = svg_export.find_rasterizer()
        if not raster:
            raise SystemExit("no rasterizer for --sheet")
        pngs = []
        for svg in made:
            png = outdir / (svg.stem + ".png")
            svg_export.rasterize(svg, png, 384, raster)
            pngs.append(png)
        svg_export.contact_sheet(pngs, Path(args.sheet), cell=300)
        print(f"sheet: {args.sheet}")


if __name__ == "__main__":
    main()
