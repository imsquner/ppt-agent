#!/usr/bin/env python3
"""Reusable 1280x720 SVG slide component library for PPT Agent.

Encapsulates high-frequency defense, competition, and academic deck components:
  - Two-level top header navigation (`nav_header`) with `data-role="nav-item"` & `data-role="nav-sub"`
  - 4-part KPI anatomy (`kpi_inline`, `kpi_card`): prefix + giant number + unit + label
  - Inline keyword-highlighted reflowable rich text (`rich_text`): `**keyword**` & `{semantic:text}`
  - Bento & dashed pain-point cards (`bento_card`), transition arrow (`upgrade_arrow`), unified pills (`pill`)
  - Bottom full-width conclusion takeaway banner (`takeaway_banner`)
  - Clean diagonal-anchor TOC (`toc_banner`), academic three-line table (`three_line_table`)
  - Aspect-preserving STIX math image (`math_img`) and native editable chart slot (`chart_slot`)

All emitted SVG strictly complies with `audit_svg.py` and compiles cleanly via `build_pptx.py`.
"""

from __future__ import annotations

import base64
import json
import re
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from PIL import Image

from palette_engine import get_theme

INLINE_TOKEN_RE = re.compile(r"\*\*(.+?)\*\*|\{([a-zA-Z_]+|#[0-9a-fA-F]{6}):(.+?)\}")


def estimate_width(text: str, font_size: float) -> float:
    w = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x4E00 <= code <= 0x9FFF
            or 0x3000 <= code <= 0x303F
            or 0xFF00 <= code <= 0xFFEF
            or 0x3400 <= code <= 0x4DBF
        ):
            w += 1.02 * font_size
        elif ch.isspace():
            w += 0.32 * font_size
        elif ch.isupper():
            w += 0.64 * font_size
        else:
            w += 0.54 * font_size
    return w


