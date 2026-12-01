#!/usr/bin/env python3
"""v1.1 Closed-Loop Demo Builder — True Keynote Pacing, Projection-Safe Typography (>=18px body),
Unified Pills, Reflowable Paragraphs, Inline Bold Keywords, and Native Editable PPTX Charts.
"""

from __future__ import annotations

import base64
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon


DEMO_DIR = Path(__file__).resolve().parent
TOKENS = json.loads((DEMO_DIR / "05_design_tokens.json").read_text(encoding="utf-8"))
TOK = TOKENS["tokens"]
TYPO = TOKENS["typography"]
FONT_SANS = TYPO["font_sans"]
FONT_MONO = TYPO["font_mono"]


def generate_isometric_hero(out_path: Path) -> None:
    """Seamless #0B1020 full-bleed floating isometric Bento architectural visual (no bounding box)."""
    fig, ax = plt.subplots(figsize=(6.0, 6.0), dpi=200)
    bg = TOK["canvas_bg"]  # #0B1020 seamless match with open borderless cover canvas!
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


def header_footer(eyebrow: str, title: str, page_no: int, total: int = 6) -> str:
    return f"""  <!-- Header (Projection-safe 32px = 24pt Title) -->
  <rect x="56" y="34" width="6" height="15" rx="3" fill="{TOK['accent_primary']}"/>
  <text x="72" y="47" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_primary']}">{escape(eyebrow)}</text>
  <text x="1224" y="47" text-anchor="end" font-family="{FONT_MONO}" font-size="14" fill="{TOK['text_muted']}">{page_no:02d} / {total:02d}</text>
  <text x="56" y="94" data-box-w="1168" font-family="{FONT_SANS}" font-size="32" font-weight="700" fill="{TOK['text_primary']}">{escape(title)}</text>
  <line x1="56" y1="112" x2="1224" y2="112" stroke="{TOK['border']}" stroke-width="1"/>
  <!-- Footer (13px = 9.75pt) -->
  <line x1="56" y1="680" x2="1224" y2="680" stroke="{TOK['border']}" stroke-width="1"/>
  <text x="56" y="702" font-family="{FONT_SANS}" font-size="13" fill="{TOK['text_muted']}">PPT Agent v1.1 · 五阶段专家流水线 × SciencePlots 锁色</text>
  <text x="1224" y="702" text-anchor="end" font-family="{FONT_MONO}" font-size="13" fill="{TOK['text_muted']}">tech-dark · Paul Tol Vibrant</text>"""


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
    """Unified pill (rect + immediately following centered text) -> compiled as ONE PPTX shape!"""
    return (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h//2}" fill="{bg}" stroke="{border}" stroke-width="1.2"/>\n'
        f'  <text x="{x + w//2}" y="{y + h//2 + 6}" text-anchor="middle" font-family="{FONT_SANS}" font-size="{font_size}" font-weight="700" fill="{fg}">{escape(label)}</text>'
    )


