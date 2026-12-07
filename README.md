# GeminiBot Icon

A vector avatar studio, packaged as an agent skill. Turn a photo, a prompt, or a sketch into
layered SVG — pixel, flat, line, geometric, mascot, logo — then animate, verify, and export it.

**[Documentation](https://aritosi.github.io/geminibot-icon/)** ·
[中文](https://aritosi.github.io/geminibot-icon/zh/) ·
[日本語](https://aritosi.github.io/geminibot-icon/ja/)

## What it does

- **Understands references** — palette, silhouette, pixel grid, and a style call from one image.
- **Draws nine styles** — pixel, flat, line, anime, geometric, mascot, robot, logo, Gemini orb.
- **Vectorises bitmaps** — colour-layered paths with VTracer, or crisp rects for pixel art.
- **Adds motion** — blink, breathe, float, loader, path draw, pointer follow.
- **Reviews output** — lint, path/byte budgets, render and likeness checks.
- **Exports everywhere** — SVG master, PNG, WebP at any size, contact sheets.

## Quickstart

```bash
pip install numpy pillow vtracer

python3 skill/scripts/style_analyze.py ref.png --json brief.json
python3 skill/scripts/pixel_avatar_svg.py --spec skill/assets/avatars/femi.json --out card.svg
python3 skill/scripts/qa_check.py card.svg --strict
python3 skill/scripts/svg_export.py card.svg --outdir dist --sizes 256,512 --formats png,webp
```

Copy `skill/` into your agent's skills directory (`~/.agents/skills/` for omp/Claude Code) and
invoke it by name.

## Repository

```
docs/    trilingual product site (EN · 中文 · 日本語)
skill/   the skill: SKILL.md, references/, scripts/, assets/, tests/
```

- `skill/SKILL.md` — router and non-negotiables.
- `skill/references/` — per-module guides (understanding, styles, drawing, vectorization, motion,
  generation, QA, export).
- `skill/scripts/` — 12 CLIs; `skill/tests/` — 29 tests.

Run the site locally:

```bash
cd docs && python3 -m http.server 8080
```

Run the tests:

```bash
cd skill && python3 -m unittest discover -s tests -v
```

## Samples

Pixel cards, flat and monoline portraits, geometric avatars, a bot mascot, a logo mark, a traced
bitmap, and an animated card — all in [`docs/assets/img/`](docs/assets/img/) and
[`skill/assets/examples/`](skill/assets/examples/).

## License

Sample avatars and the GeminiBot visual system are original work made for this repository.
