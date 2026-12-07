# Understanding references

Goal: turn pixels into decisions before drawing. Never open a drawing tool first.

## 1. Run the analyser

```bash
python3 scripts/style_analyze.py ref.png --colors 8 --json brief.json --preview palette.png
python3 scripts/style_analyze.py existing.svg --json brief.json
```

`brief.json` contains:

| Field | Use |
| --- | --- |
| `palette[]` (`hex`, `share`, `h/s/v`) | choose body, hair, accent, background roles |
| `background` | stage colour for the card or illustration |
| `stats.edge_density` | high → detailed/photo, low → flat/vector-friendly |
| `stats.symmetry_mask` | > 0.85 → front-facing mascot suits the style |
| `grid.pitch_px` | non-null → the image is pixel art; reuse its cell size |
| `assessment.style` | first recommendation (pixel / flat / line / photo) |
| `tokens` | ready-to-use `primary`/`secondary`/`accent` |

## 2. Read the image like a designer

Write down, in this order — it is the order that decides the drawing:

1. **Silhouette** — what shape reads at 32 px? (round head + body, tall antenna, wide base…)
2. **Framing** — bust, three-quarter, full body, icon/mark. Crop tight; the silhouette must touch
   the visual centre, not the canvas edge.
3. **Proportion** — head-to-body ratio, ear/antenna height, shoulder width. Express as fractions
   of the canvas; these become coordinates.
4. **Palette** — pick 2–4 dominant colours + 1 accent from `palette[]`, then assign roles.
5. **Values** — where is the light? One key light, one highlight band, one shadow band.
6. **Features** — eyes (shape, spacing, highlight), mouth, blush, hairline, costume marks.
7. **Line language** — none (flat), thin uniform (line), tapered (anime), pixel grid.
8. **Texture/effects** — glow, bloom, grain, stripes, halftone.

## 3. Multi-reference synthesis

When given several images:

- Analyse each separately; keep a table of `palette`, `style`, `silhouette` notes.
- Choose **one** base for anatomy/proportion (usually the clearest front view).
- Take colour from the second, costume/accessory from the third, lighting from the fourth.
- Do not average palettes — pick roles per reference; averaging produces mud.
- Record the decision in the brief: `"base": "ref1", "palette_from": "ref2", ...`.

## 4. Map to a drawing plan

```
canvas 1080×1080
stage      ← background + halo/orb
subject    ← body → head → hair-back → face → hair-front → features
accents    ← spark, rim light, badge
```

Convert proportions to coordinates and keep them on a 6 px or 12 px grid; that is what makes
the result editable later.

## 5. Check before drawing

- Palette has enough contrast? (body vs background ≥ 25 ΔRGB)
- Silhouette distinguishable from the other avatars in the set?
- Any feature that must survive at 24 px? If yes, enlarge it now, not later.

## Output contract

A brief that another agent can execute without seeing the image:

```json
{
  "subject": "blonde character resting on folded arms",
  "style": "flat",
  "canvas": [1080, 1080],
  "palette": {"background": "#171C24", "hair": "#E7CB9C", "skin": "#F8E4D4",
               "accent": "#4E7F57", "costume": ["#5A7FA8", "#F0EBDC"]},
  "silhouette": "round head 0.38 W, bob hair to shoulders, trapezoid torso",
  "features": ["large green eyes", "small smile", "blush", "striped sweater"],
  "motion": ["blink", "float"],
  "risks": ["thin stripes vanish under 96 px"]
}
```
