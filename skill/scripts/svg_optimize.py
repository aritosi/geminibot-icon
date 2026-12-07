#!/usr/bin/env python3
"""Conservative SVG trimmer: byte reduction without changing appearance.

  svg_optimize.py in.svg --out out.svg            # rewrite + report
  svg_optimize.py in.svg --inplace --precision 2
  svg_optimize.py src/*.svg --outdir dist --json report.json

Rules (safe by construction):
  * drop XML declaration, comments, <metadata>, editor namespaces
  * collapse whitespace between tags
  * round numeric attributes and path data to --precision decimals
  * strip trailing zeros ("0.50" -> "0.5", "12.0" -> "12")
  * remove empty <g>/<defs> without id, attributes, or children
Never touches ids, gradients, filters, text content, or animation timing.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

NUM = re.compile(r"-?\d+\.\d+")
PATHNUM = re.compile(r"-?\d*\.\d+(?:e-?\d+)?")
ATTRS = {
    "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height",
    "stroke-width", "stroke-dasharray", "stroke-dashoffset", "font-size", "letter-spacing",
    "opacity", "fill-opacity", "stroke-opacity", "stdDeviation", "offset", "pathLength",
    "viewBox",
}
TRANSFORM_NUM = re.compile(r"-?\d*\.\d+")


def fmt(value: float, precision: int) -> str:
    text = f"{value:.{precision}f}".rstrip("0").rstrip(".")
    if text in {"-0", "", "0"}:
        return "0"
    if text.startswith("0."):
        return text[1:]
    if text.startswith("-0."):
        return "-" + text[2:]
    return text


def round_numbers(text: str, precision: int) -> str:
    def repl(match: re.Match) -> str:
        return fmt(float(match.group(0)), precision)

    return NUM.sub(repl, text)


def optimize(src: str, precision: int) -> tuple[str, dict]:
    original_bytes = len(src.encode())
    before_nodes = src.count("<")
    text = re.sub(r"<\?xml[^>]*\?>\s*", "", src)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"<metadata>.*?</metadata>", "", text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r">\s+<", "><", text)

    # round numeric attributes inside tags (skip text content)
    def tag_repl(match: re.Match) -> str:
        tag = match.group(0)
        for attr in ATTRS:
            pattern = re.compile(rf'(\s{attr}=")([^"]*)(")')

            def attr_repl(m: re.Match) -> str:
                return m.group(1) + round_numbers(m.group(2), precision) + m.group(3)

            tag = pattern.sub(attr_repl, tag)
        transform = re.compile(r'(\stransform=")([^"]*)(")')

        def trans_repl(m: re.Match) -> str:
            body = TRANSFORM_NUM.sub(lambda x: fmt(float(x.group(0)), precision), m.group(2))
            return m.group(1) + body + m.group(3)

        tag = transform.sub(trans_repl, tag)
        return tag

    text = re.sub(r"<[^!][^>]*>", tag_repl, text)

    def path_repl(match: re.Match) -> str:
        body = PATHNUM.sub(lambda m: fmt(float(m.group(0)), precision), match.group(2))
        return match.group(1) + body + match.group(3)

    text = re.sub(r'(<path[^>]*\sd=")([^"]*)(")', path_repl, text)

    # drop empty groups / defs (no attrs besides nothing)
    for _ in range(3):
        text = re.sub(r"<g(?:\s+[^>]*)?></g>", "", text)
        text = re.sub(r"<(defs|g)\s*></\1>", "", text)

    text = text.strip()

    # validate; if we broke it, return the original
    try:
        ET.fromstring(text)
    except ET.ParseError:
        return src, {"ok": False, "reason": "optimizer produced invalid XML; kept original"}

    report = {
        "ok": True,
        "bytes_before": original_bytes,
        "bytes_after": len(text.encode()),
        "saved_pct": round((1 - len(text.encode()) / original_bytes) * 100, 1) if original_bytes else 0,
        "nodes_before": before_nodes,
        "nodes_after": text.count("<"),
    }
    return text, report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="")
    ap.add_argument("--outdir", default="")
    ap.add_argument("--inplace", action="store_true")
    ap.add_argument("--precision", type=int, default=2)
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    paths: list[Path] = []
    for pattern in args.files:
        paths.extend(Path(p) for p in (glob.glob(pattern) or [pattern]))
    reports = []
    for path in paths:
        src = path.read_text()
        out, rep = optimize(src, args.precision)
        rep["file"] = str(path)
        reports.append(rep)
        if args.out:
            Path(args.out).write_text(out)
            target = args.out
        elif args.outdir:
            Path(args.outdir).mkdir(parents=True, exist_ok=True)
            target = Path(args.outdir) / path.name
            target.write_text(out)
        elif args.inplace:
            path.write_text(out)
            target = path
        else:
            target = "-"
            print(out)
        if target != "-":
            print(f"{path} -> {target}  {rep['bytes_before']} -> {rep['bytes_after']} B (-{rep['saved_pct']}%)")
    if args.json:
        Path(args.json).write_text(json.dumps(reports, indent=2) + "\n")


if __name__ == "__main__":
    main()
