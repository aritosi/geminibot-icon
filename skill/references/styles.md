# Style system (nine presets)

`assets/styles/presets.json` is the machine-readable source: palette, stroke, grid, effects,
recommended motion, prompt fragment, example. Pick one primary style; mixing two is a redesign,
not a style.

## Choosing

| If the subject is… | Choose | Because |
| --- | --- | --- |
| a mascot / collectible, needs variants at speed | **pixel** | one grid, finite cells, trivial variants |
| a profile photo or friendly portrait | **flat** | reads instantly, scales, no texture |
| an icon, tattoo, editorial mark | **line** | one weight, no fill, high legibility |
| a character illustration with eyes/facial expression | **anime** | cel shadows + catchlights carry emotion |
| a system/agent avatar from simple shapes | **geometric** | circles/arcs are brand-safe and animatable |
| a product or assistant character | **mascot** | soft volumes + visor + glow = friendly tech |
| a brand | **logo** | flat, geometric, survives 24 px |
| a machine/agent persona | **robot** | panels, seams, indicator lights |
| an assistant identity in the Gemini idiom | **gemini** | luminous gradient orb on a dark stage |

## Shared GeminiBot traits (carry these across styles)

1. **Dark stage** `#1B2028`–`#12161D`, lifted centre, darkened corners.
2. **One light source** from the top-left; a single warm/cool rim light.
3. **Restraint**: one accent hue used once or twice; everything else is a material ramp.
4. **Quiet chrome**: small index/label text, generous margin, no decoration for its own sake.
5. **Motion is subtle**: ≤ 6 px displacement, ≤ 1.8 % scale, 4–6 s cycles.

## Per-style specifics

### pixel
Cell size = `round(canvas / 33)` (33 px at 1080); keyline 1 cell; 3 tones per material; eyes
2×2–3×2; symmetric silhouette; all rects on the grid; `shape-rendering="crispEdges"`.
Renderer: `pixel_avatar_svg.py`. Measured evidence in `style-spec.md`.

### flat
2–5 filled shapes per part, no outlines, one soft radial background, one highlight band. Shadows
are a darker hue of the base, not black. Stroke only for separations (≤ 6 px at 1080).

### line
One stroke weight (6–8 px at 1080), round caps/joins, no fill. A single closed contour plus 5–10
detail strokes. Accent: one solid spark or dot. Works well with `--preset draw`.

### anime
Line art 3–5 px, 2-step cel shadow (base + one darker band), eyes = sclera + iris + pupil +
catchlight, hair in 3 masses. Rim light on the shadow side. Avoid gradients inside the face.

### geometric
Strict grid (60 px at 1080), shapes limited to circles, arcs, rectangles. Max 2 accents. Overlap
with `mix-blend-mode` avoided; use explicit fills. Guide rings are optional chrome.

### mascot / robot / gemini
Rounded volumes with two-stop gradients, a visor with 1–2 glowing eyes, antenna/orbit accent,
contact shadow under floating poses. Glow = blurred duplicate, not a drop shadow filter. Keep
the silhouette simple enough to animate as a unit.

## Do / don't

| Do | Don't |
| --- | --- |
| one accent, repeated at most twice | rainbow palettes |
| hue-shifted shadows | pure black shadows on coloured bodies |
| keep hair in 2–3 masses | strand-by-strand drawing |
| align to a grid/pitch | arbitrary decimals everywhere |
| test at 24 / 96 / 512 px | judge only at 200 % zoom |
