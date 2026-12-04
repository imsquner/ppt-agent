#!/usr/bin/env python3
"""Static SVG linter for PowerPoint/WPS compatibility, text overflow, theme color lock,
formal math hygiene, zero meta-leakage, inline keyword highlight density, and two-level
top navigation consistency.

Usage:
    python audit_svg.py --slides slides/ --theme tech-dark --out qa_static.json
    python audit_svg.py --slides slides/ --theme contest-blue --strict-audience --out qa_static.json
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


def _parse_translate(transform_str: str | None) -> tuple[float, float]:
    if not transform_str:
        return 0.0, 0.0
    m = re.search(r"translate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)", transform_str)
    if not m:
        return 0.0, 0.0
    return float(m.group(1)), float(m.group(2)) if m.group(2) is not None else 0.0


def _iter_with_translate(node: ET.Element, ox: float = 0.0, oy: float = 0.0):
    dx, dy = _parse_translate(node.attrib.get("transform"))
    cur_x, cur_y = ox + dx, oy + dy
    yield node, cur_x, cur_y
    for child in node:
        yield from _iter_with_translate(child, cur_x, cur_y)


def _extract_visual_lines(elem: ET.Element, ox: float = 0.0, oy: float = 0.0) -> tuple[list[dict[str, Any]], int]:
    """Reconstruct visual lines for <text> including nested/sibling inline <tspan> runs and parent <g> translate.
    Returns (lines, highlight_span_count) where each line has text, x, y, width, max_fs."""
    base_x = parse_float(elem.attrib.get("x"), 0.0) + ox
    base_y = parse_float(elem.attrib.get("y"), 0.0) + oy
    base_fs = parse_float(elem.attrib.get("font-size"), 14.0)
    base_fill = (elem.attrib.get("fill") or "").strip().lower()

    lines: list[dict[str, Any]] = []
    cur_y = base_y
    highlight_count = 0

    def ensure_line(lx: float, ly: float, fs: float) -> dict[str, Any]:
        if not lines:
            lines.append({"text": "", "x": lx, "y": ly, "width": 0.0, "max_fs": fs})
        return lines[-1]

    def append_frag(raw_txt: str | None, lx: float, ly: float, fs: float, fill: str, is_highlighted: bool) -> None:
        nonlocal highlight_count
        if not raw_txt:
            return
        cleaned = re.sub(r"[\r\n]+\s*", "", raw_txt) if ("\n" in raw_txt or "\r" in raw_txt) else raw_txt
        if not cleaned.strip():
            if cleaned == " " and lines and lines[-1]["text"]:
                lines[-1]["text"] += " "
                lines[-1]["width"] += estimate_text_width(" ", fs)
            return
        ln = ensure_line(lx, ly, fs)
        ln["text"] += cleaned
        ln["width"] += estimate_text_width(cleaned, fs)
        ln["max_fs"] = max(ln["max_fs"], fs)
        if is_highlighted:
            highlight_count += 1

    def walk(node: ET.Element, parent_x: float, parent_fs: float, parent_fill: str, is_root: bool = False) -> None:
        nonlocal cur_y
        if is_root:
            nx, nfs, nfill = parent_x, parent_fs, parent_fill
            is_hi = False
        else:
            nx = (parse_float(node.attrib.get("x"), 0.0) + ox) if "x" in node.attrib else parent_x
            dy = parse_float(node.attrib.get("dy"), 0.0)
            if "y" in node.attrib:
                cur_y = parse_float(node.attrib.get("y"), 0.0) + oy
            elif dy != 0.0:
                cur_y += dy
            nfs = parse_float(node.attrib.get("font-size"), parent_fs)
            explicit_fill = (node.attrib.get("fill") or "").strip().lower()
            nfill = explicit_fill or parent_fill
            is_hi = bool(explicit_fill and base_fill and explicit_fill != base_fill)
            starts_new = (
                ("dy" in node.attrib and dy != 0.0)
                or ("y" in node.attrib)
                or ("x" in node.attrib and "dy" in node.attrib and len(lines) > 0)
            )
            if starts_new:
                lines.append({"text": "", "x": nx, "y": cur_y, "width": 0.0, "max_fs": nfs})

        append_frag(node.text, nx, cur_y, nfs, nfill, is_hi)
        for child in node:
            ctag = child.tag.split("}")[-1]
            if ctag == "tspan":
                walk(child, nx, nfs, nfill, is_root=False)
                append_frag(child.tail, nx, cur_y, nfs, nfill, False)

    walk(elem, base_x, base_fs, base_fill, is_root=True)
    return [ln for ln in lines if ln["text"].strip()], highlight_count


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
    active_chapters: list[str] = []
    nav_sub_items: list[str] = []
    active_sub_items: list[str] = []
    nav_sub_chapter: str = ""
    nav_subtitle: str = ""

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
            "active_chapters": [],
            "nav_sub_items": [],
            "active_sub_items": [],
            "nav_sub_chapter": "",
            "nav_subtitle": "",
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

    # 5. Text boundary, meta-leakage, ASCII-math, highlight density, telemetry, and two-level nav collection
    meta_phrases = list(FORBIDDEN_META_PHRASES) + (STRICT_AUDIENCE_PHRASES if strict_audience else [])
    total_chars = 0
    body_font_sizes: list[float] = []
    text_blocks = 0
    for elem, ox, oy in _iter_with_translate(root):
        tag = elem.tag.split("}")[-1]
        if tag != "text":
            continue
        anchor = (elem.attrib.get("text-anchor") or "start").strip()
        role = (elem.attrib.get("data-role") or "").strip().lower()
        is_active = (elem.attrib.get("data-active") or "").strip().lower() == "true"

        lines, highlight_spans = _extract_visual_lines(elem, ox=ox, oy=oy)
        full_joined = "".join(ln["text"] for ln in lines).strip()
        if full_joined:
            text_blocks += 1
            total_chars += len(full_joined)
            if role not in ("nav-item", "nav-sub", "kpi"):
                for ln in lines:
                    body_font_sizes.append(round(ln["max_fs"], 1))

        if role == "nav-item" and full_joined:
            nav_items.append(full_joined)
            if is_active:
                active_chapters.append(full_joined)
        elif role == "nav-sub" and full_joined:
            nav_sub_items.append(full_joined)
            if is_active:
                active_sub_items.append(full_joined)
            ch_attr = (elem.attrib.get("data-chapter") or "").strip()
            if ch_attr and not nav_sub_chapter:
                nav_sub_chapter = ch_attr
        elif role == "nav-subtitle" and full_joined:
            nav_subtitle = full_joined

        if highlight_spans > 3 and role not in ("takeaway-banner", "nav-item", "nav-sub", "kpi"):
            warnings.append(
                f"[highlight-density] '{full_joined[:24]}' has {highlight_spans} colored inline highlights (recommend <= 3 per block)"
            )

        for ln in lines:
            txt = ln["text"].strip()
            lx = ln["x"]
            ly = ln["y"]
            est_w = ln["width"]

            for phrase in meta_phrases:
                if phrase.lower() in txt.lower():
                    errors.append(
                        f"[meta-leak] Internal process/layout phrase '{phrase}' leaked into slide text: '{txt[:36]}'"
                    )
            for code, pat, hint in ASCII_MATH_PATTERNS:
                if pat.search(txt):
                    errors.append(f"[{code}] '{txt[:36]}' — {hint}")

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

    if len(active_chapters) > 1:
        errors.append(f"[nav-active-chapter] Multiple active top chapters on one slide: {active_chapters}")
    if len(active_sub_items) > 1:
        errors.append(f"[nav-sub-active] Multiple active sub-tabs on one slide: {active_sub_items}")
    if nav_sub_items and not active_sub_items:
        warnings.append(f"[nav-sub-active] Slide declares nav-sub tabs {nav_sub_items} but none is marked data-active='true'")
    if not nav_sub_chapter and active_chapters:
        nav_sub_chapter = active_chapters[0]

    sorted_fs = sorted(body_font_sizes)
    median_fs = sorted_fs[len(sorted_fs) // 2] if sorted_fs else 0.0
    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    return {
        "file": svg_path.name,
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "nav_items": nav_items,
        "active_chapters": active_chapters,
        "nav_sub_items": nav_sub_items,
        "active_sub_items": active_sub_items,
        "nav_sub_chapter": nav_sub_chapter,
        "nav_subtitle": nav_subtitle,
        "telemetry": {
            "char_count": total_chars,
            "text_blocks": text_blocks,
            "font_size_min_px": sorted_fs[0] if sorted_fs else 0.0,
            "font_size_median_px": median_fs,
            "font_size_max_px": sorted_fs[-1] if sorted_fs else 0.0,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Static SVG PPT-compat, math, two-level nav & overflow auditor")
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

    # Cross-slide top navigation consistency check (Level 1: chapters)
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

    # Cross-slide sub-navigation consistency check (Level 2: per-chapter sub-tabs)
    canonical_sub_by_ch: dict[str, tuple[str, list[str]]] = {}
    for r in results:
        sub_items = r.get("nav_sub_items") or []
        if len(sub_items) < 2:
            continue
        ch_key = r.get("nav_sub_chapter") or "__default__"
        if ch_key not in canonical_sub_by_ch:
            canonical_sub_by_ch[ch_key] = (r["file"], sub_items)
        else:
            ref_file, ref_subs = canonical_sub_by_ch[ch_key]
            if sub_items != ref_subs:
                r["errors"].append(
                    f"[nav-sub-consistency] Chapter '{ch_key}' sub-nav {sub_items} differs from {ref_file} {ref_subs}"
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
        "nav_sub_chapters": {k: v[1] for k, v in canonical_sub_by_ch.items()},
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
        top_ok = not any("[nav-consistency]" in e for r in results for e in r["errors"])
        print(f"\nTop Nav Consistency: {'PASS' if top_ok else 'FAIL'} ({' · '.join(canonical_nav)})")
    if canonical_sub_by_ch:
        sub_ok = not any("[nav-sub-consistency]" in e for r in results for e in r["errors"])
        sub_summary = " | ".join(f"{ch}: {' / '.join(subs)}" for ch, (_, subs) in canonical_sub_by_ch.items())
        print(f"Sub Nav Consistency: {'PASS' if sub_ok else 'FAIL'} ({sub_summary})")

    print(f"\nStatic SVG Audit Overall: {report['overall']} ({len(results)} slides, {failed} fail, {warned} warn)")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
