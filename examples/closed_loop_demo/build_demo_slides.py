#!/usr/bin/env python3
"""Generate the closed-loop demo hero visual and 6 PPT-compatible 1280x720 Bento Grid SVGs."""

from __future__ import annotations

import base64
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
import numpy as np


DEMO_DIR = Path(__file__).resolve().parent
TOKENS = json.loads((DEMO_DIR / "05_design_tokens.json").read_text(encoding="utf-8"))
TOK = TOKENS["tokens"]
TYPO = TOKENS["typography"]
FONT_SANS = TYPO["font_sans"]
FONT_MONO = TYPO["font_mono"]


def generate_isometric_hero(out_path: Path) -> None:
    """Deterministic palette-locked isometric Bento architectural visual (no text, seamless #131B2E bg)."""
    fig, ax = plt.subplots(figsize=(6.0, 6.0), dpi=200)
    bg = TOK["card_bg"]  # #131B2E seamless match with cover right card
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    ax.set_xlim(-5.2, 5.2)
    ax.set_ylim(-5.0, 5.4)
    ax.set_aspect("equal")
    ax.axis("off")

    # Subtle radial glow discs (pure layered low-alpha circles, palette-locked)
    for r, a, c in [
        (4.1, 0.05, TOK["accent_primary"]),
        (2.8, 0.08, TOK["accent_primary"]),
        (1.8, 0.07, TOK["accent_tertiary"]),
    ]:
        ax.add_patch(Circle((0.0, 0.3), r, facecolor=c, edgecolor="none", alpha=a, zorder=0))

    # Isometric projection helper
    cos30 = math.cos(math.radians(30))
    sin30 = math.sin(math.radians(30))

    def iso(x: float, y: float, z: float) -> tuple[float, float]:
        return ((x - y) * cos30, (x + y) * sin30 + z)

    # Subtle isometric base grid
    for i in range(-4, 5):
        p1, p2 = iso(i, -4, -0.35), iso(i, 4, -0.35)
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=TOK["border"], lw=0.7, alpha=0.45, zorder=1)
        q1, q2 = iso(-4, i, -0.35), iso(4, i, -0.35)
        ax.plot([q1[0], q2[0]], [q1[1], q2[1]], color=TOK["border"], lw=0.7, alpha=0.45, zorder=1)

    def draw_prism(
        x0: float, y0: float, z0: float,
        dx: float, dy: float, dz: float,
        top_c: str, left_c: str, right_c: str,
        edge_c: str, z_order: int = 5, lw: float = 1.1,
    ) -> None:
        # 8 corners
        p000 = iso(x0, y0, z0)
        p100 = iso(x0 + dx, y0, z0)
        p110 = iso(x0 + dx, y0 + dy, z0)
        p010 = iso(x0, y0 + dy, z0)
        p001 = iso(x0, y0, z0 + dz)
        p101 = iso(x0 + dx, y0, z0 + dz)
        p111 = iso(x0 + dx, y0 + dy, z0 + dz)
        p011 = iso(x0, y0 + dy, z0 + dz)

        # Left visible face (y = y0 face? Wait: x0..x0+dx at y=y0 faces bottom-right; x=x0 at y0..y0+dy faces bottom-left)
        left_face = Polygon([p000, p010, p011, p001], closed=True, facecolor=left_c, edgecolor=edge_c, lw=lw, zorder=z_order)
        right_face = Polygon([p000, p100, p101, p001], closed=True, facecolor=right_c, edgecolor=edge_c, lw=lw, zorder=z_order)
        top_face = Polygon([p001, p101, p111, p011], closed=True, facecolor=top_c, edgecolor=edge_c, lw=lw, zorder=z_order + 1)
        ax.add_patch(left_face)
        ax.add_patch(right_face)
        ax.add_patch(top_face)

    # Draw modular Bento blocks back-to-front (sorted by x+y descending)
    blocks = [
        # Base platform tiles
        (1.1, 1.1, 0.0, 2.0, 2.0, 0.45, "#1E2D4D", "#121B30", "#17233C", TOK["border"], 4),
        (-1.4, 1.3, 0.0, 2.1, 1.8, 0.65, "#1D324D", "#122136", "#162A44", TOK["accent_primary"], 6),
        (1.3, -1.4, 0.0, 1.8, 2.1, 0.85, "#23314F", "#151E34", "#1B2742", TOK["border"], 7),
        # Central hero tower (cyan accent)
        (-0.85, -0.85, 0.25, 1.8, 1.8, 2.15, "#1E4B68", "#112E45", "#163B57", TOK["accent_primary"], 10),
        # Floating cyan top cap
        (-0.65, -0.65, 2.65, 1.4, 1.4, 0.28, TOK["accent_primary"], "#1E84AD", "#27A2CF", "#88DDFF", 14),
        # Front-left teal module
        (-2.6, -1.2, 0.1, 1.4, 2.0, 1.05, "#14494A", "#0E3236", "#113E42", TOK["accent_tertiary"], 12),
        # Front-right amber accent module
        (-0.8, -2.7, 0.15, 2.0, 1.4, 1.25, "#5A3826", "#3A2319", "#4A2D1F", TOK["accent_secondary"], 13),
        # Small amber floating accent tile
        (-0.45, -2.35, 1.62, 1.2, 0.8, 0.22, TOK["accent_secondary"], "#B55622", "#CF6429", "#FFAA77", 15),
        # Front-most corner slate chip
        (-2.5, -2.6, 0.0, 1.3, 1.1, 0.55, "#1F2C4A", "#131C31", "#18243D", TOK["border"], 16),
    ]
    for b in blocks:
        draw_prism(*b)

    # Crisp glowing data conduits connecting blocks
    paths = [
        ([iso(-0.3, 2.2, 0.68), iso(-0.3, 0.95, 0.68), iso(-0.3, 0.95, 1.35)], TOK["accent_primary"]),
        ([iso(2.2, -0.3, 0.88), iso(0.95, -0.3, 0.88), iso(0.95, -0.3, 1.5)], TOK["accent_primary"]),
        ([iso(-1.9, -0.2, 1.18), iso(-0.85, -0.2, 1.18)], TOK["accent_tertiary"]),
        ([iso(0.2, -2.0, 1.86), iso(0.2, -0.85, 1.86)], TOK["accent_secondary"]),
    ]
    for pts, col in paths:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        ax.plot(xs, ys, color=col, lw=2.2, alpha=0.9, solid_capstyle="round", zorder=18)
        ax.scatter([xs[0], xs[-1]], [ys[0], ys[-1]], s=28, color=col, edgecolors=bg, linewidths=0.8, zorder=19)

    # Floating crisp orbit dots
    for ang_deg, rad, col in [(28, 3.85, TOK["accent_primary"]), (145, 3.6, TOK["accent_tertiary"]), (315, 3.55, TOK["accent_secondary"])]:
        rad_a = math.radians(ang_deg)
        ax.scatter([math.cos(rad_a) * rad], [math.sin(rad_a) * rad * 0.72 + 0.3], s=32, color=col, zorder=20)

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


