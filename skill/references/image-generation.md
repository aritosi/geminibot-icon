# Image generation

Vector work is always available. Raster generation depends on the environment — check first,
never assume.

## 1. Detect

```bash
python3 scripts/image_gen.py detect
```

Reports:

- API keys present in env (`OPENAI_API_KEY`, `GEMINI_API_KEY`/`GOOGLE_API_KEY`,
  `REPLICATE_API_TOKEN`, `STABILITY_API_KEY`, `HF_TOKEN`)
- local runtimes/binaries on `PATH` (`comfy`, `ollama`, …)
- cached local model directories
- `fallback`: what to do when nothing is available

This environment (2026-12): no key, no local image runtime → **prompt-only mode**.

## 2. Prompt-only mode (default)

```bash
python3 scripts/style_analyze.py ref.png --json brief.json
python3 scripts/image_gen.py prompt --subject "blonde character resting on arms" \
  --style flat --analysis brief.json --out prompt.json
```

Deliver `prompt.json` plus vector art. Do not claim an image was generated. Offer the prompt to
the user for their own model, and continue with the SVG pipeline.

Prompt schema: `prompt`, `negative_prompt`, `size`, `style_preset`, `palette_source`, `params`.

## 3. With a backend (opt-in)

```bash
OPENAI_API_KEY=… python3 scripts/image_gen.py generate --prompt prompt.json \
  --out art.png --provider openai --allow-network
```

Guards: `--allow-network` required, key required, non-zero exit on HTTP error with the body.
Only the OpenAI Images API path is implemented; other providers are prompt-only until wired.
The call path is **not exercised** in this environment — report it as untested when used.

## 4. Workflows

| # | Flow | Steps |
| --- | --- | --- |
| 1 | ref image → SVG | `style_analyze` → draw/trace → lint → QA |
| 2 | text → SVG | brief → draw (preset) → lint → QA |
| 3 | text → image | `prompt` → backend → save → review |
| 4 | ref image → stylised image | `style_analyze` → `prompt --analysis` → backend |
| 5 | AI image → vector | `vectorize.py --mode trace` → clean → QA |
| 6 | SVG → PNG/WebP | `svg_export.py` |
| 7 | existing SVG → rework | lint → edit/optimise → animate |
| 8 | many refs → new identity | per-ref briefs → synthesis (understanding.md §3) → draw |

## 5. Using generated rasters in vector work

- Never embed the raster in the SVG.
- Trace at 12–16 colours, then redraw the face/logo by hand.
- Keep the generated image as `source.png` next to the SVG for provenance.

## Safety

- No API call without explicit consent (`--allow-network`).
- No secrets in prompts or files.
- Generated imagery must be reviewed before shipping; report the model and prompt used.
