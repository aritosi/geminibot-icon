#!/usr/bin/env python3
"""Extract a pixel-art sprite matrix from a rendered frame.

The source video renders each mascot on a hard nearest-neighbour pixel grid
(measured pitch ~= 3.05% of frame width). This script finds that grid, samples
one colour per cell and quantises the result into a letter-keyed palette that
`pixel_avatar_svg.py` can render as clean SVG.

Usage:
  python3 frame_to_sprite.py --frame frame.png \
      --box 8,8,16,12 --name femi --out avatars/femi.json \
      --preview femi_preview.png

`--box C0,R0,COLS,ROWS` selects cells; always render `--preview` and look at it
before trusting the JSON crop.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def find_ffmpeg() -> str | None:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def load_frame(frame: Path, workdir: Path) -> np.ndarray:
    if frame.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
        return np.asarray(Image.open(frame).convert("RGB")).astype(np.float64)
    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        raise SystemExit("video input needs ffmpeg (pip install imageio-ffmpeg)")
    out = workdir / "_frame.png"
    subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-i", str(frame),
         "-frames:v", "1", "-y", str(out)],
        check=True,
    )
    return np.asarray(Image.open(out).convert("RGB")).astype(np.float64)


def detect_pitch(img: np.ndarray, lo: float = 0.012, hi: float = 0.05) -> float:
    """Comb-filter the gradient profile for the strongest cell period.

    Ranges are fractions of frame width; the fundamental wins over its
    harmonics, which are rejected by the 0.85x score gate.
    """
    g = np.abs(np.diff(img, axis=1)).sum(2)
    g = np.minimum(g, 400.0)
    h, w = g.shape
    prof = g[int(h * 0.2): int(h * 0.75)].sum(0)
    if prof.max() <= 0:
        raise SystemExit("frame has no detectable edges")
    prof = (prof - prof.min()) / (prof.max() - prof.min())
    scored = []
    for p in np.arange(max(8.0, w * lo), w * hi, 0.25):
        fold = np.zeros(int(np.ceil(p)))
        np.add.at(fold, (np.arange(prof.size) % p).astype(int), prof)
        scored.append((float(fold.max() / (fold.mean() + 1e-9)), float(p)))
    top = max(s for s, _ in scored)
    for score, p in sorted(scored, key=lambda t: t[1]):
        if score >= top * 0.85:
            return round(p, 2)
    return round(max(scored)[1], 2)


def _prefix(a: np.ndarray) -> np.ndarray:
    out = np.zeros((a.shape[0] + 1, a.shape[1] + 1), dtype=np.float64)
    out[1:, 1:] = a.cumsum(0).cumsum(1)
    return out


def align_grid(img: np.ndarray, pitch: float) -> tuple[int, int]:
    """Offset maximising intra-cell flatness (integral-image, vectorised)."""
    h, w, _ = img.shape
    step = max(3, int(round(pitch / 16)))
    pad = max(4, int(pitch * 0.18))
    p_int = int(round(pitch))
    inner = p_int - 2 * pad
    sums = [_prefix(img[:, :, c]) for c in range(3)]
    sqsums = [_prefix((img[:, :, c] ** 2)) for c in range(3)]

    def rect(prefix, x, y):
        x2, y2 = x + inner, y + inner
        return prefix[y2, x2] - prefix[y, x2] - prefix[y2, x] + prefix[y, x]

    best = (1e18, 0, 0)
    for oy in range(0, max(1, p_int), step):
        for ox in range(0, max(1, p_int), step):
            xs = np.arange(ox, w - inner - 1, pitch).astype(int)
            ys = np.arange(oy, h - inner - 1, pitch).astype(int)
            if xs.size == 0 or ys.size == 0:
                continue
            var = np.zeros((ys.size, xs.size))
            for c in range(3):
                n = inner * inner
                s = np.array([[rect(sums[c], x, y) for x in xs] for y in ys])
                q = np.array([[rect(sqsums[c], x, y) for x in xs] for y in ys])
                var += np.maximum(q / n - (s / n) ** 2, 0)
            score = float(var.mean())
            if score < best[0]:
                best = (score, ox, oy)
    _, ox, oy = best
    # refine +-step at 1px resolution
    best = (1e18, ox, oy)
    for dy in range(-step, step + 1):
        for dx in range(-step, step + 1):
            xs = np.arange(ox + dx, w - inner - 1, pitch).astype(int)
            ys = np.arange(oy + dy, h - inner - 1, pitch).astype(int)
            if xs.size == 0 or ys.size == 0:
                continue
            var = np.zeros((ys.size, xs.size))
            for c in range(3):
                n = inner * inner
                s = np.array([[rect(sums[c], x, y) for x in xs] for y in ys])
                q = np.array([[rect(sqsums[c], x, y) for x in xs] for y in ys])
                var += np.maximum(q / n - (s / n) ** 2, 0)
            score = float(var.mean())
            if score < best[0]:
                best = (score, ox + dx, oy + dy)
    return int(best[1]), int(best[2])


def sample_cells(img, pitch: float, ox: int, oy: int, c0: int, r0: int, cols: int, rows: int) -> np.ndarray:
    cell = np.zeros((rows, cols, 3))
    a, b = int(pitch * 0.30), int(pitch * 0.70)
    for j in range(rows):
        for i in range(cols):
            x = int(ox + (c0 + i) * pitch)
            y = int(oy + (r0 + j) * pitch)
            blk = img[y + a: y + b, x + a: x + b]
            if blk.size == 0:
                raise SystemExit(f"cell {i},{j} outside frame")
            cell[j, i] = np.median(blk.reshape(-1, 3), 0)
    return cell


def quantize(cell: np.ndarray, k: int) -> tuple[dict[str, str], list[str]]:
    """Deterministic k-means, letter palette sorted by luminance."""
    px = cell.reshape(-1, 3)
    uniq = np.unique(np.round(px), axis=0)
    k = int(min(k, len(uniq)))
    order = np.argsort(px.sum(1))
    centers = px[order[np.linspace(0, len(px) - 1, k).astype(int)]].copy()
    for _ in range(40):
        d = ((px[:, None, :] - centers[None, :, :]) ** 2).sum(2)
        lab = d.argmin(1)
        for c in range(k):
            if (lab == c).any():
                centers[c] = px[lab == c].mean(0)
    centers = np.clip(np.round(centers), 0, 255).astype(int)

    groups: list[list[int]] = []
    keys: list[tuple] = []
    for c in range(k):
        key = tuple(int(v) for v in centers[c])
        if key in keys:
            groups[keys.index(key)].append(c)
        else:
            keys.append(key)
            groups.append([c])
    order = sorted(range(len(groups)), key=lambda g: sum(keys[g]))
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    palette: dict[str, str] = {}
    lut: dict[int, str] = {}
    for rank, g in enumerate(order):
        letter = letters[rank]
        palette[letter] = "#%02x%02x%02x" % keys[g]
        for member in groups[g]:
            lut[member] = letter
    rows = []
    for j in range(cell.shape[0]):
        line = ""
        for i in range(cell.shape[1]):
            d = ((centers - cell[j, i]) ** 2).sum(1)
            line += lut[int(d.argmin())]
        rows.append(line)
    return palette, rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frame", required=True)
    ap.add_argument("--box", required=True, help="C0,R0,COLS,ROWS in grid cells")
    ap.add_argument("--name", default="")
    ap.add_argument("--pitch", type=float, default=0.0, help="override cell size in px")
    ap.add_argument("--offset", default="", help="override grid origin 'X,Y' in px")
    ap.add_argument("--colors", type=int, default=12)
    ap.add_argument("--bg", default="auto", help="auto | none | #RRGGBB background colour")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview", default="")
    args = ap.parse_args()

    frame = Path(args.frame)
    img = load_frame(frame, Path(args.out).parent)
    pitch = args.pitch or detect_pitch(img)
    if args.offset:
        ox, oy = (int(v) for v in args.offset.split(","))
    else:
        ox, oy = align_grid(img, pitch)
    c0, r0, cols, rows = (int(v) for v in args.box.split(","))
    cell = sample_cells(img, pitch, ox, oy, c0, r0, cols, rows)
    palette, sprite_rows = quantize(cell, args.colors)
    border = np.concatenate([cell[0], cell[-1], cell[:, 0], cell[:, -1]])
    bg = np.median(border, 0)
    if args.bg != "none" and args.bg != "auto":
        bg = np.array([int(args.bg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
    if args.bg != "none":
        bbox_border = set()
        for i in range(cols):
            bbox_border.update((sprite_rows[0][i], sprite_rows[-1][i]))
        for j in range(rows):
            bbox_border.update((sprite_rows[j][0], sprite_rows[j][-1]))
        dropped = set()
        for letter, hexv in list(palette.items()):
            rgb = np.array([int(hexv.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)
            if np.abs(rgb - bg).max() <= 14 and letter in bbox_border:
                dropped.add(letter)
                del palette[letter]
        if dropped:
            sprite_rows = ["".join("." if ch in dropped else ch for ch in row) for row in sprite_rows]

    spec = {
        "name": args.name,
        "grid": {"cols": cols, "rows": rows},
        "palette": palette,
        "rows": sprite_rows,
        "source": {"frame": frame.name, "pitch": pitch, "origin": [ox, oy], "box": [c0, r0, cols, rows]},
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(spec, indent=2) + "\n")

    if args.preview:
        Image.fromarray(cell.astype(np.uint8)).resize(
            (cols * 40, rows * 40), Image.NEAREST
        ).save(args.preview)
    print(f"pitch={pitch} origin=({ox},{oy}) cells={cols}x{rows} colors={len(palette)} -> {out}")
    print("\n".join(f"  {i:02d} {r}" for i, r in enumerate(sprite_rows)))


if __name__ == "__main__":
    main()