def header_footer(eyebrow: str, title: str, page_no: int, total: int = 6, footer_note: str = "") -> str:
    note = footer_note or "PPT Agent v1.0 · SciencePlots × Bento Grid 闭环验收样例"
    return f"""  <!-- Header -->
  <rect x="48" y="34" width="6" height="14" rx="3" fill="{TOK['accent_primary']}"/>
  <text x="64" y="46" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_primary']}" letter-spacing="1">{escape(eyebrow)}</text>
  <text x="1232" y="46" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{TOK['text_muted']}">{page_no:02d} / {total:02d}</text>
  <text x="48" y="88" font-family="{FONT_SANS}" font-size="26" font-weight="700" fill="{TOK['text_primary']}">{escape(title)}</text>
  <line x1="48" y1="104" x2="1232" y2="104" stroke="{TOK['border']}" stroke-width="1"/>
  <!-- Footer -->
  <line x1="48" y1="686" x2="1232" y2="686" stroke="{TOK['border']}" stroke-width="1"/>
  <text x="48" y="704" font-family="{FONT_SANS}" font-size="11" fill="{TOK['text_muted']}">{escape(note)}</text>
  <text x="1232" y="704" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{TOK['text_muted']}">THEME: tech-dark · CYCLE: SciencePlots/vibrant</text>"""


def multiline_text(
    x: int,
    y: int,
    lines: list[str],
    font_size: int = 14,
    line_h: int = 22,
    fill: str | None = None,
    weight: str = "400",
    font_family: str | None = None,
) -> str:
    f_col = fill or TOK["text_secondary"]
    ff = font_family or FONT_SANS
    tspans = []
    for idx, ln in enumerate(lines):
        dy = 0 if idx == 0 else line_h
        tspans.append(f'<tspan x="{x}" dy="{dy}">{escape(ln)}</tspan>')
    return f'  <text x="{x}" y="{y}" font-family="{ff}" font-size="{font_size}" font-weight="{weight}" fill="{f_col}">{"".join(tspans)}</text>'


