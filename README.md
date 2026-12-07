<p align="center">
  <img src="assets/brand/mark.svg" width="96" alt="GeminiBot Icon">
</p>

<h1 align="center">GeminiBot Icon</h1>

<p align="center"><b>Pixel avatars, drawn as editable SVG.</b><br>
One style. A measured grid, a neon aura, a chunky mascot, an oversized name.</p>

<p align="center">
  <b>English</b> · <a href="README.zh-CN.md">中文</a> · <a href="README.ja.md">日本語</a>
</p>

<p align="center">
  <img src="assets/badges/pixel-only.svg" height="22" alt="pixel only">
  <img src="assets/badges/svg-native.svg" height="22" alt="SVG native">
  <img src="assets/badges/tests.svg" height="22" alt="29 tests passing">
  <img src="assets/badges/langs.svg" height="22" alt="EN 中文 日本語">
</p>

<p align="center">
  <img src="assets/samples/gallery.png" width="880" alt="Six pixel avatar cards">
</p>

## What it is

GeminiBot Icon is an agent skill for making pixel avatars that stay sharp at every size.
It reads a reference, folds it onto a 16-cell sprite grid, and renders the GeminiBot card:
dark stage, neon aura disc, nearest-neighbour pixels, readable name.

```text
reference ──► palette + grid ──► sprite matrix ──► card SVG ──► PNG / WebP
```

Every part is vector geometry — no embedded rasters, no remote fonts. Sprites live as JSON
matrices, so a variant is a one-line edit and a re-render.

## What you can do

<table>
<tr>
<td width="33%" valign="top">
  <img src="assets/icons/image.svg" width="26" alt=""><br>
  <b>Read a reference</b><br>
  <sub>Palette, silhouette, grid and a pixel-readiness call from one image.</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/grid.svg" width="26" alt=""><br>
  <b>Snap to a 16-cell grid</b><br>
  <sub>33 px cells at 1080. One keyline, three tones, no anti-aliasing.</sub>
</td>
<td width="33%" valign="top">
  <img src="assets/icons/motion.svg" width="26" alt=""><br>
  <b>Animate the eyes</b><br>
  <sub>Blink, breathe, float or draw — CSS, with reduced-motion guard.</sub>
</td>
</tr>
<tr>
<td valign="top">
  <img src="assets/icons/palette.svg" width="26" alt=""><br>
  <b>Swap moods</b><br>
  <sub>Ember, ice, aura, aurora: the aura changes, the sprite stays.</sub>
</td>
<td valign="top">
  <img src="assets/icons/check.svg" width="26" alt=""><br>
  <b>Verify every card</b><br>
  <sub>Lint, path budget, render and silhouette checks before shipping.</sub>
</td>
<td valign="top">
  <img src="assets/icons/download.svg" width="26" alt=""><br>
  <b>Export anywhere</b><br>
  <sub>SVG master plus PNG and WebP at 96, 256, 512, 1024.</sub>
</td>
</tr>
</table>

## The style

<table>
<tr>
<td align="center"><img src="assets/samples/femi.png" width="190" alt="Femi"><br><sub><b>Femi</b> · ice · 045/200</sub></td>
<td align="center"><img src="assets/samples/sapa.png" width="190" alt="Sapa"><br><sub><b>Sapa</b> · aurora · 193/200</sub></td>
<td align="center"><img src="assets/samples/wita.png" width="190" alt="Wita"><br><sub><b>Wita</b> · ember · 023/200</sub></td>
</tr>
<tr>
<td align="center"><img src="assets/samples/zunk.png" width="190" alt="Zunk"><br><sub><b>Zunk</b> · ember · 101/200</sub></td>
<td align="center"><img src="assets/samples/mika.png" width="190" alt="Mika"><br><sub><b>Mika</b> · aura · 007/200</sub></td>
<td align="center"><img src="assets/samples/live.png" width="190" alt="Femi live"><br><sub><b>Femi · live</b> · blink</sub></td>
</tr>
</table>

| Token | Value |
| --- | --- |
| Cell | 33 px at 1080 · 3.05 % of width |
| Palette | 7–12 colours incl. keyline `#09090F` |
| Sprite | 16 cells wide, 8–12 tall, symmetric |
| Aura | centre 540,546 · rx 292 · ry 232 |
| Name | Inter 800 · 119 px · baseline 947 |

## Get started

```bash
# 1 · install
pip install numpy pillow

# 2 · read a reference
python3 skill/scripts/style_analyze.py ref.png --json brief.json

# 3 · sprite → card
python3 skill/scripts/pixel_avatar_svg.py \
  --spec skill/assets/avatars/femi.json --out card.svg

# 4 · verify
python3 skill/scripts/svg_lint.py card.svg --strict
python3 skill/scripts/qa_check.py card.svg --strict

# 5 · animate + export
python3 skill/scripts/svg_animate.py card.svg --preset blink \
  --target eyes --wrap-fill "#9febfa" --out live.svg
python3 skill/scripts/svg_export.py live.svg --outdir dist \
  --sizes 96,512 --formats png,webp
```

Install the skill by copying `skill/` into your agent's skills directory and invoking
`geminibot-pixel-avatar`.

## Workflow

<table>
<tr>
<td align="center"><img src="assets/icons/image.svg" width="24" alt=""><br><b>Analyse</b><br><sub>palette · grid · silhouette</sub></td>
<td align="center"><img src="assets/icons/grid.svg" width="24" alt=""><br><b>Draw</b><br><sub>matrix → layered SVG</sub></td>
<td align="center"><img src="assets/icons/check.svg" width="24" alt=""><br><b>Verify</b><br><sub>lint · render · likeness</sub></td>
<td align="center"><img src="assets/icons/download.svg" width="24" alt=""><br><b>Ship</b><br><sub>animate · export · embed</sub></td>
</tr>
</table>

## Outputs

| Format | Use | Notes |
| --- | --- | --- |
| `SVG` | master | editable, any size, named layers |
| `PNG` | avatars, icons | alpha, exact sizes |
| `WebP` | web | about 10× smaller |
| `CSS` | motion | blink / breathe / float, reduced-motion aware |

## Repository

```text
geminibot-icon/
├── README.md · README.zh-CN.md · README.ja.md
├── assets/
│   ├── brand/mark.svg
│   ├── badges/*.svg
│   ├── icons/*.svg
│   └── samples/*.png
└── skill/
    ├── SKILL.md
    ├── references/   style spec · understanding · drawing · motion · qa
    ├── scripts/      12 CLI tools
    ├── assets/       palette, presets, avatar matrices, examples
    └── tests/        29 tests
```

## Docs

- [Skill entry](skill/SKILL.md) — routing, rules, fast path
- [Style spec](skill/references/style-spec.md) — measured card system
- [Reference → sprite](skill/references/understanding.md)
- [Vector construction](skill/references/vector-drawing.md)
- [Motion](skill/references/motion.md)
- [QA](skill/references/qa.md) · [Export](skill/references/export.md)

```bash
cd skill && python3 -m unittest discover -s tests -v   # 29 tests
```

<p align="center"><sub>GeminiBot Icon · pixel avatars as real vectors</sub></p>
