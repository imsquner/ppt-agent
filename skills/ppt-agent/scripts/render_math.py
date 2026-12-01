#!/usr/bin/env python3
"""Render publication-grade mathematical formulas and bracketed matrices
using Matplotlib's built-in STIX MathText engine (zero TeX installation needed).

Eliminates ASCII math hacks like `1/(0.08s+1)`, `dx_hat/dt`, or stacked `[ 0 0 0 ]`
in PPT-Agent SVG/PPTX slides. Outputs crisp 300 DPI transparent PNGs locked to the
active theme's Design Token colors.

Usage:
    python render_math.py --expr "$G_t(s) = \\frac{1}{0.08s + 1}$" --color "#26263A" --fontsize 18 --out math_gt.png
    python render_math.py --matrix "A = [[0,0,0],[12.5,-12.5,0],[0,5,-5]]" --color "#26263A" --fontsize 16 --out math_A.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


def _configure_stix() -> None:
    plt.rcParams.update(
        {
            "mathtext.fontset": "stix",
            "font.family": "STIXGeneral",
            "font.sans-serif": ["Microsoft YaHei", "Noto Sans SC", "Arial"],
            "axes.unicode_minus": False,
        }
    )


def _trim_transparent(png_path: Path, pad: int = 6) -> tuple[int, int]:
    """Tightly crop transparent margins with uniform padding and return (w, h) px."""
    im = Image.open(png_path).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(im.width, r + pad)
        b = min(im.height, b + pad)
        im = im.crop((l, t, r, b))
        im.save(png_path)
    return im.size


def render_expr(
    expr: str,
    out_path: Path,
    color: str = "#26263A",
    fontsize: float = 18.0,
    dpi: int = 300,
    bold: bool = False,
) -> tuple[int, int]:
    """Render a Matplotlib STIX mathtext expression to a tightly cropped transparent PNG."""
    _configure_stix()
    fig = plt.figure(figsize=(8.0, 2.0), dpi=dpi, facecolor="none")
    ax = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax.axis("off")
    weight = "bold" if bold else "normal"
    ax.text(
        0.5,
        0.5,
        expr,
        color=color,
        fontsize=fontsize,
        fontweight=weight,
        ha="center",
        va="center",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, transparent=True, facecolor="none")
    plt.close(fig)
    return _trim_transparent(out_path, pad=6)


def render_matrix_equation(
    lhs: str,
    rows: list[list[str]],
    out_path: Path,
    rhs: str = "",
    color: str = "#26263A",
    accent_color: str | None = None,
    fontsize: float = 16.0,
    dpi: int = 300,
    col_step: float = 0.72,
    row_step: float = 0.44,
) -> tuple[int, int]:
    """Render a true bracketed mathematical matrix equation (e.g. A = [...], B = [...])
    with crisp vector square brackets and STIX-aligned entries."""
    _configure_stix()
    nrows = len(rows)
    ncols = max(len(r) for r in rows)
    mat_w = max(ncols * col_step, 0.7)
    mat_h = max(nrows * row_step, 0.5)

    lhs_w = 0.78 if lhs else 0.0
    rhs_w = 0.78 if rhs else 0.0
    total_w = lhs_w + mat_w + rhs_w + 0.65
    total_h = mat_h + 0.45

    fig = plt.figure(figsize=(total_w, total_h), dpi=dpi, facecolor="none")
    ax = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax.set_xlim(0, total_w)
    ax.set_ylim(0, total_h)
    ax.axis("off")

    cy = total_h / 2.0
    x_left = 0.22
    if lhs:
        ax.text(
            x_left + lhs_w - 0.14,
            cy,
            lhs,
            color=accent_color or color,
            fontsize=fontsize,
            ha="right",
            va="center",
        )
    bx0 = x_left + lhs_w
    bx1 = bx0 + mat_w
    by0 = cy - mat_h / 2.0 - 0.04
    by1 = cy + mat_h / 2.0 + 0.04
    hook = 0.10
    lw = max(1.3, fontsize * 0.095)

    # Left crisp square bracket
    ax.plot([bx0 + hook, bx0, bx0, bx0 + hook], [by1, by1, by0, by0], color=color, linewidth=lw, solid_capstyle="butt")
    # Right crisp square bracket
    ax.plot([bx1 - hook, bx1, bx1, bx1 - hook], [by1, by1, by0, by0], color=color, linewidth=lw, solid_capstyle="butt")

    # Matrix entries
    for r_idx, row in enumerate(rows):
        ry = cy + ((nrows - 1) / 2.0 - r_idx) * row_step
        for c_idx, cell in enumerate(row):
            rx = bx0 + (c_idx + 0.5) * col_step
            ax.text(rx, ry, cell, color=color, fontsize=fontsize, ha="center", va="center")

    if rhs:
        ax.text(
            bx1 + 0.14,
            cy,
            rhs,
            color=color,
            fontsize=fontsize,
            ha="left",
            va="center",
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, transparent=True, facecolor="none")
    plt.close(fig)
    return _trim_transparent(out_path, pad=6)


def render_state_space_triple(
    out_path: Path,
    color: str = "#26263A",
    accent_color: str = "#0F4D92",
    fontsize: float = 15.0,
    dpi: int = 300,
) -> tuple[int, int]:
    """Render compact publication-grade A, B, C state-space matrices side-by-side."""
    _configure_stix()
    fig = plt.figure(figsize=(6.8, 1.85), dpi=dpi, facecolor="none")
    ax = fig.add_axes([0, 0, 1, 1], facecolor="none")
    ax.set_xlim(0, 6.8)
    ax.set_ylim(0, 1.85)
    ax.axis("off")

    cy = 0.92
    lw = 1.5
    hook = 0.09

    def draw_mat(x0: float, rows: list[list[str]], col_s: float, row_s: float, lhs: str) -> float:
        ax.text(x0 - 0.10, cy, lhs, color=accent_color, fontsize=fontsize, ha="right", va="center")
        nr = len(rows)
        nc = len(rows[0])
        mw = nc * col_s
        mh = nr * row_s
        y0, y1 = cy - mh / 2.0 - 0.04, cy + mh / 2.0 + 0.04
        x1 = x0 + mw
        ax.plot([x0 + hook, x0, x0, x0 + hook], [y1, y1, y0, y0], color=color, linewidth=lw)
        ax.plot([x1 - hook, x1, x1, x1 - hook], [y1, y1, y0, y0], color=color, linewidth=lw)
        for ri, r in enumerate(rows):
            ry = cy + ((nr - 1) / 2.0 - ri) * row_s
            for ci, v in enumerate(r):
                rx = x0 + (ci + 0.5) * col_s
                ax.text(rx, ry, v, color=color, fontsize=fontsize, ha="center", va="center")
        return x1

    x_end = draw_mat(
        0.65,
        [["$0$", "$0$", "$0$"], ["$12.5$", "$-12.5$", "$0$"], ["$0$", "$5$", "$-5$"]],
        col_s=0.70,
        row_s=0.42,
        lhs=r"$\mathbf{A}=$",
    )
    x_end2 = draw_mat(
        x_end + 0.95,
        [["$1.2$"], ["$0$"], ["$0$"]],
        col_s=0.56,
        row_s=0.42,
        lhs=r"$\mathbf{B}=$",
    )
    draw_mat(
        x_end2 + 0.95,
        [["$0$", "$0$", "$1$"]],
        col_s=0.44,
        row_s=0.42,
        lhs=r"$\mathbf{C}=$",
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=dpi, transparent=True, facecolor="none")
    plt.close(fig)
    return _trim_transparent(out_path, pad=6)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render STIX publication formulas/matrices to transparent PNG")
    parser.add_argument("--expr", default=None, help="MathText expression, e.g. '$G_t(s)=\\frac{1}{0.08s+1}$'")
    parser.add_argument("--matrix-json", default=None, help="JSON dict with lhs, rows, rhs")
    parser.add_argument("--color", default="#26263A")
    parser.add_argument("--accent", default=None)
    parser.add_argument("--fontsize", type=float, default=18.0)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    if args.expr:
        w, h = render_expr(args.expr, args.out, color=args.color, fontsize=args.fontsize, dpi=args.dpi)
        print(f"Rendered expr -> {args.out} ({w}x{h}px)")
    elif args.matrix_json:
        spec: dict[str, Any] = json.loads(args.matrix_json)
        w, h = render_matrix_equation(
            lhs=spec.get("lhs", ""),
            rows=spec["rows"],
            rhs=spec.get("rhs", ""),
            out_path=args.out,
            color=args.color,
            accent_color=args.accent,
            fontsize=args.fontsize,
            dpi=args.dpi,
        )
        print(f"Rendered matrix -> {args.out} ({w}x{h}px)")
    else:
        raise SystemExit("Specify --expr or --matrix-json")


if __name__ == "__main__":
    main()
