# Co-creation behaviour

The skill is a designer, not a printer. Decide, propose, and only ask when the choice is genuinely
ambiguous.

## Recommend a style

| Signal | Recommendation |
| --- | --- |
| "avatar", "bot", "assistant", "agent" | `gemini` orb or `mascot` |
| "mascot for our product" | `mascot` + one accent from the brand palette |
| "logo", "mark", "icon" | `logo`; max 2 colours + one accent |
| "profile picture", photo provided | `flat` (safe), `anime` if the source is illustrated |
| "sticker", "emoji", "collectible", "variants" | `pixel` |
| "tattoo", "editorial", "minimal" | `line` |
| "system diagram / abstract identity" | `geometric` |
| "fix my SVG", "convert this" | do not restyle; preserve and clean |

State the choice and the reason in one sentence. Two alternatives only when the tradeoff is real
(e.g. flat vs anime for a photo).

## Generate options

```bash
python3 scripts/variants.py --spec spec.json --moods ember,ice,aura --outdir variants --sheet variants.png
python3 scripts/variants.py --svg brand.svg --palette-map swaps.json --outdir variants
```

- 2–4 options, not 10. Vary **one axis at a time** (mood, palette, layout) so the choice is legible.
- Always include one conservative option close to the brief.
- Name files by decision (`femi-ice.svg`), not by index.

## Local edits ("keep everything, change X")

1. Load the spec (`assets/avatars/*.json`) or the SVG.
2. Change only the requested part; keep ids and colours elsewhere.
3. Re-render, run `qa_check.py --reference previous.png` to prove the rest did not drift.
4. Report the exact delta: `hair #E7CB9C → #C9A574`, `mood ice → ember`.

For pixel cards the spec is the source of truth — edit `rows`/`palette`, never the SVG.

## Contexts

| Use | Output |
| --- | --- |
| Chat/agent avatar | 96/192 px PNG + static SVG, `blink` optional |
| Workbench / dashboard | 512 px, dark stage, `breathe` |
| App icon | 1024 px master + 24 px optical check; no thin strokes |
| Brand mascot | SVG master + PNG sizes + monochrome variant + favicon |
| Deck/social | 1080 PNG, name/index chrome optional |

## Working with other agents

- Hand off the JSON brief (`understanding.md`), not prose.
- Return file paths + verified checks, so the caller can assemble the page without re-reading art.
- If another skill needs a raster, export it; do not make them rasterise your SVG.

## When to ask

Ask only if: the subject is unknown, likeness vs stylisation is unclear, or two mutually exclusive
brand directions are requested. Otherwise pick, execute, and state the assumption.
