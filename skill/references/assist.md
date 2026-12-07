# Co-creation

Pixel only. Pick, execute, state the assumption.

## Offer directions

```bash
python3 scripts/variants.py --spec assets/avatars/femi.json --moods ice,ember,aura --outdir variants --sheet variants.png
```

- 2–4 options, one axis at a time (mood or palette).
- One conservative option close to the brief.
- File names describe the decision: `femi-ember.svg`.

## Local edits

1. Edit the sprite JSON (`rows`, `palette`, `mood`) — never the rendered SVG.
2. Re-render.
3. Verify the rest did not drift: `qa_check.py --reference previous.png`.
4. Report the delta: `eye #9FE8FA → #F8D37E`, `mood ice → ember`.

## Contexts

| Use | Output |
| --- | --- |
| Chat avatar | 96/192 px PNG + SVG; `blink` optional |
| Workbench | 512 px PNG, dark stage, static |
| App icon | 1024 px master + 24 px optical check |
| Pixel set | 16-cell masters + contact sheet |
| Other agents | sprite JSON + verified file paths |

## When to ask

Only when the subject or the required likeness is unknown. Otherwise choose and proceed.
