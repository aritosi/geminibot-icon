# Bitmap → SVG

Two engines, picked by the source:

| Source | Mode | Why |
| --- | --- | --- |
| pixel art, sprites, screenshots of pixel cards | `--mode pixel` | rects on the real grid, zero smearing |
| flat art, logos, illustrations | `--mode trace --preset logo/art` | true spline/polygon paths |
| portraits, semi-detailed art | `--mode trace --preset portrait` | colour regions with corner detail |
| photos | `--mode trace --preset portrait --colors 16-24` | posterised, then hand-clean |

```bash
python3 scripts/vectorize.py art.png --out art.svg --mode trace --preset portrait --colors 14 \
  --json vec.json
python3 scripts/svg_optimize.py art.svg --out art.min.svg
python3 scripts/svg_lint.py art.min.svg --strict
python3 scripts/qa_check.py art.min.svg --reference art.png --strict
```

## What the script guarantees

- `trace` groups paths into `<g id="layer…" fill="…">` layers **preserving z-order**;
  `pixel` emits run-length rects grouped by colour with `crispEdges`.
- `viewBox` is preserved/derived; `<title>` is injected.
- Output is XML-validated before writing; failure exits non-zero.
- No raster is embedded and no external reference is added.

## Cleaning traced output (do this by eye)

1. Re-render at 512 and 96 px. Trace artefacts (speckles, melted corners) show at 96 px.
2. Delete groups < 0.2 % of the area (background noise) or re-trace with higher `filter_speckle`.
3. Flatten near-identical colours: 14 → 9 colours usually looks *better*.
4. Re-draw the face and text by hand — tracing turns eyes and letters into mud.
5. Re-establish named layers (`stage`, `subject`, `features`) after cleaning.

## Choosing colours

- Start at 12–16; reduce until the silhouette survives.
- Keep the darkest colour for the keyline, not for shadows.
- For pixel sources, sample exact colours instead of tracing (`--mode pixel --colors 8-12`).

## Background

`trace` keeps whatever was in the bitmap, including the stage. To get transparency:
1. `--mode pixel` (drops transparent pixels by definition), or
2. remove the background path from the SVG, or
3. prepare a transparent PNG first (cutout) and trace that.

`--background keep` only affects `pixel` mode.

## When not to trace

- Text, UI, icons with sharp geometry → author them directly; tracing adds hundreds of nodes.
- Anything that must stay editable by a designer → redraw; traces have anonymous nodes.
- Pixel art with a known grid → `pixel` mode and the sprite pipeline.

## Budget after tracing

If `vec.json` reports `nodes > 2000` or bytes > 250 kB: re-trace with fewer colours, larger
`filter_speckle`, or `--mode polygon` (fewer, straighter segments). Then run `svg_optimize.py`.
