#!/usr/bin/env python3
"""v1.2 Closed-Loop Demo Builder — Showcases ALL v1.2 Upgrades:
- Single-line top 4-chapter navigation bar (data-role="nav-item" cross-slide verified)
- Bottom full-width conclusion takeaway banners (zero cluttered footer notes)
- Left pain-point -> Right solution narrative split
- Native editable SciencePlots PPTX chart + STIX mathematical formula via render_math.py
- Native academic three-line capability comparison table
- Unified pills, reflowable paragraphs, and real PowerPoint/WPS COM visual QA
"""

from __future__ import annotations

import base64
import json
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "ppt-agent" / "scripts"))
from render_math import render_expr

TOKENS = json.loads((DEMO_DIR / "05_design_tokens.json").read_text(encoding="utf-8"))
TOK = TOKENS["tokens"]
TYPO = TOKENS["typography"]
FONT_SANS = TYPO["font_sans"]
FONT_MONO = TYPO["font_mono"]

NAV_CHAPTERS = ["痛点破局", "五阶流水线", "锁色与公式", "编译与交付"]


def generate_isometric_hero(out_path: Path) -> None:
    """Seamless #0B1020 full-bleed floating isometric Bento architectural visual."""
    fig, ax = plt.subplots(figsize=(6.0, 6.0), dpi=200)
    bg = TOK["canvas_bg"]
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(-5.1, 5.1)
    ax.set_ylim(-4.8, 5.2)
    ax.set_aspect("equal")
    ax.axis("off")

    for r, a, c in [
        (4.3, 0.05, TOK["accent_primary"]),
        (2.9, 0.08, TOK["accent_primary"]),
        (1.8, 0.07, TOK["accent_tertiary"]),
    ]:
        ax.add_patch(Circle((0.0, 0.2), r, facecolor=c, edgecolor="none", alpha=a, zorder=0))

    cos30 = math.cos(math.radians(30))
    sin30 = math.sin(math.radians(30))

    def iso(x: float, y: float, z: float) -> tuple[float, float]:
        return ((x - y) * cos30, (x + y) * sin30 + z)

    for i in range(-4, 5):
        p1, p2 = iso(i, -4, -0.35), iso(i, 4, -0.35)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=TOK["border"], lw=0.7, alpha=0.45, zorder=1)
        q1, q2 = iso(-4, i, -0.35), iso(4, i, -0.35)
        ax.plot([q1[0], q2[0]], [q1[1], q2[1]], color=TOK["border"], lw=0.7, alpha=0.45, zorder=1)

    def draw_prism(
        x0: float, y0: float, z0: float,
        dx: float, dy: float, dz: float,
        top_c: str, left_c: str, right_c: str,
        edge_c: str, z_order: int = 5, lw: float = 1.15,
    ) -> None:
        p000 = iso(x0, y0, z0)
        p100 = iso(x0 + dx, y0, z0)
        p110 = iso(x0 + dx, y0 + dy, z0)
        p010 = iso(x0, y0 + dy, z0)
        p001 = iso(x0, y0, z0 + dz)
        p101 = iso(x0 + dx, y0, z0 + dz)
        p111 = iso(x0 + dx, y0 + dy, z0 + dz)
        p011 = iso(x0, y0 + dy, z0 + dz)
        ax.add_patch(Polygon([p000, p010, p011, p001], closed=True, facecolor=left_c, edgecolor=edge_c, lw=lw, zorder=z_order))
        ax.add_patch(Polygon([p000, p100, p101, p001], closed=True, facecolor=right_c, edgecolor=edge_c, lw=lw, zorder=z_order))
        ax.add_patch(Polygon([p001, p101, p111, p011], closed=True, facecolor=top_c, edgecolor=edge_c, lw=lw, zorder=z_order + 1))

    blocks = [
        (1.1, 1.1, 0.0, 2.0, 2.0, 0.45, "#1E2D4D", "#121B30", "#17233C", TOK["border"], 4),
        (-1.4, 1.3, 0.0, 2.1, 1.8, 0.65, "#1D324D", "#122136", "#162A44", TOK["accent_primary"], 6),
        (1.3, -1.4, 0.0, 1.8, 2.1, 0.85, "#23314F", "#151E34", "#1B2742", TOK["border"], 7),
        (-0.85, -0.85, 0.25, 1.8, 1.8, 2.15, "#1E4B68", "#112E45", "#163B57", TOK["accent_primary"], 10),
        (-0.65, -0.65, 2.65, 1.4, 1.4, 0.28, TOK["accent_primary"], "#1E84AD", "#27A2CF", "#88DDFF", 14),
        (-2.6, -1.2, 0.1, 1.4, 2.0, 1.05, "#14494A", "#0E3236", "#113E42", TOK["accent_tertiary"], 12),
        (-0.8, -2.7, 0.15, 2.0, 1.4, 1.25, "#5A3826", "#3A2319", "#4A2D1F", TOK["accent_secondary"], 13),
        (-0.45, -2.35, 1.62, 1.2, 0.8, 0.22, TOK["accent_secondary"], "#B55622", "#CF6429", "#FFAA77", 15),
        (-2.5, -2.6, 0.0, 1.3, 1.1, 0.55, "#1F2C4A", "#131C31", "#18243D", TOK["border"], 16),
    ]
    for b in blocks:
        draw_prism(*b)

    paths = [
        ([iso(-0.3, 2.2, 0.68), iso(-0.3, 0.95, 0.68), iso(-0.3, 0.95, 1.35)], TOK["accent_primary"]),
        ([iso(2.2, -0.3, 0.88), iso(0.95, -0.3, 0.88), iso(0.95, -0.3, 1.5)], TOK["accent_primary"]),
        ([iso(-1.9, -0.2, 1.18), iso(-0.85, -0.2, 1.18)], TOK["accent_tertiary"]),
        ([iso(0.2, -2.0, 1.86), iso(0.2, -0.85, 1.86)], TOK["accent_secondary"]),
    ]
    for pts, col in paths:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color=col, lw=2.3, alpha=0.92, solid_capstyle="round", zorder=18)
        ax.scatter([xs[0], xs[-1]], [ys[0], ys[-1]], s=30, color=col, edgecolors=bg, linewidths=0.8, zorder=19)

    for ang_deg, rad, col in [(28, 3.85, TOK["accent_primary"]), (145, 3.6, TOK["accent_tertiary"]), (315, 3.55, TOK["accent_secondary"])]:
        rad_a = math.radians(ang_deg)
        ax.scatter([math.cos(rad_a) * rad], [math.sin(rad_a) * rad * 0.72 + 0.2], s=34, color=col, zorder=20)

    fig.subplots_adjust(left=0, right=1, top=1, bottom=0)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, facecolor=bg)
    plt.close(fig)


