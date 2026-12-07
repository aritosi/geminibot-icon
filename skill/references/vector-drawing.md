# Drawing editable SVG

## Skeleton

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"
     role="img" aria-label="…">
  <title>…</title>
  <defs>
    <!-- gradients, clipPaths, filters — all with explicit regions -->
  </defs>
  <g id="stage">…</g>
  <g id="subject">
    <g id="body">…</g>
    <g id="head">
      <g id="hair-back">…</g>
      <g id="face">…</g>
      <g id="hair-front">…</g>
      <g id="features">…</g>
    </g>
  </g>
  <g id="accents">…</g>
</svg>
```

Layer order is z-order: stage → body → head parts → features → accents → HUD.

## Naming contract (used by animation and QA)

| id | Meaning |
| --- | --- |
| `stage` | background, halo, guide rings |
| `subject` | everything that floats/breathes |
| `head`, `body`, `hair-back`, `hair-front`, `face` | anatomy |
| `eyes`, `eye-left`, `eye-right`, `brow-left/right` | blink targets |
| `mouth`, `face-neutral`, `face-happy` | expression swap |
| `accents` | sparks, rim lights, badges |
| `card`, `hud` | pixel-card chrome |

Anything without a name is not animatable and hard to edit — name it or delete it.

## Geometry rules

- **Precision**: 1 decimal is enough at 1080; 2 at print sizes. No 6-decimal exports.
- **Grid**: pick 6 / 12 / 60 px; keep anchors on it. Pixel style uses the cell (33 px).
- **Curve economy**: a face profile needs 6–12 cubic segments, not 40. Prefer `C` over chained
  `S`; convert hand-drawn wobble into 2–3 smooth beziers.
- **Closed silhouettes**: one path per mass, `Z` closing it. Open paths only for lines and strokes.
- **Strokes**: `stroke-linecap="round"`, `stroke-linejoin="round"` for organic; `miter` for marks.
- **Boolean shapes happen before export**, not with 12 overlapping paths of the same colour.
- **Text**: either system-font `<text>` (editable, may reflow) or converted outlines (stable,
  no longer editable). Never leave text on an invisible path.
- **Filters**: always declare `x/y/width/height` (default regions clip the blur and produce grey
  boxes). Prefer a blurred duplicate ellipse over `filter` on small elements.

## Path budget

| Asset | Paths | Bytes |
| --- | --- | --- |
| icon / logo | ≤ 12 | ≤ 8 kB |
| avatar illustration | ≤ 60 | ≤ 40 kB |
| detailed scene | ≤ 300 | ≤ 150 kB |
| traced photo | ≤ 3 000 | ≤ 250 kB |

Over budget → simplify anchors, merge same-colour shapes, or re-trace with fewer colours.

## Colour

- Base + one darker (hue-shifted) + one lighter. No pure black (`#09090F` is the keyline).
- Gradients: 2–4 stops, same hue family; keep them out of pixel art.
- Contrast: text vs stage ≥ 4.5:1; silhouette vs stage ≥ 3:1.

## Editability checklist

- [ ] no `style="…;fill:#ab12cd"` soup — use presentation attributes
- [ ] no `<use>` chains deeper than 2
- [ ] no transforms on shapes when absolute coordinates are simpler
- [ ] no empty groups, no duplicate ids
- [ ] gradients/filters named by role (`#aura`, `#glow`), not `gradient7`
- [ ] every group has an id or is deleted

## Pixel cards

For the GeminiBot card system (`references/style-spec.md`), the sprite is a JSON matrix rendered
as run-length `<rect>`s by `pixel_avatar_svg.py`. Never upscale a raster sprite; never place rects
off the 33 px grid.