def build_slide_01(hero_uri: str) -> str:
    """SLIDE 01: Open Borderless Keynote Cover (NO outer box frame, floating hero on #0B1020)."""
    body = f"""  <defs>
    <linearGradient id="topAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{TOK['accent_primary']}"/>
      <stop offset="55%" stop-color="{TOK['accent_tertiary']}"/>
      <stop offset="100%" stop-color="{TOK['accent_secondary']}"/>
    </linearGradient>
  </defs>
  <!-- Top Full-Bleed Accent Bar -->
  <rect x="0" y="0" width="1280" height="6" fill="url(#topAccent)"/>

  <!-- Left Open Typography Stage (Zero claustrophobic card wrapper) -->
  {pill(64, 112, 268, 38, "PPT-AGENT v1.1 · 闭环白皮书", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'], 15)}

  <text x="64" y="232" data-box-w="610" font-family="{FONT_SANS}" font-size="54" font-weight="700" fill="{TOK['text_primary']}">PPT Agent 工程架构</text>
  <text x="64" y="294" data-box-w="620" font-family="{FONT_SANS}" font-size="25" font-weight="700" fill="{TOK['accent_primary']}">五阶段专家流水线 × SciencePlots 锁色</text>

  {paragraph_svg(64, 358, [
      "告别一键套模板与不可改字的整图盲盒。",
      "从调研、线框、锁色图表到原生可编辑 PPTX，",
      "全程脚本门禁把关，WPS 打开直接改字改数据。"
  ], box_w=590, font_size=19, line_h=33, fill=TOK['text_secondary'], flow="paragraph")}

  <!-- Unified Click-to-Move Pill Badges -->
  {pill(64, 496, 178, 40, "5 阶段门禁解耦", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}
  {pill(258, 496, 206, 40, "13 套科学色轮融合", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}
  {pill(480, 496, 184, 40, "WPS 原生即改", TOK['card_bg'], TOK['border'], TOK['text_primary'], 15)}

  <!-- Subtle Token Bar + Meta -->
  <rect x="64" y="592" width="44" height="10" rx="3" fill="{TOK['accent_primary']}"/>
  <rect x="116" y="592" width="44" height="10" rx="3" fill="{TOK['accent_secondary']}"/>
  <rect x="168" y="592" width="44" height="10" rx="3" fill="{TOK['accent_tertiary']}"/>
  <rect x="220" y="592" width="44" height="10" rx="3" fill="{TOK['semantic_negative']}"/>
  <text x="64" y="638" font-family="{FONT_MONO}" font-size="14" fill="{TOK['text_muted']}">SKILL: ~/.agents/skills/ppt-agent  ·  2026</text>

  <!-- Right Floating Seamless Visual (blends edge-to-edge into #0B1020) -->
  <image xlink:href="{hero_uri}" href="{hero_uri}" x="716" y="96" width="516" height="516" preserveAspectRatio="xMidYMid meet"/>"""
    return svg_wrap(body)


def build_slide_02() -> str:
    """SLIDE 02: Open Asymmetric Contrast (Before vs After, 3-Second Keyword Scan, >=18px Body)."""
    old_items = [
        ("跳过需求：", "直接硬套固定模板，受众目标全缺失"),
        ("脱离事实：", "全凭模型记忆发挥，数据过时难溯源"),
        ("撞色贴图：", "图表默认蓝橙、AI 配图生硬白底框"),
        ("整图难改：", "导出即死图，改两个字要整页重做"),
    ]
    new_items = [
        ("调研先行：", "联网摸底 + 便利贴大纲，逻辑可调序"),
        ("线框解耦：", "黑白草稿先锁密度，再上视觉零返工"),
        ("全链路锁色：", "SciencePlots 色轮 + ΔE 像素级审计"),
        ("原生可编辑：", "框字合一、段落自动回流、图表改数据"),
    ]

    l_rows = []
    r_rows = []
    for i, (kw, rest) in enumerate(old_items):
        ry = 264 + i * 96
        l_rows.append(
            f'  <rect x="76" y="{ry - 18}" width="4" height="44" rx="2" fill="{TOK["accent_secondary"]}" fill-opacity="0.7"/>\n'
            + keyword_line(96, ry + 11, kw, rest, box_w=490, kw_color=TOK["accent_secondary"], font_size=19)
        )
    for i, (kw, rest) in enumerate(new_items):
        ry = 264 + i * 96
        r_rows.append(
            f'  <rect x="688" y="{ry - 18}" width="4" height="44" rx="2" fill="{TOK["accent_primary"]}"/>\n'
            + keyword_line(708, ry + 11, kw, rest, box_w=490, kw_color=TOK["accent_primary"], font_size=19)
        )

    body = f"""{header_footer("01 · 破局视角", "别把内容、版式、视觉塞进同一步黑盒", 2)}

  <!-- Left Open Muted Column (No heavy enclosing border) -->
  {pill(76, 146, 178, 36, "传统一键 AI PPT", "#2B1E21", TOK['accent_secondary'], TOK['accent_secondary'], 15)}
  <text x="76" y="218" data-box-w="510" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_secondary']}">单步盲盒生成，返工成本极高</text>
{"".join(l_rows)}

  <!-- Right Highlighted Hero Surface (Visual Contrast!) -->
  <rect x="652" y="132" width="572" height="524" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.5"/>
  {pill(688, 158, 206, 36, "PPT Agent 专家范式", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'], 15)}
  <text x="688" y="226" data-box-w="510" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">五阶段门禁拆解，低成本拦截错误</text>
{"".join(r_rows)}"""
    return svg_wrap(body)


