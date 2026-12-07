# Drawing the card

## Layer order

```svg
<svg viewBox="0 0 1080 1080" role="img" aria-label="…">
  <title>…</title>
  <g id="stage">        <!-- background wash, aura disc, rim, bloom -->
  <g id="sprite">       <!-- crispEdges, integer rects -->
  <g id="hud">          <!-- index, mood dot + label -->
  <g id="name">         <!-- display name -->
  <g id="caption">      <!-- pixelbot:NNN -->
</svg>
```

## Sprite rects

- One rect per run of equal cells; merge horizontally.
- `shape-rendering="crispEdges"` on `#sprite` only.
- Translate the group by integers; never scale it.

```svg
<g id="sprite" shape-rendering="crispEdges" transform="translate(210,287)">
  <rect x="0" y="165" width="33" height="33" fill="#09090F"/>
  <rect x="33" y="165" width="231" height="33" fill="#F7ABD7"/>
</g>
```

## Aura disc

Order: bloom → gradient ellipse → top shade → inner pool → rim → rim bloom.
Filters need explicit regions (`x/y/width/height`) or the blur clips into a grey box.

```svg
<g transform="translate(540,546)">
  <ellipse rx="403" ry="339" fill="#2F6FB0" opacity=".2" filter="url(#bloom)"/>
  <ellipse rx="292" ry="232" fill="url(#aura)"/>
  <ellipse rx="292" ry="232" fill="url(#topShade)"/>
  <ellipse cy="102" rx="257" ry="107" fill="url(#pool)"/>
  <ellipse rx="292" ry="232" fill="none" stroke="url(#rim)" stroke-width="3"/>
</g>
```

## Text

System fonts only. `letter-spacing` in user units = em value × font size.
Name 119 px / 800, caption 28 px mono, index 36 px / 500.

## Budget

| Card | Paths/rects | Bytes |
| --- | --- | --- |
| one avatar | ≤ 400 | ≤ 25 kB |
| gallery sheet | ≤ 1 600 | ≤ 80 kB |

## Editability

- Named groups only; delete anything unnamed.
- No inline `style="..."` soup; use presentation attributes.
- No `<use>` chains; no transforms on individual rects.
- Keep sprite data in `assets/avatars/*.json`, not hand-edited in the SVG.

## Chrome

Index, mood dot/label, name, caption and optional credit chip. Mood affects only the aura and
dot; the sprite palette is independent.
