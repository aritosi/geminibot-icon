# Bitmap → pixel SVG

One engine: quantise → snap to grid → run-length rects. Same construction as the card renderer.

```bash
python3 scripts/vectorize.py photo.png --out sprite.svg --grid 16 --colors 10
python3 scripts/vectorize.py card.png  --out copy.svg   --colors 12 --grid 0
python3 scripts/svg_lint.py sprite.svg --strict
```

- `--grid 16` downsamples the image to 16 cells across (area averaging) and keeps hard edges.
- `--grid 0` keeps source pixels — use for rendered pixel frames.
- `--colors 8–12` matches the house palette range; fewer colours read better at small sizes.
- Transparent pixels are dropped; `--background keep` paints the border colour first.
- Output groups shapes by colour (`<g id="c-xxxxxx">`), preserves z-order and validates XML.

## Cleanup pass (do by eye)

1. Render at 96 px; delete orphan cells and melted diagonals.
2. Rebuild the keyline as a closed 1-cell outline.
3. Reduce to one accent; recompute shade colours as hue shifts.
4. Re-render the card through `pixel_avatar_svg.py` once the matrix is clean.

## Budget

`nodes ≤ 2 000`, bytes ≤ 250 kB. Otherwise lower `--colors` or `--grid`.

## When not to vectorise

Text and UI chrome: author them directly. Photos of faces: simplify to 16 cells first, then
draw the matrix by hand — tracing detail is lost at this grid anyway.