def pill(x: int, y: int, w: int, h: int, label: str, bg: str, border: str, fg: str) -> str:
    return (
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h//2}" fill="{bg}" stroke="{border}" stroke-width="1"/>\n'
        f'  <text x="{x + w//2}" y="{y + h//2 + 5}" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="{fg}">{escape(label)}</text>'
    )


def build_slide_01(hero_uri: str) -> str:
    body = f"""  <defs>
    <clipPath id="heroClip"><rect x="720" y="96" width="472" height="472" rx="22"/></clipPath>
    <linearGradient id="accentLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{TOK['accent_primary']}"/>
      <stop offset="60%" stop-color="{TOK['accent_tertiary']}"/>
      <stop offset="100%" stop-color="{TOK['accent_secondary']}"/>
    </linearGradient>
  </defs>
  <!-- Subtle geometric background frame -->
  <rect x="48" y="48" width="1184" height="624" rx="24" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <rect x="72" y="48" width="1136" height="4" rx="2" fill="url(#accentLine)"/>

  <!-- Left Typography Hero -->
  {pill(96, 118, 260, 32, "PPT-AGENT · 闭环架构白皮书", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'])}
  <text x="96" y="226" font-family="{FONT_SANS}" font-size="48" font-weight="700" fill="{TOK['text_primary']}">PPT Agent 工程架构</text>
  <text x="96" y="284" font-family="{FONT_SANS}" font-size="24" font-weight="700" fill="{TOK['accent_primary']}">五阶段专家流水线 × SciencePlots 配色锁定</text>
  {multiline_text(96, 336, [
      "把“需求调研 → 便利贴大纲 → 事实检索 → 黑白线框 → Bento 矢量”",
      "沉淀为确定性 Skill 仓库，确保每一张图表与配图严格服从主题色板，",
      "并一键输出支持 PowerPoint / WPS 转换为形状的原生可编辑 PPTX。"
  ], font_size=15, line_h=27, fill=TOK['text_secondary'])}

  <!-- Feature Badges -->
  {pill(96, 448, 174, 36, "5 阶段门禁解耦", TOK['card_alt_bg'], TOK['border'], TOK['text_primary'])}
  {pill(284, 448, 206, 36, "13 套 SciencePlots 色轮", TOK['card_alt_bg'], TOK['border'], TOK['text_primary'])}
  {pill(504, 448, 180, 36, "OOXML 原生 svgBlip", TOK['card_alt_bg'], TOK['border'], TOK['text_primary'])}

  <!-- Palette Preview Strip on Cover -->
  <text x="96" y="534" font-family="{FONT_MONO}" font-size="11" fill="{TOK['text_muted']}">ACTIVE DESIGN TOKENS · TECH-DARK × PAUL TOL VIBRANT</text>
  <rect x="96" y="548" width="38" height="12" rx="3" fill="{TOK['canvas_bg']}" stroke="{TOK['border']}"/>
  <rect x="142" y="548" width="38" height="12" rx="3" fill="{TOK['card_alt_bg']}" stroke="{TOK['border']}"/>
  <rect x="188" y="548" width="56" height="12" rx="3" fill="{TOK['accent_primary']}"/>
  <rect x="252" y="548" width="46" height="12" rx="3" fill="{TOK['accent_secondary']}"/>
  <rect x="306" y="548" width="46" height="12" rx="3" fill="{TOK['accent_tertiary']}"/>
  <rect x="360" y="548" width="36" height="12" rx="3" fill="{TOK['semantic_negative']}"/>

  <text x="96" y="624" font-family="{FONT_MONO}" font-size="13" fill="{TOK['text_muted']}">REPO: ppt-agent  ·  SKILL: ~/.agents/skills/ppt-agent  ·  2026</text>

  <!-- Right Palette-Locked Hero Visual -->
  <rect x="720" y="96" width="472" height="472" rx="22" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <image xlink:href="{hero_uri}" href="{hero_uri}" x="720" y="96" width="472" height="472" preserveAspectRatio="xMidYMid slice" clip-path="url(#heroClip)"/>
  <rect x="720" y="96" width="472" height="472" rx="22" fill="none" stroke="{TOK['border']}" stroke-width="1.5"/>
  <text x="956" y="604" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TOK['text_muted']}">PALETTE-LOCKED HERO VISUAL · SEAMLESS #131B2E</text>"""
    return svg_wrap(body)