def build_slide_03() -> str:
    """SLIDE 03: Open Horizontal 5-Stage Timeline (no enclosing mega-box!) + 3 Big-Number Pillars."""
    stages = [
        ("01", "需求调研", "01_brief.md", TOK["accent_primary"]),
        ("02", "便利贴大纲", "02_outline", TOK["accent_primary"]),
        ("03", "逐页检索", "03_research", TOK["accent_tertiary"]),
        ("04", "黑白线框", "04_wireframe", TOK["accent_secondary"]),
        ("05", "锁色交付", "deck.pptx", TOK["accent_primary"]),
    ]
    nodes = []
    sx, nw, gap = 56, 208, 32
    for i, (num, name, art, col) in enumerate(stages):
        nx = sx + i * (nw + gap)
        ny = 166
        nodes.append(
            f'  <rect x="{nx}" y="{ny}" width="{nw}" height="152" rx="14" fill="{TOK["card_bg"]}" stroke="{col}" stroke-width="1.4"/>\n'
            f'  <text x="{nx + 22}" y="{ny + 38}" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{col}">STAGE {num}</text>\n'
            f'  <text x="{nx + 22}" y="{ny + 78}" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(name)}</text>\n'
            f'  <rect x="{nx + 22}" y="{ny + 98}" width="{nw - 44}" height="32" rx="8" fill="{TOK["canvas_bg"]}" stroke="{TOK["border"]}"/>\n'
            f'  <text x="{nx + nw//2}" y="{ny + 119}" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" fill="{TOK["text_secondary"]}">{escape(art)}</text>'
        )
        if i < len(stages) - 1:
            ax1 = nx + nw + 6
            ax2 = nx + nw + gap - 8
            ay = ny + 76
            nodes.append(
                f'  <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{TOK["accent_primary"]}" stroke-width="2.2"/>\n'
                f'  <polygon points="{ax2},{ay-6} {ax2+8},{ay} {ax2},{ay+6}" fill="{TOK["accent_primary"]}"/>'
            )

    pillars = [
        ("01", "结构先审后写", [
            "便利贴大纲 + 黑白线框提前锁定",
            "每页核心结论与字数密度，零返工。"
        ], TOK["accent_primary"], 56),
        ("02", "色板全链路锁死", [
            "UI、图表、AI 配图共用一份 Token，",
            "杜绝页间风格漂移与白底贴图。"
        ], TOK["accent_tertiary"], 456),
        ("03", "真机成品双质检", [
            "静态红线 + 无头 PNG + WPS 实测",
            "三重闭环验收，确保所见即所得。"
        ], TOK["accent_secondary"], 856),
    ]
    pil_svg = []
    for num, head, lines, col, px in pillars:
        pil_svg.append(
            f'  <line x1="{px}" y1="382" x2="{px + 368}" y2="382" stroke="{col}" stroke-width="3"/>\n'
            f'  <text x="{px}" y="444" font-family="{FONT_MONO}" font-size="44" font-weight="700" fill="{col}">{num}</text>\n'
            f'  <text x="{px}" y="494" data-box-w="368" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(head)}</text>\n'
            + paragraph_svg(px, 536, lines, box_w=368, font_size=18, line_h=31, fill=TOK["text_secondary"], flow="paragraph")
        )

    body = f"""{header_footer("01 · 架构流水线", "五阶段确定性链路 + 三道硬门禁把关", 3)}

  <!-- Top Open Pipeline Row -->
{"".join(nodes)}

  <!-- Bottom 3 Open Typographic Anchor Pillars (No repetitive box borders!) -->
{"".join(pil_svg)}"""
    return svg_wrap(body)


