# Export

```bash
python3 scripts/svg_export.py art.svg --outdir dist --sizes 256,512,1024 --formats png,webp \
  --sheet dist/sheet.png --json dist/export.json
```

Rasterizer order: `resvg` → `rsvg-convert` → macOS `qlmanage` (WebKit). Outputs are verified with
Pillow; if a rasterizer returns the wrong size, the script clamps and re-saves.

## Size table

| Target | Sizes | Format |
| --- | --- | --- |
| chat avatar | 96, 192 | PNG (alpha) |
| workbench / web | 256, 512 | WebP + PNG fallback |
| app icon | 1024 | PNG, no alpha for iOS |
| print/deck | 2048 | PNG |
| favicon | 16, 32, 48 | PNG/ICO (convert externally) |

SVG is the master. Never ship only the raster.

## Checks before delivery

- File size per format reported (`export.json`).
- Alpha preserved where needed (WebP/PNG).
- 24 px and 96 px legible.
- Animation removed for static exports (or documented).
- Filenames describe content and size (`sora-flat-512.webp`).

## Bundles

For a brand/agent asset pack deliver: `master.svg`, `mono.svg` (single colour), PNG sizes, WebP,
and a `README` with palette tokens + license/usage note.
