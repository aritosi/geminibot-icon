# Pixel image prompts

Vector drawing is always available. Raster generation depends on the environment.

## Detect

```bash
python3 scripts/image_gen.py detect
```

This environment (2026-12): no API key and no local runtime → prompt-only mode.

## Prompt

```bash
python3 scripts/style_analyze.py ref.png --json brief.json
python3 scripts/image_gen.py prompt --subject "pink cat-bot mascot, front view" \
  --analysis brief.json --out prompt.json
```

Output: `prompt`, `negative_prompt`, `size`, `style_preset: pixel`, palette hints.
Deliver the prompt; do not claim an image was produced.

## With a backend

```bash
OPENAI_API_KEY=… python3 scripts/image_gen.py generate --prompt prompt.json \
  --out art.png --provider openai --allow-network
```

Requires `--allow-network`, a key, and returns HTTP errors verbatim. The call path is not
exercised in this environment.

## Turning a generated image into a vector

1. Keep the raster as `source.png` beside the SVG (provenance).
2. `vectorize.py --grid 16 --colors 10` → matrix clean-up.
3. Render the final card with `pixel_avatar_svg.py`.
4. Never embed the raster in the SVG.
