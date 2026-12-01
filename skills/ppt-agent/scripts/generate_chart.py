#!/usr/bin/env python3
"""Generate palette-locked publication charts using Matplotlib + SciencePlots color cycles.

Guarantees 100% visual alignment with the active PPT Design Token theme:
- Figure/Axes background matches the target Bento card background (or transparent)
- Spines, ticks, grid, and typography match theme text/border tokens
- Data series colors come strictly from the theme's SciencePlots/Nature color cycle
- Exports BOTH editable vector SVG (svg.fonttype='none') and 300 DPI PNG

Usage:
    python generate_chart.py --theme tech-dark --spec chart_spec.json --out assets/chart_01
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from palette_engine import get_theme, load_registry


def configure_matplotlib(theme: dict[str, Any], card_bg: str | None = None, transparent: bool = False) -> None:
    tok = theme["tokens"]
    bg = "none" if transparent else (card_bg or tok["card_bg"])
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Microsoft YaHei", "Noto Sans SC", "SimHei", "Arial", "DejaVu Sans"],
            "axes.unicode_minus": False,
            "svg.fonttype": "none",
            "figure.facecolor": bg,
            "axes.facecolor": bg,
            "savefig.facecolor": bg,
            "axes.edgecolor": tok["border"],
            "axes.linewidth": 1.1,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": tok["text_secondary"],
            "axes.titlecolor": tok["text_primary"],
            "xtick.color": tok["text_secondary"],
            "ytick.color": tok["text_secondary"],
            "text.color": tok["text_primary"],
            "grid.color": tok["border"],
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "grid.alpha": 0.45,
            "legend.frameon": False,
        }
    )


def render_chart(
    spec: dict[str, Any],
    theme: dict[str, Any],
    out_base: Path,
    cycle_override: str | None = None,
    themes_path: Path | None = None,
) -> dict[str, str]:
    tok = theme["tokens"]
    transparent = bool(spec.get("transparent", False))
    card_bg = spec.get("card_bg", tok["card_bg"])
    configure_matplotlib(theme, card_bg=card_bg, transparent=transparent)

    if cycle_override:
        reg = load_registry(themes_path)
        colors = reg["scienceplots_cycles"][cycle_override]["colors"]
    else:
        colors = list(theme["chart_cycle"])

    w_in, h_in = spec.get("figsize", [6.8, 3.8])
    fig, ax = plt.subplots(figsize=(w_in, h_in), dpi=300)

    chart_type = spec["type"]
    title = spec.get("title", "")
    xlabel = spec.get("xlabel", "")
    ylabel = spec.get("ylabel", "")
    show_grid = spec.get("grid", True)

    if chart_type == "grouped_bar":
        categories = spec["categories"]
        series = spec["series"]
        n_series = len(series)
        x = np.arange(len(categories))
        total_w = 0.72
        bar_w = total_w / max(n_series, 1)
        for i, s in enumerate(series):
            vals = np.asarray(s["values"], dtype=float)
            offset = (i - (n_series - 1) / 2.0) * bar_w
            c = s.get("color") or colors[i % len(colors)]
            bars = ax.bar(
                x + offset,
                vals,
                width=bar_w * 0.9,
                label=s["label"],
                color=c,
                edgecolor="none",
                zorder=3,
            )
            if spec.get("annotate", True):
                fmt = spec.get("value_fmt", "{:.0f}")
                for bar, v in zip(bars, vals):
                    ax.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        bar.get_height() + (ax.get_ylim()[1] * 0.015 if ax.get_ylim()[1] else 0.5),
                        fmt.format(v),
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        fontweight="bold",
                        color=tok["text_primary"],
                    )
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=10)
        if show_grid:
            ax.yaxis.grid(True, zorder=0)
            ax.set_axisbelow(True)
        if spec.get("ylim"):
            ax.set_ylim(spec["ylim"])
        ax.legend(loc=spec.get("legend_loc", "upper left"), fontsize=9.5, ncol=min(n_series, 3))

    elif chart_type == "line":
        x_vals = spec["x"]
        for i, s in enumerate(spec["series"]):
            c = s.get("color") or colors[i % len(colors)]
            y_vals = np.asarray(s["values"], dtype=float)
            ax.plot(
                x_vals,
                y_vals,
                label=s["label"],
                color=c,
                linewidth=2.4,
                marker=s.get("marker", "o"),
                markersize=5.5,
                zorder=3,
            )
            if s.get("fill_alpha"):
                ax.fill_between(x_vals, y_vals, color=c, alpha=float(s["fill_alpha"]), zorder=2)
        if show_grid:
            ax.yaxis.grid(True, zorder=0)
            ax.set_axisbelow(True)
        if spec.get("ylim"):
            ax.set_ylim(spec["ylim"])
        ax.legend(loc=spec.get("legend_loc", "best"), fontsize=9.5)

    elif chart_type == "barh":
        labels = spec["categories"]
        vals = np.asarray(spec["values"], dtype=float)
        y = np.arange(len(labels))
        bar_colors = [colors[i % len(colors)] for i in range(len(labels))]
        if spec.get("highlight_index") is not None:
            hi = int(spec["highlight_index"])
            bar_colors = [
                colors[0] if i == hi else tok["border"]
                for i in range(len(labels))
            ]
        bars = ax.barh(y, vals, height=0.58, color=bar_colors, zorder=3)
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=10)
        ax.invert_yaxis()
        fmt = spec.get("value_fmt", "{:.1f}")
        vmax = float(np.max(vals)) if len(vals) else 1.0
        for bar, v in zip(bars, vals):
            ax.text(
                v + vmax * 0.02,
                bar.get_y() + bar.get_height() / 2.0,
                fmt.format(v),
                va="center",
                ha="left",
                fontsize=9.5,
                fontweight="bold",
                color=tok["text_primary"],
            )
        ax.set_xlim(0, vmax * 1.18)
        if show_grid:
            ax.xaxis.grid(True, zorder=0)
            ax.set_axisbelow(True)

    else:
        raise ValueError(f"Unsupported chart type: {chart_type}")

    if title:
        ax.set_title(title, fontsize=12, fontweight="bold", loc="left", pad=12)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=10, labelpad=6)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=10, labelpad=6)

    fig.tight_layout(pad=1.0)
    out_base.parent.mkdir(parents=True, exist_ok=True)
    png_path = out_base.with_suffix(".png")
    svg_path = out_base.with_suffix(".svg")
    fig.savefig(png_path, dpi=300, transparent=transparent)
    fig.savefig(svg_path, transparent=transparent)
    plt.close(fig)
    return {"png": str(png_path), "svg": str(svg_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate palette-locked SciencePlots chart")
    parser.add_argument("--theme", required=True)
    parser.add_argument("--spec", type=Path, required=True, help="JSON chart specification")
    parser.add_argument("--out", type=Path, required=True, help="Output base path (without extension)")
    parser.add_argument("--cycle", default=None, help="Optional SciencePlots cycle override")
    parser.add_argument("--themes", type=Path, default=None)
    args = parser.parse_args()

    theme = get_theme(args.theme, args.themes)
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    outputs = render_chart(spec, theme, args.out, cycle_override=args.cycle, themes_path=args.themes)
    print(f"Generated chart -> PNG: {outputs['png']} | SVG: {outputs['svg']}")


if __name__ == "__main__":
    main()
