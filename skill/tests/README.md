# Tests

```bash
cd skills/geminibot-pixel-avatar
python3 -m unittest discover -s tests -v
```

29 tests, no network, ~2 s. Optional dependencies degrade to `skipTest`:
`vtracer` (trace mode) and a rasterizer (`resvg` / `rsvg-convert` / macOS `qlmanage`).

## Coverage

| File | What it protects |
| --- | --- |
| `test_lint.py` | clean SVG passes; base64 raster, external href, duplicate ids rejected; script warned |
| `test_optimize.py` | byte reduction, path/number rounding, text content preserved, ids kept |
| `test_vectorize.py` | pixel mode emits rects; trace mode layers paths; transparency dropped |
| `test_animate.py` | blink/combo/draw/hover injection, reduced-motion guard, wrap-fill grouping |
| `test_export.py` | PNG + WebP at exact size, sheet output, no silent oversizing |
| `test_pixel.py` | pixel card regression, deterministic output, sheet balance, all examples parse |
| `test_pipeline.py` | style analysis palette, variants count, QA pass/fail on good vs blank art |
| `test_imagegen.py` | capability shape, prompt construction, network consent gate |

## Last run (2026-12-07)

```
Ran 29 tests in 1.828s
OK
```

Examples QA (`qa_check.py --strict`):

| Example | Bytes | Nodes | Coverage | Result |
| --- | --- | --- | --- | --- |
| femi.svg (pixel card) | 7 164 | 108 | 0.281 | PASS |
| flat-portrait.svg | 6 614 | 74 | 0.333 | PASS |
| line-portrait.svg | 2 379 | 23 | 0.021 | PASS |
| geometric-avatar.svg | 3 164 | 40 | 0.269 | PASS |
| bot-mascot.svg | 3 754 | 53 | 0.245 | PASS |
| mark-sora.svg | 1 680 | 20 | 0.054 | PASS |
| vectorized-portrait.svg | 43 457 | 134 | 0.311 | PASS |
| flat-portrait-live.svg | 7 097 | 75 | 0.333 | PASS |

All examples pass `svg_lint.py --strict` (0 errors).
Likeness check: `femi.svg` vs source frame → silhouette IoU 0.379, palette Δ 6.2 (pass ≥ 0.35).
Animation: `flat-portrait-live.svg` verified in headless Chromium —
`#eyes → blink`, `#subject → float`, `transform-box: fill-box`.

## Known test limits

- Raster comparison is mask/palette based, not perceptual SSIM.
- Animation tests assert computed styles and CSS presence, not frame-accurate motion.
- No test covers the live OpenAI call path (no key in this environment).
