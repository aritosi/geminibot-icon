# Reference → pixel avatar

## 1. Analyse

```bash
python3 scripts/style_analyze.py ref.png --colors 8 --json brief.json --preview palette.png
```

Read from `brief.json`:

- `palette[]` — candidate body, hair, shade and accent colours (with HSV).
- `grid.pitch_px` — non-null means the source is already pixel art; reuse its cell.
- `assessment.pixel_readiness` — native grid, flat source, or needs reduction.
- `assessment.suggested_colors` / `suggested_sprite_grid` — starting values.
- `tokens` — background, primary, secondary, accent.

## 2. Reduce to a sprite brief

```
subject:      what the character is (species, role, vibe)
framing:      face / bust / icon
silhouette:   width and height in cells, top and side breaks (ears, plugs, base)
palette:      keyline, 3 body tones, 1 eye/accent, blush
face idiom:   visor or open face; eye shape; mouth
distinctive:  one feature that must survive at 96 px (antenna, plug, visor slit)
```

Write it as JSON so the renderer or another agent can execute it without the image:

```json
{
  "subject": "pink cat-bot",
  "grid": [16, 12],
  "palette": {"body": "#F27FC2", "light": "#F7ABD7", "shade": "#B66B84",
               "eye": "#9FE8FA", "keyline": "#09090F"},
  "silhouette": "wide head, 3-cell ears, coral side plugs",
  "face": "visor band with one slit",
  "risk": "thin antenna disappears at 96 px"
}
```

## 3. Photo → grid

1. Pick the grid: 16 cells wide is the house standard; 12 for icons.
2. Downscale with area averaging, then quantise to 8–12 colours (`vectorize.py`).
3. Simplify: delete orphan cells, straighten diagonals into 1:1 / 2:1 steps.
4. Rebuild the keyline as a closed 1-cell outline.
5. Keep the light from the photo as one highlight row; drop texture.

`frame_to_sprite.py` does steps 1–2 for already-rendered pixel frames; for photos use
`vectorize.py --grid 16 --colors 10` and clean the matrix by hand.

## 4. Multi-reference

- One reference defines the silhouette.
- A second supplies palette roles (body / hair / accent).
- A third supplies one costume marker (plug, badge, stripe).
- Never average palettes; assign roles.

## 5. Before drawing

- Does the silhouette read at 32 px?
- Is there one accent, used at most twice?
- Does the eye colour have enough contrast against the body?
- Is every feature expressible as whole cells?