def build_slide_04(chart_uri: str) -> str:
    """SLIDE 04: Native Editable SciencePlots Chart Hero (Left 62%) + Open Typographic Insights (Right 38%)."""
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
        sx = 832 + i * 66
        sw_svg.append(
            f'  <rect x="{sx}" y="316" width="54" height="36" rx="8" fill="{hx}"/>\n'
            f'  <text x="{sx + 27}" y="372" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TOK["text_secondary"]}">{name}</text>'
        )

    body = f"""{header_footer("02 · SCIENCEPLOTS 锁色", "色轮直通原生图表，配图必过像素级 ΔE 审计", 4)}

  <!-- Left 62% Chart Card (Compiles to TRUE NATIVE EDITABLE PPTX CHART!) -->
  <rect x="56" y="136" width="732" height="516" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="84" y="176" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">四维工程能力对照（WPS 双击图表可直接改数）</text>
  {pill(626, 152, 138, 32, "原生可改图表", "#113A3B", TOK['accent_tertiary'], TOK['accent_tertiary'], 14)}
  <image data-chart-spec="assets/chart_spec.json" xlink:href="{chart_uri}" href="{chart_uri}" x="76" y="198" width="692" height="432" preserveAspectRatio="xMidYMid meet"/>

  <!-- Right 38% Open Typographic Insights (No cramped double boxes!) -->
  <text x="832" y="182" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_primary']}">COLOR HARMONY SCORE</text>
  <text x="832" y="252" font-family="{FONT_SANS}" font-size="56" font-weight="700" fill="{TOK['accent_primary']}">100<tspan font-size="24" fill="{TOK['text_muted']}"> / 100</tspan></text>
  <text x="832" y="290" data-box-w="392" font-family="{FONT_SANS}" font-size="18" fill="{TOK['text_secondary']}">同步 13 套 SciencePlots 色盲友好色轮</text>
{"".join(sw_svg)}

  <line x1="832" y1="404" x2="1224" y2="404" stroke="{TOK['border']}" stroke-width="1"/>
  <text x="832" y="446" font-family="{FONT_SANS}" font-size="21" font-weight="700" fill="{TOK['text_primary']}">三层配图锁色硬约束</text>
  {keyword_line(832, 492, "图表直连：", "自动匹配卡片底色与色轮", box_w=392, kw_color=TOK['accent_primary'], font_size=18)}
  {keyword_line(832, 538, "生图合同：", "前置锁定背景 Hex 与禁色", box_w=392, kw_color=TOK['accent_tertiary'], font_size=18)}
  {keyword_line(832, 584, "像素审计：", "拦截暗底白框与 ΔE 越界", box_w=392, kw_color=TOK['accent_secondary'], font_size=18)}
  <text x="832" y="636" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_tertiary']}">PASS ≥ 80 · WARN 70-79 · FAIL &lt; 70</text>"""
    return svg_wrap(body)