def build_slide_02() -> str:
    left_rows = [
        ("01 跳过需求直接套模板", "一输入主题就生成泛泛大纲，受众、目标与核心观点全部缺失。"),
        ("02 凭空编造过时信息", "依赖模型记忆填充正文，缺少逐页资料核验与来源区分。"),
        ("03 图表配图严重撞色", "页面一套色、Matplotlib 默认蓝橙、AI 配图白底贴块。"),
        ("04 交付不可二次编辑", "整页出图字迹糊且不能改字，复杂 HTML 拖进 PPT 样式崩坏。"),
    ]
    right_rows = [
        ("01 顾问式调研 + 便利贴大纲", "先联网摸底再定金字塔结构，每页像便利贴一样可增删调序。"),
        ("02 逐页事实检索底稿", "按章节并行检索真实数据与规范，严格区分实测与示意内容。"),
        ("03 SciencePlots 全链路锁色", "UI、图表与 AI 配图共享 Design Token，经 CIE Lab 像素审计放行。"),
        ("04 黑白线框 → 原生可编辑", "先用线框稿锁定文字密度，再导出含 svgBlip 的 16:9 PPTX。"),
    ]

    l_svg = []
    r_svg = []
    for idx, (h, desc) in enumerate(left_rows):
        ry = 224 + idx * 102
        l_svg.append(
            f'  <rect x="76" y="{ry}" width="526" height="84" rx="12" fill="{TOK["card_alt_bg"]}" stroke="{TOK["border"]}"/>\n'
            f'  <rect x="76" y="{ry}" width="4" height="84" rx="2" fill="{TOK["accent_secondary"]}"/>\n'
            f'  <text x="98" y="{ry + 31}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{TOK["text_primary"]}">{escape(h)}</text>\n'
            f'  <text x="98" y="{ry + 59}" font-family="{FONT_SANS}" font-size="13" fill="{TOK["text_secondary"]}">{escape(desc)}</text>'
        )
    for idx, (h, desc) in enumerate(right_rows):
        ry = 224 + idx * 102
        r_svg.append(
            f'  <rect x="678" y="{ry}" width="526" height="84" rx="12" fill="{TOK["card_highlight_bg"]}" stroke="{TOK["accent_primary"]}" stroke-opacity="0.45"/>\n'
            f'  <rect x="678" y="{ry}" width="4" height="84" rx="2" fill="{TOK["accent_primary"]}"/>\n'
            f'  <text x="700" y="{ry + 31}" font-family="{FONT_SANS}" font-size="16" font-weight="700" fill="{TOK["text_primary"]}">{escape(h)}</text>\n'
            f'  <text x="700" y="{ry + 59}" font-family="{FONT_SANS}" font-size="13" fill="{TOK["text_secondary"]}">{escape(desc)}</text>'
        )

    body = f"""{header_footer("PART 01 · PROBLEM VS PARADIGM", "传统 AI PPT 输在把内容、版式、视觉混成一步盲盒", 2)}

  <!-- Left Card: Traditional -->
  <rect x="48" y="120" width="582" height="548" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  {pill(76, 144, 168, 30, "传统单步一键生成", "#36201D", TOK['accent_secondary'], TOK['accent_secondary'])}
  <text x="76" y="204" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK['text_primary']}">一次提示词硬扛全部任务，返工成本极高</text>
{"".join(l_svg)}

  <!-- Right Card: PPT Agent -->
  <rect x="650" y="120" width="582" height="548" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.4"/>
  {pill(678, 144, 186, 30, "PPT AGENT 专家流水线", TOK['accent_soft'], TOK['accent_primary'], TOK['accent_primary'])}
  <text x="678" y="204" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK['text_primary']}">借鉴咨询公司分工，每层错误在最低成本处拦截</text>
{"".join(r_svg)}"""
    return svg_wrap(body)