def img_to_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def svg_wrap(body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 720" width="1280" height="720">\n'
        f'  <rect x="0" y="0" width="1280" height="720" fill="{TOK["canvas_bg"]}"/>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def nav_header(page_title: str, active_idx: int) -> str:
    """v1.2 Single-line top header: left concise page title + right 4-chapter nav bar."""
    parts = [
        f'  <rect x="56" y="24" width="6" height="30" rx="3" fill="{TOK["accent_primary"]}"/>',
        f'  <text x="72" y="49" font-family="{FONT_SANS}" font-size="28" font-weight="700" fill="{TOK["text_primary"]}">{escape(page_title)}</text>',
    ]
    start_x = 740
    slot_w = 114
    gap = 10
    for i, ch in enumerate(NAV_CHAPTERS):
        cx = start_x + i * (slot_w + gap)
        if i == active_idx:
            parts.append(
                f'  <rect x="{cx}" y="22" width="{slot_w}" height="34" rx="17" fill="{TOK["accent_primary"]}"/>\n'
                f'  <text x="{cx + slot_w // 2}" y="44" text-anchor="middle" data-role="nav-item" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK["canvas_bg"]}">{escape(ch)}</text>'
            )
        else:
            parts.append(
                f'  <text x="{cx + slot_w // 2}" y="44" text-anchor="middle" data-role="nav-item" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK["text_muted"]}">{escape(ch)}</text>'
            )
    parts.append(f'  <line x1="56" y1="72" x2="1224" y2="72" stroke="{TOK["accent_primary"]}" stroke-width="1.8"/>')
    return "\n".join(parts)


def takeaway_banner(segments: list[tuple[str, str]]) -> str:
    """v1.2 Bottom full-width conclusion takeaway banner (dark theme edition)."""
    spans = "".join(
        f'<tspan fill="{col}" font-weight="700">{escape(txt)}</tspan>' for txt, col in segments
    )
    return (
        f'  <rect x="0" y="656" width="1280" height="64" fill="{TOK["card_highlight_bg"]}"/>\n'
        f'  <line x1="0" y1="656" x2="1280" y2="656" stroke="{TOK["accent_primary"]}" stroke-width="2.0"/>\n'
        f'  <text x="640" y="696" text-anchor="middle" font-family="{FONT_SANS}" font-size="21" font-weight="700" fill="{TOK["text_primary"]}">{spans}</text>'
    )


def paragraph_svg(
    x: int,
    y: int,
    lines: list[str],
    box_w: int,
    font_size: int = 18,
    line_h: int = 29,
    fill: str | None = None,
    weight: str = "400",
    flow: str = "paragraph",
) -> str:
    f_col = fill or TOK["text_secondary"]
    tspans = []
    for idx, ln in enumerate(lines):
        dy = 0 if idx == 0 else line_h
        tspans.append(f'<tspan x="{x}" dy="{dy}">{escape(ln)}</tspan>')
    return (
        f'  <text x="{x}" y="{y}" data-flow="{flow}" data-box-w="{box_w}" '
        f'font-family="{FONT_SANS}" font-size="{font_size}" font-weight="{weight}" fill="{f_col}">'
        f'{"".join(tspans)}</text>'
    )


def keyword_line(
    x: int,
    y: int,
    keyword: str,
    rest: str,
    box_w: int,
    kw_color: str,
    font_size: int = 18,
) -> str:
    return (
        f'  <text x="{x}" y="{y}" data-box-w="{box_w}" font-family="{FONT_SANS}" font-size="{font_size}" fill="{TOK["text_secondary"]}">'
        f'<tspan font-weight="700" fill="{kw_color}">{escape(keyword)}</tspan>{escape(rest)}</text>'
    )


def pill(x: int, y: int, w: int, h: int, label: str, bg: str, border: str, fg: str, font_size: int = 15) -> str:
    return (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h//2}" fill="{bg}" stroke="{border}" stroke-width="1.2"/>\n'
        f'  <text x="{x + w//2}" y="{y + h//2 + 6}" text-anchor="middle" font-family="{FONT_SANS}" font-size="{font_size}" font-weight="700" fill="{fg}">{escape(label)}</text>'
    )


def build_slide_01(hero_uri: str) -> str:
    """SLIDE 01: Open Borderless Keynote Cover."""
    body = f"""  <defs>
    <linearGradient id="topAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{TOK['accent_primary']}"/>
      <stop offset="55%" stop-color="{TOK['accent_tertiary']}"/>
      <stop offset="100%" stop-color="{TOK['accent_secondary']}"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="1280" height="6" fill="url(#topAccent)"/>

  {pill(64, 108, 260, 38, "PPT-AGENT · 闭环工程架构", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'], 15)}

  <text x="64" y="228" data-box-w="610" font-family="{FONT_SANS}" font-size="54" font-weight="700" fill="{TOK['text_primary']}">PPT Agent 工程架构</text>
  <text x="64" y="290" data-box-w="620" font-family="{FONT_SANS}" font-size="25" font-weight="700" fill="{TOK['accent_primary']}">五阶段专家流水线 × SciencePlots 锁色 × 答辩导航</text>

  {paragraph_svg(64, 354, [
      "告别一键套模板、ASCII 伪公式与不可改字的整图盲盒。",
      "集成顶部章节导航、STIX 规范公式、原生可改图表与",
      "PowerPoint / WPS 真机 COM 视觉闭环验收。"
  ], box_w=598, font_size=19, line_h=33, fill=TOK['text_secondary'], flow="paragraph")}

  {pill(64, 492, 178, 40, "顶部导航一致门禁", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}
  {pill(258, 492, 186, 40, "STIX 规范公式引擎", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}
  {pill(460, 492, 200, 40, "WPS / PPT 原生即改", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}

  <rect x="64" y="590" width="44" height="10" rx="3" fill="{TOK['accent_primary']}"/>
  <rect x="116" y="590" width="44" height="10" rx="3" fill="{TOK['accent_secondary']}"/>
  <rect x="168" y="590" width="44" height="10" rx="3" fill="{TOK['accent_tertiary']}"/>
  <rect x="220" y="590" width="44" height="10" rx="3" fill="{TOK['semantic_negative']}"/>
  <text x="64" y="636" font-family="{FONT_MONO}" font-size="14" fill="{TOK['text_muted']}">SKILL: ~/.agents/skills/ppt-agent  ·  OPEN SOURCE  ·  2026</text>

  <image xlink:href="{hero_uri}" href="{hero_uri}" x="716" y="96" width="516" height="516" preserveAspectRatio="xMidYMid meet"/>"""
    return svg_wrap(body)


def build_slide_02() -> str:
    """SLIDE 02: Left Pain Point -> Right Solution Split + Top Nav + Bottom Takeaway Banner."""
    old_items = [
        ("跳过框架：", "单步硬套模板，缺全局目录与章节定位"),
        ("撞色伪公式：", "白底贴图撞色，公式用 ASCII 斜杠凑合"),
        ("元话术泄露：", "页脚堆砌制作过程注解，干扰评委视线"),
        ("整图难改：", "导出即死图，改数字与排版要全页重做"),
    ]
    new_items = [
        ("顶栏导航：", "单行章节进度条跨页锁死，随时知晓位置"),
        ("锁色 + STIX：", "SciencePlots 色轮 + 300 dpi STIX 公式矩阵"),
        ("纯净底栏：", "核心页通栏金句收束，自动拦截过程元话术"),
        ("原生可编辑：", "框字合一、段落回流、双击图表改底层数据"),
    ]

    l_rows = []
    r_rows = []
    for i, (kw, rest) in enumerate(old_items):
        ry = 248 + i * 92
        l_rows.append(
            f'  <rect x="80" y="{ry - 18}" width="4" height="44" rx="2" fill="{TOK["accent_secondary"]}"/>\n'
            + keyword_line(100, ry + 11, kw, rest, box_w=486, kw_color=TOK["accent_secondary"], font_size=18)
        )
    for i, (kw, rest) in enumerate(new_items):
        ry = 248 + i * 92
        r_rows.append(
            f'  <rect x="688" y="{ry - 18}" width="4" height="44" rx="2" fill="{TOK["accent_primary"]}"/>\n'
            + keyword_line(708, ry + 11, kw, rest, box_w=486, kw_color=TOK["accent_primary"], font_size=18)
        )

    body = f"""{nav_header("痛点与范式破局", active_idx=0)}

  <!-- Left Pain-Point Zone -->
  <rect x="56" y="96" width="560" height="536" rx="18" fill="{TOK['canvas_bg']}" stroke="{TOK['accent_secondary']}" stroke-width="1.3" stroke-dasharray="7,5"/>
  {pill(80, 122, 184, 36, "传统一键 AI PPT", "#2B1E21", TOK['accent_secondary'], TOK['accent_secondary'], 15)}
  <text x="80" y="194" data-box-w="508" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_secondary']}">单步黑盒生成，逻辑、视觉与编辑全失控</text>
{"".join(l_rows)}

  <!-- Right Solution Hero Surface -->
  <rect x="652" y="96" width="572" height="536" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.6"/>
  {pill(688, 122, 206, 36, "PPT Agent 工程范式", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'], 15)}
  <text x="688" y="194" data-box-w="510" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">五阶段门禁拆解，低成本拦截每类质量风险</text>
{"".join(r_rows)}

{takeaway_banner([
    ("把内容、版式、锁色与编译彻底解耦，实现 ", TOK["text_primary"]),
    ("零撞色 · 零伪公式 · 100% 原生可改", TOK["accent_primary"]),
    (" 的工程闭环", TOK["text_primary"]),
])}"""
    return svg_wrap(body)


def build_slide_03() -> str:
    """SLIDE 03: 5-Stage Deterministic Pipeline + 3 Anchor Pillars + Top Nav + Bottom Banner."""
    stages = [
        ("01", "需求调研", "01_brief.md", TOK["accent_primary"]),
        ("02", "金字塔大纲", "02_outline", TOK["accent_primary"]),
        ("03", "逐页检索", "03_research", TOK["accent_tertiary"]),
        ("04", "黑白线框", "04_wireframe", TOK["accent_secondary"]),
        ("05", "锁色交付", "deck.pptx", TOK["accent_primary"]),
    ]
    nodes = []
    sx, nw, gap = 56, 208, 32
    for i, (num, name, art, col) in enumerate(stages):
        nx = sx + i * (nw + gap)
        ny = 122
        nodes.append(
            f'  <rect x="{nx}" y="{ny}" width="{nw}" height="156" rx="14" fill="{TOK["card_bg"]}" stroke="{col}" stroke-width="1.4"/>\n'
            f'  <text x="{nx + 22}" y="{ny + 38}" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{col}">STAGE {num}</text>\n'
            f'  <text x="{nx + 22}" y="{ny + 80}" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(name)}</text>\n'
            f'  <rect x="{nx + 22}" y="{ny + 102}" width="{nw - 44}" height="32" rx="8" fill="{TOK["canvas_bg"]}" stroke="{TOK["border"]}"/>\n'
            f'  <text x="{nx + nw//2}" y="{ny + 123}" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" fill="{TOK["text_secondary"]}">{escape(art)}</text>'
        )
        if i < len(stages) - 1:
            ax1 = nx + nw + 6
            ax2 = nx + nw + gap - 8
            ay = ny + 78
            nodes.append(
                f'  <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{TOK["accent_primary"]}" stroke-width="2.2"/>\n'
                f'  <polygon points="{ax2},{ay-6} {ax2+8},{ay} {ax2},{ay+6}" fill="{TOK["accent_primary"]}"/>'
            )

    pillars = [
        ("01", "先定框架后写页", [
            "目录锚点 + 顶部章节导航条统一驱动，",
            "黑白线框提前锁定密度与字数上限。"
        ], TOK["accent_primary"], 56),
        ("02", "图表公式全锁色", [
            "SciencePlots 色轮、实跑原图与 STIX 公式",
            "共用一套 Design Token，彻底零色差。"
        ], TOK["accent_tertiary"], 456),
        ("03", "三重门禁验真机", [
            "静态红线 + 无头 PNG + PowerPoint COM ",
            "实测导图复核，消除跨端兼容盲区。"
        ], TOK["accent_secondary"], 856),
    ]
    pil_svg = []
    for num, head, lines, col, px in pillars:
        pil_svg.append(
            f'  <line x1="{px}" y1="340" x2="{px + 368}" y2="340" stroke="{col}" stroke-width="3"/>\n'
            f'  <text x="{px}" y="406" font-family="{FONT_MONO}" font-size="44" font-weight="700" fill="{col}">{num}</text>\n'
            f'  <text x="{px}" y="458" data-box-w="368" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(head)}</text>\n'
            + paragraph_svg(px, 500, lines, box_w=368, font_size=18, line_h=31, fill=TOK["text_secondary"], flow="paragraph")
        )

    body = f"""{nav_header("五阶段确定性链路", active_idx=1)}

{"".join(nodes)}

{"".join(pil_svg)}

{takeaway_banner([
    ("以 ", TOK["text_primary"]),
    ("5 阶段工程工件 + 3 层自动质检门禁", TOK["accent_primary"]),
    (" 替代盲盒抽卡，让每页汇报都可追溯、可复现", TOK["text_primary"]),
])}"""
    return svg_wrap(body)


def build_slide_04(chart_uri: str, math_uri: str, math_w: int, math_h: int) -> str:
    """SLIDE 04: Native Editable SciencePlots Chart + STIX Formula Proof + Palette Swatches."""
    swatches = [
        ("#33BBEE", "Cyan"),
        ("#EE7733", "Amber"),
        ("#009988", "Teal"),
        ("#EE3377", "Rose"),
        ("#0077BB", "Blue"),
        ("#CCBB44", "Gold"),
    ]
    sw_svg = []
    for i, (hx, name) in enumerate(swatches):
        sx = 828 + i * 66
        sw_svg.append(
            f'  <rect x="{sx}" y="274" width="54" height="34" rx="8" fill="{hx}"/>\n'
            f'  <text x="{sx + 27}" y="328" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TOK["text_secondary"]}">{name}</text>'
        )

    # Fit STIX Delta-E formula cleanly into 368x54 slot
    scale = min(368.0 / math_w, 54.0 / math_h)
    mw, mh = round(math_w * scale, 1), round(math_h * scale, 1)
    mx = round(828 + (396 - mw) / 2.0, 1)
    my = round(374 + (68 - mh) / 2.0, 1)

    body = f"""{nav_header("科学锁色与公式引擎", active_idx=2)}

  <!-- Left 60% Native Editable SciencePlots Chart -->
  <rect x="56" y="96" width="736" height="536" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="84" y="136" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">四维工程能力对照（SciencePlots Paul Tol Vibrant）</text>
  <image data-chart-spec="assets/chart_spec.json" xlink:href="{chart_uri}" href="{chart_uri}" x="76" y="156" width="696" height="456" preserveAspectRatio="xMidYMid meet"/>

  <!-- Right 40% Harmony KPI + Swatches + STIX Formula Box -->
  <text x="828" y="134" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_primary']}">COLOR HARMONY AUDIT</text>
  <text x="828" y="202" font-family="{FONT_SANS}" font-size="54" font-weight="700" fill="{TOK['accent_primary']}">100<tspan font-size="22" fill="{TOK['text_muted']}"> / 100</tspan></text>
  <text x="828" y="244" data-box-w="396" font-family="{FONT_SANS}" font-size="17" fill="{TOK['text_secondary']}">同步 13 套 SciencePlots 色盲友好色轮</text>
{"".join(sw_svg)}

  <!-- STIX Formula Card (render_math.py showcase!) -->
  <rect x="828" y="352" width="396" height="104" rx="12" fill="{TOK['card_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.2"/>
  <text x="846" y="376" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_tertiary']}">STIX MATH · CIE LAB HARMONY METRIC</text>
  <image xlink:href="{math_uri}" href="{math_uri}" x="{mx}" y="{my}" width="{mw}" height="{mh}" preserveAspectRatio="xMidYMid meet"/>

  <text x="828" y="494" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">三层视觉与公式锁色约束</text>
  {keyword_line(828, 534, "原生图表：", "自动同步主题底色与科学色轮", box_w=396, kw_color=TOK['accent_primary'], font_size=17)}
  {keyword_line(828, 572, "STIX 公式：", "上下分式与长括号矩阵零失真", box_w=396, kw_color=TOK['accent_tertiary'], font_size=17)}
  {keyword_line(828, 610, "像素审计：", "拦截暗底白框与 ΔE 越界贴图", box_w=396, kw_color=TOK['accent_secondary'], font_size=17)}

{takeaway_banner([
    ("全套图表、配图与 ", TOK["text_primary"]),
    ("STIX 数学公式", TOK["accent_primary"]),
    (" 共享单一 Design Token，自动通过 ", TOK["text_primary"]),
    ("CIE Lab ΔE 像素级和谐度审计", TOK["accent_secondary"]),
])}"""
    return svg_wrap(body)


def build_slide_05() -> str:
    """SLIDE 05: Native Academic Three-Line Comparison Table + v1.2 Compiler & QA Bento."""
    # Native 3-line table rows on left card (x=80..652, width=572)
    tx0, tw = 80, 572
    ty_head = 176
    t_rows = [
        ("顶栏章节导航", "无", "手动易错", "跨页一致胶囊", False),
        ("数学公式排版", "ASCII 斜杠", "零散截图", "STIX 分式矩阵", False),
        ("实验数据图表", "静态图片", "默认蓝橙", "原生 + 实跑双轨", False),
        ("PPTX 改稿体验", "死图难改", "散架文本框", "框字合一 + 回流", True),
        ("质量验收门禁", "无校验", "人工肉眼", "三检 + COM 实渲", True),
    ]
    row_svg = []
    ry = ty_head + 46
    for idx_r, (dim, v0, v1, v2, hi) in enumerate(t_rows):
        if hi:
            row_svg.append(
                f'  <rect x="{tx0}" y="{ry}" width="{tw}" height="58" fill="{TOK["card_highlight_bg"]}" stroke="{TOK["accent_primary"]}" stroke-width="1.2"/>'
            )
        elif idx_r % 2 == 1:
            row_svg.append(
                f'  <rect x="{tx0}" y="{ry}" width="{tw}" height="58" fill="{TOK["card_alt_bg"]}"/>'
            )
        cy = ry + 35
        row_svg.append(
            f'  <text x="{tx0 + 14}" y="{cy}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{TOK["text_primary"]}">{dim}</text>\n'
            f'  <text x="{tx0 + 206}" y="{cy}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" fill="{TOK["text_muted"]}">{v0}</text>\n'
            f'  <text x="{tx0 + 340}" y="{cy}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" fill="{TOK["text_secondary"]}">{v1}</text>\n'
            f'  <text x="{tx0 + 492}" y="{cy}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK["accent_primary"]}">{v2}</text>'
        )
        ry += 58

    body = f"""{nav_header("三线总评与原生编译", active_idx=3)}

  <!-- Left Card: Native Academic Three-Line Capability Table -->
  <rect x="56" y="96" width="620" height="536" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="80" y="136" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK['accent_primary']}">CAPABILITY MATRIX</text>
  <text x="80" y="164" font-family="{FONT_SANS}" font-size="21" font-weight="700" fill="{TOK['text_primary']}">核心工程能力对比（原生可编辑三线表）</text>

  <line x1="{tx0}" y1="{ty_head}" x2="{tx0 + tw}" y2="{ty_head}" stroke="{TOK['accent_primary']}" stroke-width="2.2"/>
  <rect x="{tx0}" y="{ty_head + 2}" width="{tw}" height="42" fill="{TOK['accent_soft']}"/>
  <text x="{tx0 + 14}" y="{ty_head + 29}" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK['accent_primary']}">评估维度</text>
  <text x="{tx0 + 206}" y="{ty_head + 29}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK['text_secondary']}">单步 AI</text>
  <text x="{tx0 + 340}" y="{ty_head + 29}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK['text_secondary']}">传统模板</text>
  <text x="{tx0 + 492}" y="{ty_head + 29}" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="700" fill="{TOK['accent_primary']}">PPT Agent</text>
  <line x1="{tx0}" y1="{ty_head + 44}" x2="{tx0 + tw}" y2="{ty_head + 44}" stroke="{TOK['accent_primary']}" stroke-width="1.2"/>
{"".join(row_svg)}
  <line x1="{tx0}" y1="{ry}" x2="{tx0 + tw}" y2="{ry}" stroke="{TOK['accent_primary']}" stroke-width="2.2"/>
  <text x="{tx0}" y="{ry + 36}" font-family="{FONT_SANS}" font-size="15" fill="{TOK['text_secondary']}">原生三线表与图表可同页联排，兼顾精确数字核查与视觉趋势。</text>

  <!-- Right Top Card: Native PPTX Compiler -->
  <rect x="700" y="96" width="524" height="260" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="728" y="136" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK['accent_secondary']}">NATIVE PPTX COMPILER</text>
  <text x="728" y="172" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">WPS / PowerPoint 开箱即改</text>
  {keyword_line(728, 224, "框字合一：", "导航胶囊与标签文字合一，拖动不散架", box_w=468, kw_color=TOK['accent_primary'], font_size=18)}
  {keyword_line(728, 268, "自动回流：", "连续段落无硬回车，增删字按卡宽重排", box_w=468, kw_color=TOK['accent_tertiary'], font_size=18)}
  {keyword_line(728, 312, "东亚锁字：", "强制 Microsoft YaHei，拒绝回退宋体", box_w=468, kw_color=TOK['accent_secondary'], font_size=18)}

  <!-- Right Bottom 2 Cards -->
  <rect x="700" y="380" width="250" height="252" rx="18" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.2"/>
  <text x="724" y="420" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK['accent_primary']}">COM REAL VERIFY</text>
  <text x="724" y="458" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">真机导图验收</text>
  {paragraph_svg(724, 500, [
      "通过本机 Office / WPS ",
      "COM 导出成品截图复核，",
      "零渲染盲区。"
  ], box_w=204, font_size=17, line_h=28, fill=TOK['text_secondary'], flow="paragraph")}

  <rect x="974" y="380" width="250" height="252" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="998" y="420" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK['accent_tertiary']}">STATIC GATES</text>
  <text x="998" y="458" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">新增三道静态门</text>
  {paragraph_svg(998, 500, [
      "自动拦截顶栏导航漂移、",
      "ASCII 伪公式与过程元",
      "话术泄露。"
  ], box_w=204, font_size=17, line_h=28, fill=TOK['text_secondary'], flow="paragraph")}

{takeaway_banner([
    ("PPT Agent 实现 ", TOK["text_primary"]),
    ("顶栏导航一致 · STIX 规范公式 · 三线表联排 · COM 真机验收", TOK["accent_primary"]),
    (" 全链路自动化", TOK["text_primary"]),
])}"""
    return svg_wrap(body)


def build_slide_06() -> str:
    """SLIDE 06: Open High-Impact Closing."""
    kpis = [
        ("6 套", "投影级预设主题", TOK["accent_primary"], 56),
        ("13 套", "SciencePlots 科学色轮", TOK["accent_tertiary"], 456),
        ("100%", "WPS 原生可改 + 真机验收", TOK["accent_secondary"], 856),
    ]
    kpi_svg = []
    for big, label, col, kx in kpis:
        kpi_svg.append(
            f'  <text x="{kx}" y="274" font-family="{FONT_SANS}" font-size="56" font-weight="700" fill="{col}">{escape(big)}</text>\n'
            f'  <text x="{kx}" y="316" font-family="{FONT_SANS}" font-size="18" fill="{TOK["text_secondary"]}">{escape(label)}</text>'
        )

    steps = [
        ("01", "一键同步技能", "运行 install_skill.py 即刻同步全套规范与自动化脚本。", TOK["accent_primary"], 56),
        ("02", "选用答辩模式", "自动生成目录锚点、顶栏导航条、STIX 公式与三线表。", TOK["accent_tertiary"], 456),
        ("03", "开箱直接精修", "文字、胶囊与图表在 PowerPoint / WPS 内即点即改。", TOK["accent_secondary"], 856),
    ]
    st_svg = []
    for num, head, desc, col, sx in steps:
        st_svg.append(
            f'  <rect x="{sx}" y="440" width="44" height="32" rx="8" fill="{TOK["card_bg"]}" stroke="{col}" stroke-width="1.2"/>\n'
            f'  <text x="{sx + 22}" y="462" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{col}">{num}</text>\n'
            f'  <text x="{sx + 58}" y="464" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(head)}</text>\n'
            + paragraph_svg(sx, 508, [desc[:16], desc[16:]], box_w=368, font_size=18, line_h=30, fill=TOK["text_secondary"], flow="paragraph")
        )

    body = f"""{nav_header("开源闭环与快速启动", active_idx=3)}

  <text x="56" y="168" data-box-w="1168" font-family="{FONT_SANS}" font-size="38" font-weight="700" fill="{TOK['text_primary']}">逻辑有框架 · 公式有排面 · 打开即精修</text>
{"".join(kpi_svg)}

  <rect x="56" y="358" width="1168" height="46" rx="10" fill="{TOK['card_bg']}" stroke="{TOK['border']}"/>
  <text x="80" y="387" font-family="{FONT_MONO}" font-size="15" fill="{TOK['accent_primary']}">$ python scripts/install_skill.py   &amp;&amp;   python skills/ppt-agent/scripts/palette_engine.py list</text>

{"".join(st_svg)}

{takeaway_banner([
    ("github.com/imsquner/ppt-agent", TOK["accent_primary"]),
    ("  ·  让每一次学术答辩与工程汇报都达到发布会级水准", TOK["text_primary"]),
])}"""
    return svg_wrap(body)


def main() -> None:
    hero_path = DEMO_DIR / "assets" / "hero_bento_core.png"
    chart_path = DEMO_DIR / "assets" / "chart_palette_comparison.png"
    math_path = DEMO_DIR / "assets" / "math_delta_e.png"

    generate_isometric_hero(hero_path)
    print(f"Generated v1.2 seamless #0B1020 isometric hero -> {hero_path}")

    mw, mh = render_expr(
        r"$\overline{\Delta E} = \sum_{i=1}^{k} w_i \min_{j} \|\mathbf{c}_i - \mathbf{p}_j\|_{\mathrm{Lab}}$",
        math_path,
        color=TOK["text_primary"],
        fontsize=17.5,
        dpi=300,
    )
    print(f"Rendered v1.2 STIX Delta-E formula -> {math_path} ({mw}x{mh}px)")

    hero_uri = img_to_data_uri(hero_path)
    chart_uri = img_to_data_uri(chart_path)
    math_uri = img_to_data_uri(math_path)

    slides_dir = DEMO_DIR / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)
    builders = [
        ("slide_01.svg", build_slide_01(hero_uri)),
        ("slide_02.svg", build_slide_02()),
        ("slide_03.svg", build_slide_03()),
        ("slide_04.svg", build_slide_04(chart_uri, math_uri, mw, mh)),
        ("slide_05.svg", build_slide_05()),
        ("slide_06.svg", build_slide_06()),
    ]
    for name, content in builders:
        out = slides_dir / name
        out.write_text(content, encoding="utf-8")
        print(f"Wrote v1.2 {out.name} ({len(content):,} chars)")


if __name__ == "__main__":
    main()