def build_slide_05() -> str:
    """SLIDE 05: Classic 1+3 Bento Grid Showcase (shines by contrast with surrounding open slides!)."""
    body = f"""{header_footer("02 · 原生编译与排版", "Bento 坐标规范 × v1.1 原生编译：WPS 丝滑改稿", 5)}

  <!-- Left Tall Bento Card: Projection Typography & Spacing -->
  <rect x="56" y="136" width="440" height="516" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="84" y="176" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_primary']}">PROJECTION READABILITY</text>
  <text x="84" y="214" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">投影级字号与留白底线</text>

  <!-- Mini Bento Blueprint Diagram -->
  <rect x="84" y="242" width="384" height="186" rx="12" fill="{TOK['canvas_bg']}" stroke="{TOK['border']}"/>
  <rect x="100" y="258" width="136" height="154" rx="8" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}"/>
  <text x="168" y="340" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK['accent_primary']}">HERO</text>
  <rect x="248" y="258" width="204" height="70" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['accent_tertiary']}"/>
  <text x="350" y="298" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" fill="{TOK['accent_tertiary']}">WIDE CARD</text>
  <rect x="248" y="340" width="96" height="72" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['accent_secondary']}"/>
  <text x="296" y="381" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" fill="{TOK['accent_secondary']}">KPI A</text>
  <rect x="356" y="340" width="96" height="72" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['border']}"/>
  <text x="404" y="381" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" fill="{TOK['text_secondary']}">KPI B</text>

  {keyword_line(84, 474, "正文 ≥ 14pt：", "大屏后排一眼清晰", box_w=384, kw_color=TOK['accent_primary'], font_size=18)}
  {keyword_line(84, 518, "间距 ≥ 20px：", "拒绝拥挤堆砌呼吸感足", box_w=384, kw_color=TOK['accent_tertiary'], font_size=18)}
  {keyword_line(84, 562, "3 秒扫视：", "粗体关键词领衔短句", box_w=384, kw_color=TOK['accent_secondary'], font_size=18)}
  {keyword_line(84, 606, "节奏起伏：", "开放页与 Bento 交替", box_w=384, kw_color=TOK['text_primary'], font_size=18)}

  <!-- Right Top Wide Card: v1.1 Native Editing Upgrades -->
  <rect x="520" y="136" width="704" height="246" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="548" y="176" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_secondary']}">v1.1 NATIVE PPTX COMPILER</text>
  <text x="548" y="214" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">直接编译为 WPS / PowerPoint 原生对象</text>
  {keyword_line(548, 266, "框字合一：", "胶囊与标签文字写入形状自身，拖动不散架", box_w=648, kw_color=TOK['accent_primary'], font_size=18)}
  {keyword_line(548, 310, "自动回流：", "连续段落消除硬回车，增删字按卡宽重排", box_w=648, kw_color=TOK['accent_tertiary'], font_size=18)}
  {keyword_line(548, 354, "东亚锁字：", "强制写入 Microsoft YaHei，拒绝回退宋体", box_w=648, kw_color=TOK['accent_secondary'], font_size=18)}

  <!-- Right Bottom Left Card -->
  <rect x="520" y="406" width="340" height="246" rx="18" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}" stroke-opacity="0.6" stroke-width="1.2"/>
  <text x="548" y="446" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_primary']}">WPS REAL VERIFY</text>
  <text x="548" y="486" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">成品真机导图验收</text>
  {paragraph_svg(548, 530, [
      "通过 COM 直接导出最终",
      ".pptx 每页实景截图，彻",
      "底封死 SVG 兼容盲区。"
  ], box_w=284, font_size=18, line_h=30, fill=TOK['text_secondary'], flow="paragraph")}

  <!-- Right Bottom Right Card -->
  <rect x="884" y="406" width="340" height="246" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="912" y="446" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{TOK['accent_tertiary']}">OFFLINE PREVIEW</text>
  <text x="912" y="486" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">单文件离线演播器</text>
  {paragraph_svg(912, 530, [
      "同步交付 preview.html，",
      "支持全屏路演、网格总览",
      "与实时色板抽屉核查。"
  ], box_w=292, font_size=18, line_h=30, fill=TOK['text_secondary'], flow="paragraph")}"""
    return svg_wrap(body)


