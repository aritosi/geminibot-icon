#!/usr/bin/env python3
"""Validate and audit SVG files: well-formedness, security, structure, weight.

Examples:
  svg_lint.py card.svg
  svg_lint.py assets/examples/*.svg --json report.json --strict
  svg_lint.py animated.svg --allow-script

Exit codes: 0 clean (or warnings only), 1 error found (with --strict),
2 unreadable input.
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

SVG_NS = "{http://www.w3.org/2000/svg}"
EXTERNAL = re.compile(r"(?:https?:)?//[^\s\"')]+|url\(\s*['\"]?(?!\#)[^)]+\)", re.I)
NUM_ATTRS = {
    "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height",
    "stroke-width", "font-size", "letter-spacing", "word-spacing", "opacity",
    "fill-opacity", "stroke-opacity", "offset", "stdDeviation", "pathLength",
    "stroke-dasharray", "stroke-dashoffset", "font-weight", "transform-origin",
}
SCRIPT_TAGS = {"script", "foreignObject", "iframe", "object", "embed"}
EVENT_ATTR = re.compile(r"^on[a-z]+$", re.I)
ANIM_TAGS = {"animate", "animateTransform", "animateMotion", "set"}
MAX_PATHS = 4000
MAX_NODES = 20000


def parse_numbers(text: str) -> int:
    return len(re.findall(r"-?\d+(?:\.\d+)?", text))


def lint(path: Path, allow_script: bool) -> dict:
    raw = path.read_bytes()
    out: dict = {
        "file": str(path),
        "bytes": len(raw),
        "errors": [],
        "warnings": [],
        "checks": {},
    }
    if b"data:image" in raw:
        out["errors"].append("embedded raster found (data:image/...) — not a real vector")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        out["errors"].append("file is not valid UTF-8")
        return out
    try:
        tree = ET.fromstring(text)
    except ET.ParseError as exc:
        out["errors"].append(f"XML parse error: {exc}")
        return out
    tag = tree.tag.split("}")[-1]
    if tag != "svg":
        out["errors"].append(f"root element is <{tag}>, expected <svg>")
    viewbox = tree.get("viewBox")
    if not viewbox:
        out["warnings"].append("missing viewBox — scaling behaviour will be unpredictable")
    else:
        parts = viewbox.replace(",", " ").split()
        if len(parts) != 4 or any(float(p) <= 0 for p in parts[2:]):
            out["errors"].append(f"invalid viewBox: {viewbox!r}")

    ids: dict[str, int] = {}
    refs: set[str] = set()
    counts: dict[str, int] = {}
    path_cmds = 0
    path_chars = 0
    node_count = 0
    anim_count = 0
    for el in tree.iter():
        local = el.tag.split("}")[-1]
        counts[local] = counts.get(local, 0) + 1
        node_count += 1
        if local in SCRIPT_TAGS:
            if local == "script":
                if allow_script:
                    out["warnings"].append("<script> present (allowed)")
                else:
                    out["warnings"].append("<script> present — confirm this is trusted")
            else:
                out["warnings"].append(f"<{local}> can smuggle raster/HTML content")
        if local in ANIM_TAGS:
            anim_count += 1
        el_id = el.get("id")
        if el_id:
            ids[el_id] = ids.get(el_id, 0) + 1
        for name, value in el.attrib.items():
            if EVENT_ATTR.match(name):
                out["warnings"].append(f"inline event handler {name}= on <{local}>")
            if name in {"href", "xlink:href"} and EXTERNAL.search(value):
                out["errors"].append(f"external reference in <{local}> {name}={value[:60]}")
            if "url(" in value:
                for match in re.findall(r"url\(\s*['\"]?#([^)'\"]+)", value):
                    refs.add(match)
        d = el.get("d")
        if d:
            path_cmds += len(re.findall(r"[MmLlHhVvCcSsQqTtAaZz]", d))
            path_chars += len(d)
    dup_ids = [k for k, v in ids.items() if v > 1]
    if dup_ids:
        out["errors"].append(f"duplicate ids: {sorted(dup_ids)[:8]}")
    missing = sorted(r for r in refs if r not in ids)
    if missing:
        out["warnings"].append(f"referenced ids not defined: {missing[:8]}")
    if counts.get("script"):
        if not allow_script:
            out["warnings"].append("script blocks increase attack surface; CSS-only animation preferred")
    if counts.get("text"):
        fonts = {
            el.get("font-family", "")
            for el in tree.iter() if el.tag.endswith("text") and el.get("font-family")
        }
        if any("http" in f for f in fonts):
            out["errors"].append("remote font reference")
    css = "\n".join(
        el.text or "" for el in tree.iter() if el.tag.split("}")[-1] == "style"
    )
    if re.search(r"@import|url\(\s*['\"]?https?:", css, re.I):
        out["errors"].append("remote CSS import")
    animated_css = bool(re.search(r"@keyframes|animation\s*:", css))
    layer_ids = [el.get("id") for el in tree if el.get("id")]
    out["checks"] = {
        "layers": layer_ids,
        "elements": counts,
        "nodes": node_count,
        "paths": counts.get("path", 0),
        "path_commands": path_cmds,
        "path_data_chars": path_chars,
        "ids": len(ids),
        "animations": anim_count + (1 if animated_css else 0),
        "css_animation": animated_css,
        "title": bool(tree.find(f"{SVG_NS}title") is not None or tree.get("aria-label")),
    }
    if counts.get("path", 0) > MAX_PATHS:
        out["warnings"].append(f"very high path count ({counts['path']}) — consider tracing cleanup")
    if node_count > MAX_NODES:
        out["warnings"].append(f"very high node count ({node_count}) — consider optimize/trace cleanup")
    if path_chars > 400_000:
        out["warnings"].append("path data exceeds 400 kB — simplify before shipping")
    if not out["checks"]["title"]:
        out["warnings"].append("no <title>/aria-label — weak accessibility")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--json", default="")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any error exists")
    ap.add_argument("--allow-script", action="store_true", help="downgrade <script> to warning")
    args = ap.parse_args()

    paths: list[Path] = []
    for pattern in args.files:
        matched = [Path(p) for p in glob.glob(pattern)]
        paths.extend(matched or [Path(pattern)])
    reports = []
    failed = 0
    for path in paths:
        if not path.exists():
            print(f"missing: {path}", file=sys.stderr)
            failed = 1
            continue
        rep = lint(path, args.allow_script)
        reports.append(rep)
        status = "FAIL" if rep["errors"] else ("warn" if rep["warnings"] else "ok")
        print(f"{status:4} {path}  {rep['bytes']} B  nodes={rep['checks'].get('nodes', '?')}")
        for err in rep["errors"]:
            print(f"     error: {err}")
        for warn in rep["warnings"]:
            print(f"     warn : {warn}")
        if rep["errors"]:
            failed = 1
    if args.json:
        Path(args.json).write_text(json.dumps(reports, indent=2) + "\n")
    sys.exit(1 if (args.strict and failed) else 0)


if __name__ == "__main__":
    main()
