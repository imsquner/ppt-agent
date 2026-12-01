#!/usr/bin/env python3
"""Render 1280x720 slide SVGs to 1920x1080 PNGs via headless Chrome/Edge and run Color Harmony QA.

Usage:
    python render_and_qa.py --slides slides/ --assets assets/ --theme tech-dark --out-dir rendered/ --report qa_report.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image

from palette_engine import audit_image_harmony, get_theme, hex_to_rgb


def measure_visual_coverage(png_path: Path, canvas_bg_hex: str) -> dict[str, float]:
    """Compute objective non-background visual coverage (%) for Visual Critic telemetry (no hard fail)."""
    bg_r, bg_g, bg_b = hex_to_rgb(canvas_bg_hex)
    with Image.open(png_path) as im:
        small = im.convert("RGB").resize((320, 180), Image.Resampling.BILINEAR)
        pixels = list(small.getdata())
    total = max(len(pixels), 1)
    non_bg = sum(
        1
        for r, g, b in pixels
        if (abs(r - bg_r) + abs(g - bg_g) + abs(b - bg_b)) > 24
    )
    cov = round(non_bg * 100.0 / total, 1)
    return {"visual_coverage_pct": cov, "blank_canvas_pct": round(100.0 - cov, 1)}


def find_browser() -> Path:
    candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for exe in ("chrome", "google-chrome", "msedge", "chromium"):
        found = shutil.which(exe)
        if found:
            candidates.insert(0, Path(found))
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        "No headless Chromium browser (Chrome/Edge) found. Install Chrome or Microsoft Edge."
    )


def render_svg_to_png(
    browser: Path,
    svg_path: Path,
    png_path: Path,
    scale_factor: float = 1.5,
) -> None:
    svg_content = svg_path.read_text(encoding="utf-8")
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1280px; height: 720px; overflow: hidden; background: transparent; }}
  svg {{ width: 1280px; height: 720px; display: block; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>
"""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ppt_agent_render_") as tmpdir:
        html_file = Path(tmpdir) / "slide.html"
        html_file.write_text(html, encoding="utf-8")
        user_data_dir = Path(tmpdir) / "profile"
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--user-data-dir={user_data_dir}",
            "--window-size=1280,720",
            f"--force-device-scale-factor={scale_factor}",
            f"--screenshot={png_path.resolve()}",
            html_file.resolve().as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if proc.returncode != 0 or not png_path.exists():
            raise RuntimeError(
                f"Headless render failed for {svg_path.name} (rc={proc.returncode}): {proc.stderr[:400]}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Headless render SVG slides and run Color Harmony QA")
    parser.add_argument("--slides", type=Path, required=True)
    parser.add_argument("--assets", type=Path, default=None, help="Optional directory of embedded PNG/JPG assets to audit")
    parser.add_argument("--theme", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--scale", type=float, default=1.5, help="Device scale factor (1.5 => 1920x1080)")
    parser.add_argument("--themes", type=Path, default=None)
    args = parser.parse_args()

    browser = find_browser()
    theme = get_theme(args.theme, args.themes)
    svg_files = sorted(args.slides.glob("*.svg"))
    if not svg_files:
        print(f"No SVG files found in {args.slides}", file=sys.stderr)
        sys.exit(2)

    print(f"Using headless browser: {browser}")
    slide_audits: list[dict[str, Any]] = []
    for svg_file in svg_files:
        png_out = args.out_dir / f"{svg_file.stem}.png"
        render_svg_to_png(browser, svg_file, png_out, scale_factor=args.scale)
        audit = audit_image_harmony(png_out, theme, slot_bg=theme["tokens"]["canvas_bg"])
        audit.update(measure_visual_coverage(png_out, theme["tokens"]["canvas_bg"]))
        slide_audits.append(audit)
        print(
            f"  Rendered & audited {svg_file.name} -> {png_out.name} | "
            f"[{audit['status']}] harmony={audit['harmony_score']}/100 (ΔE={audit['weighted_delta_e']}, "
            f"coverage={audit['visual_coverage_pct']}%)"
        )

    asset_audits: list[dict[str, Any]] = []
    if args.assets and args.assets.exists():
        img_exts = {".png", ".jpg", ".jpeg", ".webp"}
        for asset in sorted(args.assets.iterdir()):
            if asset.is_file() and asset.suffix.lower() in img_exts:
                audit = audit_image_harmony(asset, theme)
                asset_audits.append(audit)
                print(
                    f"  Asset color audit {asset.name} | "
                    f"[{audit['status']}] harmony={audit['harmony_score']}/100 (ΔE={audit['weighted_delta_e']}, edge_ΔE={audit['edge_delta_e']})"
                )
                for iss in audit["issues"]:
                    print(f"     ! {iss}")

    failed_assets = [a for a in asset_audits if a["status"] == "FAIL"]
    failed_slides = [s for s in slide_audits if s["status"] == "FAIL"]
    overall = "FAIL" if (failed_assets or failed_slides) else "PASS"

    report = {
        "theme": args.theme,
        "browser": str(browser),
        "scale_factor": args.scale,
        "overall": overall,
        "slide_count": len(slide_audits),
        "asset_count": len(asset_audits),
        "slides": slide_audits,
        "assets": asset_audits,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nRender & Color Harmony QA Overall: {overall}")
    if overall == "FAIL":
        sys.exit(1)


if __name__ == "__main__":
    main()