def build_slide_06() -> str:
    """SLIDE 06: Open High-Impact Keynote Closing (Zero crowded boxes!)."""
    kpis = [
        ("6 套", "投影级预设主题", TOK["accent_primary"], 56),
        ("13 套", "SciencePlots 科学色轮", TOK["accent_tertiary"], 456),
        ("100%", "WPS 原生可改 + 真机验收", TOK["accent_secondary"], 856),
    ]
    kpi_svg = []
    for big, label, col, kx in kpis:
        kpi_svg.append(
            f'  <text x="{kx}" y="314" font-family="{FONT_SANS}" font-size="56" font-weight="700" fill="{col}">{escape(big)}</text>\n'
            f'  <text x="{kx}" y="356" font-family="{FONT_SANS}" font-size="18" fill="{TOK["text_secondary"]}">{escape(label)}</text>'
        )

    steps = [
        ("01", "一句话启动", "说“帮我做 XXX 的 PPT”，自动走完五阶段。", TOK["accent_primary"], 56),
        ("02", "一键同步色板", "运行 scienceplots_sync.py 扩展新色轮。", TOK["accent_tertiary"], 456),
        ("03", "开箱直接微调", "文字、胶囊与图表在 WPS 内皆可即点即改。", TOK["accent_secondary"], 856),
    ]
    st_svg = []
    for num, head, desc, col, sx in steps:
        st_svg.append(
            f'  <rect x="{sx}" y="476" width="44" height="32" rx="8" fill="{TOK["card_bg"]}" stroke="{col}" stroke-width="1.2"/>\n'
            f'  <text x="{sx + 22}" y="498" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{col}">{num}</text>\n'
            f'  <text x="{sx + 58}" y="500" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK["text_primary"]}">{escape(head)}</text>\n'
            + paragraph_svg(sx, 544, [desc[:15], desc[15:]], box_w=368, font_size=18, line_h=30, fill=TOK["text_secondary"], flow="paragraph")
        )

    body = f"""{header_footer("CLOSING · READY TO PRESENT", "一套仓库，让每次汇报都达到发布会水准", 6)}

  <!-- Big Open Hero Headline + KPI Row -->
  <text x="56" y="210" data-box-w="1168" font-family="{FONT_SANS}" font-size="36" font-weight="700" fill="{TOK['text_primary']}">逻辑有章法 · 配图不撞色 · 打开即精修</text>
{"".join(kpi_svg)}

  <!-- Sleek Command Strip -->
  <rect x="56" y="398" width="1168" height="44" rx="10" fill="{TOK['card_bg']}" stroke="{TOK['border']}"/>
  <text x="80" y="426" font-family="{FONT_MONO}" font-size="15" fill="{TOK['accent_primary']}">$ python scripts/install_skill.py   &amp;&amp;   python skills/ppt-agent/scripts/palette_engine.py list</text>

  <!-- 3 Clean Open Action Columns -->
{"".join(st_svg)}"""
    return svg_wrap(body)


def main() -> None:
    hero_path = DEMO_DIR / "assets" / "hero_bento_core.png"
    chart_path = DEMO_DIR / "assets" / "chart_palette_comparison.png"
    generate_isometric_hero(hero_path)
    print(f"Generated v1.1 seamless #0B1020 isometric hero -> {hero_path}")

    hero_uri = img_to_data_uri(hero_path)
    chart_uri = img_to_data_uri(chart_path)

    slides_dir = DEMO_DIR / "slides"
    slides_dir.mkdir(parents=True, exist_ok=True)
    builders = [
        ("slide_01.svg", build_slide_01(hero_uri)),
        ("slide_02.svg", build_slide_02()),
        ("slide_03.svg", build_slide_03()),
        ("slide_04.svg", build_slide_04(chart_uri)),
        ("slide_05.svg", build_slide_05()),
        ("slide_06.svg", build_slide_06()),
    ]
    for name, content in builders:
        out = slides_dir / name
        out.write_text(content, encoding="utf-8")
        print(f"Wrote v1.1 {out.name} ({len(content):,} chars)")


if __name__ == "__main__":
    main()
