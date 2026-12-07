---
name: geminibot-pixel-avatar
description: Multimodal visual studio for SVG and image work: analyse reference images, design pixel/flat/line/geometric/anime/mascot/logo/Gemini-style avatars, vectorise bitmaps, add motion, generate variants, export PNG/WebP, and QA the result. Use for avatar/profile art, mascots, logos, icons, illustration, SVG repair, or image-to-vector conversion.
---

# GeminiBot Visual Studio

A measured visual system (from a 200-avatar showcase) plus a production toolchain:
analyse → decide → draw → animate → verify → export. Everything ships as real
vector geometry; no base64 rasters, no remote fonts, no hidden scripts.

## Route the task (load only what you need)

| The user wants | Read first | Run |
| --- | --- | --- |
| Avatar from a photo / reference | `references/understanding.md` | `style_analyze.py` |
| A known style (pixel, flat, line, anime, geometric, mascot, logo, robot, gemini) | `references/styles.md` | `assets/styles/presets.json` |
| Draw or repair vector art | `references/vector-drawing.md` | `pixel_avatar_svg.py` (pixel cards), hand-authored SVG |
| Bitmap → SVG | `references/vectorization.md` | `vectorize.py`, `svg_optimize.py` |
| Animate an SVG | `references/motion.md` | `svg_animate.py` |
| Pick a direction, variants, local edits | `references/assist.md` | `variants.py` |
| Generate a raster image | `references/image-generation.md` | `image_gen.py detect|prompt` |
| Validate / review output | `references/qa.md` | `svg_lint.py`, `qa_check.py` |
| Deliver PNG/WebP/sizes | `references/export.md` | `svg_export.py` |
| The pixel-card system itself | `references/style-spec.md`, `references/svg-recipes.md` | `frame_to_sprite.py` |

If a task spans stages, run the stages in order and stop reading modules you no longer need.

## Non-negotiables

- **Real vectors.** Shapes, paths, gradients only. `data:image`, external `href`, remote fonts,
  and inline scripts are lint errors (script is allowed only when the user asks for interaction,
  and must degrade under `prefers-reduced-motion`).
- **Layered, named, editable.** Every semantic part (stage/backdrop, body, head, hair, eyes,
  accents) is a `<g id="…">`. One layer = one idea.
- **Budget.** ≤ 3 000 paths, ≤ 250 kB by default, ≤ 20 000 nodes. Above that, simplify the source
  or trace at fewer colours.
- **Palette discipline.** 2–6 core colours per illustration, 1–2 accents; derive shades from the
  same hue (hue-shift, not black).
- **No fabricated tool results.** If no image model exists, say so and deliver prompts + vectors.
- **Verify before claiming done.** Render, inspect, and report what was actually checked.

## Fast path

```bash
S=~/.claude/skills/geminibot-pixel-avatar    # or this repo's skills/ dir

# 1. understand a reference
python3 $S/scripts/style_analyze.py ref.png --json brief.json --preview palette.png

# 2. draw (pixel card) or author an SVG, then lint
python3 $S/scripts/pixel_avatar_svg.py --spec spec.json --out card.svg
python3 $S/scripts/svg_lint.py card.svg --strict

# 3. animate, export, verify
python3 $S/scripts/svg_animate.py card.svg --preset combo --out live.svg
python3 $S/scripts/svg_export.py live.svg --outdir dist --sizes 256,512 --formats png,webp
python3 $S/scripts/qa_check.py live.svg --reference ref.png --strict
```

## Assets

- `assets/palette.json` — GeminiBot card tokens (canvas, type, moods, layout).
- `assets/styles/presets.json` — nine style recipes with palettes, motion, prompt fragments.
- `assets/avatars/*.json` — sprite matrices (extracted + authored) for the pixel-card renderer.
- `assets/examples/*.svg` + `.png` — pixel, flat, line, geometric, bot mascot, logo, traced, live.
- `references/` — module docs, measured spec, SVG recipes, raw video analysis.

## Scripts

| Script | One line |
| --- | --- |
| `style_analyze.py` | image/SVG → palette, stats, style call, tokens |
| `pixel_avatar_svg.py` | sprite matrix → pixel card SVG (deterministic) |
| `frame_to_sprite.py` | rendered frame → sprite matrix (+preview) |
| `extract_keyframes.py` | video → keyframes, contact sheet, style report |
| `vectorize.py` | bitmap → layered SVG (vtracer trace or crisp pixel) |
| `svg_lint.py` | structure, safety, weight, a11y audit |
| `svg_optimize.py` | conservative byte reduction, appearance-preserving |
| `svg_animate.py` | blink/breathe/float/loader/draw/hover/expression |
| `variants.py` | moods × palettes → design directions + sheet |
| `svg_export.py` | PNG/WebP at sizes, contact sheets |
| `qa_check.py` | acceptance gate: render, blank check, likeness, budget |
| `image_gen.py` | detect image backends, craft prompts, opt-in API call |

## Quality gate (always)

1. `svg_lint.py --strict` → no errors.
2. `qa_check.py --strict` → renders, not blank, within budget.
3. With a reference: likeness `silhouette_iou ≥ 0.35`, palette delta reported.
4. Look at the PNG at target size; fix proportion/outline/animation before shipping.
5. Report exactly what passed, what was visual, and what remains a limitation.

## Environment reality (verified 2026-12)

- Rasteriser: macOS `qlmanage` (WebKit). Vectoriser: `vtracer` (installed via pip).
- No image-generation model/API key was detected; `image_gen.py detect` prints the truth.
  Until a key exists, deliver prompt packs + vector art rather than claiming images were generated.
- `svgo`/`resvg` are optional accelerators; the bundled scripts do not require them.