def build_slide_03() -> str:
    stages = [
        ("01", "需求调研", "01_brief.md", "明确受众/页数/主题", TOK["accent_primary"]),
        ("02", "便利贴大纲", "02_outline.json", "金字塔结构可调序", TOK["accent_primary"]),
        ("03", "逐页检索", "03_research.md", "事实数据分层核验", TOK["accent_tertiary"]),
        ("04", "线框策划稿", "04_wireframe.html", "黑白灰先锁定版位", TOK["accent_secondary"]),
        ("05", "锁色与质检", "deck.pptx / html", "SVG审计+PNG复核", TOK["accent_primary"]),
    ]
    nodes_svg = []
    start_x = 80
    node_w = 200
    gap = 30
    for i, (num, name, art, sub, col) in enumerate(stages):
        nx = start_x + i * (node_w + gap)
        ny = 198
        nodes_svg.append(
            f'  <rect x="{nx}" y="{ny}" width="{node_w}" height="186" rx="14" fill="{TOK["card_alt_bg"]}" stroke="{col}" stroke-width="1.3"/>\n'
            f'  <rect x="{nx + 16}" y="{ny}" width="{node_w - 32}" height="4" rx="2" fill="{col}"/>\n'
            f'  <text x="{nx + 18}" y="{ny + 38}" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{col}">STAGE {num}</text>\n'
            f'  <text x="{nx + 18}" y="{ny + 70}" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK["text_primary"]}">{escape(name)}</text>\n'
            f'  <rect x="{nx + 18}" y="{ny + 90}" width="{node_w - 36}" height="28" rx="6" fill="{TOK["canvas_bg"]}" stroke="{TOK["border"]}"/>\n'
            f'  <text x="{nx + 28}" y="{ny + 109}" font-family="{FONT_MONO}" font-size="11" fill="{TOK["text_secondary"]}">{escape(art)}</text>\n'
            f'  <text x="{nx + 18}" y="{ny + 150}" font-family="{FONT_SANS}" font-size="13" fill="{TOK["text_secondary"]}">{escape(sub)}</text>'
        )
        if i < len(stages) - 1:
            ax1 = nx + node_w + 5
            ax2 = nx + node_w + gap - 6
            ay = ny + 93
            nodes_svg.append(
                f'  <line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{TOK["accent_primary"]}" stroke-width="2"/>\n'
                f'  <polygon points="{ax2},{ay-5} {ax2+7},{ay} {ax2},{ay+5}" fill="{TOK["accent_primary"]}"/>'
            )

    gates = [
        ("GATE 01 · 结构与密度锁", "先定文案与格子，再谈视觉", [
            "Stage 2 大纲用 JSON 固定每页核心结论",
            "与布局原型；Stage 4 黑白线框提前暴露",
            "文字过密问题，避免带样式返工。"
        ], TOK["accent_primary"], 48, 381),
        ("GATE 02 · 色板与配图锁", "同一份 Token 管住全页像素", [
            "palette_engine 导出统一色值；图表直接",
            "复用 card_bg 与 SciencePlots 色轮，AI 配图",
            "强制注入无缝背景与禁色合同。"
        ], TOK["accent_tertiary"], 449, 382),
        ("GATE 03 · 静态与渲染双检", "未过门禁严禁输出 PPTX", [
            "audit_svg 拦截不兼容标签与文字越界；",
            "render_and_qa 无头出图 1920×1080 并",
            "计算色板和谐度，逐页目视复核后交付。"
        ], TOK["accent_secondary"], 851, 381),
    ]
    gates_svg = []
    for tag, heading, lines, col, gx, gw in gates:
        gates_svg.append(
            f'  <rect x="{gx}" y="448" width="{gw}" height="220" rx="16" fill="{TOK["card_bg"]}" stroke="{TOK["border"]}" stroke-width="1.2"/>\n'
            f'  <rect x="{gx + 24}" y="472" width="10" height="10" rx="5" fill="{col}"/>\n'
            f'  <text x="{gx + 42}" y="482" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{col}">{escape(tag)}</text>\n'
            f'  <text x="{gx + 24}" y="518" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="{TOK["text_primary"]}">{escape(heading)}</text>\n'
            + multiline_text(gx + 24, 554, lines, font_size=14, line_h=24, fill=TOK["text_secondary"])
        )

    body = f"""{header_footer("PART 01 · FIVE-STAGE PIPELINE", "五阶段门禁流水线：用确定性工程管住 AI 幻觉与排版失控", 3)}

  <!-- Top Hero Pipeline Card -->
  <rect x="48" y="120" width="1184" height="308" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="80" y="160" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="{TOK['text_primary']}">端到端可追溯工程链路（每一步均落盘标准工件，可单独复用或局部微调）</text>
  <text x="1200" y="160" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{TOK['accent_primary']}">5 STAGES · 3 QUALITY GATES</text>
{"".join(nodes_svg)}

  <!-- Bottom 3 Gate Cards -->
{"".join(gates_svg)}"""
    return svg_wrap(body)


