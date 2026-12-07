#!/usr/bin/env python3
"""Render GeminiBot-style avatar cards to SVG from sprite JSON specs.

Spec (see assets/avatars/*.json):
  {
    "name": "Femi",
    "index": 45, "total": 200,        # optional
    "mood": "ice",                    # ember | ice | aura | aurora
    "grid": {"cols": 16, "rows": 12},
    "palette": {"A": "#0a0a10", ...},
    "rows": ["ABCD...", ...],
    "credit": {"handle": "@testingcatalog"}   # optional inset chip
  }

Usage:
  pixel_avatar_svg.py --spec assets/avatars/femi.json --out femi.svg
  pixel_avatar_svg.py --spec a.json --spec b.json --sheet sheet.svg
"""
from __future__ import annotations

import argparse
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

TOKENS_PATH = Path(__file__).resolve().parent.parent / "assets" / "palette.json"


def esc(text: str) -> str:
    return (
        str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def runs(row: str) -> list[tuple[str, int, int]]:
    out: list[tuple[str, int, int]] = []
    for i, ch in enumerate(row):
        if out and out[-1][0] == ch:
            out[-1] = (ch, out[-1][1], out[-1][2] + 1)
        else:
            out.append((ch, i, 1))
    return out


def sprite_group(spec: dict, tokens: dict, x0: float, bottom: float, cell: float) -> tuple[str, float, float]:
    rows = spec["rows"]
    cols = spec["grid"]["cols"]
    nrows = len(rows)
    palette = spec["palette"]
    left = x0 - cols * cell / 2
    top = bottom - nrows * cell
    parts = [f'<g shape-rendering="crispEdges" transform="translate({left:g},{top:g})">']
    for j, row in enumerate(rows):
        if len(row) != cols:
            raise ValueError(f"{spec.get('name')}: row {j} has {len(row)} cells, expected {cols}")
        for letter, i, length in runs(row):
            if letter == ".":
                continue
            color = palette.get(letter)
            if color is None:
                raise ValueError(f"{spec.get('name')}: letter {letter} missing from palette")
            parts.append(
                f'<rect x="{i * cell:g}" y="{j * cell:g}" width="{length * cell:g}" '
                f'height="{cell:g}" fill="{color}"/>'
            )
    parts.append("</g>")
    return "".join(parts), left, top


def defs(tokens: dict, used_moods: list[str], uid: str) -> str:
    layout = tokens["layout"]
    rx, ry = layout["aura_rx"], layout["aura_ry"]
    out = [
        "<defs>",
        f'<radialGradient id="bg{uid}" cx="50%" cy="42%" r="72%">'
        f'<stop offset="0" stop-color="{tokens["canvas"]["bg_center"]}"/>'
        f'<stop offset="0.55" stop-color="{tokens["canvas"]["bg"]}"/>'
        f'<stop offset="1" stop-color="{tokens["canvas"]["bg_edge"]}"/>'
        "</radialGradient>",
        f'<filter id="bloom{uid}" x="-80%" y="-80%" width="260%" height="260%" '
        'color-interpolation-filters="sRGB">'
        f'<feGaussianBlur stdDeviation="{round(rx * 0.15)}"/></filter>',
        f'<filter id="soft{uid}" x="-80%" y="-80%" width="260%" height="260%" '
        'color-interpolation-filters="sRGB">'
        '<feGaussianBlur stdDeviation="16"/></filter>',
        f'<linearGradient id="discShade{uid}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#04050A" stop-opacity="0.85"/>'
        '<stop offset="0.55" stop-color="#04050A" stop-opacity="0.25"/>'
        '<stop offset="0.72" stop-color="#04050A" stop-opacity="0"/>'
        "</linearGradient>",
        f'<radialGradient id="pool{uid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{tokens["moods"][used_moods[0]]["rim"]}" stop-opacity="0.55"/>'
        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>'
        "</radialGradient>",
    ]
    for mood in used_moods:
        m = tokens["moods"][mood]
        stops = m["stops"]
        n = len(stops)
        grad = "".join(
            f'<stop offset="{i / (n - 1):g}" stop-color="{c}"/>' for i, c in enumerate(stops)
        )
        out.append(
            f'<linearGradient id="aura-{mood}{uid}" x1="0" y1="0" x2="0" y2="1">{grad}</linearGradient>'
        )
        out.append(
            f'<linearGradient id="rim-{mood}{uid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{m["rim"]}" stop-opacity="0"/>'
            f'<stop offset="0.42" stop-color="{m["rim"]}" stop-opacity="0.06"/>'
            f'<stop offset="0.72" stop-color="{m["rim"]}" stop-opacity="0.55"/>'
            f'<stop offset="1" stop-color="{m["rim"]}"/>'
            "</linearGradient>"
        )
        out.append(
            f'<radialGradient id="pool-{mood}{uid}" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0" stop-color="{m["rim"]}" stop-opacity="0.50"/>'
            f'<stop offset="0.65" stop-color="{m["glow"]}" stop-opacity="0.22"/>'
            '<stop offset="1" stop-color="#000000" stop-opacity="0"/>'
            "</radialGradient>"
        )
    out.append("</defs>")
    return "".join(out)


def aura_group(mood: str, tokens: dict, uid: str) -> str:
    layout = tokens["layout"]
    cx, cy = layout["aura_center"]
    rx, ry = layout["aura_rx"], layout["aura_ry"]
    m = tokens["moods"][mood]
    return (
        f'<g transform="translate({cx},{cy})">'
        f'<ellipse rx="{rx * 1.30:.0f}" ry="{ry * 1.34:.0f}" fill="{m["glow"]}" '
        f'opacity="0.22" filter="url(#bloom{uid})"/>'
        f'<ellipse rx="{rx}" ry="{ry}" fill="url(#aura-{mood}{uid})"/>'
        f'<ellipse rx="{rx}" ry="{ry}" fill="url(#discShade{uid})"/>'
        f'<ellipse cx="0" cy="{ry * 0.44:.0f}" rx="{rx * 0.88:.0f}" ry="{ry * 0.46:.0f}" '
        f'fill="url(#pool-{mood}{uid})"/>'
        f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="url(#rim-{mood}{uid})" stroke-width="3"/>'
        f'<ellipse rx="{rx}" ry="{ry}" fill="none" stroke="{m["rim"]}" stroke-width="2.5" '
        f'opacity="0.45" filter="url(#soft{uid})"/>'
        "</g>"
    )


def text_width(text: str, size: float, tracking_em: float) -> float:
    return len(text) * size * 0.58 + max(0, len(text) - 1) * size * tracking_em


def card_body(spec: dict, tokens: dict, uid: str) -> str:
    L = tokens["layout"]
    T = tokens["type"]
    W, H = tokens["canvas"]["width"], tokens["canvas"]["height"]
    mood = spec.get("mood", "ember")
    if mood not in tokens["moods"]:
        raise ValueError(f"unknown mood {mood!r}")
    m = tokens["moods"][mood]

    bits = [f'<rect width="{W}" height="{H}" fill="url(#bg{uid})"/>']
    bits.append(aura_group(mood, tokens, uid))
    if spec.get("ground_shadow", True):
        bits.append(
            f'<ellipse cx="{L["aura_center"][0]}" cy="{L["sprite_bottom"] - 8}" rx="240" ry="26" '
            f'fill="#04050A" opacity="0.45" filter="url(#soft{uid})"/>'
        )

    sprite, _, _ = sprite_group(spec, tokens, L["aura_center"][0], L["sprite_bottom"], L["sprite_cell"])
    bits.append(sprite)

    # HUD: index
    if "index" in spec:
        total = spec.get("total", 200)
        label = f'{int(spec["index"]):03d} / {int(total):03d}'
        bits.append(
            f'<text x="{L["pad"]}" y="{L["hud_baseline"]}" fill="{T["index"]["color"]}" '
            f'font-family="{T["index"]["family"]}" font-size="{T["index"]["size"]}" '
            f'font-weight="{T["index"]["weight"]}" letter-spacing="{T["index"]["size"] * T["index"]["tracking_em"]:.2f}">'
            f"{esc(label)}</text>"
        )
    # HUD: mood chip
    if spec.get("show_mood", True):
        label = m["label"]
        size = T["label"]["size"]
        x_end = W - L["pad"]
        width = text_width(label, size, T["label"]["tracking_em"])
        dot_x = x_end - width - 26
        bits.append(
            f'<circle cx="{dot_x:.1f}" cy="{L["hud_baseline"] - 11}" r="{L["dot_radius"] * 3.4}" '
            f'fill="{m["dot"]}" opacity="0.09"/>'
            f'<circle cx="{dot_x:.1f}" cy="{L["hud_baseline"] - 11}" r="{L["dot_radius"] * 1.9}" '
            f'fill="{m["dot"]}" opacity="0.20"/>'
            f'<circle cx="{dot_x:.1f}" cy="{L["hud_baseline"] - 11}" r="{L["dot_radius"]}" fill="{m["dot"]}"/>'
            f'<text x="{x_end}" y="{L["hud_baseline"]}" text-anchor="end" fill="{T["label"]["color"]}" '
            f'font-family="{T["label"]["family"]}" font-size="{size}" font-weight="{T["label"]["weight"]}" '
            f'letter-spacing="{size * T["label"]["tracking_em"]:.2f}">{esc(label)}</text>'
        )

    # display name
    name = spec.get("name", "Untitled")
    bits.append(
        f'<text x="{W / 2}" y="{L["display_baseline"]}" text-anchor="middle" fill="{T["display"]["color"]}" '
        f'font-family="{T["display"]["family"]}" font-size="{T["display"]["size"]}" '
        f'font-weight="{T["display"]["weight"]}" '
        f'letter-spacing="{T["display"]["size"] * T["display"]["tracking_em"]:.1f}">{esc(name)}</text>'
    )
    cap = spec.get("caption")
    if cap is None and "index" in spec:
        cap = f'pixelbot:{int(spec["index"]):03d}'
    if cap:
        bits.append(
            f'<text x="{W / 2}" y="{L["caption_baseline"]}" text-anchor="middle" fill="{T["caption"]["color"]}" '
            f'font-family="{T["caption"]["family"]}" font-size="{T["caption"]["size"]}" '
            f'font-weight="{T["caption"]["weight"]}" '
            f'letter-spacing="{T["caption"]["size"] * T["caption"]["tracking_em"]:.1f}">{esc(cap)}</text>'
        )
    credit = spec.get("credit")
    if credit:
        size = 176
        x = W - L["pad"] - size
        y = H - L["pad"] - size
        handle = esc(credit.get("handle", ""))
        bits.append(
            f'<text x="{x + size}" y="{y - 16}" text-anchor="end" fill="{m["dot"]}" '
            f'font-family="{T["label"]["family"]}" font-size="24" font-weight="500">{handle}</text>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="#20252E" stroke="#2C323C"/>'
        )
        mini = dict(spec)
        mini["show_mood"] = False
        inner_x = x + 12
        parts, _, _ = sprite_group(mini, tokens, inner_x + (size - 24) / 2, y + size - 14, (size - 28) / max(spec["grid"]["cols"], len(spec["rows"])))
        bits.append(parts)
    return "".join(bits)


def render(spec: dict, tokens: dict) -> str:
    used = [spec.get("mood", "ember")]
    W, H = tokens["canvas"]["width"], tokens["canvas"]["height"]
    uid = "-" + hashlib.sha1(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:6]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'role="img" aria-label="{esc(spec.get("name", "avatar"))}">'
        f"<title>{esc(spec.get('name', 'avatar'))}</title>"
        + defs(tokens, used, uid)
        + card_body(spec, tokens, uid)
        + "</svg>"
    )


