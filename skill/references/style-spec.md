> Module: pixel-card system. For general work start at `SKILL.md`, then `understanding.md`.

# GeminiBot avatar — measured style spec

Source: `oxG2Ys5E7ZCKru8L.mp4` — 25.87 s, 2090×2160, 30 fps, H.264, no audio, ~85 scene cuts
(3.3 cards/s). Every number below was measured on full-resolution keyframes
(`references/style-report.json`; raw frames in the repo under `analysis/keyframes/` and
`analysis/reference_frames/`).

## 1. Stage

| Property | Value | Evidence |
| --- | --- | --- |
| Base background | `#1B2028` | mode of interior pixels |
| Vignette corners | `#141821` | corner median |
| Lifted centre | `#232833` | centre column, y≈0.25 H |
| Card ratio | 2090×2160 (0.968) | probe |
| Safe padding | 68 px @1080 (6.3 % W) | HUD text origin x=68, y=77 |

The stage is a vertical radial wash, darkest at the corners, plus a faint cool bloom spilling out
of the aura disc. Nothing else occupies the background — no texture, no grid, no logo.

## 2. Type scale (1080 px canvas)

| Role | Family | Weight | Size | Tracking | Colour | Baseline |
| --- | --- | --- | --- | --- | --- | --- |
| Index `045 / 200` | Inter / Helvetica Neue | 500 | 36 | +0.055 em | `#A8ADB6` | 78, x=68 |
| Mood `Ice` | same | 500 | 30 | +0.02 em | `#AEB6C0` | 78, right edge 1012 |
| Name `Femi` | Inter / Helvetica Neue | 800 | 119 | −0.02 em | `#F2F5FB` | 947, centred |
| Caption `pixelbot:045` | SF Mono / Menlo | 400 | 28 | +0.02 em | `#949AA5` | 1016, centred |

Measured cap heights: index 53 px, name 171 px, caption 42 px on the 2160-high frame
(2.45 %, 7.9 %, 1.9 % of height). Name baseline sits at 87.7 % of height.

## 3. Aura disc

Centred horizontally; centre y = 546, `rx = 292`, `ry = 232` (54 % × 43 % of the canvas).
The disc is a **stage light**, not a badge:

- interior is near-black at the top (`#04050A`–`#0A0910`), dissolving into the background;
- the lower third carries the mood gradient, brightest at the rim;
- the bottom arc has a 2–3 px rim light tinted by the mood (`#DFF7FF`, `#FFD3A0`, …) plus a broad
  bloom that bleeds 60–120 px outside the disc;
- the sprite overlaps the disc; the luminous band under the sprite stays visible (~95 px).

Measured bottom-band colours (median clusters, share of band):

| Mood | Stops (dark → light) | HUD dot |
| --- | --- | --- |
| `ember` | `#4C0D24` `#6C142D` `#84332A` `#924D2E` | `#F9D47E` |
| `ice` | `#1B2566` `#2F4681` `#3F668D` `#568497` | `#A6F0FD` |
| `aurora` | `#372665` `#385581` `#33858C` | `#88FECC` |
| `aura` | violet family (by analogy with the above) | `#B48CFF` |

Mood is a lighting decision only. It does not constrain the sprite palette (Ember cards still run
pink, cream or green mascots).

## 4. Sprite grid

- Cell pitch measured 63.82 px at frame width 2090 = **3.05 % W**; at 1080 that is **33 px**.
  The frame is ~32.7 cells across; a sprite spans 16–19 cells.
- Pixel edges are hard: nearest-neighbour scaling only, no antialiasing, no dithering.
- Sprite body: 16 cells wide, 8–12 cells tall; total silhouette 18–19 × 10–15 cells.
- Palette per avatar: 7–12 colours including the keyline. Flat fills, no shading gradients.

## 5. Painting grammar (the "style")

1. **Silhouette first.** One fused head-body blob, bilaterally symmetric. Ears, antennae or horns
   break the top edge by 1–3 cells; side plugs or arms break the waist by 1–2 cells.
2. **Closed keyline.** Every silhouette edge carries 1 cell of near-black (`#09090F`). Stepped
   diagonals (2:1 or 1:1 staircases) — never rounded corners.
3. **Three-tone material ramp.** Highlight strip (1 row) on the top surface, base colour for the
   body, shade colour for the bottom 1–2 rows. Ramps are hue-shifted, not just darker
   (pink `#F27FC2` → shaded mauve `#B66B84`, not grey).
4. **Face as a graphic.** Two idioms:
   - *visor*: a dark band across the face with one glowing slit or a 1-cell iris (cyan / lime);
   - *open face*: two 2×2 eyes (square, dot or plus-shaped) and a mouth made of 2–5 cells, often
     a notched "teeth" bar of alternating light cells.
   Blush or accent plugs are 1–2 cells of coral (`#EB826C`) or violet.
5. **Accents are pure.** Eye glow uses a single saturated hue that never appears elsewhere except
   on antenna tips. Everything else stays in the body ramp.
6. **No story props.** No text, shadows cast on the ground, or outlines around the aura.

Example palettes (extracted):

| Avatar | Body ramp | Accent | Keyline |
| --- | --- | --- | --- |
| Femi `ice` | `#F27FC2` / `#F7ABD7` / `#B66B84` | `#9FE8FA` eye | `#09090F` |
| Sapa `aurora` | `#E1CF9F` / `#FDFDFD`, pink `#EE458C` eyes | `#9A8D74` | `#09090F` |
| Wita `ember` | `#F27FC2` / `#F7B0CB` / `#9A688F` | `#FDFDFD` rim | `#09090F` |
| Zunk `ember` | `#86E8A5` / `#F6D27D` glyphs | violet `#A46BE0` plugs | `#09090F` |

## 6. Composition

```
y=0    ┌──────────────────────────────┐
       │ 045 / 200              ● Ice │   HUD, 78 baseline
y=310  │        ╭──────────╮          │   aura top
       │        │  sprite  │          │   sprite top ≈ 254
y=683  │        │  bottom  │          │   sprite bottom
y=778  │        ╰──rim─────╯          │   aura bottom
y=947  │            Femi              │   name baseline
y=1016 │        pixelbot:045          │   caption
y=1080 └──────────────────────────────┘
```

The name is optically centred on the canvas, not on the sprite. The gap sprite-bottom → name
baseline is 264 px; keeping it constant is what makes a gallery of mixed sprite heights look
aligned.

## 7. Motion (source video)

- Hard cut between avatars, ~0.3 s per card, ~3.3 cards/s overall.
- Within a hold, a slow push-in (scale 1.00 → ~1.06) and a 4–6 frame cross-fade.
- No bounce, no rotation, no per-cell animation. The pixel art itself never moves.

For SVG, animate only `<g transform>` (scale) and card opacity; keep the sprite group static so
`crispEdges` never fights sub-pixel transforms.
