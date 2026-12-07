---
name: geminibot-pixel-avatar
description: Create GeminiBot-style pixel avatars and cards as editable SVG: analyse a reference, quantise it to a pixel sprite, render the neon card, animate, verify, export. Use for pixel avatars, profile cards, pixel mascots, sprite sheets, or converting a photo into a pixel avatar.
---

# GeminiBot Pixel Avatar

One style only: the measured GeminiBot pixel card. Dark stage, neon aura disc, chunky
nearest-neighbour sprite on a real cell grid, oversized grotesk name, small HUD.

Everything is real vector geometry. No embedded rasters, no remote fonts, no other styles.

## Inputs → one output

| Input | Route |
| --- | --- |
| Photo / reference image | `style_analyze.py` → matrix → `pixel_avatar_svg.py` |
| Rendered pixel card / sprite | `frame_to_sprite.py` → matrix |
| Natural language description | brief → author matrix → render |
| Existing sprite JSON | `pixel_avatar_svg.py` |
| Existing SVG card | `svg_lint.py` → edit spec → re-render |
| Several references | one base for silhouette + palette roles from the others |

## Fast path

```bash
S=~/.claude/skills/geminibot-pixel-avatar

# read a reference
python3 $S/scripts/style_analyze.py ref.png --json brief.json

# sprite matrix → card SVG
python3 $S/scripts/pixel_avatar_svg.py --spec $S/assets/avatars/femi.json --out card.svg

# verify, animate, export
python3 $S/scripts/svg_lint.py card.svg --strict
python3 $S/scripts/qa_check.py card.svg --strict
python3 $S/scripts/svg_animate.py card.svg --preset blink --target eyes --wrap-fill "<eye-hex>" --out live.svg
python3 $S/scripts/svg_export.py live.svg --outdir dist --sizes 256,512 --formats png,webp
```

## Style rules

- **Grid:** cell = 3.05 % of canvas width (33 px at 1080); every sprite rect is an integer
  multiple of the cell; `shape-rendering="crispEdges"` on the sprite group only.
- **Palette:** 7–12 colours including the keyline `#09090F`; 3 tones per material
  (highlight / base / shade), hue-shifted, never black.
- **Composition:** sprite bottom at y≈683; aura disc centre y≈546, rx 292, ry 232; name baseline
  947; caption 1016; HUD at 78.
- **Silhouette:** one fused head-body blob, symmetric, 16 cells wide, 8–12 tall; right-angle or
  2:1 stair steps, no rounded pixel corners.
- **Face:** visor + glowing slit, or two 2×3 eyes and a 2-cell mouth; blush optional.
- **Chrome:** index, mood dot and label, name, `pixelbot:NNN`; mood only changes the aura.

Measured numbers: `references/style-spec.md`. Card SVG recipes: `references/svg-recipes.md`.

## Modules (read only what the task needs)

| Task | Module |
| --- | --- |
| Reference → sprite decisions | `references/understanding.md` |
| The style itself (anatomy, palette, moods) | `references/pixel-style.md` |
| SVG construction / layers / budget | `references/vector-drawing.md` |
| Bitmap → pixel SVG | `references/vectorization.md` |
| Variants, edits, delivery contexts | `references/assist.md` |
| Motion presets | `references/motion.md` |
| Raster generation prompts | `references/image-generation.md` |
| Acceptance checks | `references/qa.md` |
| Formats and sizes | `references/export.md` |

## Assets

- `assets/palette.json` — canvas, type, mood and layout tokens.
- `assets/styles/presets.json` — the single `pixel` preset.
- `assets/avatars/*.json` — sprite matrices (Femi, Sapa, Wita, Zunk, Mika, template).
- `assets/examples/*.svg` — rendered cards and a contact sheet.

## Scripts

| Script | Purpose |
| --- | --- |
| `style_analyze.py` | image → palette, grid, pixel-readiness, tokens |
| `pixel_avatar_svg.py` | sprite JSON → card SVG (deterministic) |
| `frame_to_sprite.py` | rendered frame → sprite JSON (+preview) |
| `extract_keyframes.py` | video → keyframes, contact sheet, style report |
| `vectorize.py` | bitmap → pixel SVG (quantise + grid + rects) |
| `svg_lint.py` | structure, safety, weight |
| `svg_optimize.py` | appearance-preserving byte reduction |
| `svg_animate.py` | blink / breathe / float / loader / draw / hover |
| `variants.py` | moods × palettes → directions + sheet |
| `svg_export.py` | PNG / WebP at sizes + contact sheets |
| `qa_check.py` | render, blank, likeness, budget gate |
| `image_gen.py` | detect image backends, craft pixel prompts |

## Verification gate

1. `svg_lint.py --strict` passes.
2. `qa_check.py --strict` renders, is not blank, stays in budget.
3. With a reference: silhouette IoU ≥ 0.35, palette delta reported.
4. Look at the 96 px render: eyes, mouth and silhouette still read.

Environment: macOS `qlmanage` rasterises; no image model is available, so raster generation is
prompt-only and vector work is delivered.
