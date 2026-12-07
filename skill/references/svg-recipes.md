> Module: pixel-card SVG recipes. General vector construction lives in `vector-drawing.md`.

# SVG recipes — GeminiBot avatar card

All snippets assume `viewBox="0 0 1080 1080"` and are drawn in this order:
background → aura → ground shadow → sprite → HUD → name → caption.

## 1. Canvas

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"
     role="img" aria-label="Femi"><title>Femi</title>
  <defs>
    <radialGradient id="bg" cx="50%" cy="42%" r="72%">
      <stop offset="0"    stop-color="#232833"/>
      <stop offset="0.55" stop-color="#1B2028"/>
      <stop offset="1"    stop-color="#141821"/>
    </radialGradient>
  </defs>
  <rect width="1080" height="1080" fill="url(#bg)"/>
```

## 2. Aura disc

Order matters: bloom → gradient fill → top shade → inner pool → rim → rim bloom.
Give every `<filter>` an explicit region; the default `-10% … 120%` clips the blur and renders a
grey box around the glow.

```svg
<filter id="bloom" x="-80%" y="-80%" width="260%" height="260%" color-interpolation-filters="sRGB">
  <feGaussianBlur stdDeviation="44"/>
</filter>
<filter id="soft" x="-80%" y="-80%" width="260%" height="260%" color-interpolation-filters="sRGB">
  <feGaussianBlur stdDeviation="16"/>
</filter>

<linearGradient id="aura" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0"    stop-color="#05060B"/>
  <stop offset="0.25" stop-color="#081026"/>
  <stop offset="0.5"  stop-color="#12204A"/>
  <stop offset="0.75" stop-color="#2F5C86"/>
  <stop offset="1"    stop-color="#79BBD6"/>
</linearGradient>
<linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0"    stop-color="#DFF7FF" stop-opacity="0"/>
  <stop offset="0.42" stop-color="#DFF7FF" stop-opacity="0.06"/>
  <stop offset="0.72" stop-color="#DFF7FF" stop-opacity="0.55"/>
  <stop offset="1"    stop-color="#DFF7FF"/>
</linearGradient>
<linearGradient id="topShade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0"    stop-color="#04050A" stop-opacity="0.85"/>
  <stop offset="0.55" stop-color="#04050A" stop-opacity="0.25"/>
  <stop offset="0.72" stop-color="#04050A" stop-opacity="0"/>
</linearGradient>

<g transform="translate(540,546)">
  <ellipse rx="403" ry="339" fill="#2F6FB0" opacity="0.20" filter="url(#bloom)"/>
  <ellipse rx="292" ry="232" fill="url(#aura)"/>
  <ellipse rx="292" ry="232" fill="url(#topShade)"/>
  <ellipse cy="102" rx="257" ry="107" fill="url(#pool)"/>
  <ellipse rx="292" ry="232" fill="none" stroke="url(#rim)" stroke-width="3"/>
  <ellipse rx="292" ry="232" fill="none" stroke="#DFF7FF" stroke-width="4" opacity="0.55" filter="url(#soft)"/>
</g>
```

`pool` is a radial gradient of the mood's rim colour → transparent, placed at `cy = +0.44·ry`;
it lifts the band under the sprite without washing the whole disc.

```svg
<radialGradient id="pool" cx="50%" cy="50%" r="50%">
  <stop offset="0"    stop-color="#DFF7FF" stop-opacity="0.30"/>
  <stop offset="0.65" stop-color="#2F6FB0" stop-opacity="0.16"/>
  <stop offset="1"    stop-color="#000000" stop-opacity="0"/>
</radialGradient>
```

## 3. Sprite from a matrix

Merge equal neighbours into horizontal runs: 16 cells become 3–6 rects per row, keeping the file
small and the diff readable. Every rect is an integer multiple of the cell.

```svg
<g shape-rendering="crispEdges" transform="translate(210,287)">
  <!-- row 5 of a 16x12 sprite, cell = 33 -->
  <rect x="0"   y="165" width="33"  height="33" fill="#09090F"/>
  <rect x="33"  y="165" width="231" height="33" fill="#F7ABD7"/>
  <rect x="264" y="165" width="99"  height="33" fill="#B66B84"/>
  <rect x="363" y="165" width="165" height="33" fill="#09090F"/>
</g>
```

Rules:

- `shape-rendering="crispEdges"` on the sprite group only (it would ruin the ellipse rim).
- Translate by integers; never scale the sprite group (33 × 0.5 = 16.5 kills the grid).
- `.` cells emit nothing; do not emit `fill="none"` rects.

## 4. Text

```svg
<text x="68" y="78" fill="#A8ADB6" font-family="Inter, 'Helvetica Neue', Arial, sans-serif"
      font-size="36" font-weight="500" letter-spacing="1.98">045 / 200</text>

<text x="540" y="947" text-anchor="middle" fill="#F2F5FB"
      font-family="Inter, 'Helvetica Neue', Arial, sans-serif"
      font-size="119" font-weight="800" letter-spacing="-2.4">Femi</text>

<text x="540" y="1016" text-anchor="middle" fill="#949AA5"
      font-family="ui-monospace, SFMono-Regular, Menlo, monospace"
      font-size="28" letter-spacing="0.56">pixelbot:045</text>
```

`letter-spacing` is in user units, not `em` — multiply the em value by the font size. The HUD dot
is positioned from an estimated label width (`0.58 · size · chars`); verify visually before shipping.

## 5. Mood chip

```svg
<circle cx="921" cy="67" r="17" fill="#A6F0FD" opacity="0.09"/>
<circle cx="921" cy="67" r="10" fill="#A6F0FD" opacity="0.20"/>
<circle cx="921" cy="67" r="5"  fill="#A6F0FD"/>
```

Concentric circles instead of a blurred circle: a blurred 5 px circle plus a small filter region is
the classic source of grey boxes in headless renderers.

## 6. Gallery sheet

Compose cards as nested groups scaled by a factor, not by re-rendering at a different size:

```svg
<rect width="2280" height="2280" fill="#12151B"/>
<g transform="translate(24,24) scale(0.46)"> <!-- full 1080 card --> </g>
```

Seed per-card `id`s deterministically (`sha1(spec)[:6]`), otherwise two cards in one document
collide on `url(#bg)` and the second picks up the first card's gradients.

## 7. Optional life

```svg
<style>
  .card { animation: push 5s ease-in-out infinite alternate; transform-origin: 540px 546px; }
  @keyframes push { from { transform: scale(1); } to { transform: scale(1.06); } }
</style>
```

Keep the sprite group out of any scaling animation when rasterising for thumbnails; scale the card
group instead, and stop the animation for the first frame (`prefers-reduced-motion` guard).

## 8. Renderer pitfalls

- **Filter regions**: default `x/y/width/height` clip the blur → grey rectangle. Always set them.
- **`clip-path` + transform**: clip is resolved in the element's user space, not the transformed
  space; avoid clipping the aura, use a gradient overlay instead.
- **Text width**: SVG has no text metrics; estimate for dot placement and verify by rasterising.
- **Fonts**: no `@font-face`; fall back to Helvetica/Arial. Inter ships with most design machines.
- **Rasterising for review**: `qlmanage -t -s 1080 -o out card.svg` (macOS) produces `card.svg.png`.
  Chrome/Safari screenshot works too — compare against `assets/examples/*.png`.