class DeckKit:
    """Theme-locked SVG component builder for 1280x720 PPT Agent slides."""

    def __init__(
        self,
        theme_id: str,
        chapters: list[str] | None = None,
        tokens_path: Path | None = None,
        themes_path: Path | None = None,
    ) -> None:
        if tokens_path and tokens_path.exists():
            self.theme = json.loads(tokens_path.read_text(encoding="utf-8"))
        else:
            self.theme = get_theme(theme_id, themes_path)
        self.theme_id = self.theme.get("id", theme_id)
        self.mode = self.theme.get("mode", "light")
        self.is_dark = self.mode == "dark"
        self.tok: dict[str, str] = self.theme["tokens"]
        self.typo: dict[str, Any] = self.theme["typography"]
        self.geom: dict[str, Any] = self.theme["geometry"]
        self.chart_cycle: list[str] = self.theme.get("chart_cycle", [])
        self.font_sans: str = self.typo["font_sans"]
        self.font_mono: str = self.typo["font_mono"]
        self.chapters: list[str] = list(chapters or [])

        # Semantic convenience colors
        self.pill_fg_on_accent: str = self.tok["canvas_bg"] if self.is_dark else "#FFFFFF"
        self.inline_highlight: str = (
            self.tok["accent_secondary"] if self.is_dark else self.tok["accent_primary"]
        )
        self.kpi_color: str = (
            self.tok["accent_secondary"] if self.is_dark else self.tok["accent_primary"]
        )

    def resolve_color(self, key: str) -> str:
        if key.startswith("#"):
            return key
        mapping = {
            "primary": self.tok["accent_primary"],
            "secondary": self.tok["accent_secondary"],
            "tertiary": self.tok["accent_tertiary"],
            "gold": self.tok["accent_secondary"],
            "cyan": self.tok["accent_primary"],
            "positive": self.tok["semantic_positive"],
            "warning": self.tok["semantic_warning"],
            "negative": self.tok["semantic_negative"],
            "muted": self.tok["text_muted"],
            "text": self.tok["text_primary"],
        }
        return mapping.get(key.lower(), self.tok.get(key, self.inline_highlight))

    @staticmethod
    def img_data_uri(path: Path) -> str:
        ext = path.suffix.lower().lstrip(".")
        mime = "jpeg" if ext in ("jpg", "jpeg") else "png"
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:image/{mime};base64,{b64}"

    def svg_wrap(self, body: str, defs: str = "", bg: str | None = None) -> str:
        canvas = bg or self.tok["canvas_bg"]
        defs_block = f"  <defs>\n{defs}\n  </defs>\n" if defs.strip() else ""
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            'viewBox="0 0 1280 720" width="1280" height="720">\n'
            f"{defs_block}"
            f'  <rect x="0" y="0" width="1280" height="720" fill="{canvas}"/>\n'
            f"{body}\n"
            "</svg>\n"
        )

    # ------------------------------------------------------------------
    # 1. Two-Level Header Navigation
    # ------------------------------------------------------------------
    def nav_header(
        self,
        page_title: str,
        active_chapter_idx: int,
        sub_tabs: list[str] | None = None,
        active_sub_idx: int | None = None,
        subtitle: str | None = None,
        chapters: list[str] | None = None,
        chapter_no: str | None = None,
    ) -> str:
        """Render a single-line or two-level top header navigation bar.

        - Level 1 (y=16..58): left accent bar + optional chapter_no + page_title; right chapter nav (`data-role="nav-item"`).
        - Level 2 (y=64..96, optional): sub-tabs breadcrumb (`data-role="nav-sub"`) or single subtitle (`data-role="nav-subtitle"`).
        Content safe top: y=92 (single-level) or y=108 (two-level).
        """
        ch_list = chapters if chapters is not None else self.chapters
        has_level2 = bool(sub_tabs or subtitle)
        title_y = 44 if has_level2 else 49
        bar_y = 18 if has_level2 else 23
        bar_h = 30
        pill_y = 17 if has_level2 else 22
        pill_h = 32 if has_level2 else 34
        nav_text_y = 38 if has_level2 else 44
        div_y = 60 if has_level2 else 72
        title_color = self.tok["text_primary"] if self.is_dark else self.tok["accent_primary"]

        parts: list[str] = [
            f'  <rect x="48" y="{bar_y}" width="6" height="{bar_h}" rx="3" fill="{self.tok["accent_primary"]}"/>'
        ]
        title_x = 64
        if chapter_no:
            parts.append(
                f'  <text x="{title_x}" y="{title_y}" font-family="{self.font_sans}" '
                f'font-size="26" font-weight="700" fill="{self.tok["accent_secondary"]}">{escape(chapter_no)}</text>'
            )
            title_x += int(round(estimate_width(chapter_no, 26) + 12))

        nav_start_x = 1232
        if ch_list:
            n = len(ch_list)
            slot_w = 110 if n <= 4 else 102
            gap = 10 if n <= 4 else 8
            total_w = n * slot_w + (n - 1) * gap
            nav_start_x = 1232 - total_w

        avail_title_w = max(nav_start_x - title_x - 24, 260)
        title_fs = 26
        while title_fs > 21 and estimate_width(page_title, title_fs) > avail_title_w:
            title_fs -= 1

        parts.append(
            f'  <text x="{title_x}" y="{title_y}" font-family="{self.font_sans}" '
            f'font-size="{title_fs}" font-weight="700" fill="{title_color}">{escape(page_title)}</text>'
        )

        # Right horizontal chapter nav
        if ch_list:
            n = len(ch_list)
            slot_w = 110 if n <= 4 else 102
            gap = 10 if n <= 4 else 8
            start_x = nav_start_x
            for i, ch in enumerate(ch_list):
                cx = start_x + i * (slot_w + gap)
                if i == active_chapter_idx:
                    parts.append(
                        f'  <rect x="{cx}" y="{pill_y}" width="{slot_w}" height="{pill_h}" rx="{pill_h // 2}" fill="{self.tok["accent_primary"]}"/>\n'
                        f'  <text x="{cx + slot_w // 2}" y="{nav_text_y}" text-anchor="middle" '
                        f'data-role="nav-item" data-active="true" font-family="{self.font_sans}" '
                        f'font-size="15" font-weight="700" fill="{self.pill_fg_on_accent}">{escape(ch)}</text>'
                    )
                else:
                    parts.append(
                        f'  <text x="{cx + slot_w // 2}" y="{nav_text_y}" text-anchor="middle" '
                        f'data-role="nav-item" font-family="{self.font_sans}" '
                        f'font-size="15" font-weight="700" fill="{self.tok["text_muted"]}">{escape(ch)}</text>'
                    )

        parts.append(
            f'  <line x1="48" y1="{div_y}" x2="1232" y2="{div_y}" '
            f'stroke="{self.tok["accent_primary"]}" stroke-width="1.6"/>'
        )

        # Level 2: sub-tabs breadcrumb or single subtitle
        active_ch_name = ch_list[active_chapter_idx] if (ch_list and 0 <= active_chapter_idx < len(ch_list)) else ""
        if sub_tabs:
            cur_x = 64
            sub_y = 85
            for j, tab in enumerate(sub_tabs):
                is_act = (active_sub_idx == j)
                tw = int(round(estimate_width(tab, 15)))
                col = self.tok["accent_secondary"] if (is_act and self.is_dark) else (
                    self.tok["accent_primary"] if is_act else self.tok["text_muted"]
                )
                wt = "700" if is_act else "400"
                act_attr = ' data-active="true"' if is_act else ""
                ch_attr = f' data-chapter="{escape(active_ch_name)}"' if active_ch_name else ""
                parts.append(
                    f'  <text x="{cur_x}" y="{sub_y}" data-role="nav-sub"{act_attr}{ch_attr} '
                    f'font-family="{self.font_sans}" font-size="15" font-weight="{wt}" fill="{col}">{escape(tab)}</text>'
                )
                if is_act:
                    parts.append(
                        f'  <rect x="{cur_x}" y="{sub_y + 6}" width="{tw}" height="3" rx="1.5" fill="{col}"/>'
                    )
                cur_x += tw + 16
                if j < len(sub_tabs) - 1:
                    parts.append(
                        f'  <text x="{cur_x}" y="{sub_y}" font-family="{self.font_sans}" '
                        f'font-size="14" fill="{self.tok["border"]}">|</text>'
                    )
                    cur_x += 20
            parts.append(
                f'  <line x1="48" y1="96" x2="1232" y2="96" stroke="{self.tok["border"]}" stroke-width="1.0" stroke-opacity="0.6"/>'
            )
        elif subtitle:
            parts.append(
                f'  <text x="64" y="85" data-role="nav-subtitle" font-family="{self.font_sans}" '
                f'font-size="15" font-weight="700" fill="{self.tok["text_secondary"]}">{escape(subtitle)}</text>'
            )
            parts.append(
                f'  <line x1="48" y1="96" x2="1232" y2="96" stroke="{self.tok["border"]}" stroke-width="1.0" stroke-opacity="0.6"/>'
            )

        return "\n".join(parts)

    # ------------------------------------------------------------------
    # 2. 4-Part KPI Anatomy (Prefix + Giant Number + Unit + Label)
    # ------------------------------------------------------------------
    def kpi_inline(
        self,
        x: int,
        y: int,
        value: str,
        prefix: str = "",
        unit: str = "",
        accent: str | None = None,
        value_size: int = 48,
        small_size: int = 18,
        anchor: str = "start",
    ) -> str:
        """Render a single-line mixed-size KPI: [small prefix] + [GIANT NUMBER] + [small unit]."""
        num_col = self.resolve_color(accent) if accent else self.kpi_color
        meta_col = self.tok["text_secondary"]
        spans: list[str] = []
        if prefix:
            spans.append(
                f'<tspan font-size="{small_size}" font-weight="700" fill="{meta_col}">{escape(prefix)} </tspan>'
            )
        spans.append(
            f'<tspan font-size="{value_size}" font-weight="700" fill="{num_col}">{escape(value)}</tspan>'
        )
        if unit:
            spans.append(
                f'<tspan font-size="{small_size}" font-weight="700" fill="{meta_col}"> {escape(unit)}</tspan>'
            )
        return (
            f'  <text x="{x}" y="{y}" text-anchor="{anchor}" data-role="kpi" '
            f'font-family="{self.font_sans}" font-size="{value_size}" font-weight="700" fill="{num_col}">'
            f'{"".join(spans)}</text>'
        )

    def kpi_card(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        value: str,
        label: str,
        prefix: str = "",
        unit: str = "",
        sublabel: str = "",
        accent: str | None = None,
        value_size: int = 54,
        style: str = "solid",
    ) -> str:
        """Render a complete KPI card with 4-part anatomy: prefix / giant number / unit / label."""
        num_col = self.resolve_color(accent) if accent else self.kpi_color
        r = int(self.geom.get("card_radius", 14))
        bg = self.tok["card_highlight_bg"] if style == "highlight" else (
            self.tok["card_alt_bg"] if style == "alt" else self.tok["card_bg"]
        )
        bd = num_col if style == "highlight" else self.tok["border"]
        cx = x + w // 2
        val_y = y + int(h * 0.44) + 10
        lbl_y = val_y + 34
        parts = [
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>',
            f'  <rect x="{x + 18}" y="{y}" width="{w - 36}" height="4" rx="2" fill="{num_col}"/>',
            self.kpi_inline(cx, val_y, value=value, prefix=prefix, unit=unit, accent=num_col, value_size=value_size, small_size=20, anchor="middle"),
            f'  <text x="{cx}" y="{lbl_y}" text-anchor="middle" font-family="{self.font_sans}" '
            f'font-size="20" font-weight="700" fill="{self.tok["text_primary"]}">{escape(label)}</text>',
        ]
        if sublabel:
            parts.append(
                f'  <text x="{cx}" y="{lbl_y + 27}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="16" fill="{self.tok["text_secondary"]}">{escape(sublabel)}</text>'
            )
        return "\n".join(parts)

    # ------------------------------------------------------------------
    # 3. Inline Keyword-Highlighted Reflowable Rich Text
    # ------------------------------------------------------------------
    def _parse_inline_runs(
        self,
        text: str,
        default_fill: str,
        highlight_color: str,
        default_bold: bool,
        bold_highlight: bool,
    ) -> list[dict[str, Any]]:
        runs: list[dict[str, Any]] = []
        pos = 0
        for m in INLINE_TOKEN_RE.finditer(text):
            if m.start() > pos:
                clean = text[pos:m.start()].replace("`", "")
                if clean:
                    runs.append({"text": clean, "fill": default_fill, "bold": default_bold})
            if m.group(1) is not None:
                clean = m.group(1).replace("`", "")
                if clean:
                    runs.append({"text": clean, "fill": highlight_color, "bold": bold_highlight})
            else:
                col_key, inner = m.group(2), m.group(3).replace("`", "")
                if inner:
                    runs.append({"text": inner, "fill": self.resolve_color(col_key), "bold": bold_highlight})
            pos = m.end()
        if pos < len(text):
            clean = text[pos:].replace("`", "")
            if clean:
                runs.append({"text": clean, "fill": default_fill, "bold": default_bold})
        return [r for r in runs if r["text"]]

    def _wrap_runs(self, runs: list[dict[str, Any]], box_w: float, font_size: float) -> list[list[dict[str, Any]]]:
        """Token-aware wrap preserving number+unit, intervals, and ASCII identifiers (plus CJK 避头点)."""
        no_line_start = set("，。、；：！？）》】%‰")
        token_re = re.compile(
            r"\n|\[[^\]\n]+\](?:\s*(?:m/s|rad/s|m|s|rad|Hz|mm|%))?"
            r"|[A-Za-z]\([^)\n]+\)(?:\s*=\s*0)?"
            r"|(?:[><=≥≤−]+\s*)?\d+(?:\.\d+)?(?:\s*(?:m/s|rad/s|m|s|rad|Hz|mm|%|×))?"
            r"|[A-Za-z0-9_./+\-−≤≥∈~()]+|\s+|."
        )
        lines: list[list[dict[str, Any]]] = [[]]
        cur_w = 0.0
        for run in runs:
            buf = ""
            for tok in token_re.findall(run["text"]):
                if tok == "\n":
                    if buf:
                        lines[-1].append({"text": buf, "fill": run["fill"], "bold": run["bold"]})
                        buf = ""
                    lines.append([])
                    cur_w = 0.0
                    continue
                tw = estimate_width(tok, font_size) * (1.06 if run["bold"] else 1.0)
                is_no_start = len(tok) == 1 and tok in no_line_start
                if cur_w + tw > box_w and (buf or lines[-1]) and not is_no_start:
                    if buf:
                        lines[-1].append({"text": buf, "fill": run["fill"], "bold": run["bold"]})
                        buf = ""
                    lines.append([])
                    cur_w = 0.0
                    if tok.isspace():
                        continue
                buf += tok
                cur_w += tw
            if buf:
                lines[-1].append({"text": buf, "fill": run["fill"], "bold": run["bold"]})
        return [ln for ln in lines if ln]

    def rich_text(
        self,
        x: int,
        y: int,
        text: str,
        box_w: int,
        font_size: int = 18,
        line_h: int = 29,
        fill: str | None = None,
        highlight_color: str | None = None,
        default_bold: bool = False,
        bold_highlight: bool = True,
        flow: str = "paragraph",
        anchor: str = "start",
    ) -> str:
        """Render multi-line reflowable text with inline `**keyword**` or `{color:keyword}` highlights."""
        base_fill = fill or self.tok["text_secondary"]
        hi_col = self.resolve_color(highlight_color) if highlight_color else self.inline_highlight
        runs = self._parse_inline_runs(text, base_fill, hi_col, default_bold, bold_highlight)
        wrapped = self._wrap_runs(runs, float(box_w), float(font_size))

        tspans: list[str] = []
        for idx, ln in enumerate(wrapped):
            dy = 0 if idx == 0 else line_h
            for r_idx, r in enumerate(ln):
                attrs: list[str] = []
                if r_idx == 0:
                    attrs.append(f'x="{x}"')
                    attrs.append(f'dy="{dy}"')
                if r["fill"] != base_fill:
                    attrs.append(f'fill="{r["fill"]}"')
                if r["bold"] != default_bold:
                    attrs.append(f'font-weight="{"700" if r["bold"] else "400"}"')
                attr_str = (" " + " ".join(attrs)) if attrs else ""
                tspans.append(f"<tspan{attr_str}>{escape(r['text'])}</tspan>")

        wt_attr = ' font-weight="700"' if default_bold else ""
        anc_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        return (
            f'  <text x="{x}" y="{y}"{anc_attr} data-flow="{flow}" data-box-w="{box_w}" '
            f'font-family="{self.font_sans}" font-size="{font_size}"{wt_attr} fill="{base_fill}">'
            f'{"".join(tspans)}</text>'
        )

    # ------------------------------------------------------------------
    # 4. Cards, Pills, Transition Arrow & Takeaway Banner
    # ------------------------------------------------------------------
    def pill(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        label: str,
        bg: str | None = None,
        border: str | None = None,
        fg: str | None = None,
        font_size: int = 15,
    ) -> str:
        bg_c = self.resolve_color(bg) if bg else self.tok["accent_soft"]
        bd_c = self.resolve_color(border) if border else self.tok["accent_primary"]
        fg_c = self.resolve_color(fg) if fg else self.tok["accent_primary"]
        return (
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{bg_c}" stroke="{bd_c}" stroke-width="1.2"/>\n'
            f'  <text x="{x + w // 2}" y="{y + h // 2 + 5}" text-anchor="middle" '
            f'font-family="{self.font_sans}" font-size="{font_size}" font-weight="700" fill="{fg_c}">{escape(label)}</text>'
        )

    def bento_card(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        title: str | None = None,
        badge: str | None = None,
        style: str = "solid",
        radius: int | None = None,
        accent: str | None = None,
    ) -> str:
        """Render a Bento card container (`style`: solid | alt | highlight | pain | dashed)."""
        r = radius if radius is not None else int(self.geom.get("card_radius", 14))
        acc = self.resolve_color(accent) if accent else self.tok["accent_primary"]
        dash_attr = ""
        if style == "pain":
            bg = self.tok["card_alt_bg"]
            bd = self.tok["semantic_negative"]
            bd_w = "1.6"
            dash_attr = ' stroke-dasharray="6,4"'
            title_c = self.tok["semantic_negative"]
        elif style == "dashed":
            bg = self.tok["card_bg"]
            bd = acc
            bd_w = "1.4"
            dash_attr = ' stroke-dasharray="6,4"'
            title_c = self.tok["text_primary"]
        elif style == "highlight":
            bg = self.tok["card_highlight_bg"]
            bd = acc
            bd_w = "1.6"
            title_c = self.tok["text_primary"]
        elif style == "alt":
            bg = self.tok["card_alt_bg"]
            bd = self.tok["border"]
            bd_w = "1.2"
            title_c = self.tok["text_primary"]
        else:
            bg = self.tok["card_bg"]
            bd = self.tok["border"]
            bd_w = "1.2"
            title_c = self.tok["text_primary"]

        parts = [
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{bg}" stroke="{bd}" stroke-width="{bd_w}"{dash_attr}/>'
        ]
        if style == "highlight":
            parts.append(f'  <rect x="{x + 16}" y="{y}" width="{w - 32}" height="4" rx="2" fill="{acc}"/>')
        badge_bx = x + w - 20
        badge_svg = ""
        if badge:
            bw = max(92, int(round(estimate_width(badge, 15) + 30)))
            badge_bx = x + w - bw - 20
            b_bg = self.tok["semantic_negative"] if style == "pain" else self.tok["accent_soft"]
            b_fg = "#FFFFFF" if style == "pain" else acc
            b_bd = self.tok["semantic_negative"] if style == "pain" else acc
            badge_svg = self.pill(badge_bx, y + 16, bw, 32, badge, bg=b_bg, border=b_bd, fg=b_fg, font_size=15)
        if title:
            avail_ct_w = max(badge_bx - (x + 24) - (16 if badge else 4), 120)
            ct_fs = 23
            while ct_fs > 18 and estimate_width(title, ct_fs) > avail_ct_w:
                ct_fs -= 1
            parts.append(
                f'  <text x="{x + 24}" y="{y + 40}" font-family="{self.font_sans}" '
                f'font-size="{ct_fs}" font-weight="700" fill="{title_c}">{escape(title)}</text>'
            )
        if badge_svg:
            parts.append(badge_svg)
        return "\n".join(parts)

    def upgrade_arrow(
        self,
        x: int,
        y: int,
        w: int = 52,
        h: int = 44,
        label: str = "升级",
        color: str | None = None,
    ) -> str:
        """Horizontal chevron/arrow bridge between pain-point and solution columns."""
        col = self.resolve_color(color) if color else self.tok["accent_primary"]
        mid_y = y + h // 2
        shaft_h = max(14, int(h * 0.44))
        sy1 = mid_y - shaft_h // 2
        sy2 = mid_y + shaft_h // 2
        head_x = x + int(w * 0.58)
        pts = f"{x},{sy1} {head_x},{sy1} {head_x},{y} {x + w},{mid_y} {head_x},{y + h} {head_x},{sy2} {x},{sy2}"
        parts = [f'  <polygon points="{pts}" fill="{col}"/>']
        if label:
            parts.append(
                f'  <text x="{x + w // 2}" y="{y + h + 22}" text-anchor="middle" '
                f'font-family="{self.font_sans}" font-size="14" font-weight="700" fill="{col}">{escape(label)}</text>'
            )
        return "\n".join(parts)

    def takeaway_banner(
        self,
        content: str | list[tuple[str, str]],
        y: int = 656,
        h: int = 64,
        font_size: int = 21,
    ) -> str:
        """Bottom full-width conclusion takeaway bar.
        Accepts either a rich-markup string ('用**柔性干电极**提速**30倍**') or list[(text, color)].
        """
        if self.is_dark:
            bg = self.tok["card_highlight_bg"]
            base_fg = self.tok["text_primary"]
            hi_fg = self.tok["accent_secondary"]
            top_line = f'  <line x1="0" y1="{y}" x2="1280" y2="{y}" stroke="{self.tok["accent_primary"]}" stroke-width="2.0"/>\n'
        else:
            bg = self.tok["accent_primary"]
            base_fg = "#FFFFFF"
            hi_fg = "#F2C94C"
            top_line = ""

        if isinstance(content, str):
            runs = self._parse_inline_runs(content, base_fg, hi_fg, True, True)
            spans = "".join(
                f'<tspan fill="{r["fill"]}" font-weight="700">{escape(r["text"])}</tspan>' for r in runs
            )
        else:
            spans = "".join(
                f'<tspan fill="{self.resolve_color(col)}" font-weight="700">{escape(txt)}</tspan>'
                for txt, col in content
            )

        return (
            f'  <rect x="0" y="{y}" width="1280" height="{h}" fill="{bg}"/>\n'
            f"{top_line}"
            f'  <text x="640" y="{y + h // 2 + 8}" text-anchor="middle" data-role="takeaway-banner" '
            f'font-family="{self.font_sans}" font-size="{font_size}" font-weight="700" fill="{base_fg}">{spans}</text>'
        )

    # ------------------------------------------------------------------
    # 5. TOC Banner, Three-Line Table, Math Image & Chart Slot
    # ------------------------------------------------------------------
    def toc_banner(
        self,
        items: list[tuple[str, str]] | list[tuple[str, str, str]],
        title: str = "目录",
        subtitle: str = "CONTENTS",
        project_desc: str = "",
    ) -> str:
        """Left diagonal-anchor polygon + right numbered horizontal bars (4-5 chapters) with optional right tag."""
        left_bg = self.tok["card_highlight_bg"] if self.is_dark else self.tok["accent_soft"]
        title_c = self.tok["text_primary"] if self.is_dark else self.tok["accent_primary"]
        sub_fs = 26
        while sub_fs > 16 and estimate_width(subtitle, sub_fs) > 280:
            sub_fs -= 1
        parts = [
            f'  <polygon points="0,0 390,0 456,720 0,720" fill="{left_bg}"/>',
            f'  <rect x="52" y="206" width="60" height="6" rx="3" fill="{self.tok["accent_primary"]}"/>',
            f'  <text x="52" y="280" font-family="{self.font_sans}" font-size="60" font-weight="700" fill="{title_c}">{escape(title)}</text>',
            f'  <text x="52" y="328" font-family="{self.font_sans}" font-size="{sub_fs}" font-weight="700" fill="{self.tok["accent_secondary"]}">{escape(subtitle)}</text>',
        ]
        if project_desc:
            parts.append(self.rich_text(52, 392, project_desc, box_w=324, font_size=20, line_h=32))

        n = len(items)
        bar_h = 104 if n <= 4 else 86
        gap = 24 if n <= 4 else 18
        total_h = n * bar_h + (n - 1) * gap
        start_y = (720 - total_h) // 2
        for i, item in enumerate(items):
            ch_name = item[0]
            ch_desc = item[1]
            ch_tag = item[2] if len(item) >= 3 else ""
            by = start_y + i * (bar_h + gap)
            num_str = f"{i + 1:02d}"
            parts.append(
                f'  <rect x="496" y="{by}" width="724" height="{bar_h}" rx="16" '
                f'fill="{self.tok["card_bg"]}" stroke="{self.tok["border"]}" stroke-width="1.3"/>\n'
                f'  <rect x="514" y="{by + (bar_h - 64) // 2}" width="64" height="64" rx="14" fill="{self.tok["accent_primary"]}"/>\n'
                f'  <text x="546" y="{by + bar_h // 2 + 9}" text-anchor="middle" font-family="{self.font_sans}" '
                f'font-size="24" font-weight="700" fill="{self.pill_fg_on_accent}">{num_str}</text>\n'
                f'  <text x="602" y="{by + bar_h // 2 - 6}" font-family="{self.font_sans}" '
                f'font-size="25" font-weight="700" fill="{self.tok["text_primary"]}">{escape(ch_name)}</text>\n'
                f'  <text x="602" y="{by + bar_h // 2 + 26}" font-family="{self.font_sans}" '
                f'font-size="19" fill="{self.tok["text_secondary"]}">{escape(ch_desc)}</text>'
            )
            if ch_tag:
                tw = max(116, int(round(estimate_width(ch_tag, 15) + 32)))
                tx = 1220 - tw - 20
                parts.append(
                    self.pill(
                        tx,
                        by + (bar_h - 34) // 2,
                        tw,
                        34,
                        ch_tag,
                        bg=self.tok["accent_soft"],
                        border=self.tok["border"],
                        fg=self.tok["accent_primary"],
                        font_size=15,
                    )
                )
        return "\n".join(parts)

    def three_line_table(
        self,
        x: int,
        y: int,
        w: int,
        headers: list[str],
        rows: list[list[str]],
        col_widths: list[int] | None = None,
        highlight_row: int | None = None,
        row_h: int = 46,
        header_h: int = 44,
        font_size: int = 16,
    ) -> str:
        """Render a publication-grade academic three-line table with optional winning-row highlight."""
        ncols = len(headers)
        if col_widths is None:
            cw = w // ncols
            col_widths = [cw] * (ncols - 1) + [w - cw * (ncols - 1)]

        col_xs: list[int] = []
        cx = x
        for cw in col_widths:
            col_xs.append(cx)
            cx += cw

        parts: list[str] = [
            f'  <line x1="{x}" y1="{y}" x2="{x + w}" y2="{y}" stroke="{self.tok["accent_primary"]}" stroke-width="2.2"/>'
        ]
        # Header cells
        for j, htxt in enumerate(headers):
            tx = col_xs[j] + (14 if j == 0 else col_widths[j] // 2)
            anc = "start" if j == 0 else "middle"
            parts.append(
                f'  <text x="{tx}" y="{y + header_h // 2 + 6}" text-anchor="{anc}" '
                f'font-family="{self.font_sans}" font-size="{font_size}" font-weight="700" '
                f'fill="{self.tok["accent_primary"]}">{escape(htxt)}</text>'
            )
        parts.append(
            f'  <line x1="{x}" y1="{y + header_h}" x2="{x + w}" y2="{y + header_h}" '
            f'stroke="{self.tok["accent_primary"]}" stroke-width="1.2"/>'
        )

        # Body rows
        cur_y = y + header_h
        for i, row in enumerate(rows):
            is_hi = (highlight_row == i)
            if is_hi:
                parts.append(
                    f'  <rect x="{x}" y="{cur_y + 2}" width="{w}" height="{row_h - 4}" rx="6" '
                    f'fill="{self.tok["card_highlight_bg"]}" stroke="{self.tok["accent_primary"]}" stroke-width="1.4"/>'
                )
            elif i % 2 == 1:
                parts.append(
                    f'  <rect x="{x}" y="{cur_y}" width="{w}" height="{row_h}" fill="{self.tok["card_alt_bg"]}" fill-opacity="0.55"/>'
                )
            for j, cell in enumerate(row):
                tx = col_xs[j] + (14 if j == 0 else col_widths[j] // 2)
                anc = "start" if j == 0 else "middle"
                col = self.tok["accent_secondary"] if (is_hi and j > 0 and self.is_dark) else (
                    self.tok["text_primary"] if (is_hi or j == 0) else self.tok["text_secondary"]
                )
                wt = "700" if (is_hi or j == 0) else "400"
                sub_lines = cell.split("\n")
                if len(sub_lines) > 1:
                    lh = font_size + 4
                    start_y = cur_y + row_h // 2 - ((len(sub_lines) - 1) * lh) // 2 + 5
                    spans = "".join(
                        f'<tspan x="{tx}" dy="{0 if k == 0 else lh}">{escape(sl)}</tspan>'
                        for k, sl in enumerate(sub_lines)
                    )
                    parts.append(
                        f'  <text x="{tx}" y="{start_y}" text-anchor="{anc}" '
                        f'font-family="{self.font_sans}" font-size="{font_size}" font-weight="{wt}" '
                        f'fill="{col}">{spans}</text>'
                    )
                else:
                    parts.append(
                        f'  <text x="{tx}" y="{cur_y + row_h // 2 + 6}" text-anchor="{anc}" '
                        f'font-family="{self.font_sans}" font-size="{font_size}" font-weight="{wt}" '
                        f'fill="{col}">{escape(cell)}</text>'
                    )
            cur_y += row_h

        parts.append(
            f'  <line x1="{x}" y1="{cur_y}" x2="{x + w}" y2="{cur_y}" stroke="{self.tok["accent_primary"]}" stroke-width="2.2"/>'
        )
        return "\n".join(parts)

    def math_img(
        self,
        x: int,
        y: int,
        max_w: int,
        max_h: int,
        img_path: Path,
        align: str = "center",
    ) -> str:
        """Embed a STIX math PNG preserving exact aspect ratio inside (x, y, max_w, max_h)."""
        with Image.open(img_path) as im:
            iw, ih = im.size
        scale = min(max_w / max(iw, 1), max_h / max(ih, 1))
        fw = int(round(iw * scale))
        fh = int(round(ih * scale))
        fx = x + (max_w - fw) // 2 if align == "center" else (x + max_w - fw if align == "right" else x)
        fy = y + (max_h - fh) // 2
        uri = self.img_data_uri(img_path)
        return (
            f'  <image x="{fx}" y="{fy}" width="{fw}" height="{fh}" '
            f'preserveAspectRatio="xMidYMid meet" xlink:href="{uri}"/>'
        )

    def chart_slot(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        preview_png: Path,
        chart_spec_rel: str,
    ) -> str:
        """Embed preview chart PNG + data-chart-spec so build_pptx.py compiles a native editable Chart."""
        uri = self.img_data_uri(preview_png)
        return (
            f'  <image x="{x}" y="{y}" width="{w}" height="{h}" '
            f'data-chart-spec="{escape(chart_spec_rel)}" '
            f'preserveAspectRatio="xMidYMid meet" xlink:href="{uri}"/>'
        )
