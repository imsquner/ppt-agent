#!/usr/bin/env python3
"""PPT Agent Palette Engine — SciencePlots & Nature color fusion + Image Harmony Audit.

Commands:
    python palette_engine.py list
    python palette_engine.py export --theme tech-dark --out 05_design_tokens.json
    python palette_engine.py image-brief --theme tech-dark --subject "AI agent workflow" --aspect 16:9
    python palette_engine.py audit-image --theme tech-dark --image assets/hero.png
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image


def locate_themes_json(explicit: Path | None = None) -> Path:
    if explicit and explicit.exists():
        return explicit
    here = Path(__file__).resolve().parent
    candidates = [
        here.parent.parent.parent / "palettes" / "themes.json",  # repo/palettes/themes.json
        here / "themes.json",                                     # bundled inside installed skill
        here.parent / "palettes" / "themes.json",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(
        "Could not locate themes.json. Searched: " + ", ".join(str(c) for c in candidates)
    )


def load_registry(themes_path: Path | None = None) -> dict[str, Any]:
    p = locate_themes_json(themes_path)
    return json.loads(p.read_text(encoding="utf-8"))


def get_theme(theme_id: str, themes_path: Path | None = None) -> dict[str, Any]:
    reg = load_registry(themes_path)
    themes = reg["themes"]
    if theme_id not in themes:
        raise KeyError(f"Unknown theme '{theme_id}'. Available: {', '.join(themes.keys())}")
    theme = dict(themes[theme_id])
    cycle_name = theme.get("scienceplots_cycle")
    if cycle_name and cycle_name in reg.get("scienceplots_cycles", {}):
        theme["scienceplots_cycle_meta"] = reg["scienceplots_cycles"][cycle_name]
    return theme


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_color}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(
        max(0, min(255, int(rgb[0]))),
        max(0, min(255, int(rgb[1]))),
        max(0, min(255, int(rgb[2]))),
    )


def rgb_to_lab(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
    """Convert sRGB (0-255) to CIE L*a*b* (D65)."""
    def lin(c: float) -> float:
        c = c / 255.0
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92

    r, g, b = lin(rgb[0]), lin(rgb[1]), lin(rgb[2])
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750) / 1.00000
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    L = (116.0 * fy) - 16.0
    a = 500.0 * (fx - fy)
    b_val = 200.0 * (fy - fz)
    return L, a, b_val


def delta_e(rgb1: tuple[int, int, int], rgb2: tuple[int, int, int]) -> float:
    l1, a1, b1 = rgb_to_lab(rgb1)
    l2, a2, b2 = rgb_to_lab(rgb2)
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def build_allowed_palette(theme: dict[str, Any], include_tints: bool = True) -> list[tuple[str, tuple[int, int, int]]]:
    """Collect theme tokens + chart_cycle + interpolated tints/shades toward canvas/card bg."""
    entries: list[tuple[str, tuple[int, int, int]]] = []
    seen: set[str] = set()

    def add(name: str, hex_str: str) -> None:
        h = hex_str.upper()
        if h not in seen:
            seen.add(h)
            entries.append((name, hex_to_rgb(h)))

    tokens = theme["tokens"]
    for k, v in tokens.items():
        if isinstance(v, str) and v.startswith("#"):
            add(f"token:{k}", v)

    for idx, c in enumerate(theme.get("chart_cycle", [])):
        add(f"chart:{idx}", c)

    if include_tints:
        bg_rgb = hex_to_rgb(tokens["canvas_bg"])
        card_rgb = hex_to_rgb(tokens["card_bg"])
        # Allow smooth gradients/anti-aliasing between card_bg and accent/text colors
        anchor_keys = [
            "text_primary",
            "text_secondary",
            "accent_primary",
            "accent_secondary",
            "accent_tertiary",
            "semantic_positive",
            "semantic_warning",
            "semantic_negative",
        ]
        for k in anchor_keys:
            if k in tokens:
                c_rgb = hex_to_rgb(tokens[k])
                for alpha in (0.15, 0.28, 0.35, 0.45, 0.65):
                    mix = tuple(int(round(card_rgb[i] * (1 - alpha) + c_rgb[i] * alpha)) for i in range(3))
                    add(f"tint:{k}@{alpha:.2f}", rgb_to_hex(mix))
        for idx, c in enumerate(theme.get("chart_cycle", [])[:5]):
            c_rgb = hex_to_rgb(c)
            for alpha in (0.15, 0.35, 0.65):
                mix = tuple(int(round(card_rgb[i] * (1 - alpha) + c_rgb[i] * alpha)) for i in range(3))
                add(f"tint:chart{idx}@{alpha:.2f}", rgb_to_hex(mix))
        # Neutral bridge between canvas_bg and text_primary
        txt_rgb = hex_to_rgb(tokens["text_primary"])
        for alpha in (0.1, 0.25, 0.5, 0.75):
            mix = tuple(int(round(bg_rgb[i] * (1 - alpha) + txt_rgb[i] * alpha)) for i in range(3))
            add(f"neutral@{alpha:.2f}", rgb_to_hex(mix))

    return entries


def build_image_brief(
    theme: dict[str, Any],
    subject: str,
    slot_bg: str | None = None,
    aspect: str = "16:9",
) -> str:
    policy = theme["image_policy"]
    bg_hex = (slot_bg or policy["seamless_bg_hex"]).upper()
    forbidden = ", ".join(policy["forbidden_elements"])
    return (
        f"[PPT-AGENT COLOR-LOCKED VISUAL BRIEF]\n"
        f"Theme: {theme['name']} ({theme['id']}, {theme['mode']} mode)\n"
        f"Aspect Ratio: {aspect}\n"
        f"Subject & Composition: {subject}\n"
        f"Mandatory Color Lock:\n"
        f"  - Seamless edge/background color: {bg_hex} (must blend edge-to-edge with zero contrasting frame or white sticker box)\n"
        f"  - Primary accent (20% visual weight): {policy['primary_hex']}\n"
        f"  - Secondary accent (10% visual weight): {policy['secondary_hex']}\n"
        f"  - Tertiary subtle accent (optional <5%): {policy['tertiary_hex']}\n"
        f"  - Neutral material/surface base (~65-70%): derived from {bg_hex} and {theme['tokens']['canvas_bg']}\n"
        f"Visual Style Directive: {policy['style_directive']}.\n"
        f"Strict Exclusions: NO text, NO letters, NO numbers, NO watermarks, NO logos, NO {forbidden}.\n"
        f"Output Role: Clean editorial/presentation visual asset that sits inside a Bento Grid card filled with {bg_hex}."
    )


def audit_image_harmony(
    image_path: Path,
    theme: dict[str, Any],
    slot_bg: str | None = None,
    n_colors: int = 8,
) -> dict[str, Any]:
    """Quantize an image and measure perceptual color harmony against the active theme."""
    img = Image.open(image_path)
    # Composite RGBA over expected slot_bg so transparent PNGs audit cleanly
    bg_hex = (slot_bg or theme["image_policy"]["seamless_bg_hex"]).upper()
    bg_rgb = hex_to_rgb(bg_hex)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        canvas = Image.new("RGBA", rgba.size, bg_rgb + (255,))
        canvas.alpha_composite(rgba)
        rgb_img = canvas.convert("RGB")
    else:
        rgb_img = img.convert("RGB")

    # Downscale for fast, robust dominant color extraction
    small = rgb_img.copy()
    small.thumbnail((240, 240))
    quant = small.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    palette_raw = quant.getpalette() or []
    counts = quant.getcolors() or []
    total_px = sum(c for c, _ in counts) or 1

    allowed = build_allowed_palette(theme, include_tints=True)
    dominant: list[dict[str, Any]] = []
    weighted_de = 0.0
    polarity_clash_ratio = 0.0
    is_dark_theme = theme["mode"] == "dark"

    for count, idx in sorted(counts, key=lambda x: x[0], reverse=True):
        weight = count / total_px
        rgb = (palette_raw[idx * 3], palette_raw[idx * 3 + 1], palette_raw[idx * 3 + 2])
        best_name = ""
        best_de = 999.0
        for name, ref_rgb in allowed:
            d = delta_e(rgb, ref_rgb)
            if d < best_de:
                best_de = d
                best_name = name
        weighted_de += weight * best_de
        lum = relative_luminance(rgb)
        if is_dark_theme and lum > 225:
            polarity_clash_ratio += weight
        elif (not is_dark_theme) and lum < 22:
            polarity_clash_ratio += weight
        dominant.append(
            {
                "hex": rgb_to_hex(rgb),
                "weight": round(weight, 4),
                "nearest_token": best_name,
                "delta_e": round(best_de, 2),
                "luminance": round(lum, 1),
            }
        )

    # Check border seamlessness (sample 1px frame around edges)
    w, h = small.size
    edge_pixels: list[tuple[int, int, int]] = []
    px = small.load()
    for x in range(w):
        edge_pixels.append(px[x, 0])
        edge_pixels.append(px[x, h - 1])
    for y in range(h):
        edge_pixels.append(px[0, y])
        edge_pixels.append(px[w - 1, y])
    bg_candidates = [
        hex_to_rgb(bg_hex),
        hex_to_rgb(theme["tokens"]["canvas_bg"]),
        hex_to_rgb(theme["tokens"]["card_bg"]),
        hex_to_rgb(theme["tokens"]["card_alt_bg"]),
    ]
    edge_des = [min(delta_e(ep, bc) for bc in bg_candidates) for ep in edge_pixels]
    avg_edge_de = sum(edge_des) / max(len(edge_des), 1)

    # Harmony score 0..100: reward low weighted_de and zero polarity clash
    max_de = float(theme["image_policy"].get("harmony_max_delta_e", 36.0))
    color_penalty = max(0.0, (weighted_de - 6.0) / max_de) * 42.0
    polarity_penalty = polarity_clash_ratio * 85.0
    edge_penalty = max(0.0, (avg_edge_de - 18.0) / 45.0) * 18.0
    score = max(0.0, min(100.0, 100.0 - color_penalty - polarity_penalty - edge_penalty))

    issues: list[str] = []
    if is_dark_theme and polarity_clash_ratio > 0.18:
        issues.append(
            f"Dark theme polarity clash: {polarity_clash_ratio*100:.1f}% near-white pixels detected (likely white sticker box)."
        )
    if (not is_dark_theme) and polarity_clash_ratio > 0.25:
        issues.append(
            f"Light theme polarity clash: {polarity_clash_ratio*100:.1f}% pitch-black pixels detected."
        )
    if weighted_de > max_de:
        issues.append(
            f"Mean color distance ΔE={weighted_de:.1f} exceeds theme ceiling {max_de:.1f}."
        )
    if avg_edge_de > 35.0:
        issues.append(
            f"Border edge distance ΔE={avg_edge_de:.1f} suggests visible box edge against {bg_hex}."
        )

    if score >= 80 and not issues:
        status = "PASS"
    elif score >= 70 and polarity_clash_ratio <= 0.18:
        status = "WARN"
    else:
        status = "FAIL"

    return {
        "image": str(image_path),
        "theme": theme["id"],
        "mode": theme["mode"],
        "expected_bg": bg_hex,
        "harmony_score": round(score, 1),
        "weighted_delta_e": round(weighted_de, 2),
        "edge_delta_e": round(avg_edge_de, 2),
        "polarity_clash_ratio": round(polarity_clash_ratio, 4),
        "status": status,
        "issues": issues,
        "dominant_colors": dominant,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="PPT Agent Palette Engine")
    parser.add_argument("--themes", type=Path, default=None, help="Path to themes.json")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List available themes and SciencePlots cycles")

    p_exp = sub.add_parser("export", help="Export locked Design Token JSON for a deck")
    p_exp.add_argument("--theme", required=True)
    p_exp.add_argument("--out", type=Path, required=True)

    p_brief = sub.add_parser("image-brief", help="Generate color-locked AI image prompt contract")
    p_brief.add_argument("--theme", required=True)
    p_brief.add_argument("--subject", required=True)
    p_brief.add_argument("--slot-bg", default=None)
    p_brief.add_argument("--aspect", default="16:9")

    p_audit = sub.add_parser("audit-image", help="Audit an image's color harmony against a theme")
    p_audit.add_argument("--theme", required=True)
    p_audit.add_argument("--image", type=Path, required=True)
    p_audit.add_argument("--slot-bg", default=None)
    p_audit.add_argument("--json", action="store_true")

    args = parser.parse_args()

    if args.cmd == "list":
        reg = load_registry(args.themes)
        print("=== PPT Themes ===")
        for tid, t in reg["themes"].items():
            tok = t["tokens"]
            print(
                f"  {tid:<20} | {t['name']} ({t['mode']}) | cycle={t['scienceplots_cycle']} | "
                f"bg={tok['canvas_bg']} accent={tok['accent_primary']}/{tok['accent_secondary']}"
            )
        print("\n=== SciencePlots & Nature Cycles ===")
        for cid, c in reg["scienceplots_cycles"].items():
            print(f"  {cid:<20} | {', '.join(c['colors'])}")
        return

    theme = get_theme(args.theme, args.themes)

    if args.cmd == "export":
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Exported design tokens for '{args.theme}' -> {args.out}")
        return

    if args.cmd == "image-brief":
        print(build_image_brief(theme, args.subject, args.slot_bg, args.aspect))
        return

    if args.cmd == "audit-image":
        res = audit_image_harmony(args.image, theme, args.slot_bg)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(
                f"[{res['status']}] {res['image']} | score={res['harmony_score']}/100 | "
                f"mean_ΔE={res['weighted_delta_e']} | edge_ΔE={res['edge_delta_e']} | "
                f"polarity_clash={res['polarity_clash_ratio']*100:.1f}%"
            )
            for iss in res["issues"]:
                print(f"  ! {iss}")
        if res["status"] == "FAIL":
            sys.exit(1)


if __name__ == "__main__":
    main()
