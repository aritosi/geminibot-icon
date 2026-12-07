# Quality gate

Run after every generation. "Looks fine" is not a check.

```bash
python3 scripts/svg_lint.py out.svg --strict
python3 scripts/qa_check.py out.svg --strict --reference ref.png --max-bytes 250000
python3 scripts/svg_export.py out.svg --outdir preview --sizes 96,512 --formats png
```

## Structural / safety (automatic)

| Check | Threshold | Tool |
| --- | --- | --- |
| XML valid, `viewBox` present | required | `svg_lint` |
| no `data:image`, external `href`, remote CSS/fonts | required | `svg_lint` |
| no duplicate ids / dangling `url(#…)` | required | `svg_lint` |
| `<script>` only with consent | allowlist | `svg_lint` |
| paths / nodes / bytes | ≤ 3000 / 20 000 / 250 kB | `svg_lint`, `qa_check` |
| animation guard | `prefers-reduced-motion` present | `qa_check` |

## Visual / semantic (automatic + eye)

| Check | How | Pass |
| --- | --- | --- |
| renders, not blank | `qa_check` render std / coverage | std > 4, coverage > 2 % |
| silhouette matches reference | IoU of foreground masks | ≥ 0.35 (portrait), ≥ 0.5 (trace) |
| palette drift | nearest-colour delta | report; > 90 warns |
| proportion | compare head/body bbox ratios to brief | ±10 % |
| legibility | render at 24/96 px | face still readable |
| animation | computed style in Chromium | animation name present |

## Self-review loop

1. Render 512 px and 96 px; view both.
2. If the 96 px version fails (eyes merge, stripes vanish, silhouette ambiguous) → enlarge or
   remove the offending feature; re-render.
3. If likeness fails with a reference → adjust silhouette first (scale/crop), palette second.
4. Only then export.

## Reporting

State three lines:
- `pass` — checks that ran (list tools).
- `visual` — what you inspected yourself.
- `limits` — what could not be verified (e.g. animation timing, browser-specific rendering).
