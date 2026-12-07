# Pixel style

The only style this skill produces. Numbers come from the source showcase
(`references/style-report.json`).

## Card anatomy (1080 canvas)

| Part | Value |
| --- | --- |
| Stage | `#1B2028`, radial wash to `#141821`, lifted centre `#232833` |
| Aura disc | centre (540, 546), rx 292, ry 232; dark top → mood gradient bottom |
| Rim | 2–3 px mood-tinted arc + soft bloom outside the disc |
| Sprite | cell 33 px, bottom y=683, centred x=540 |
| Index | 36 px / 500 / x=68, baseline 78, `#A8ADB6` |
| Mood | dot + 30 px label, right edge 1012 |
| Name | 119 px / 800, baseline 947, `#F2F5FB` |
| Caption | 28 px mono, baseline 1016, `#949AA5` |

## Sprite grammar

- 16 cells wide, 8–12 tall; total silhouette 16–19 × 10–15 cells.
- Fused head-body blob, bilaterally symmetric. Ears/antennae break the top edge by 1–3 cells.
- Closed keyline of `#09090F` around the silhouette, stepped 1:1 or 2:1. No rounded pixels.
- Three tones per material: highlight row on top, base, shade on the bottom 1–2 rows.
  Shading is hue-shifted (`#F27FC2` → `#B66B84`), never grey.
- Face idioms: visor with one glowing slit, or two 2×3 eyes (highlight top-left) + 2-cell mouth.
- Accents: blush `#E7B3A6`, coral plugs, one saturated eye colour used twice at most.
- No gradients, no dithering, no anti-aliased edges inside the sprite.

## Moods

Mood only changes the aura gradient, rim and HUD dot. Sprite palette is independent.

| Mood | Gradient stops | Dot |
| --- | --- | --- |
| `ember` | `#0A0910` `#2B0A1B` `#5B0C28` `#84332A` `#924D2E` | `#F8D37E` |
| `ice` | `#05060B` `#081026` `#12204A` `#2F5C86` `#79BBD6` | `#A6F0FD` |
| `aura` | `#06050C` `#120A26` `#2A1450` `#6B3FA8` `#9F78E0` | `#B48CFF` |
| `aurora` | `#04070B` `#071A22` `#12404A` `#33858C` `#64CDB4` | `#88FECC` |

## Variants

A variant changes one axis at a time:

1. **Mood** — `variants.py --moods ember,ice,aura`.
2. **Palette** — swap body/hair/accent hexes in the sprite JSON, keep values.
3. **Silhouette** — ears, antenna, mouth, eye shape; keep the grid.

Never mix two moods or two sprite scales on one card.

## Do / don't

| Do | Don't |
| --- | --- |
| keep every rect on the 33 px grid | sub-pixel positions |
| 7–12 colours incl. keyline | gradients/dithering inside the sprite |
| symmetric silhouette | photo-like asymmetry |
| one accent hue | rainbow palettes |
| test at 96 px | judging at 200 % only |
