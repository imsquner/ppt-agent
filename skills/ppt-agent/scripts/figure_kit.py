#!/usr/bin/env python3
"""Publication-Grade Natively Editable Paper Figure Engine (`FigureKit`).

Produces 100% vector-editable SVG diagrams & sub-figures that compile into native
PowerPoint / WPS shapes, connectors, arrowheads (<a:tailEnd>), dashed swimlanes,
2.5D stacked feature tensors, 3D isometric blocks, FC node columns, and legends.

Supports modular sub-figure workflow:
  1. Build each independent sub-figure via `save_subfigure(name, w, h, body, sub_dir)`
  2. Render each sub-figure individually to PNG for isolated inspection
  3. Compose into a 1280x720 master slide via `compose_master(...)` using `<g transform="translate(x, y)">`
  4. Compile via `build_pptx.py` into 100% natively editable PowerPoint / WPS shapes!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from deck_kit import DeckKit, estimate_width
from palette_engine import hex_to_rgb, rgb_to_hex
from render_and_qa import find_browser, render_svg_to_png


class FigureKit:
    """Theme-locked publication diagram primitive builder."""

    def __init__(
        self,
        theme_id: str = "academic-nature",
        tokens_path: Path | None = None,
        themes_path: Path | None = None,
    ) -> None:
        self.deck = DeckKit(theme_id, tokens_path=tokens_path, themes_path=themes_path)
        self.tok = self.deck.tok
        self.font_sans = self.deck.font_sans
        self.font_mono = self.deck.font_mono
        self.chart_cycle = self.deck.chart_cycle

        self.arrow_palette: dict[str, str] = {
            "primary": self.tok["accent_primary"],
            "secondary": self.tok["accent_secondary"],
            "tertiary": self.tok["accent_tertiary"],
            "positive": self.tok["semantic_positive"],
            "warning": self.tok["semantic_warning"],
            "negative": self.tok["semantic_negative"],
            "muted": self.tok["text_muted"],
            "text": self.tok["text_primary"],
            "purple": self.chart_cycle[4] if len(self.chart_cycle) > 4 else self.tok["accent_tertiary"],
            "sage": self.chart_cycle[1] if len(self.chart_cycle) > 1 else self.tok["semantic_positive"],
            "gold": self.tok["semantic_warning"],
        }

    def resolve_color(self, key: str | None, default: str = "primary") -> str:
        if not key:
            return self.arrow_palette.get(default, self.tok["accent_primary"])
        if key.startswith("#"):
            return key
        return self.arrow_palette.get(key.lower(), self.deck.resolve_color(key))

    def tint(self, color_key: str, alpha: float = 0.15) -> str:
        """Blend theme color toward card_bg so SVG tints stay strictly on-palette."""
        hx = self.resolve_color(color_key)
        bg = hex_to_rgb(self.tok["card_bg"])
        fg = hex_to_rgb(hx)
        mix = tuple(int(round(bg[i] * (1.0 - alpha) + fg[i] * alpha)) for i in range(3))
        return rgb_to_hex(mix)

    def arrow_defs(self) -> str:
        """Generate SVG <marker> defs matching native PowerPoint <a:tailEnd> triangles."""
        markers: list[str] = []
        for name, hx in self.arrow_palette.items():
            markers.append(
                f'    <marker id="arr-{name}" viewBox="0 0 10 10" refX="8.5" refY="5" '
                f'markerWidth="7" markerHeight="7" orient="auto-start-reverse">\n'
                f'      <path d="M 0 1.2 L 9 5 L 0 8.8 z" fill="{hx}"/>\n'
                f'    </marker>'
            )
        return "\n".join(markers)

    # ------------------------------------------------------------------
    # Archetype 1: Isometric Multi-Layer & 3D Blocks
    # ------------------------------------------------------------------
    def iso_layer(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        skew: float = 72.0,
        fill: str | None = None,
        stroke: str | None = None,
        label: str = "",
        stroke_w: float = 1.6,
        label_size: int = 16,
    ) -> str:
        """Tilted parallelogram layer compiled as native MSO_SHAPE.PARALLELOGRAM in PPTX."""
        fc = self.resolve_color(fill) if fill else self.tint("primary", 0.15)
        sc = self.resolve_color(stroke) if stroke else self.tok["accent_primary"]
        pts = f"{x + skew:.1f},{y:.1f} {x + w:.1f},{y:.1f} {x + w - skew:.1f},{y + h:.1f} {x:.1f},{y + h:.1f}"
        parts = [
            f'  <polygon points="{pts}" fill="{fc}" stroke="{sc}" stroke-width="{stroke_w}" '
            f'data-pptx-shape="parallelogram" data-x="{x:.1f}" data-y="{y:.1f}" '
            f'data-w="{w:.1f}" data-h="{h:.1f}" data-skew="{skew:.1f}"/>'
        ]
        if label:
            lx = x + w - skew - 18
            ly = y + h - 14
            parts.append(
                f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="end" font-family="{self.font_sans}" '
                f'font-size="{label_size}" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def iso_block(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        dx: float = 16.0,
        dy: float = 12.0,
        accent: str = "primary",
        label: str = "",
        label_size: int = 15,
        group_id: str = "",
    ) -> str:
        """3D isometric shaded rectangular block wrapped in a native PowerPoint Group."""
        front_c = self.tint(accent, 0.35)
        top_c = self.tint(accent, 0.15)
        side_c = self.tint(accent, 0.65)
        sc = self.resolve_color(accent)

        front = f"{x:.1f},{y:.1f} {x + w:.1f},{y:.1f} {x + w:.1f},{y + h:.1f} {x:.1f},{y + h:.1f}"
        top = f"{x:.1f},{y:.1f} {x + dx:.1f},{y - dy:.1f} {x + w + dx:.1f},{y - dy:.1f} {x + w:.1f},{y:.1f}"
        side = f"{x + w:.1f},{y:.1f} {x + w + dx:.1f},{y - dy:.1f} {x + w + dx:.1f},{y + h - dy:.1f} {x + w:.1f},{y + h:.1f}"
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <polygon points="{top}" fill="{top_c}" stroke="{sc}" stroke-width="1.2"/>',
            f'    <polygon points="{side}" fill="{side_c}" stroke="{sc}" stroke-width="1.2"/>',
            f'    <polygon points="{front}" fill="{front_c}" stroke="{sc}" stroke-width="1.4"/>',
        ]
        if label:
            parts.append(
                f'    <text x="{x + w / 2:.1f}" y="{y + h / 2 + 5:.1f}" text-anchor="middle" '
                f'font-family="{self.font_sans}" font-size="{label_size}" font-weight="700" '
                f'fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        parts.append("  </g>")
        return "\n".join(parts)

    def iso_cuboid_layer(
        self,
        x: float,
        y: float,
        front_w: float,
        front_h: float,
        depth_x: float = 28.0,
        depth_y: float = 18.0,
        accent: str = "warning",
        inner_accent: str | None = "negative",
        inner_ratio: float = 0.62,
        top_label: str = "",
        bottom_label: str = "",
        sub_label: str = "",
        group_id: str = "",
    ) -> str:
        """3D isometric slab layer (with optional nested inner pool block) compiled as a native Group."""
        sc = self.resolve_color(accent)
        top_c = self.tint(accent, 0.15)
        front_c = self.tint(accent, 0.28)
        side_c = self.tint(accent, 0.45)

        def cuboid_polys(cx: float, cy: float, cw: float, ch: float, dx: float, dy: float, tc: str, fc: str, rsc: str, edge: str, op: float = 0.88) -> list[str]:
            p_front = f"{cx:.1f},{cy:.1f} {cx + cw:.1f},{cy:.1f} {cx + cw:.1f},{cy + ch:.1f} {cx:.1f},{cy + ch:.1f}"
            p_top = f"{cx:.1f},{cy:.1f} {cx + dx:.1f},{cy - dy:.1f} {cx + cw + dx:.1f},{cy - dy:.1f} {cx + cw:.1f},{cy:.1f}"
            p_side = f"{cx + cw:.1f},{cy:.1f} {cx + cw + dx:.1f},{cy - dy:.1f} {cx + cw + dx:.1f},{cy + ch - dy:.1f} {cx + cw:.1f},{cy + ch:.1f}"
            return [
                f'    <polygon points="{p_top}" fill="{tc}" fill-opacity="{op:.2f}" stroke="{edge}" stroke-width="1.2"/>',
                f'    <polygon points="{p_side}" fill="{rsc}" fill-opacity="{op:.2f}" stroke="{edge}" stroke-width="1.2"/>',
                f'    <polygon points="{p_front}" fill="{fc}" fill-opacity="{op:.2f}" stroke="{edge}" stroke-width="1.4"/>',
            ]

        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [f'  <g data-pptx-group="true"{gid_attr}>']
        parts.extend(cuboid_polys(x, y, front_w, front_h, depth_x, depth_y, top_c, front_c, side_c, sc, op=0.82))
        if inner_accent:
            isc = self.resolve_color(inner_accent)
            iw = max(10.0, front_w * 0.72)
            ih = max(16.0, front_h * inner_ratio)
            ix = x + (front_w - iw) / 2.0 + 1.5
            iy = y + (front_h - ih) / 2.0
            idx = depth_x * inner_ratio
            idy = depth_y * inner_ratio
            parts.extend(
                cuboid_polys(
                    ix, iy, iw, ih, idx, idy,
                    self.tint(inner_accent, 0.22),
                    self.tint(inner_accent, 0.40),
                    self.tint(inner_accent, 0.60),
                    isc,
                    op=0.88,
                )
            )
        parts.append("  </g>")

        cx = x + (front_w + depth_x) / 2.0
        if top_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y - depth_y - 8:.1f}" text-anchor="middle" font-family="{self.font_mono}" '
                f'font-size="13" font-weight="700" fill="{sc}">{escape(top_label)}</text>'
            )
        if bottom_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + front_h + 18:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="14" font-weight="700" fill="{self.tok["text_primary"]}">{escape(bottom_label)}</text>'
            )
        if sub_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + front_h + 36:.1f}" text-anchor="middle" font-family="{self.font_mono}" '
                f'font-size="12" fill="{self.tok["text_secondary"]}">{escape(sub_label)}</text>'
            )
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # Vector Energy / Power Icon Library (All Natively Grouped for PPTX)
    # ------------------------------------------------------------------
    def icon_wind_turbine(
        self, x: float, y: float, scale: float = 1.0, accent: str = "primary", label: str = "", group_id: str = ""
    ) -> str:
        """Vector wind turbine icon wrapped as an independently draggable/recolorable PPTX Group."""
        sc = self.resolve_color(accent)
        fc = self.tint(accent, 0.25)
        s = scale
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        # Center hub at (x + 22*s, y + 18*s), tower down to y + 50*s
        hx, hy = x + 22 * s, y + 18 * s
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <rect x="{x + 12 * s:.1f}" y="{y + 49 * s:.1f}" width="{20 * s:.1f}" height="{4 * s:.1f}" rx="2" fill="{sc}"/>',
            f'    <polygon points="{hx - 2.2 * s:.1f},{hy:.1f} {hx + 2.2 * s:.1f},{hy:.1f} {hx + 4.2 * s:.1f},{y + 49 * s:.1f} {hx - 4.2 * s:.1f},{y + 49 * s:.1f}" fill="{fc}" stroke="{sc}" stroke-width="1.2"/>',
        ]
        for deg in (-90, 30, 150):
            rad = math.radians(deg)
            tx = hx + 17 * s * math.cos(rad)
            ty = hy + 17 * s * math.sin(rad)
            px = -2.4 * s * math.sin(rad)
            py = 2.4 * s * math.cos(rad)
            mx = hx + 5 * s * math.cos(rad)
            my = hy + 5 * s * math.sin(rad)
            pts = f"{hx:.1f},{hy:.1f} {mx + px:.1f},{my + py:.1f} {tx:.1f},{ty:.1f} {mx - px:.1f},{my - py:.1f}"
            parts.append(f'    <polygon points="{pts}" fill="{fc}" stroke="{sc}" stroke-width="1.1"/>')
        parts.append(f'    <circle cx="{hx:.1f}" cy="{hy:.1f}" r="{3.2 * s:.1f}" fill="{sc}"/>')
        parts.append("  </g>")
        if label:
            parts.append(
                f'  <text x="{hx:.1f}" y="{y + 66 * s:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def icon_solar_panel(
        self, x: float, y: float, scale: float = 1.0, accent: str = "secondary", label: str = "", group_id: str = ""
    ) -> str:
        """Vector tilted solar PV array wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        fc = self.tint(accent, 0.30)
        s = scale
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        pts = f"{x + 10 * s:.1f},{y + 10 * s:.1f} {x + 48 * s:.1f},{y + 10 * s:.1f} {x + 38 * s:.1f},{y + 36 * s:.1f} {x:.1f},{y + 36 * s:.1f}"
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <polygon points="{pts}" fill="{fc}" stroke="{sc}" stroke-width="1.5"/>',
            f'    <line x1="{x + 23 * s:.1f}" y1="{y + 10 * s:.1f}" x2="{x + 13 * s:.1f}" y2="{y + 36 * s:.1f}" stroke="{sc}" stroke-width="1.0"/>',
            f'    <line x1="{x + 35 * s:.1f}" y1="{y + 10 * s:.1f}" x2="{x + 25 * s:.1f}" y2="{y + 36 * s:.1f}" stroke="{sc}" stroke-width="1.0"/>',
            f'    <line x1="{x + 5 * s:.1f}" y1="{y + 23 * s:.1f}" x2="{x + 43 * s:.1f}" y2="{y + 23 * s:.1f}" stroke="{sc}" stroke-width="1.0"/>',
            f'    <line x1="{x + 18 * s:.1f}" y1="{y + 36 * s:.1f}" x2="{x + 18 * s:.1f}" y2="{y + 47 * s:.1f}" stroke="{sc}" stroke-width="2.0"/>',
            f'    <line x1="{x + 30 * s:.1f}" y1="{y + 36 * s:.1f}" x2="{x + 30 * s:.1f}" y2="{y + 47 * s:.1f}" stroke="{sc}" stroke-width="2.0"/>',
            f'    <rect x="{x + 10 * s:.1f}" y="{y + 46 * s:.1f}" width="{28 * s:.1f}" height="{4 * s:.1f}" rx="2" fill="{sc}"/>',
            "  </g>",
        ]
        if label:
            parts.append(
                f'  <text x="{x + 24 * s:.1f}" y="{y + 64 * s:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def icon_tree(
        self, x: float, y: float, scale: float = 1.0, accent: str = "positive", label: str = "", group_id: str = ""
    ) -> str:
        """Vector ecological tree icon wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        fc_top = self.tint(accent, 0.25)
        fc_mid = self.tint(accent, 0.45)
        trunk_c = self.tok["text_secondary"]
        s = scale
        cx = x + 20 * s
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <rect x="{cx - 3 * s:.1f}" y="{y + 34 * s:.1f}" width="{6 * s:.1f}" height="{16 * s:.1f}" rx="1.5" fill="{trunk_c}"/>',
            f'    <circle cx="{cx:.1f}" cy="{y + 26 * s:.1f}" r="{12 * s:.1f}" fill="{fc_mid}" stroke="{sc}" stroke-width="1.2"/>',
            f'    <circle cx="{cx - 6 * s:.1f}" cy="{y + 22 * s:.1f}" r="{8.5 * s:.1f}" fill="{fc_top}" stroke="{sc}" stroke-width="1.1"/>',
            f'    <circle cx="{cx + 6 * s:.1f}" cy="{y + 22 * s:.1f}" r="{8.5 * s:.1f}" fill="{fc_top}" stroke="{sc}" stroke-width="1.1"/>',
            f'    <circle cx="{cx:.1f}" cy="{y + 14 * s:.1f}" r="{9.5 * s:.1f}" fill="{fc_top}" stroke="{sc}" stroke-width="1.2"/>',
            "  </g>",
        ]
        if label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + 65 * s:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def icon_power_tower(
        self, x: float, y: float, scale: float = 1.0, accent: str = "primary", label: str = "", group_id: str = ""
    ) -> str:
        """Vector transmission pylon icon wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        s = scale
        cx = x + 22 * s
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            # Main A-frame legs
            f'    <line x1="{cx:.1f}" y1="{y + 4 * s:.1f}" x2="{x + 8 * s:.1f}" y2="{y + 49 * s:.1f}" stroke="{sc}" stroke-width="2.0"/>',
            f'    <line x1="{cx:.1f}" y1="{y + 4 * s:.1f}" x2="{x + 36 * s:.1f}" y2="{y + 49 * s:.1f}" stroke="{sc}" stroke-width="2.0"/>',
            # Crossarms
            f'    <line x1="{x + 6 * s:.1f}" y1="{y + 16 * s:.1f}" x2="{x + 38 * s:.1f}" y2="{y + 16 * s:.1f}" stroke="{sc}" stroke-width="2.2"/>',
            f'    <line x1="{x + 3 * s:.1f}" y1="{y + 28 * s:.1f}" x2="{x + 41 * s:.1f}" y2="{y + 28 * s:.1f}" stroke="{sc}" stroke-width="2.2"/>',
            # Lattice bracing
            f'    <line x1="{x + 14 * s:.1f}" y1="{y + 28 * s:.1f}" x2="{x + 32 * s:.1f}" y2="{y + 42 * s:.1f}" stroke="{sc}" stroke-width="1.2"/>',
            f'    <line x1="{x + 30 * s:.1f}" y1="{y + 28 * s:.1f}" x2="{x + 12 * s:.1f}" y2="{y + 42 * s:.1f}" stroke="{sc}" stroke-width="1.2"/>',
            f'    <rect x="{x + 5 * s:.1f}" y="{y + 48 * s:.1f}" width="{34 * s:.1f}" height="{3 * s:.1f}" rx="1.5" fill="{sc}"/>',
            "  </g>",
        ]
        if label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + 65 * s:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def icon_fuel_cell_stack(
        self, x: float, y: float, scale: float = 1.0, accent: str = "tertiary", label: str = "", group_id: str = ""
    ) -> str:
        """Vector PEMFC stack icon wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        fc_cell = self.tint(accent, 0.25)
        fc_end = sc
        s = scale
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <rect x="{x + 4 * s:.1f}" y="{y + 10 * s:.1f}" width="{6 * s:.1f}" height="{34 * s:.1f}" rx="2" fill="{fc_end}"/>',
        ]
        for idx in range(4):
            cx = x + (12 + idx * 6) * s
            parts.append(
                f'    <rect x="{cx:.1f}" y="{y + 13 * s:.1f}" width="{4.5 * s:.1f}" height="{28 * s:.1f}" rx="1" fill="{fc_cell}" stroke="{sc}" stroke-width="1.0"/>'
            )
        parts.extend([
            f'    <rect x="{x + 37 * s:.1f}" y="{y + 10 * s:.1f}" width="{6 * s:.1f}" height="{34 * s:.1f}" rx="2" fill="{fc_end}"/>',
            f'    <rect x="{x + 12 * s:.1f}" y="{y + 6 * s:.1f}" width="{22 * s:.1f}" height="{4 * s:.1f}" rx="1.5" fill="{sc}"/>',
            f'    <rect x="{x + 12 * s:.1f}" y="{y + 44 * s:.1f}" width="{22 * s:.1f}" height="{4 * s:.1f}" rx="1.5" fill="{sc}"/>',
            "  </g>",
        ])
        if label:
            parts.append(
                f'  <text x="{x + 23.5 * s:.1f}" y="{y + 64 * s:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # Archetype 2: End-to-End Swimlane Architecture & Modules
    # ------------------------------------------------------------------
    def swimlane_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        badge: str | None = None,
        accent: str = "primary",
        dashed: bool = True,
        fill: str | None = None,
        rx: int = 14,
        title_size: int = 18,
    ) -> str:
        """Dashed/solid group swimlane container with clean editable header title and optional badge."""
        sc = self.resolve_color(accent)
        fc = fill if fill else self.tok["card_bg"]
        dash_attr = ' stroke-dasharray="7,4"' if dashed else ""
        parts = [
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fc}" stroke="{sc}" stroke-width="1.8"{dash_attr}/>'
        ]
        if title:
            parts.append(
                f'  <rect x="{x + 16:.1f}" y="{y + 12:.1f}" width="5" height="22" rx="2.5" fill="{sc}"/>\n'
                f'  <text x="{x + 28:.1f}" y="{y + 29:.1f}" font-family="{self.font_sans}" '
                f'font-size="{title_size}" font-weight="700" fill="{sc}">{escape(title)}</text>'
            )
        if badge:
            bw = max(84, int(round(estimate_width(badge, 13) + 24)))
            bx = x + w - bw - 14
            parts.append(
                self.deck.pill(
                    int(round(bx)),
                    int(round(y + 10)),
                    bw,
                    26,
                    badge,
                    bg=self.tint(accent, 0.15),
                    border=sc,
                    fg=sc,
                    font_size=13,
                )
            )
        return "\n".join(parts)

    def module_box(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        title: str,
        sublabel: str = "",
        accent: str = "primary",
        style: str = "tinted",
        rx: int = 10,
        title_size: int = 16,
        sub_size: int = 13,
    ) -> str:
        """Editable architecture module node (solid / tinted / highlight / pill)."""
        sc = self.resolve_color(accent)
        if style == "highlight":
            fc = sc
            tc = "#FFFFFF"
            subc = "#F1F5F9"
        elif style == "solid":
            fc = self.tok["card_bg"]
            tc = self.tok["text_primary"]
            subc = self.tok["text_secondary"]
        else:
            fc = self.tint(accent, 0.15)
            tc = self.tok["text_primary"]
            subc = self.tok["text_secondary"]

        r_val = int(round(h // 2)) if style == "pill" else rx
        parts = [
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r_val}" '
            f'fill="{fc}" stroke="{sc}" stroke-width="1.4"/>'
        ]
        cx = x + w / 2.0
        if sublabel:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + h * 0.44 + 3:.1f}" text-anchor="middle" '
                f'font-family="{self.font_sans}" font-size="{title_size}" font-weight="700" fill="{tc}">{escape(title)}</text>\n'
                f'  <text x="{cx:.1f}" y="{y + h * 0.76 + 2:.1f}" text-anchor="middle" '
                f'font-family="{self.font_sans}" font-size="{sub_size}" fill="{subc}">{escape(sublabel)}</text>'
            )
        else:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + h / 2.0 + 5:.1f}" text-anchor="middle" '
                f'font-family="{self.font_sans}" font-size="{title_size}" font-weight="700" fill="{tc}">{escape(title)}</text>'
            )
        return "\n".join(parts)

    def block_arrow(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        direction: str = "right",
        color: str = "primary",
        opacity: float = 0.85,
    ) -> str:
        """Wide publication flow block/chevron arrow (`<polygon>`)."""
        col = self.resolve_color(color)
        if direction == "right":
            sh = h * 0.46
            y1, y2 = y + (h - sh) / 2.0, y + (h + sh) / 2.0
            hx = x + w * 0.56
            pts = f"{x:.1f},{y1:.1f} {hx:.1f},{y1:.1f} {hx:.1f},{y:.1f} {x+w:.1f},{y+h/2:.1f} {hx:.1f},{y+h:.1f} {hx:.1f},{y2:.1f} {x:.1f},{y2:.1f}"
        elif direction == "left":
            sh = h * 0.46
            y1, y2 = y + (h - sh) / 2.0, y + (h + sh) / 2.0
            hx = x + w * 0.44
            pts = f"{x+w:.1f},{y1:.1f} {hx:.1f},{y1:.1f} {hx:.1f},{y:.1f} {x:.1f},{y+h/2:.1f} {hx:.1f},{y+h:.1f} {hx:.1f},{y2:.1f} {x+w:.1f},{y2:.1f}"
        else:  # down
            sw = w * 0.46
            x1, x2 = x + (w - sw) / 2.0, x + (w + sw) / 2.0
            hy = y + h * 0.56
            pts = f"{x1:.1f},{y:.1f} {x2:.1f},{y:.1f} {x2:.1f},{hy:.1f} {x+w:.1f},{hy:.1f} {x+w/2:.1f},{y+h:.1f} {x:.1f},{hy:.1f} {x1:.1f},{hy:.1f}"
        op = f' fill-opacity="{opacity:.2f}"' if opacity < 0.99 else ""
        return f'  <polygon points="{pts}" fill="{col}"{op}/>'

    # ------------------------------------------------------------------
    # Archetype 3 & 4: Stacked Feature Tensors + FC/Attention Columns + Bars
    # ------------------------------------------------------------------
    def tensor_stack(
        self,
        x: float,
        y: float,
        slice_w: float,
        slice_h: float,
        count: int = 5,
        dx: float = 6.0,
        dy: float = 5.0,
        accent: str = "primary",
        top_label: str = "",
        bottom_label: str = "",
        sub_label: str = "",
        group_id: str = "",
    ) -> str:
        """2.5D stacked multi-channel feature tensor slices wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        fc = self.tint(accent, 0.15)
        front_fc = self.tint(accent, 0.35)
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts: list[str] = [f'  <g data-pptx-group="true"{gid_attr}>']
        for idx in range(count):
            sx = x + idx * dx
            sy = y + idx * dy
            cur_fc = front_fc if idx == count - 1 else fc
            parts.append(
                f'    <rect x="{sx:.1f}" y="{sy:.1f}" width="{slice_w:.1f}" height="{slice_h:.1f}" rx="3" '
                f'fill="{cur_fc}" fill-opacity="0.90" stroke="{sc}" stroke-width="1.2"/>'
            )
        parts.append("  </g>")
        total_w = slice_w + (count - 1) * dx
        total_h = slice_h + (count - 1) * dy
        cx = x + total_w / 2.0
        if top_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y - 10:.1f}" text-anchor="middle" font-family="{self.font_mono}" '
                f'font-size="14" font-weight="700" fill="{sc}">{escape(top_label)}</text>'
            )
        if bottom_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + total_h + 20:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="14" font-weight="700" fill="{self.tok["text_primary"]}">{escape(bottom_label)}</text>'
            )
        if sub_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + total_h + 38:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" fill="{self.tok["text_secondary"]}">{escape(sub_label)}</text>'
            )
        return "\n".join(parts)

    def _node_ys(self, y: float, h: float, count: int) -> list[float]:
        pad = 16.0
        usable = max(h - 2 * pad, 20.0)
        if count <= 1:
            return [y + h / 2.0]
        step = usable / (count - 1)
        return [y + pad + i * step for i in range(count)]

    def fc_column(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        nodes: int = 5,
        accent: str = "primary",
        top_label: str = "",
        bottom_label: str = "",
        group_id: str = "",
    ) -> str:
        """Vertical rounded neural/attention node column wrapped as a native PPTX Group."""
        sc = self.resolve_color(accent)
        node_fc = self.tint(accent, 0.35)
        gid_attr = f' id="{escape(group_id)}"' if group_id else ""
        parts = [
            f'  <g data-pptx-group="true"{gid_attr}>',
            f'    <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{w / 2:.1f}" '
            f'fill="{self.tok["card_bg"]}" stroke="{sc}" stroke-width="1.5"/>',
        ]
        cx = x + w / 2.0
        r = min(w * 0.28, 7.5)
        for ny in self._node_ys(y, h, nodes):
            parts.append(
                f'    <circle cx="{cx:.1f}" cy="{ny:.1f}" r="{r:.1f}" fill="{node_fc}" stroke="{sc}" stroke-width="1.2"/>'
            )
        parts.append("  </g>")
        if top_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y - 10:.1f}" text-anchor="middle" font-family="{self.font_mono}" '
                f'font-size="14" font-weight="700" fill="{sc}">{escape(top_label)}</text>'
            )
        if bottom_label:
            parts.append(
                f'  <text x="{cx:.1f}" y="{y + h + 20:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="14" font-weight="700" fill="{self.tok["text_primary"]}">{escape(bottom_label)}</text>'
            )
        return "\n".join(parts)

    def dense_links(
        self,
        x1: float,
        y1: float,
        h1: float,
        n1: int,
        x2: float,
        y2: float,
        h2: float,
        n2: int,
        color: str = "muted",
        stroke_w: float = 0.9,
        opacity: float = 0.45,
    ) -> str:
        """Crisp bipartite connector lines between two fc_column layers."""
        col = self.resolve_color(color)
        ys1 = self._node_ys(y1, h1, n1)
        ys2 = self._node_ys(y2, h2, n2)
        lines: list[str] = []
        for a in ys1:
            for b in ys2:
                lines.append(
                    f'  <line x1="{x1:.1f}" y1="{a:.1f}" x2="{x2:.1f}" y2="{b:.1f}" '
                    f'stroke="{col}" stroke-width="{stroke_w}" stroke-opacity="{opacity:.2f}"/>'
                )
        return "\n".join(lines)

    def prob_bars(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        items: list[tuple[str, float, str]],
        title: str = "",
        label_w: float | None = None,
    ) -> str:
        """Compact confidence / health-index horizontal bar card with auto-fitted label column."""
        parts = [
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
            f'fill="{self.tok["card_bg"]}" stroke="{self.tok["border"]}" stroke-width="1.2"/>'
        ]
        top_pad = 16.0
        if title:
            parts.append(
                f'  <text x="{x + 14:.1f}" y="{y + 24:.1f}" font-family="{self.font_sans}" '
                f'font-size="15" font-weight="700" fill="{self.tok["text_primary"]}">{escape(title)}</text>'
            )
            top_pad = 38.0
        n = max(len(items), 1)
        row_h = (h - top_pad - 12.0) / n
        if label_w is None:
            max_lbl = max((estimate_width(lbl, 14) for lbl, _, _ in items), default=68.0)
            label_w = max(78.0, min(w * 0.45, max_lbl + 18.0))
        val_w = 48.0
        bar_max_w = max(w - label_w - val_w - 28.0, 40.0)
        for idx, (lbl, prob, col_key) in enumerate(items):
            cy = y + top_pad + idx * row_h + row_h / 2.0
            col = self.resolve_color(col_key)
            bw = max(6.0, min(1.0, prob) * bar_max_w)
            bx = x + label_w + 12.0
            parts.append(
                f'  <text x="{x + 14:.1f}" y="{cy + 5:.1f}" font-family="{self.font_sans}" '
                f'font-size="14" font-weight="700" fill="{self.tok["text_secondary"]}">{escape(lbl)}</text>\n'
                f'  <rect x="{bx:.1f}" y="{cy - 8:.1f}" width="{bar_max_w:.1f}" height="16" rx="4" fill="{self.tok["card_alt_bg"]}"/>\n'
                f'  <rect x="{bx:.1f}" y="{cy - 8:.1f}" width="{bw:.1f}" height="16" rx="4" fill="{col}"/>\n'
                f'  <text x="{bx + bar_max_w + 8:.1f}" y="{cy + 5:.1f}" font-family="{self.font_mono}" '
                f'font-size="13" font-weight="700" fill="{col}">{prob * 100:.0f}%</text>'
            )
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # Connectors & Legend
    # ------------------------------------------------------------------
    def _arrow_marker_key(self, color: str) -> str:
        if color in self.arrow_palette:
            return color.lower()
        hx = self.resolve_color(color).upper()
        for k, v in self.arrow_palette.items():
            if v.upper() == hx:
                return k
        return "primary"

    def arrow_line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "primary",
        stroke_w: float = 2.2,
        dashed: bool = False,
        arrow: str = "end",
        label: str = "",
        label_dx: float = 0.0,
        label_dy: float = -8.0,
    ) -> str:
        """Straight connector compiled into native PowerPoint connector + <a:tailEnd> arrowhead."""
        col = self.resolve_color(color)
        mkey = self._arrow_marker_key(color)
        dash_attr = ' stroke-dasharray="6,4"' if dashed else ""
        mark_attr = ""
        if arrow in ("end", "both"):
            mark_attr += f' marker-end="url(#arr-{mkey})"'
        if arrow in ("start", "both"):
            mark_attr += f' marker-start="url(#arr-{mkey})"'
        da_attr = f' data-arrow="{arrow}"' if arrow != "none" else ""
        out = [
            f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="{stroke_w}"{dash_attr}{mark_attr}{da_attr}/>'
        ]
        if label:
            mx, my = (x1 + x2) / 2.0 + label_dx, (y1 + y2) / 2.0 + label_dy
            out.append(
                f'  <text x="{mx:.1f}" y="{my:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{col}">{escape(label)}</text>'
            )
        return "\n".join(out)

    def ortho_arrow(
        self,
        points: list[tuple[float, float]],
        color: str = "primary",
        stroke_w: float = 2.2,
        dashed: bool = False,
        arrow: str = "end",
        label: str = "",
        label_pos: tuple[float, float] | None = None,
    ) -> str:
        """Multi-segment orthogonal polyline arrow compiled into native PPTX connectors."""
        col = self.resolve_color(color)
        mkey = self._arrow_marker_key(color)
        pts_str = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        dash_attr = ' stroke-dasharray="6,4"' if dashed else ""
        mark_attr = ""
        if arrow in ("end", "both"):
            mark_attr += f' marker-end="url(#arr-{mkey})"'
        if arrow in ("start", "both"):
            mark_attr += f' marker-start="url(#arr-{mkey})"'
        da_attr = f' data-arrow="{arrow}"' if arrow != "none" else ""
        out = [
            f'  <polyline points="{pts_str}" fill="none" stroke="{col}" '
            f'stroke-width="{stroke_w}"{dash_attr}{mark_attr}{da_attr}/>'
        ]
        if label and points:
            lx, ly = label_pos if label_pos else (points[len(points) // 2][0], points[len(points) // 2][1] - 8)
            out.append(
                f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="13" font-weight="700" fill="{col}">{escape(label)}</text>'
            )
        return "\n".join(out)

    def legend_bar(
        self,
        x: float,
        y: float,
        w: float,
        items: list[tuple[str, str, str]],
        h: float = 42.0,
    ) -> str:
        """Clean bottom publication legend strip (`items`: list[(kind, color_key, label)])."""
        parts = [
            f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
            f'fill="{self.tok["card_bg"]}" stroke="{self.tok["border"]}" stroke-width="1.2"/>'
        ]
        n = max(len(items), 1)
        slot_w = (w - 32.0) / n
        cy = y + h / 2.0
        for i, (kind, col_key, lbl) in enumerate(items):
            sx = x + 22.0 + i * slot_w
            col = self.resolve_color(col_key)
            if kind == "dashed":
                parts.append(
                    f'  <rect x="{sx:.1f}" y="{cy - 8:.1f}" width="24" height="16" rx="4" '
                    f'fill="{self.tok["card_bg"]}" stroke="{col}" stroke-width="1.6" stroke-dasharray="4,3"/>'
                )
            elif kind == "arrow":
                parts.append(self.arrow_line(sx, cy, sx + 26, cy, color=col_key, stroke_w=2.2))
            elif kind == "dot":
                parts.append(
                    f'  <circle cx="{sx + 12:.1f}" cy="{cy:.1f}" r="7" fill="{self.tint(col_key, 0.35)}" stroke="{col}" stroke-width="1.4"/>'
                )
            else:
                parts.append(
                    f'  <rect x="{sx:.1f}" y="{cy - 8:.1f}" width="24" height="16" rx="4" '
                    f'fill="{self.tint(col_key, 0.25)}" stroke="{col}" stroke-width="1.4"/>'
                )
            parts.append(
                f'  <text x="{sx + 34:.1f}" y="{cy + 5:.1f}" font-family="{self.font_sans}" '
                f'font-size="14" font-weight="700" fill="{self.tok["text_secondary"]}">{escape(lbl)}</text>'
            )
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # Sub-Figure Export & Master Composition
    # ------------------------------------------------------------------
    def save_subfigure(
        self,
        name: str,
        w: int,
        h: int,
        body: str,
        svg_dir: Path,
        render_dir: Path | None = None,
        bg: str | None = None,
    ) -> Path:
        """Write an independent sub-figure SVG (`sub_<name>.svg`) and optionally render `sub_<name>.png`."""
        svg_dir.mkdir(parents=True, exist_ok=True)
        canvas = bg or self.tok["canvas_bg"]
        svg_txt = (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'  <defs>\n{self.arrow_defs()}\n  </defs>\n'
            f'  <rect x="0" y="0" width="{w}" height="{h}" fill="{canvas}"/>\n'
            f'{body}\n'
            f'</svg>\n'
        )
        out_svg = svg_dir / f"sub_{name}.svg"
        out_svg.write_text(svg_txt, encoding="utf-8")
        if render_dir is not None:
            browser = find_browser()
            render_dir.mkdir(parents=True, exist_ok=True)
            render_svg_to_png_custom(browser, out_svg, render_dir / f"sub_{name}.png", w, h, scale_factor=1.5)
        return out_svg

    def compose_master(
        self,
        sub_placements: list[tuple[str, float, float, str]],
        extra_body: str = "",
        title_bar: str = "",
        bg: str | None = None,
    ) -> str:
        """Compose sub-figures into a unified 1280x720 SVG via <g transform="translate(x, y)">."""
        groups: list[str] = []
        for name, tx, ty, body in sub_placements:
            groups.append(
                f'  <g id="sub_{escape(name)}" transform="translate({tx:.1f}, {ty:.1f})">\n'
                f'{body}\n'
                f'  </g>'
            )
        full_body = "\n".join([title_bar, *groups, extra_body])
        return self.deck.svg_wrap(full_body, defs=self.arrow_defs(), bg=bg)


def render_svg_to_png_custom(
    browser: Path,
    svg_path: Path,
    png_path: Path,
    width: int,
    height: int,
    scale_factor: float = 1.5,
) -> None:
    """Render arbitrary-sized sub-figure SVG to PNG via headless browser."""
    import subprocess
    import tempfile

    if width == 1280 and height == 720:
        render_svg_to_png(browser, svg_path, png_path, scale_factor=scale_factor)
        return

    svg_content = svg_path.read_text(encoding="utf-8")
    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: {width}px; height: {height}px; overflow: hidden; background: transparent; }}
  svg {{ width: {width}px; height: {height}px; display: block; }}
</style>
</head>
<body>
{svg_content}
</body>
</html>
"""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ppt_agent_sub_") as tmpdir:
        html_file = Path(tmpdir) / "sub.html"
        html_file.write_text(html, encoding="utf-8")
        user_data = Path(tmpdir) / "profile"
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--user-data-dir={user_data}",
            f"--window-size={width},{height}",
            f"--force-device-scale-factor={scale_factor}",
            f"--screenshot={png_path.resolve()}",
            html_file.resolve().as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if proc.returncode != 0 or not png_path.exists():
            raise RuntimeError(
                f"Headless sub-figure render failed for {svg_path.name}: {proc.stderr[:300]}"
            )