def build_slide_04(chart_uri: str) -> str:
    # Swatch bar showing actual synced SciencePlots vibrant + nature colors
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
        sx = 856 + i * 58
        sw_svg.append(
            f'  <rect x="{sx}" y="276" width="48" height="34" rx="7" fill="{hx}"/>\n'
            f'  <text x="{sx + 24}" y="328" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TOK["text_secondary"]}">{name}</text>\n'
            f'  <text x="{sx + 24}" y="344" text-anchor="middle" font-family="{FONT_MONO}" font-size="9" fill="{TOK["text_muted"]}">{hx}</text>'
        )

    body = f"""{header_footer("PART 02 · SCIENCEPLOTS × IMAGE HARMONY", "SciencePlots 色轮 × 配图像素审计：彻底消除贴图撞色割裂感", 4)}
  <defs>
    <clipPath id="chartClip"><rect x="72" y="182" width="716" height="418" rx="10"/></clipPath>
  </defs>

  <!-- Left 65% Hero Chart Card -->
  <rect x="48" y="120" width="764" height="548" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="72" y="156" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="{TOK['text_primary']}">SciencePlots 锁色实测图（背景零色差融合 #131B2E）</text>
  {pill(646, 134, 142, 28, "审计分 100/100", "#113A3B", TOK['accent_tertiary'], TOK['accent_tertiary'])}
  <image xlink:href="{chart_uri}" href="{chart_uri}" x="72" y="182" width="716" height="418" preserveAspectRatio="xMidYMid meet" clip-path="url(#chartClip)"/>
  <text x="72" y="638" font-family="{FONT_SANS}" font-size="12" fill="{TOK['text_muted']}">注：该柱状图由 scripts/generate_chart.py 自动渲染，直接读取 tech-dark 主题 card_bg 与 Paul Tol Vibrant 色轮。</text>

  <!-- Right Top Card: SciencePlots Fusion -->
  <rect x="832" y="120" width="400" height="264" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="856" y="154" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_primary']}">SCIENCEPLOTS × NATURE FUSION</text>
  <text x="856" y="188" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK['text_primary']}">13 套科学色轮一键同步</text>
  {multiline_text(856, 218, [
      "直接解析本地 SciencePlots 仓库的 Paul Tol",
      "色盲友好色轮，并融合 6 套演示 Design Token。"
  ], font_size=13, line_h=21, fill=TOK['text_secondary'])}
{"".join(sw_svg)}

  <!-- Right Bottom Card: Pixel Delta-E Gate -->
  <rect x="832" y="404" width="400" height="264" rx="16" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}" stroke-opacity="0.55" stroke-width="1.2"/>
  <text x="856" y="438" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_secondary']}">AUTOMATED COLOR HARMONY GATE</text>
  <text x="856" y="472" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK['text_primary']}">CIE Lab ΔE 像素级配图门禁</text>
  {multiline_text(856, 504, [
      "1. 生图前：image-brief 锁定背景 Hex 与禁色清单",
      "2. 生图后：量化主导色并计算感知色差 ΔE",
      "3. 极性检查：拦截暗黑页白底框与边缘硬切块",
      "4. 评分低于 70 或撞色超标即自动打回重制"
  ], font_size=13, line_h=24, fill=TOK['text_secondary'])}
  <text x="856" y="638" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_tertiary']}">PASS ≥ 80   |   WARN 70-79   |   FAIL &lt; 70</text>"""
    return svg_wrap(body)


