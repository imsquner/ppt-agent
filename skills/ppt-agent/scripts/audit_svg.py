#!/usr/bin/env python3
"""Static SVG linter for PowerPoint/WPS compatibility, text overflow, theme color lock,
formal math hygiene, zero meta-leakage, and cross-slide top navigation consistency (v1.2).

Usage:
    python audit_svg.py --slides slides/ --theme tech-dark --out qa_static.json
    python audit_svg.py --slides slides/ --theme academic-nature --strict-audience --out qa_static.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

from palette_engine import build_allowed_palette, delta_e, get_theme, hex_to_rgb

HEX_COLOR_RE = re.compile(r"#([0-9a-fA-F]{6})\b")
FORBIDDEN_ELEMENT_TAGS = {
    "foreignObject": "PowerPoint drops <foreignObject> on shape conversion.",
    "feGaussianBlur": "Gaussian blur filters often render as dark blocks in WPS/PPT.",
}
FORBIDDEN_ATTR_PATTERNS = [
    ("css-var", re.compile(r"var\(\s*--", re.I), "PowerPoint does not support CSS custom properties var(--*)."),
    ("backdrop-filter", re.compile(r"backdrop-filter", re.I), "backdrop-filter is unsupported in PowerPoint SVG import."),
    ("external-image", re.compile(r"^https?://", re.I), "External image URLs break offline portability; embed base64 data URI."),
]

# Unconditional internal process / layout-commentary leakage terms
FORBIDDEN_META_PHRASES = [
    "可双击改数",
    "左右翻转",
    "破节奏",
    "无框开放",
    "提示词",
    "实跑结果",
]

# Additional strict audience terms (enabled with --strict-audience when deck topic is not ppt-agent itself)
STRICT_AUDIENCE_PHRASES = [
    "SciencePlots",
    "Bento Grid",
    "原生可编辑",
    "双击改数据",
]

# Raw ASCII math hacks that must be rendered with scripts/render_math.py instead
ASCII_MATH_PATTERNS = [
    (
        "ascii-fraction",
        re.compile(r"(?:\b\d+(?:\.\d+)?|\))\s*/\s*(?:\([^)]*[a-zA-Z][^)]*\)|s\b)"),
        "Use stacked math fraction via scripts/render_math.py instead of ASCII '/'.",
    ),
    (
        "ascii-matrix",
        re.compile(r"^\s*(?:[A-Z]\s*=\s*)?\[\s*[-+]?\d+(?:\.\d+)?(?:\s+[-+]?\d+(?:\.\d+)?){1,}\s*\]\s*$"),
        "Use real bracketed matrix via scripts/render_math.py instead of ASCII stacked brackets.",
    ),
    (
        "code-math",
        re.compile(r"\b(?:dx_hat/dt|x_hat|inv\([A-Za-z_]+\))"),
        "Use formal mathematical notation (\\dot{\\hat{x}}, A^{-1}) via scripts/render_math.py.",
    ),
]


def estimate_text_width(text: str, font_size: float) -> float:
    width = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x4E00 <= code <= 0x9FFF
            or 0x3000 <= code <= 0x303F
            or 0xFF00 <= code <= 0xFFEF
            or 0x3400 <= code <= 0x4DBF
        ):
            width += 1.02 * font_size
        elif ch.isspace():
            width += 0.32 * font_size
        elif ch.isupper():
            width += 0.64 * font_size
        else:
            width += 0.54 * font_size
    return width


def parse_float(val: str | None, default: float = 0.0) -> float:
    if not val:
        return default
    m = re.match(r"^\s*([-+]?\d*\.?\d+)", val)
    return float(m.group(1)) if m else default


def audit_single_svg(
    svg_path: Path,
    theme: dict[str, Any],
    color_delta_e_limit: float = 20.0,
    strict_audience: bool = False,
) -> dict[str, Any]:
    raw = svg_path.read_text(encoding="utf-8")
    errors: list[str] = []
    warnings: list[str] = []
    nav_items: list[str] = []

    # 1. Parse XML first
    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return {
            "file": svg_path.name,
            "status": "FAIL",
            "errors": [f"[xml-parse] Invalid XML: {exc}"],
            "warnings": [],
            "nav_items": [],
        }

    # 2. Check forbidden tags, attributes, and <style> contents
    seen_errs: set[str] = set()
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag in FORBIDDEN_ELEMENT_TAGS:
            msg = f"[{tag}] {FORBIDDEN_ELEMENT_TAGS[tag]}"
            if msg not in seen_errs:
                seen_errs.add(msg)
                errors.append(msg)
        if tag == "style" and elem.text:
            for code, pat, hint in FORBIDDEN_ATTR_PATTERNS[:2]:
                if pat.search(elem.text):
                    msg = f"[{code}] {hint}"
                    if msg not in seen_errs:
                        seen_errs.add(msg)
                        errors.append(msg)
        if tag == "image":
            has_xlink = any(ak.endswith("}href") for ak in elem.attrib)
            if not has_xlink:
                errors.append(
                    "[svg11-image-href] <image> must include xlink:href (xmlns:xlink) for WPS/Office SVG 1.1 compatibility."
                )
        for ak, av in elem.attrib.items():
            aname = ak.split("}")[-1]
            for code, pat, hint in FORBIDDEN_ATTR_PATTERNS:
                if code == "external-image" and aname != "href":
                    continue
                if pat.search(av):
                    msg = f"[{code}] {hint} (attr {aname})"
                    if msg not in seen_errs:
                        seen_errs.add(msg)
                        errors.append(msg)

    # 3. Check viewBox
    vb = (root.attrib.get("viewBox") or "").strip()
    if vb != "0 0 1280 720":
        errors.append(f"[viewBox] Expected '0 0 1280 720', got '{vb}'")

    # 4. Palette consistency check (strip base64 image payloads first!)
    stripped = re.sub(r'data:image/[^"\']+', "", raw)
    allowed = build_allowed_palette(theme, include_tints=True)
    allowed_plus = allowed + [("white", (255, 255, 255)), ("black", (0, 0, 0))]
    off_palette: dict[str, float] = {}
    for m in HEX_COLOR_RE.finditer(stripped):
        hx = f"#{m.group(1).upper()}"
        rgb = hex_to_rgb(hx)
        min_d = min(delta_e(rgb, ref) for _, ref in allowed_plus)
        if min_d > color_delta_e_limit:
            off_palette[hx] = round(min_d, 1)
    if off_palette:
        details = ", ".join(f"{k}(ΔE={v})" for k, v in sorted(off_palette.items()))
        warnings.append(f"[off-palette] Hex colors outside theme tokens: {details}")

    # 5. Text boundary, meta-leakage, ASCII-math, and top-nav collection
    meta_phrases = list(FORBIDDEN_META_PHRASES) + (STRICT_AUDIENCE_PHRASES if strict_audience else [])
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag != "text":
            continue
        x = parse_float(elem.attrib.get("x"), 0.0)
        y = parse_float(elem.attrib.get("y"), 0.0)
        fs = parse_float(elem.attrib.get("font-size"), 14.0)
        anchor = (elem.attrib.get("text-anchor") or "start").strip()
        role = (elem.attrib.get("data-role") or "").strip().lower()

        lines: list[tuple[str, float, float, float]] = []
        if elem.text and elem.text.strip():
            lines.append((elem.text.strip(), x, y, fs))
        cur_y = y
        for child in elem:
            ctag = child.tag.split("}")[-1]
            if ctag == "tspan":
                cx = parse_float(child.attrib.get("x"), x)
                dy = parse_float(child.attrib.get("dy"), 0.0)
                cur_y = parse_float(child.attrib.get("y"), cur_y + dy)
                cfs = parse_float(child.attrib.get("font-size"), fs)
                txt = (child.text or "").strip()
                if txt:
                    lines.append((txt, cx, cur_y, cfs))
                if child.tail and child.tail.strip():
                    lines.append((child.tail.strip(), cx, cur_y, fs))

        if role == "nav-item" and lines:
            nav_items.append("".join(t for t, _, _, _ in lines).strip())

        for txt, lx, ly, lfs in lines:
            for phrase in meta_phrases:
                if phrase.lower() in txt.lower():
                    errors.append(
                        f"[meta-leak] Internal process/layout phrase '{phrase}' leaked into slide text: '{txt[:36]}'"
                    )
            for code, pat, hint in ASCII_MATH_PATTERNS:
                if pat.search(txt):
                    errors.append(f"[{code}] '{txt[:36]}' — {hint}")

            est_w = estimate_text_width(txt, lfs)
            if anchor == "middle":
                left, right = lx - est_w / 2.0, lx + est_w / 2.0
            elif anchor == "end":
                left, right = lx - est_w, lx
            else:
                left, right = lx, lx + est_w

            if left < 8 or right > 1272:
                errors.append(
                    f"[text-x-overflow] '{txt[:24]}' spans x=[{left:.0f}, {right:.0f}] outside [8, 1272]"
                )
            if ly < 12 or ly > 714:
                errors.append(
                    f"[text-y-overflow] '{txt[:24]}' baseline y={ly:.0f} outside [12, 714]"
                )

    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    return {
        "file": svg_path.name,
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "nav_items": nav_items,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Static SVG PPT-compat, math, nav-consistency & overflow auditor (v1.2)")
    parser.add_argument("--slides", type=Path, required=True, help="Directory containing slide_*.svg")
    parser.add_argument("--theme", required=True)
    parser.add_argument("--strict-audience", action="store_true", help="Also block SciencePlots/Bento Grid meta-terms")
    parser.add_argument("--out", type=Path, default=None, help="Optional JSON report path")
    parser.add_argument("--themes", type=Path, default=None)
    args = parser.parse_args()

    theme = get_theme(args.theme, args.themes)
    svg_files = sorted(args.slides.glob("*.svg"))
    if not svg_files:
        print(f"No SVG files found in {args.slides}", file=sys.stderr)
        sys.exit(2)

    results = [audit_single_svg(p, theme, strict_audience=args.strict_audience) for p in svg_files]

    # Cross-slide top navigation consistency check
    canonical_nav: list[str] | None = None
    canonical_file = ""
    for r in results:
        items = r.get("nav_items") or []
        if not items:
            continue
        if canonical_nav is None:
            canonical_nav = items
            canonical_file = r["file"]
        elif items != canonical_nav:
            r["errors"].append(
                f"[nav-consistency] Top nav {items} differs from {canonical_file} {canonical_nav}"
            )
            r["status"] = "FAIL"

    failed = sum(1 for r in results if r["status"] == "FAIL")
    warned = sum(1 for r in results if r["status"] == "WARN")
    report = {
        "theme": args.theme,
        "total_slides": len(results),
        "failed": failed,
        "warned": warned,
        "nav_chapters": canonical_nav or [],
        "overall": "FAIL" if failed else ("WARN" if warned else "PASS"),
        "slides": results,
    }

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for r in results:
        print(f"[{r['status']}] {r['file']}")
        for e in r["errors"]:
            print(f"   ERROR: {e}")
        for w in r["warnings"]:
            print(f"   WARN:  {w}")
    if canonical_nav:
        print(f"\nTop Nav Consistency: PASS ({' · '.join(canonical_nav)})" if not any(
            "[nav-consistency]" in e for r in results for e in r["errors"]
        ) else "\nTop Nav Consistency: FAIL")

    print(f"\nStatic SVG Audit Overall: {report['overall']} ({len(results)} slides, {failed} fail, {warned} warn)")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
