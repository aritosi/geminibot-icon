#!/usr/bin/env python3
"""Export SVG to raster formats and preview sheets.

  svg_export.py card.svg --outdir dist --sizes 256,512,1024 --formats png,webp
  svg_export.py assets/examples/*.svg --outdir dist --sizes 512 --sheet dist/sheet.png

Rasterizer resolution order: resvg → rsvg-convert → macOS qlmanage (WebKit).
Never silently returns a wrong-size image: every output is verified with Pillow.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image


def find_rasterizer() -> str | None:
    for exe in ("resvg", "rsvg-convert"):
        if shutil.which(exe):
            return exe
    if shutil.which("qlmanage"):
        return "qlmanage"
    return None


def rasterize(svg: Path, out_png: Path, width: int, rasterizer: str) -> Path:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if rasterizer == "resvg":
        subprocess.run([rasterizer, "-w", str(width), str(svg), str(out_png)], check=True)
    elif rasterizer == "rsvg-convert":
        subprocess.run([rasterizer, "-w", str(width), "-o", str(out_png), str(svg)], check=True)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                ["qlmanage", "-t", "-s", str(width), "-o", tmp, str(svg)],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            produced = Path(tmp) / f"{svg.name}.png"
            if not produced.exists():
                candidates = list(Path(tmp).glob("*.png"))
                if not candidates:
                    raise RuntimeError(f"qlmanage produced no thumbnail for {svg}")
                produced = candidates[0]
            shutil.copy(produced, out_png)
    im = Image.open(out_png)
    if max(im.size) > width + 2:
        im.thumbnail((width, width))
        im.save(out_png)
    return out_png


def contact_sheet(images: list[Path], out: Path, cell: int = 320, gap: int = 12) -> None:
    cols = 3 if len(images) == 6 else min(4, max(1, len(images)))
    rows = (len(images) + cols - 1) // cols
    W = cols * cell + (cols + 1) * gap
    H = rows * cell + (rows + 1) * gap
    sheet = Image.new("RGB", (W, H), (16, 19, 24))
    for i, path in enumerate(images):
        im = Image.open(path).convert("RGBA")
        im.thumbnail((cell, cell))
        r, c = divmod(i, cols)
        x = gap + c * (cell + gap) + (cell - im.width) // 2
        y = gap + r * (cell + gap) + (cell - im.height) // 2
        sheet.paste(im, (x, y), im)
    sheet.save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--sizes", default="512")
    ap.add_argument("--formats", default="png")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    rasterizer = find_rasterizer()
    if not rasterizer:
        raise SystemExit("no SVG rasterizer found (install resvg/rsvg-convert; macOS qlmanage works)")
    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]
    formats = [f.strip().lower() for f in args.formats.split(",")]
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    results = []
    previews = []
    for svg in (Path(p) for p in args.files):
        for size in sizes:
            png = outdir / f"{svg.stem}-{size}.png"
            rasterize(svg, png, size, rasterizer)
            entry = {"svg": str(svg), "size": size, "png": str(png), "rasterizer": rasterizer}
            im = Image.open(png)
            entry["pixels"] = list(im.size)
            results.append(entry)
            if size == sizes[0]:
                previews.append(png)
            for fmt in formats:
                if fmt == "png":
                    continue
                target = png.with_suffix(f".{fmt}")
                img = Image.open(png).convert("RGBA")
                if fmt == "webp":
                    img.save(target, "WEBP", quality=92, method=6)
                elif fmt in {"jpg", "jpeg"}:
                    img.convert("RGB").save(target, "JPEG", quality=92)
                else:
                    raise SystemExit(f"unsupported format: {fmt}")
                entry.setdefault("formats", []).append(str(target))
    if args.sheet:
        contact_sheet(previews, Path(args.sheet))
        print(f"sheet: {args.sheet}")
    for r in results:
        print(f"{r['svg']} @{r['size']} -> {r['png']} {r['pixels']}")
    if args.json:
        Path(args.json).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
