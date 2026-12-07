#!/usr/bin/env python3
"""Image-generation capability detection + prompt crafting (no fabrication).

  image_gen.py detect
  image_gen.py prompt --subject "blonde boy resting on arms" --style flat \
      --analysis ref.json --out prompt.json
  image_gen.py generate --prompt prompt.json --out art.png --provider openai --allow-network

`detect` only reports what actually exists in this environment: API keys, local
runtimes, and MCP endpoints. `generate` is implemented for the OpenAI Images API
and refuses to run without a key, network permission, and a provider request.
When nothing is available, use `prompt` and continue with vector work.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

STYLE_PROMPTS = {
    "pixel": "crisp 16-bit pixel art, limited palette, hard edges, no anti-aliasing, centred mascot",
    "flat": "flat vector illustration, bold shapes, no gradients, editorial palette, clean silhouette",
    "line": "single-weight monoline illustration, generous whitespace, no fill, rounded caps",
    "anime": "anime portrait, clean line art, cel shading, expressive eyes, soft rim light",
    "geometric": "geometric abstraction, circles and arcs, strict grid, two accent colours",
    "mascot": "friendly robot mascot, rounded volumes, glowing visor, soft studio lighting",
    "logo": "logo mark, single glyph, balanced negative space, works at 24 px, no text",
    "gemini": "Gemini-style assistant avatar, luminous gradient orb, soft bloom, dark stage",
}

NEGATIVE = ("text, watermark, signature, extra limbs, blurry, jpeg artifacts, "
            "cluttered background, low contrast, distorted face, duplicated features")


def detect() -> dict:
    keys = {
        "OPENAI_API_KEY": bool(os.environ.get("OPENAI_API_KEY")),
        "GEMINI_API_KEY": bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")),
        "REPLICATE_API_TOKEN": bool(os.environ.get("REPLICATE_API_TOKEN")),
        "STABILITY_API_KEY": bool(os.environ.get("STABILITY_API_KEY")),
        "HF_TOKEN": bool(os.environ.get("HF_TOKEN")),
    }
    binaries = {name: shutil.which(name) for name in
                ("comfy", "comfyui", "invoke.sh", "ollama", "diffusers", "sd", "mflux")}
    local_models = []
    for root in (Path.home() / "models", Path.home() / ".cache/huggingface/hub"):
        if root.exists():
            local_models.extend(sorted(p.name for p in root.iterdir() if p.is_dir())[:10])
    return {
        "api_keys": keys,
        "binaries": {k: v for k, v in binaries.items() if v},
        "local_models": local_models[:10],
        "available": any(keys.values()) or any(binaries.values()),
        "fallback": "none" if any(keys.values()) or any(binaries.values())
                    else "prompt-only: craft prompts, keep drawing vectors locally",
    }


def build_prompt(subject: str, style: str, analysis: dict | None, size: str) -> dict:
    style_text = STYLE_PROMPTS.get(style, STYLE_PROMPTS["flat"])
    palette = ""
    if analysis:
        pal = analysis.get("palette") or []
        hexes = [c["hex"] for c in pal[:5] if isinstance(c, dict) and "hex" in c]
        if hexes:
            palette = "palette: " + ", ".join(hexes)
        bg = analysis.get("background")
        if bg:
            palette += f"; background {bg}"
    prompt = f"{subject}. {style_text}. {palette}. Centred composition, generous margin, crisp edges."
    return {
        "provider_hint": "openai | gemini | replicate | local",
        "prompt": " ".join(prompt.split()),
        "negative_prompt": NEGATIVE,
        "size": size,
        "style_preset": style,
        "palette_source": analysis.get("file") if analysis else None,
        "params": {"steps": 30, "guidance": 6.5, "seed": -1},
    }


def call_openai(prompt: dict, out: Path) -> None:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY missing")
    payload = json.dumps({
        "model": os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1"),
        "prompt": prompt["prompt"],
        "size": prompt.get("size", "1024x1024"),
        "n": 1,
    }).encode()
    req = urllib.request.Request(
        "https://api.openai.com/v1/images/generations",
        data=payload,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            body = json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"image API error {exc.code}: {exc.read()[:400]!r}") from exc
    data = body["data"][0]
    if "b64_json" in data:
        out.write_bytes(base64.b64decode(data["b64_json"]))
    elif "url" in data:
        with urllib.request.urlopen(data["url"], timeout=180) as resp:
            out.write_bytes(resp.read())
    else:
        raise SystemExit(f"unexpected API payload: {list(data)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("detect")
    d.add_argument("--json", default="")

    p = sub.add_parser("prompt")
    p.add_argument("--subject", required=True)
    p.add_argument("--style", default="flat", choices=sorted(STYLE_PROMPTS))
    p.add_argument("--analysis", default="")
    p.add_argument("--size", default="1024x1024")
    p.add_argument("--out", default="")

    g = sub.add_parser("generate")
    g.add_argument("--prompt", required=True)
    g.add_argument("--out", required=True)
    g.add_argument("--provider", choices=["openai"], default="openai")
    g.add_argument("--allow-network", action="store_true")

    args = ap.parse_args()
    if args.cmd == "detect":
        cap = detect()
        print(json.dumps(cap, indent=2))
        if args.json:
            Path(args.json).write_text(json.dumps(cap, indent=2) + "\n")
        return
    if args.cmd == "prompt":
        analysis = json.loads(Path(args.analysis).read_text()) if args.analysis else None
        prompt = build_prompt(args.subject, args.style, analysis, args.size)
        text = json.dumps(prompt, indent=2)
        print(text)
        if args.out:
            Path(args.out).write_text(text + "\n")
        return
    if not args.allow_network:
        raise SystemExit("refusing network call: pass --allow-network")
    prompt = json.loads(Path(args.prompt).read_text())
    cap = detect()
    if not cap["available"]:
        raise SystemExit("no image backend detected; use `prompt` and vector fallback")
    call_openai(prompt, Path(args.out))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