def build_slide_05() -> str:
    redlines = [
        ("禁 <foreignObject>", "PPT 转形状会直接丢弃 HTML 内容"),
        ("禁 CSS var(--*)", "颜色字号全部写内联 XML 属性"),
        ("禁 feGaussianBlur", "避免 WPS/Office 出现黑色糊块"),
        ("禁外链图片 URL", "统一转 base64 data URI 离线可用"),
    ]
    rl_svg = []
    for i, (k, v) in enumerate(redlines):
        col_i = i % 2
        row_i = i // 2
        rx = 552 + col_i * 334
        ry = 208 + row_i * 76
        rl_svg.append(
            f'  <rect x="{rx}" y="{ry}" width="318" height="62" rx="10" fill="{TOK["card_alt_bg"]}" stroke="{TOK["border"]}"/>\n'
            f'  <rect x="{rx + 12}" y="{ry + 16}" width="8" height="8" rx="4" fill="{TOK["semantic_negative"]}"/>\n'
            f'  <text x="{rx + 28}" y="{ry + 25}" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{TOK["text_primary"]}">{escape(k)}</text>\n'
            f'  <text x="{rx + 28}" y="{ry + 47}" font-family="{FONT_SANS}" font-size="12" fill="{TOK["text_secondary"]}">{escape(v)}</text>'
        )

    body = f"""{header_footer("PART 02 · BENTO GRID & NATIVE PPTX", "Bento Grid 坐标食谱 + OOXML svgBlip：兼得高颜值与 PPT 原生可编辑", 5)}

  <!-- Left Tall Hero: 1280x720 Bento Grid Blueprint -->
  <rect x="48" y="120" width="460" height="548" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="72" y="156" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_primary']}">1280 × 720 BENTO BLUEPRINT</text>
  <text x="72" y="190" font-family="{FONT_SANS}" font-size="20" font-weight="700" fill="{TOK['text_primary']}">6 套精确坐标食谱 + 中文折行预算</text>

  <!-- Mini visual schematic of Bento Grid -->
  <rect x="76" y="216" width="404" height="228" rx="12" fill="{TOK['canvas_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <rect x="92" y="232" width="372" height="26" rx="5" fill="{TOK['card_alt_bg']}" stroke="{TOK['border']}"/>
  <text x="104" y="249" font-family="{FONT_MONO}" font-size="10" fill="{TOK['text_muted']}">HEADER ZONE · margin-x = 48px</text>
  <rect x="92" y="268" width="144" height="160" rx="8" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}" stroke-width="1.2"/>
  <text x="164" y="346" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{TOK['accent_primary']}">HERO CARD</text>
  <text x="164" y="366" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TOK['text_secondary']}">460 × 548</text>
  <rect x="248" y="268" width="216" height="74" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['accent_tertiary']}" stroke-width="1.1"/>
  <text x="356" y="309" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" fill="{TOK['accent_tertiary']}">WIDE · 704 × 264</text>
  <rect x="248" y="354" width="102" height="74" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['accent_secondary']}" stroke-width="1.1"/>
  <text x="299" y="395" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TOK['accent_secondary']}">KPI A</text>
  <rect x="362" y="354" width="102" height="74" rx="8" fill="{TOK['card_alt_bg']}" stroke="{TOK['border']}" stroke-width="1.1"/>
  <text x="413" y="395" text-anchor="middle" font-family="{FONT_MONO}" font-size="10" fill="{TOK['text_secondary']}">KPI B</text>

  <!-- Math Formula Box -->
  <rect x="76" y="464" width="404" height="176" rx="12" fill="{TOK['card_alt_bg']}" stroke="{TOK['border']}"/>
  <text x="96" y="494" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_secondary']}">ANTI-OVERFLOW METRIC</text>
  {multiline_text(96, 524, [
      "• 卡片最小间距 ≥ 20px，内边距 ≥ 24px",
      "• 中文字符估算宽度 ≈ 1.02 × font-size",
      "• 英文/数字估算宽度 ≈ 0.56 × font-size",
      "• 所有长文本用 <tspan> 手动分行，绝不越界"
  ], font_size=13, line_h=24, fill=TOK['text_secondary'])}

  <!-- Right Top Wide Card: 4 Redlines -->
  <rect x="528" y="120" width="704" height="264" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="552" y="154" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['semantic_negative']}">POWERPOINT / WPS SVG COMPATIBILITY REDLINES</text>
  <text x="552" y="188" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK['text_primary']}">audit_svg.py 静态门禁：零容忍拦截四大兼容黑洞</text>
{"".join(rl_svg)}

  <!-- Right Bottom Left: OOXML Dual Layer -->
  <rect x="528" y="404" width="342" height="264" rx="16" fill="{TOK['card_highlight_bg']}" stroke="{TOK['accent_primary']}" stroke-opacity="0.55" stroke-width="1.2"/>
  <text x="552" y="438" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_primary']}">NATIVE EDITABLE PPTX</text>
  <text x="552" y="476" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">双层 OOXML 封装</text>
  {multiline_text(552, 514, [
      "build_pptx.py 同时写入：",
      "• Office 2016+ 原生 svgBlip",
      "  矢量层（可右键转为形状）",
      "• 1920×1080 高清 PNG 回退",
      "  确保缩略图与旧版完美显示"
  ], font_size=13, line_h=24, fill=TOK['text_secondary'])}

  <!-- Right Bottom Right: Offline HTML Preview -->
  <rect x="890" y="404" width="342" height="264" rx="16" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <text x="914" y="438" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{TOK['accent_tertiary']}">INTERACTIVE PREVIEW</text>
  <text x="914" y="476" font-family="{FONT_SANS}" font-size="22" font-weight="700" fill="{TOK['text_primary']}">单文件离线演播器</text>
  {multiline_text(914, 514, [
      "build_preview.py 一键输出：",
      "• 键盘翻页、缩略图总览(G)",
      "• 全屏路演(F)与线框对照",
      "• 内置 Design Token 色板",
      "  抽屉(P)随时核验每一色值"
  ], font_size=13, line_h=24, fill=TOK['text_secondary'])}"""
    return svg_wrap(body)


