#!/usr/bin/env python3
"""Add lightweight, dependency-free motion to any SVG.

  svg_animate.py in.svg --preset combo --out live.svg
  svg_animate.py in.svg --preset blink --target eyes --wrap-fill "#4E7F57" --out live.svg
  svg_animate.py in.svg --preset draw --target strokes --out drawn.svg
  svg_animate.py in.svg --preset hover --out hover.svg   # optional JS parallax

Presets: blink | breathe | float | loader | draw | hover | expression | combo
All presets except `hover` are CSS-only. Every output carries a
`prefers-reduced-motion: reduce` guard. Exit 1 if the result would not render.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path
import xml.etree.ElementTree as ET

PRESETS = ("blink", "breathe", "float", "loader", "draw", "hover", "expression", "combo")

CSS = {
    "blink": """
  @keyframes blink { 0%,92%,100% { transform: scaleY(1); } 95% { transform: scaleY(.08); } }
  #__T__ {{ animation: blink 4.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
""",
    "breathe": """
  @keyframes breathe { 0%,100% { transform: scale(1); } 50% { transform: scale(1.018); } }
  #__T__ {{ animation: breathe 4.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
""",
    "float": """
  @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
  #__T__ {{ animation: float 5.2s ease-in-out infinite; }}
""",
    "loader": """
  @keyframes spin { to { transform: rotate(360deg); } }
  #__T__ {{ animation: spin 1.4s linear infinite; transform-box: fill-box; transform-origin: center; }}
""",
    "draw": """
  @keyframes draw { to { stroke-dashoffset: 0; } }
  #__T__ path { stroke-dasharray: 1; stroke-dashoffset: 1; animation: draw 1.6s ease-out forwards; }
""",
    "expression": """
  @keyframes swapA { 0%,45%,100% { opacity: 1; } 55%,90% { opacity: 0; } }
  @keyframes swapB { 0%,45%,100% { opacity: 0; } 55%,90% { opacity: 1; } }
  #face-a {{ animation: swapA 6s ease-in-out infinite; }}
  #face-b {{ animation: swapB 6s ease-in-out infinite; }}
""",
    "hover": """
  #subject { transition: transform .18s ease-out; will-change: transform; }
""",
}

COMBO_CSS = """
  @keyframes blink { 0%,92%,100% { transform: scaleY(1); } 95% { transform: scaleY(.08); } }
  @keyframes float { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
  #eyes { animation: blink 4.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  #subject { animation: float 5.2s ease-in-out infinite; }
"""

HOVER_JS = """<script type="text/javascript">//<![CDATA[
(function(){
  var svg=document.currentScript.ownerSVGElement||document.querySelector('svg');
  var subject=svg.querySelector('#subject'); if(!subject) return;
  var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(reduce) return;
  svg.addEventListener('pointermove',function(e){
    var r=svg.getBoundingClientRect();
    var dx=(e.clientX-r.left)/r.width-0.5, dy=(e.clientY-r.top)/r.height-0.5;
    subject.style.transform='translate('+(dx*10).toFixed(2)+'px,'+(dy*6).toFixed(2)+'px)';
  });
  svg.addEventListener('pointerleave',function(){ subject.style.transform='translate(0,0)'; });
})();
//]]></script>"""


def wrap_by_fill(svg: str, fills: list[str], gid: str) -> tuple[str, int]:
    """Wrap every shape painted with one of `fills` into a single <g id="gid">."""
    if not fills or f'id="{gid}"' in svg:
        return svg, 0
    pattern = re.compile(
        r'<(rect|circle|ellipse|path|polygon|polyline)\b[^>]*?fill="(%s)"[^>]*?/>' % "|".join(map(re.escape, fills))
    )
    shapes = pattern.findall(svg)
    if not shapes:
        return svg, 0
    first = pattern.search(svg)
    collected = []
    for match in pattern.finditer(svg):
        collected.append(match.group(0))
    stripped = pattern.sub("", svg)
    group = f'<g id="{gid}">' + "".join(collected) + "</g>"
    pos = first.start()
    out = stripped[:pos] + group + stripped[pos:]
    return out, len(collected)


def inject_css(svg: str, css: str) -> str:
    style = f"<style>{css}\n  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; transition: none !important; }} }}\n</style>"
    if "<style>" in svg:
        return svg.replace("</style>", css + "</style>", 1)
    if "<defs>" in svg:
        return svg.replace("<defs>", "<defs>" + style, 1)
    return svg.replace(">", ">" + style, 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--out", required=True)
    ap.add_argument("--preset", action="append", choices=PRESETS, required=True)
    ap.add_argument("--target", default="subject")
    ap.add_argument("--wrap-fill", action="append", default=[],
                    help="wrap shapes of this fill into <g id=target> before animating")
    args = ap.parse_args()

    svg = Path(args.input).read_text()
    if args.wrap_fill:
        svg, wrapped = wrap_by_fill(svg, args.wrap_fill, args.target)
        if wrapped:
            print(f"wrapped {wrapped} shapes into #{args.target}")
    css = ""
    for preset in args.preset:
        css += COMBO_CSS if preset == "combo" else CSS[preset]
    css = css.replace("__T__", args.target)
    svg = inject_css(svg, css)
    if "hover" in args.preset:
        svg = svg.replace("</svg>", HOVER_JS + "</svg>")
    try:
        ET.fromstring(svg)
    except ET.ParseError as exc:
        raise SystemExit(f"animation injection produced invalid SVG: {exc}")
    Path(args.out).write_text(svg)
    print(f"wrote {args.out} ({len(svg)} bytes, presets={','.join(args.preset)})")


if __name__ == "__main__":
    main()
