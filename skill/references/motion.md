# Motion

CSS-first. One `<style>` block, one `@keyframes` per behaviour, a hard
`prefers-reduced-motion` guard. JavaScript only for pointer-follow, behind `--preset hover`.

```bash
python3 scripts/svg_animate.py in.svg --preset combo --out live.svg
python3 scripts/svg_animate.py in.svg --preset blink --target eyes --wrap-fill "#4E7F57" --out live.svg
python3 scripts/svg_animate.py in.svg --preset draw --target strokes --out drawn.svg
```

| Preset | Effect | Targets | Notes |
| --- | --- | --- | --- |
| `blink` | scaleY squash | `#eyes` | `transform-box: fill-box`, 4.2 s |
| `breathe` | scale 1 → 1.018 | `#subject` | 4.6 s, subtle |
| `float` | translateY 0 → −6 px | `#subject` | 5.2 s |
| `loader` | rotate 360° | `#subject`/`#loader` | 1.4 s linear |
| `draw` | stroke-dashoffset 1 → 0 | `#strokes` | path must be stroke-only |
| `hover` | pointer parallax (JS) | `#subject` | reduced-motion guarded |
| `expression` | opacity swap A/B | `#face-a`, `#face-b` | 6 s |
| `combo` | blink + float | `#eyes`, `#subject` | needs both ids |

## Rules

- Displacement ≤ 6 px, scale ≤ 1.8 %, cycle 4–6 s; anything faster reads as a loading spinner.
- Animate transforms and opacity only — never `d`, `fill`, or filter radii per frame.
- Keep the sprite/path geometry static so `crispEdges` and small-size rendering stay sharp.
- Name the animated groups; `--wrap-fill "#hex"` can create `#eyes` from eye-coloured shapes.
- Every output must include the reduced-motion guard (the script injects it).
- For chat avatars: `blink` only. For hero art: `combo`. For loading states: `loader`.

## Verifying motion

A static raster cannot prove animation. Check, in order:

1. `svg_lint.py live.svg` → CSS animation detected, no errors.
2. Browser computed style (headless Chromium):

```js
const t = await browser.open({url:'file:///…/live.svg'});
await t.evaluate(`getComputedStyle(document.querySelector('#eyes')).animationName`) // "blink"
```

3. Optional: record or screenshot at two timestamps to compare transforms.

Report animation as *verified* only when step 2 ran; otherwise say "declared, not visually verified".

## Platform notes

| Context | Recommendation |
| --- | --- |
| Agent workbench / chat avatar | `blink`, 96 px asset, no JS |
| Marketing hero | `combo` + gradient bloom, 1080 px |
| Mobile app | export PNG spritesheet or Lottie; SVG animation cost is fine for static loads |
| Logo | `draw` on first paint only, then stop (`forwards`, finite iterations) |