def build_slide_06() -> str:
    kpis = [
        ("6 套", "高颜值 Design Token 主题", TOK["accent_primary"], 96),
        ("13 套", "SciencePlots 科学色轮融合", TOK["accent_tertiary"], 480),
        ("100%", "PPT 原生矢量 + 闭环质检", TOK["accent_secondary"], 864),
    ]
    kpi_svg = []
    for big, label, col, kx in kpis:
        kpi_svg.append(
            f'  <text x="{kx}" y="274" font-family="{FONT_SANS}" font-size="44" font-weight="700" fill="{col}">{escape(big)}</text>\n'
            f'  <text x="{kx}" y="308" font-family="{FONT_SANS}" font-size="15" fill="{TOK["text_secondary"]}">{escape(label)}</text>'
        )

    steps = [
        ("01", "直接对话调用 Skill", [
            "已安装至 ~/.agents/skills/ppt-agent",
            "只需说“帮我做一份 XXX 的 PPT”，",
            "自动从 Stage 1 调研一路跑完交付。"
        ], TOK["accent_primary"], 48, 381),
        ("02", "自定义或同步新配色", [
            "编辑 palettes/themes.json 或运行",
            "scienceplots_sync.py，即可同步本地",
            "SciencePlots 仓库色轮并更新技能。"
        ], TOK["accent_tertiary"], 449, 382),
        ("03", "全自动门禁复核交付", [
            "所有图表与配图自动过 ΔE 色板审计，",
            "同时交付可编辑 .pptx、独立 .svg、",
            "1080p 验收截图与离线 preview.html。"
        ], TOK["accent_secondary"], 851, 381),
    ]
    st_svg = []
    for num, heading, lines, col, sx, sw in steps:
        st_svg.append(
            f'  <rect x="{sx}" y="424" width="{sw}" height="244" rx="16" fill="{TOK["card_bg"]}" stroke="{TOK["border"]}" stroke-width="1.2"/>\n'
            f'  <rect x="{sx + 24}" y="450" width="38" height="28" rx="8" fill="{TOK["card_alt_bg"]}" stroke="{col}"/>\n'
            f'  <text x="{sx + 43}" y="469" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{col}">{num}</text>\n'
            f'  <text x="{sx + 24}" y="512" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="{TOK["text_primary"]}">{escape(heading)}</text>\n'
            + multiline_text(sx + 24, 550, lines, font_size=14, line_h=26, fill=TOK["text_secondary"])
        )

    body = f"""{header_footer("CLOSING · READY TO USE", "即刻开跑：一套仓库，全场景复用", 6)}
  <defs>
    <linearGradient id="closeBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{TOK['accent_primary']}"/>
      <stop offset="50%" stop-color="{TOK['accent_tertiary']}"/>
      <stop offset="100%" stop-color="{TOK['accent_secondary']}"/>
    </linearGradient>
  </defs>

  <!-- Top Summary Hero -->
  <rect x="48" y="120" width="1184" height="280" rx="18" fill="{TOK['card_bg']}" stroke="{TOK['border']}" stroke-width="1.2"/>
  <rect x="68" y="120" width="1144" height="4" rx="2" fill="url(#closeBar)"/>
  <text x="96" y="172" font-family="{FONT_SANS}" font-size="24" font-weight="700" fill="{TOK['text_primary']}">告别撞色贴图与不可编辑盲盒，用专家流水线生产每一套演示文稿</text>
  <line x1="96" y1="198" x2="1184" y2="198" stroke="{TOK['border']}" stroke-width="1"/>
{"".join(kpi_svg)}
  <rect x="96" y="340" width="1088" height="38" rx="8" fill="{TOK['canvas_bg']}" stroke="{TOK['border']}"/>
  <text x="116" y="364" font-family="{FONT_MONO}" font-size="12" fill="{TOK['accent_primary']}">$ python scripts/install_skill.py  &amp;&amp;  python skills/ppt-agent/scripts/palette_engine.py list</text>

  <!-- Bottom 3 Cards -->
{"".join(st_svg)}"""
    return svg_wrap(body)


def main() -> None:
    hero_path = DEMO_DIR / "assets" / "hero_bento_core.png"
    chart_path = DEMO_DIR / "assets" / "chart_palette_comparison.png"
    generate_isometric_hero(hero_path)
    print(f"Generated isometric hero visual -> {hero_path}")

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
        print(f"Wrote {out.name} ({len(content):,} chars)")


if __name__ == "__main__":
    main()