def render_sheet(specs: list[dict], tokens: dict) -> str:
    cols = 2 if len(specs) <= 4 else 3
    gap = 24
    scale = 0.46
    cell_w = tokens["canvas"]["width"] * scale
    cell_h = tokens["canvas"]["height"] * scale
    rows = (len(specs) + cols - 1) // cols
    W = int(cols * cell_w + (cols + 1) * gap)
    H = int(rows * cell_h + (rows + 1) * gap)
    body = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="#12151B"/>',
    ]
    for n, spec in enumerate(specs):
        r, c = divmod(n, cols)
        x = gap + c * (cell_w + gap)
        y = gap + r * (cell_h + gap)
        uid = "-s" + str(n)
        inner = (
            defs(tokens, [spec.get("mood", "ember")], uid)
            + f'<rect width="{tokens["canvas"]["width"]}" height="{tokens["canvas"]["height"]}" fill="url(#bg{uid})"/>'
            + card_body(spec, tokens, uid)
        )
        body.append(
            f'<g transform="translate({x:.1f},{y:.1f}) scale({scale})" style="clip-path:inset(0)">{inner}</g>'
        )
    body.append("</svg>")
    return "".join(body)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", action="append", required=True, help="sprite JSON (repeatable)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--tokens", default=str(TOKENS_PATH))
    args = ap.parse_args()

    tokens = json.loads(Path(args.tokens).read_text())
    specs = [json.loads(Path(p).read_text()) for p in args.spec]
    for spec in specs:
        if "mood" not in spec:
            spec["mood"] = "ember"
    svg = render_sheet(specs, tokens) if args.sheet else render(specs[0], tokens)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    ET.fromstring(svg)  # fail loudly on malformed output
    print(f"wrote {out} ({len(svg)} bytes, {len(specs)} card{'s' if len(specs) > 1 else ''})")


if __name__ == "__main__":
    main()
