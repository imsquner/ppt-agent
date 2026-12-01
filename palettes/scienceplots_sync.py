#!/usr/bin/env python3
"""Sync color cycles directly from a local SciencePlots clone into themes.json.

Usage:
    python palettes/scienceplots_sync.py --scienceplots /path/to/SciencePlots
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

HEX_RE = re.compile(r"""['"]([0-9a-fA-F]{6})['"]""")


def parse_mplstyle_colors(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    found = HEX_RE.findall(text)
    seen: list[str] = []
    for c in found:
        h = f"#{c.upper()}"
        if h not in seen:
            seen.append(h)
    return seen


def sync_scienceplots(repo_dir: Path, themes_path: Path) -> dict[str, list[str]]:
    color_dir = repo_dir / "src" / "scienceplots" / "styles" / "color"
    if not color_dir.exists():
        raise FileNotFoundError(f"SciencePlots color directory not found: {color_dir}")

    data = json.loads(themes_path.read_text(encoding="utf-8"))
    cycles = data.setdefault("scienceplots_cycles", {})
    imported: dict[str, list[str]] = {}

    for style_file in sorted(color_dir.glob("*.mplstyle")):
        colors = parse_mplstyle_colors(style_file)
        if not colors:
            continue
        name = style_file.stem
        imported[name] = colors
        existing = cycles.get(name, {})
        cycles[name] = {
            "origin": f"SciencePlots/color/{style_file.name}",
            "colorblind_safe": existing.get(
                "colorblind_safe",
                name in {"bright", "vibrant", "muted", "high-contrast", "light"},
            ),
            "colors": colors,
        }

    rainbow_dir = color_dir / "discrete-rainbow"
    if rainbow_dir.exists():
        for k in (4, 6, 8, 10, 12):
            rf = rainbow_dir / f"discrete-rainbow-{k}.mplstyle"
            if rf.exists():
                colors = parse_mplstyle_colors(rf)
                if colors:
                    name = rf.stem
                    imported[name] = colors
                    cycles[name] = {
                        "origin": f"SciencePlots/color/discrete-rainbow/{rf.name} (Paul Tol)",
                        "colorblind_safe": True,
                        "colors": colors,
                    }

    themes_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return imported


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync SciencePlots color cycles into themes.json")
    parser.add_argument(
        "--scienceplots",
        type=Path,
        required=True,
        help="Path to local SciencePlots git repository (https://github.com/garrettj403/SciencePlots)",
    )
    parser.add_argument(
        "--themes",
        type=Path,
        default=Path(__file__).with_name("themes.json"),
        help="Path to themes.json",
    )
    args = parser.parse_args()
    imported = sync_scienceplots(args.scienceplots, args.themes)
    print(f"Synced {len(imported)} SciencePlots palettes into {args.themes}:")
    for k, v in imported.items():
        print(f"  - {k}: {', '.join(v)}")


if __name__ == "__main__":
    main()
