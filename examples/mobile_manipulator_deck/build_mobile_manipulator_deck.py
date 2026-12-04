#!/usr/bin/env python3
"""Full 10-Slide Defense Presentation Builder (Mode A: Document-Grounded + Local GPT Verified).

Builds:
  - 4 crisp 300 DPI STIX mathematical expressions (Eq 2-7, 3-2, 3-6, 3-7)
  - 1 native editable SciencePlots grouped bar chart (`chart_c0_c3.json` + PNG)
  - 4 independent modular `paper-figure` sub-figures (`sub_figures/sub_*.svg` + `rendered/sub_*.png`)
  - 10 publication-grade 1280x720 SVG slides (`slides/slide_01..10.svg`) with two-level nav,
    extracted real PDF simulation photos (`assets/pdf_figs/*.png`), academic three-line tables,
    grouped 4-state slot verification flow, and embedded Slide 04 modular Figure 1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageChops

DECK_DIR = Path(__file__).resolve().parent
REPO_ROOT = DECK_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ppt-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from deck_kit import DeckKit
from figure_kit import FigureKit
from generate_chart import render_chart
from palette_engine import get_theme
from render_math import render_expr


CHAPTERS = ["研究背景", "系统架构", "协同控制", "实验验证"]


def trim_white_margin(src: Path, dst: Path, pad: int = 8) -> Path:
    """Crop redundant near-white outer margins from extracted PDF images for balanced framing."""
    im = Image.open(src).convert("RGB")
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg)
    bbox = diff.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(im.width, r + pad)
        b = min(im.height, b + pad)
        im = im.crop((l, t, r, b))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst)
    return dst


def crop_pdf_top_strip(src: Path, dst: Path, frac_bottom_cut: float = 0.08) -> Path:
    """Cleanly strip baked-in sub-captions from the 2x2 quad PDF figure (mid & bottom caption strips)."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Top panels (0%..44.5%) + Bottom panels (51.5%..92.8%) — drops tiny 7px baked-in captions!
    top_band = im.crop((0, 0, w, int(round(h * 0.445))))
    bot_band = im.crop((0, int(round(h * 0.515)), w, int(round(h * 0.928))))
    pad_mid = 14
    canvas = Image.new("RGB", (w, top_band.height + pad_mid + bot_band.height), (255, 255, 255))
    canvas.paste(top_band, (0, 0))
    canvas.paste(bot_band, (0, top_band.height + pad_mid))
    dst.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(dst)
    return dst


def fit_pdf_img(kit: DeckKit, x: int, y: int, max_w: int, max_h: int, img_path: Path) -> str:
    """Embed a real PDF-extracted image preserving its exact aspect ratio centered in (x, y, max_w, max_h)."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    scale = min(max_w / max(iw, 1), max_h / max(ih, 1))
    fw = int(round(iw * scale))
    fh = int(round(ih * scale))
    fx = x + (max_w - fw) // 2
    fy = y + (max_h - fh) // 2
    uri = kit.img_data_uri(img_path)
    return (
        f'  <image x="{fx}" y="{fy}" width="{fw}" height="{fh}" '
        f'preserveAspectRatio="xMidYMid meet" xlink:href="{uri}"/>'
    )


def four_line_box(
    fig: FigureKit,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: list[str],
    accent: str = "primary",
    style: str = "tinted",
    title_size: int = 15,
    sub_size: int = 13,
) -> str:
    tok = fig.tok
    sc = fig.resolve_color(accent)
    if style == "highlight":
        fc, tc, subc = sc, "#FFFFFF", "#FFFFFF"
    elif style == "emphasis":
        fc, tc, subc = fig.tint(accent, 0.15), tok["text_primary"], tok["text_secondary"]
    elif style == "solid":
        fc, tc, subc = tok["card_bg"], tok["text_primary"], tok["text_secondary"]
    else:
        fc, tc, subc = fig.tint(accent, 0.15), tok["text_primary"], tok["text_secondary"]

    cx = x + w / 2.0
    sw_px = "2.1" if style == "emphasis" else "1.4"
    parts = [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
        f'fill="{fc}" stroke="{sc}" stroke-width="{sw_px}"/>',
    ]
    if style == "emphasis":
        parts.append(
            f'  <rect x="{x + 6:.1f}" y="{y:.1f}" width="{w - 12:.1f}" height="4" rx="2" fill="{sc}"/>'
        )
    parts.append(
        f'  <text x="{cx:.1f}" y="{y + 25:.1f}" text-anchor="middle" font-family="{fig.font_sans}" '
        f'font-size="{title_size}" font-weight="700" fill="{tc}">{escape(title)}</text>'
    )
    if len(lines) == 2:
        ys = [y + 52, y + 76]
    else:
        ys = [y + 49, y + 72, y + 95]
    for ly, txt in zip(ys, lines):
        parts.append(
            f'  <text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="{fig.font_sans}" '
            f'font-size="{sub_size}" fill="{subc}">{escape(txt)}</text>'
        )
    return "\n".join(parts)


# ==============================================================================
# Slide 04 Modular Paper-Figure Sub-Figures (Built standalone first!)
# ==============================================================================
def build_s04_sub_task_dp(fig: FigureKit, math_dp_png: Path, dw: float, dh: float) -> tuple[int, int, str]:
    w, h = 274, 492
    tok = fig.tok
    bx, by, bw, bh = 22.0, 184.0, w - 44.0, 74.0
    mx = bx + (bw - dw) / 2.0
    my = by + (bh - dh) / 2.0
    parts = [
        fig.swimlane_box(0, 0, w, h, "任务解析与全局调度", accent="primary", dashed=False, fill=tok["card_bg"], title_size=17),
        fig.module_box(16, 48, w - 32, 62, "语义任务解析", sublabel="parser_node · 三重校核 JSON", accent="primary", style="tinted", title_size=15, sub_size=13),
        fig.arrow_line(w / 2, 110, w / 2, 130, color="primary", stroke_w=2.0),
        f'  <rect x="16" y="132" width="{w - 32}" height="158" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_primary"]}" stroke-width="1.3"/>',
        f'  <text x="{w / 2:.1f}" y="155" text-anchor="middle" font-family="{fig.font_sans}" font-size="15" font-weight="700" fill="{tok["text_primary"]}">记忆化动态规划排序</text>',
        f'  <text x="{w / 2:.1f}" y="174" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" fill="{tok["text_secondary"]}">57 节点 · 503 有向通行代价</text>',
        f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fig.deck.math_img(int(round(mx)), int(round(my)), int(round(dw)), int(round(dh)), math_dp_png, align="center"),
        f'  <text x="{w / 2:.1f}" y="279" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" fill="{tok["accent_primary"]}">空载 + 带载 + 风险总耗时最小化</text>',
        fig.arrow_line(w / 2, 290, w / 2, 310, color="primary", stroke_w=2.0),
        four_line_box(
            fig, 16, 312, w - 32, 88,
            "12 方位环形停靠选位",
            ["标称半径 0.35 m · 30° 展开", "净空初筛 → Nav2 估时排序"],
            accent="secondary", style="tinted",
        ),
        fig.arrow_line(w / 2, 400, w / 2, 420, color="primary", stroke_w=2.0),
        fig.module_box(16, 422, w - 32, 58, "任务编排器状态机", sublabel="8 候选货源 · 15 目标槽位协同", accent="primary", style="highlight", title_size=15, sub_size=13),
    ]
    return w, h, "\n".join(parts)


def build_s04_sub_nav_dock(fig: FigureKit) -> tuple[int, int, str]:
    w, h = 592, 228
    tok = fig.tok
    parts = [
        fig.swimlane_box(0, 0, w, h, "跨区动态避障与近场精对接", badge="Nav2 → 近场交接", accent="secondary", dashed=True, title_size=17),
        four_line_box(fig, 14, 48, 134, 118, "Nav2 + MPPI", ["20 Hz·1000 轨迹", "2.8 s 预测窗口", "双箱动态避障"], accent="secondary", style="tinted"),
        fig.arrow_line(148, 107, 162, 107, color="primary", stroke_w=2.0),
        four_line_box(fig, 164, 48, 134, 118, "速度平滑与监视", ["/cmd_vel 限幅", "TTC 前瞻估计", "动态降速安全滤波"], accent="primary", style="tinted"),
        fig.arrow_line(298, 107, 312, 107, color="warning", stroke_w=2.0),
        four_line_box(fig, 314, 48, 110, 118, "交接门控", ["[0.50, 0.85] m", "取消活动导航", "0.10 s 零速核验"], accent="warning", style="tinted"),
        fig.arrow_line(424, 107, 438, 107, color="secondary", stroke_w=2.0),
        four_line_box(fig, 440, 48, 138, 118, "50 Hz 近场对接", ["r ∈ [0.35, 0.48] m", "防撞硬下限 0.22 m", "稳停保持 0.60 s"], accent="secondary", style="emphasis"),
        f'  <rect x="14" y="177" width="{w - 28}" height="38" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="201" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["text_secondary"]}">AMCL 全局定位 · 25 Hz 足迹间隙探针 · 航向误差 ≤ 0.20 rad 终停放行</text>',
    ]
    return w, h, "\n".join(parts)


def build_s04_sub_vision_grasp(fig: FigureKit, math_rgbd_png: Path, rw: float, rh: float) -> tuple[int, int, str]:
    w, h = 592, 228
    tok = fig.tok
    bx, by, bw, bh = 22.0, 95.0, 188.0, 64.0
    mx = bx + (bw - rw) / 2.0
    my = by + (bh - rh) / 2.0
    parts = [
        fig.swimlane_box(0, 0, w, h, "RGB-D 视觉定位与 MoveIt 2 抓取", badge="眼在手上 · 三重校验", accent="tertiary", dashed=True, title_size=17),
        f'  <rect x="14" y="48" width="204" height="118" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_tertiary"]}" stroke-width="1.3"/>',
        f'  <text x="116" y="70" text-anchor="middle" font-family="{fig.font_sans}" font-size="15" font-weight="700" fill="{tok["text_primary"]}">RGB-D 定位 (20 Hz)</text>',
        f'  <text x="116" y="88" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" fill="{tok["text_secondary"]}">HSV 分割 + 中位深度</text>',
        f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fig.deck.math_img(int(round(mx)), int(round(my)), int(round(rw)), int(round(rh)), math_rgbd_png, align="center"),
        fig.arrow_line(218, 107, 234, 107, color="tertiary", stroke_w=2.0),
        four_line_box(fig, 236, 48, 154, 118, "预抓取三重校验", ["悬停 0.100 m", "接触 0.003 m", "球腕 IK · 覆盖 ≥ 98%"], accent="tertiary", style="tinted"),
        fig.arrow_line(390, 107, 406, 107, color="purple", stroke_w=2.0),
        four_line_box(fig, 408, 48, 170, 118, "MoveIt 2 笛卡尔", ["步长 5 mm · 0.03 m/s", "跳变阈值 ≤ 0.15 rad", "/ATTACHLINK 夹持"], accent="purple", style="highlight"),
        f'  <rect x="14" y="177" width="{w - 28}" height="38" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="201" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["text_secondary"]}">tf2 时间戳同步 arm_base_link · 关节空间移位 + 笛卡尔直线下探融合</text>',
    ]
    return w, h, "\n".join(parts)


def build_s04_sub_verify_loop(fig: FigureKit) -> tuple[int, int, str]:
    w, h = 298, 492
    tok = fig.tok
    parts = [
        fig.swimlane_box(0, 0, w, h, "落点核验与仿真闭环评价", accent="positive", dashed=False, fill=tok["card_bg"], title_size=17),
        four_line_box(
            fig, 16, 48, w - 32, 86,
            "槽位释放与稳定等待",
            ["参考距 0.40 m · /DETACHLINK", "等待 0.25 s 后核验目标区边界"],
            accent="positive", style="tinted",
        ),
        fig.arrow_line(w / 2, 134, w / 2, 154, color="positive", stroke_w=2.0),
        f'  <rect x="16" y="156" width="{w - 32}" height="102" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <text x="{w / 2:.1f}" y="178" text-anchor="middle" font-family="{fig.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">槽位落点核验状态流转</text>',
        '  <g data-pptx-group="true" id="grp_slot_fsm">',
        fig.deck.pill(24, 190, 52, 28, "可用", bg=tok["card_bg"], border=tok["text_muted"], fg=tok["text_secondary"], font_size=13),
        fig.arrow_line(76, 204, 90, 204, color="muted", stroke_w=1.8),
        fig.deck.pill(91, 190, 52, 28, "预留", bg=fig.tint("secondary", 0.15), border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=13),
        fig.arrow_line(143, 204, 157, 204, color="secondary", stroke_w=1.8),
        fig.deck.pill(158, 190, 52, 28, "释放", bg=fig.tint("primary", 0.15), border=tok["accent_primary"], fg=tok["accent_primary"], font_size=13),
        fig.arrow_line(210, 204, 224, 204, color="positive", stroke_w=1.8),
        fig.deck.pill(225, 190, 50, 28, "核验", bg=tok["semantic_positive"], border=tok["semantic_positive"], fg="#FFFFFF", font_size=13),
        '  </g>',
        f'  <text x="{w / 2:.1f}" y="242" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" fill="{tok["text_secondary"]}">落点存疑转入待确认 (UNKNOWN) 复查</text>',
        fig.arrow_line(w / 2, 258, w / 2, 278, color="secondary", stroke_w=2.0),
        fig.module_box(16, 280, w - 32, 64, "障碍地图回写与规划退离", sublabel="已放物块更新代价地图 · 触发 DP 重算", accent="secondary", style="tinted", title_size=15, sub_size=13),
        fig.arrow_line(w / 2, 344, w / 2, 364, color="positive", stroke_w=2.0),
        f'  <rect x="16" y="366" width="{w - 32}" height="114" rx="10" fill="{fig.tint("positive", 0.12)}" stroke="{tok["semantic_positive"]}" stroke-width="1.3"/>',
        f'  <text x="{w / 2:.1f}" y="390" text-anchor="middle" font-family="{fig.font_sans}" font-size="14" font-weight="700" fill="{tok["semantic_positive"]}">15 批 / 288 轮 Gazebo 仿真基准</text>',
        f'  <line x1="28" y1="400" x2="{w - 28}" y2="400" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="422" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["text_primary"]}">代表轮 5 件：158.79 s (5/5 核验)</text>',
        f'  <text x="{w / 2:.1f}" y="446" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["text_primary"]}">509 项作业：单件中位耗时 33.4 s</text>',
        f'  <text x="{w / 2:.1f}" y="470" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">C3 避障：171.1 s 中位 · 87.5% 完成</text>',
    ]
    return w, h, "\n".join(parts)


# ==============================================================================
# Individual Slides (01 .. 10)
# ==============================================================================
def build_slide_01(kit: DeckKit, fig_p08_trimmed: Path) -> str:
    tok = kit.tok
    body = [
        f'  <rect x="0" y="0" width="1280" height="8" fill="{tok["accent_primary"]}"/>',
        # Vertically balanced left column centered against right hero card (y=74..634)
        kit.pill(56, 94, 286, 36, "机器人学及其智能控制 · 专题答辩", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=15),
        f'  <text x="56" y="196" font-family="{kit.font_sans}" font-size="44" font-weight="700" fill="{tok["text_primary"]}">动态仓储移动机械臂的</text>',
        f'  <text x="56" y="256" font-family="{kit.font_sans}" font-size="44" font-weight="700" fill="{tok["accent_primary"]}">导航与抓取协同控制</text>',
        kit.rich_text(
            56, 304,
            "打通 **ROS 2 Humble × Nav2 MPPI × RGB-D 三重校验**\n**× 闭环核验** 移动操作全链路，\n实现动态障碍下的多物块有序搬运。",
            box_w=520, font_size=20, line_h=32,
        ),
        kit.pill(56, 408, 174, 34, "57 节点 DP 调度", bg=tok["card_alt_bg"], border=tok["border"], fg=tok["accent_primary"], font_size=15),
        kit.pill(242, 408, 176, 34, "50 Hz 近场对接", bg=tok["card_alt_bg"], border=tok["border"], fg=tok["accent_secondary"], font_size=15),
        kit.pill(430, 408, 176, 34, "288 轮仿真验证", bg=tok["card_alt_bg"], border=tok["border"], fg=tok["semantic_positive"], font_size=15),
        f'  <line x1="56" y1="496" x2="606" y2="496" stroke="{tok["border"]}" stroke-width="1.4"/>',
        f'  <text x="56" y="540" font-family="{kit.font_sans}" font-size="19" font-weight="700" fill="{tok["text_primary"]}">汇报人：高子明（自动化 2403）</text>',
        f'  <text x="56" y="576" font-family="{kit.font_sans}" font-size="17" fill="{tok["text_secondary"]}">武汉理工大学人工智能学院 · 任课教师：罗晶、唐必伟</text>',
        # Right real Gazebo simulation figure card (uniform 14px white framing around trimmed image)
        kit.bento_card(636, 74, 596, 560, title="World2 仓储仿真与轮式六轴平台", badge="Gazebo 原生场景", style="solid"),
        f'  <rect x="658" y="142" width="552" height="270" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fit_pdf_img(kit, 672, 156, 524, 242, fig_p08_trimmed),
        kit.rich_text(
            664, 452,
            "左图展示包含 **A/B/C 三目标区与双往复动态障碍** 的主通道场景；右图展示 **差速底盘 + 六自由度机械臂 + 眼在手上 RGB-D** 物理仿真平台。",
            box_w=542, font_size=18, line_h=30,
        ),
        kit.pill(664, 570, 246, 34, "代表轮 5 件搬运：158.79 s", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=15),
        kit.pill(926, 570, 274, 34, "C3 完成率：87.5%（28/32）", bg="#E8F5EE", border=tok["semantic_positive"], fg=tok["semantic_positive"], font_size=15),
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_02(kit: DeckKit) -> str:
    items = [
        ("研究背景与三重耦合难题", "剖析底盘停靠、跨区交接与动态避障约束及 SOTA 对照", "第 03 页"),
        ("四层闭环架构与可达域", "ROS 2 分层控制架构图与改进 D-H / 雅可比停靠锚定", "第 04–05 页"),
        ("调度、避障与视觉抓取", "记忆化 DP 选位、MPPI + 50 Hz 对接及三重校验抓取", "第 06–08 页"),
        ("仿真基准与实机演进方向", "15 批 288 轮量化对比、C3 消融优选与真机迁移路线", "第 09–10 页"),
    ]
    body = [
        kit.toc_banner(
            items,
            title="汇报目录",
            subtitle="ARCHITECTURE · CONTROL · VALIDATION",
            project_desc="围绕 **多物块有序搬运** 任务，展示从运动学可达域推导、动态规划调度、近场控制交接到 288 轮仿真评测的完整闭环。",
        )
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_03(kit: DeckKit, fig: FigureKit) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "动态仓储搬运面临停靠、交接与避障三重耦合约束",
            active_chapter_idx=0,
            sub_tabs=["01 三重耦合难题"],
            active_sub_idx=0,
            chapters=CHAPTERS,
            chapter_no="01",
        ),
        # Left column: compact pain-point cards (gap >= 36 above body baseline, concise numeric line!)
        kit.bento_card(48, 114, 558, 158, title="痛点一 · 停靠决定逆解可行性", badge="可达域耦合", style="pain"),
        kit.rich_text(72, 188, "常规导航终点容差无法保证夹爪落入核心工作空间；停偏 >0.48 m 易伸直奇异，<0.22 m 则碰撞超限。", box_w=510, font_size=19, line_h=29),

        kit.bento_card(48, 294, 558, 158, title="痛点二 · 导航与近场硬切换震荡", badge="控制交接", style="pain"),
        kit.rich_text(72, 368, "全局规划更新慢（20 Hz）且含采样扰动；未核验 0.10 s 零速与观测时效直接抢权，极易引发过冲抖振。", box_w=510, font_size=19, line_h=29),

        kit.bento_card(48, 474, 558, 160, title="痛点三 · 动态障碍与贪心取物低效", badge="调度 × 避障", style="pain"),
        kit.rich_text(72, 548, "通道双往复箱体持续压缩净空；贪心就近取物提前耗尽优位货源，拉长跨区折返与反复避让停顿。", box_w=510, font_size=19, line_h=29),

        kit.upgrade_arrow(618, 344, w=54, h=46, label="协同破局", color="primary"),

        # Right column: Astra-calibrated SOTA positioning
        kit.bento_card(686, 114, 546, 520, title="本文定位：三约束显式闭环", badge="SOTA 边界对比", style="highlight"),
        kit.rich_text(710, 190, "**① 可达域转化（vs Reuleaux / ARMAR-6）：** 将六轴臂采样约束转化为标称半径 0.35 m 环形停靠位与 [0.35, 0.48] m 放行区，**抓取期间底盘静止**。", box_w=498, font_size=18, line_h=29),
        kit.rich_text(710, 306, "**② 分级交接（vs Go Fetch 开环抓取）：** 在 [0.50, 0.85] m 门控核验 0.10 s 零速后切入 **50 Hz 比例对接**，并与抓前三重校验串联。", box_w=498, font_size=18, line_h=29),
        kit.rich_text(710, 422, "**③ 闭环重规划：** MPPI（1,000 轨迹）配合碰撞前瞻限速；每次释放经 0.25 s 边界核验后回写代价地图触发 DP 重算。", box_w=498, font_size=18, line_h=29),

        f'  <rect x="710" y="538" width="498" height="74" rx="10" fill="{tok["card_bg"]}" stroke="{tok["border"]}" stroke-width="1.1"/>',
        fig.deck.pill(724, 558, 104, 34, "DP 全局排序", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        fig.arrow_line(828, 575, 848, 575, color="primary", stroke_w=2.0),
        fig.deck.pill(850, 558, 108, 34, "交接+近场停稳", bg=fig.tint("secondary", 0.15), border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=14),
        fig.arrow_line(958, 575, 978, 575, color="secondary", stroke_w=2.0),
        fig.deck.pill(980, 558, 108, 34, "三重校验抓取", bg=fig.tint("tertiary", 0.15), border=tok["accent_tertiary"], fg=tok["accent_tertiary"], font_size=14),
        fig.arrow_line(1088, 575, 1108, 575, color="positive", stroke_w=2.0),
        fig.deck.pill(1110, 558, 86, 34, "四态核验", bg=tok["semantic_positive"], border=tok["semantic_positive"], fg="#FFFFFF", font_size=14),

        kit.takeaway_banner("将**末端可达约束**、**分级交接门控**与**四态落点核验**串联闭环，系统性解耦多物块移动操作难题。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body), defs=fig.arrow_defs())


def build_slide_04(
    kit: DeckKit,
    fig: FigureKit,
    subs: dict[str, tuple[int, int, str]],
) -> str:
    """Slide 04: Embedded `paper-figure` Slide composed from 4 independent sub-figures."""
    tok = kit.tok
    placements = [
        ("task_dp", 30, 110, subs["task_dp"][2]),
        ("nav_dock", 332, 110, subs["nav_dock"][2]),
        ("vision_grasp", 332, 374, subs["vision_grasp"][2]),
        ("verify_loop", 952, 110, subs["verify_loop"][2]),
    ]
    groups_svg = []
    for name, tx, ty, sbody in placements:
        groups_svg.append(f'  <g id="sub_{name}" transform="translate({tx}, {ty})">\n{sbody}\n  </g>')

    body = [
        kit.nav_header(
            "ROS 2 四层闭环协同控制架构全景",
            active_chapter_idx=1,
            sub_tabs=["01 协同总架构", "02 运动学可达域"],
            active_sub_idx=0,
            chapters=CHAPTERS,
            chapter_no="02",
        ),
        *groups_svg,
        fig.arrow_line(304, 217, 330, 217, color="primary", stroke_w=2.4),
        fig.arrow_line(842, 338, 842, 372, color="secondary", stroke_w=2.4),
        f'  <rect x="742" y="344" width="90" height="22" rx="6" fill="{tok["canvas_bg"]}" stroke="{tok["accent_secondary"]}" stroke-width="1.1"/>',
        f'  <text x="787" y="360" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["accent_secondary"]}">终停放行</text>',
        fig.arrow_line(924, 481, 950, 481, color="purple", stroke_w=2.4),
        fig.ortho_arrow([(1101, 602), (1101, 624), (167, 624), (167, 604)], color="positive", stroke_w=2.2, dashed=True, arrow="end"),
        f'  <rect x="438" y="612" width="392" height="24" rx="12" fill="{tok["canvas_bg"]}" stroke="{tok["semantic_positive"]}" stroke-width="1.2"/>',
        f'  <text x="634" y="629" text-anchor="middle" font-family="{fig.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">落点核验与障碍更新闭环反馈 → 动态重规划剩余序列</text>',
        kit.takeaway_banner("四层闭环通过 **Topic / Service / Action** 解耦协同，单件核验失败可安全转入待确认并重规划。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body), defs=fig.arrow_defs())


def build_slide_05(kit: DeckKit, fig: FigureKit, fig_p13: Path, math_jac_png: Path) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "球腕逆解锚定 [0.35, 0.48] m 核心抓取带",
            active_chapter_idx=1,
            sub_tabs=["01 协同总架构", "02 运动学可达域"],
            active_sub_idx=1,
            chapters=CHAPTERS,
            chapter_no="02",
        ),
        kit.bento_card(48, 114, 510, 520, title="六自由度运动学与可操作度", badge="改进 D-H + 球腕", style="highlight"),
        kit.rich_text(72, 190, "**① 主臂可达圆环域：** 由 L2 = 0.140 m 与 L4 = 0.280 m 得腕心径向范围 **[0.140, 0.420] m**，取肘部上拱构型按 Z−(−Y)−Z 欧拉角解析腕部关节。", box_w=462, font_size=18, line_h=29),
        kit.rich_text(72, 290, "**② 雅可比与 Yoshikawa 可操作度：** 避开主臂伸直与腕轴共线奇异（式 2-7）：", box_w=462, font_size=18, line_h=28),
        f'  <rect x="72" y="346" width="462" height="96" rx="10" fill="{tok["card_bg"]}" stroke="{tok["border"]}" stroke-width="1.1"/>',
        kit.math_img(82, 352, 442, 84, math_jac_png, align="center"),
        kit.rich_text(72, 470, "**③ 近场停靠锚定结论：** 结合 0.15 rad 关节跳变门限与地面采样密度，选定标称半径 0.35 m，终停放行 **[0.35, 0.48] m**，过近保护阈值 0.22 m。", box_w=462, font_size=18, line_h=29),
        kit.pill(72, 578, 144, 34, "采样 5,200 组", bg=tok["card_bg"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        kit.pill(228, 578, 154, 34, "放行 0.35–0.48 m", bg=tok["card_bg"], border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=14),
        kit.pill(394, 578, 140, 34, "防撞 ≥ 0.22 m", bg="#FCEEEE", border=tok["semantic_negative"], fg=tok["semantic_negative"], font_size=14),

        kit.bento_card(578, 114, 654, 520, title="典型构型与末端正运动学采样（图 2-2）", badge="论文实测采样", style="solid"),
        f'  <rect x="598" y="178" width="614" height="310" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fit_pdf_img(kit, 606, 184, 598, 298, fig_p13),
        f'  <rect x="598" y="502" width="614" height="112" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(618, 534, "**左图 (a)** 对比零位、巡航与预抓取矢状面构型；**右图 (b)** 蓝色密集点云标示 z≈0 地面抓取核心带，与浅色 [0.35, 0.48] m 放行带、0.22 m 保护线精确重合。", box_w=574, font_size=18, line_h=29),

        kit.takeaway_banner("底盘终停距离 [0.35, 0.48] m 并非经验猜测，而是由 **六轴臂球腕逆解与 5,200 组可达点云** 定量约束。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_06(kit: DeckKit, fig: FigureKit, fig_p18: Path, math_dp_png: Path) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "记忆化 DP 排序与 12 方位净空选位",
            active_chapter_idx=2,
            sub_tabs=["01 调度与选位", "02 避障与对接", "03 视觉与抓取"],
            active_sub_idx=0,
            chapters=CHAPTERS,
            chapter_no="03",
        ),
        kit.bento_card(48, 114, 520, 520, title="57 节点记忆化 DP 任务排序", badge="式 (3-2) 求解", style="highlight"),
        kit.rich_text(72, 190, "场景散落 8 件物块、3 区共 15 槽位；基于 **57 个拓扑节点、503 条有向记录** 构建缓存式动态规划（边界 J(n, ℓ, ∅) = 0）：", box_w=472, font_size=18, line_h=29),
        f'  <rect x="72" y="260" width="472" height="108" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.1"/>',
        kit.math_img(82, 266, 452, 96, math_dp_png, align="center"),
        kit.rich_text(72, 396, "**单件五维时间代价：** 综合空载通行、带载运输、操作退离、货源空间风险与跨区切换惩罚五项加权耗时。", box_w=472, font_size=18, line_h=29),
        f'  <rect x="72" y="486" width="472" height="128" rx="10" fill="{tok["card_bg"]}" stroke="{tok["accent_secondary"]}" stroke-width="1.2"/>',
        kit.rich_text(90, 522, "**动态滚动作业机制：** 每完成 1 件核验即刷新可用货源、槽位占用与代价地图已放障碍，从实时位姿重算剩余序列，消除贪心损耗。", box_w=436, font_size=18, line_h=29),

        kit.bento_card(588, 114, 644, 520, title="12 方位环形停靠候选与筛排（图 3-2）", badge="标称半径 0.35 m", style="solid"),
        f'  <rect x="608" y="178" width="604" height="304" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fit_pdf_img(kit, 616, 184, 588, 292, fig_p18),
        f'  <rect x="608" y="496" width="604" height="118" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(628, 526, "**两阶段选位：** 以当前方位角 θ0 为起点按 30° 交替展开 12 候选 → ① 几何净空初筛剔除碰撞位；② 请求 **Nav2 估时排序** 生成准备位与后备列表。", box_w=564, font_size=18, line_h=29),

        kit.takeaway_banner("“**全局 DP 选物块** + **局部 12 方位净空/估时选位姿**”双层解耦规划，显著降低跨区折返与无效尝试。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_07(kit: DeckKit, fig: FigureKit, fig_p23_cropped: Path, math_obs_png: Path) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "MPPI 避障与 50 Hz 分级近场对接",
            active_chapter_idx=2,
            sub_tabs=["01 调度与选位", "02 避障与对接", "03 视觉与抓取"],
            active_sub_idx=1,
            chapters=CHAPTERS,
            chapter_no="03",
        ),
        # Top left card: generous gap below title (card y=112, title y=152, body y=190) + unified formula box
        kit.bento_card(48, 112, 668, 206, title="MPPI 局部规划与周期动态障碍", badge="20 Hz · 1000 轨迹", style="solid"),
        kit.rich_text(70, 188, "MPPI 每周期采样 **1,000 条、56 步（2.8 s）** 控制序列；叠加碰撞监视器前瞻限速与 100/50 Hz 高频 TF。", box_w=624, font_size=18, line_h=27),
        f'  <rect x="70" y="232" width="624" height="72" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.math_img(82, 236, 600, 64, math_obs_png, align="center"),

        # Lower left card: clean three-line table with generous column spacing & 0 overlap
        kit.bento_card(48, 330, 668, 306, title="分级交接与 50 Hz 对接参数", badge="0.10 s 零速交接", style="highlight"),
        kit.three_line_table(
            68, 390, 628,
            headers=["控制阶段", "触发/判据条件", "关键参数整定", "物理约束作用"],
            rows=[
                ["交接门控", "r ∈ [0.50, 0.85] m", "0.10 s 零速 · ≤0.20 s", "取消 Nav2 平滑让权"],
                ["过近保护", "r < 0.22 m", "v = 0, ω = 0 紧急驻停", "防止撞击目标物块"],
                ["对准保持", "航向偏 >0.20 rad\n横向容差 ±0.04 m", "比例增益 1.80 (50 Hz)\n速度上限 0.18 m/s", "50 Hz 纠偏至 0.35 m"],
                ["终停放行", "r ∈ [0.35, 0.48] m", "航向 ≤0.20 rad · 0.60 s", "触发 RGB-D 定位抓取"],
            ],
            col_widths=[102, 174, 182, 170],
            highlight_row=3,
            row_h=47,
            header_h=40,
            font_size=13,
        ),

        # Right card: cropped PDF image + clean 14px native sub-captions
        kit.bento_card(734, 112, 498, 524, title="动态通道代价地图与避让", badge="25 Hz 足迹探针", style="solid"),
        f'  <rect x="752" y="176" width="462" height="362" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fit_pdf_img(kit, 760, 182, 446, 350, fig_p23_cropped),
        f'  <rect x="752" y="548" width="462" height="72" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="983" y="576" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">(a) 接近动态障碍     (b) 局部代价地图与路径一</text>',
        f'  <text x="983" y="604" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_secondary"]}">(c) 侧向安全通行     (d) 局部代价地图与路径二</text>',

        kit.takeaway_banner("相比单一局部控制器，**MPPI 动态绕行 + 交接门控 + 50 Hz 比例对接** 兼顾跨区通行效率与稳停精度。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_08(kit: DeckKit, fig: FigureKit, fig_p20: Path, math_rgbd_png: Path) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "眼在手上 RGB-D 定位与三重校验抓取",
            active_chapter_idx=2,
            sub_tabs=["01 调度与选位", "02 避障与对接", "03 视觉与抓取"],
            active_sub_idx=2,
            chapters=CHAPTERS,
            chapter_no="03",
        ),
        # Top card: left-aligned 3-panel Gazebo capture + compact 3-step visual legend (>=16px bottom clearance!)
        kit.bento_card(48, 112, 1184, 246, title="Gazebo 目标分割、预抓取与带载抬升（图 3-5）", badge="RGB-D 20 Hz + MoveIt 2", style="solid"),
        f'  <rect x="68" y="172" width="734" height="170" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        fit_pdf_img(kit, 76, 176, 718, 162, fig_p20),
        f'  <rect x="818" y="172" width="394" height="170" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(838, 198, "**① (a) OpenCV HSV 掩膜**", box_w=354, font_size=16, line_h=22),
        kit.rich_text(862, 220, "安全核内部中位深度滤波", box_w=330, font_size=15, line_h=20),
        kit.rich_text(838, 250, "**② (b) 侧面 0.100 m 悬停**", box_w=354, font_size=16, line_h=22),
        kit.rich_text(862, 272, "同朝向双位姿无碰撞逆解", box_w=330, font_size=15, line_h=20),
        kit.rich_text(838, 302, "**③ (c) 0.03 m/s 夹持抬升**", box_w=354, font_size=16, line_h=22),
        kit.rich_text(862, 324, "直探覆盖 ≥98% 后刚体夹持", box_w=330, font_size=15, line_h=20),

        # Bottom left: RGB-D + Eq 3-6 + 3-check (1-line crisp bullets, generous clearance above box)
        kit.bento_card(48, 374, 582, 262, title="RGB-D 深度定位与三重校验", badge="式 (3-6) 齐次变换", style="highlight"),
        f'  <rect x="70" y="446" width="224" height="84" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.math_img(76, 452, 212, 72, math_rgbd_png, align="center"),
        kit.rich_text(308, 472, "• HSV 掩膜 + 中位深度抑跳变", box_w=308, font_size=17, line_h=24),
        kit.rich_text(308, 506, "• 时间戳变换至机械臂基座系", box_w=308, font_size=17, line_h=24),
        f'  <rect x="70" y="546" width="538" height="74" rx="8" fill="{tok["card_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(88, 576, "**三重校验门控：** 同一朝向对 0.100 m 悬停位 + 0.003 m 接触位求解无碰撞逆解，并要求 **笛卡尔直线覆盖率 ≥ 98%**。", box_w=502, font_size=17, line_h=27),

        # Bottom right: MoveIt 2 + unified Chinese 4-state verification flow matching Slide 04
        kit.bento_card(650, 374, 582, 262, title="MoveIt 2 进给与四态核验", badge="0.25 s 边界核验", style="solid"),
        kit.rich_text(672, 446, "**分阶段夹持：** 关节空间以 0.25× 速移至预抓取位 → 以 **0.005 m 步长、跳变 ≤ 0.15 rad、0.03 m/s** 下探夹持。", box_w=538, font_size=17, line_h=27),
        f'  <rect x="672" y="508" width="538" height="110" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.1"/>',
        f'  <text x="941" y="532" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["text_primary"]}">槽位释放与几何边界核验四态流转（参考距 0.40 m）</text>',
        '  <g data-pptx-group="true" id="grp_s08_fsm">',
        kit.pill(702, 548, 96, 34, "可用", bg=tok["card_bg"], border=tok["text_muted"], fg=tok["text_secondary"], font_size=15),
        fig.arrow_line(798, 565, 830, 565, color="muted", stroke_w=2.0),
        kit.pill(832, 548, 96, 34, "预留", bg=fig.tint("secondary", 0.15), border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=15),
        fig.arrow_line(928, 565, 960, 565, color="secondary", stroke_w=2.0),
        kit.pill(962, 548, 96, 34, "释放", bg=fig.tint("primary", 0.15), border=tok["accent_primary"], fg=tok["accent_primary"], font_size=15),
        fig.arrow_line(1058, 565, 1090, 565, color="positive", stroke_w=2.0),
        kit.pill(1092, 548, 96, 34, "核验", bg=tok["semantic_positive"], border=tok["semantic_positive"], fg="#FFFFFF", font_size=15),
        '  </g>',
        f'  <text x="941" y="604" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" fill="{tok["text_secondary"]}">释放后静止 0.25 s 核验边界，落点存疑转入待确认复查</text>',

        kit.takeaway_banner("通过 **安全核中位滤波 + 双位姿无碰撞 IK + 0.25 s 边界核验**，阻断感知噪声与机械奇异风险。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body), defs=fig.arrow_defs())


def build_slide_09(kit: DeckKit, chart_png: Path) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "288 轮仿真：C3 中位 171.1 s · 完成率 87.5%",
            active_chapter_idx=3,
            sub_tabs=["01 仿真基准对比", "02 总结与展望"],
            active_sub_idx=0,
            chapters=CHAPTERS,
            chapter_no="04",
        ),
        kit.kpi_card(48, 112, 378, 140, value="158.79", unit="s", label="代表轮 5 件有序搬运耗时", sublabel="5/5 严格入区 · 净尝试 156.19 s", accent="primary", value_size=46, style="solid"),
        kit.kpi_card(451, 112, 378, 140, value="33.4", unit="s", label="509 项成功作业单件中位耗时", sublabel="P90 耗时 49.9 s · 15 批 288 轮归档", accent="secondary", value_size=46, style="solid"),
        kit.kpi_card(854, 112, 378, 140, value="87.5", unit="%", label="C3 定案配置有效完成率（28/32）", sublabel="主障碍重叠 1,351.3 次/千秒（最低）", accent="positive", value_size=46, style="highlight"),

        kit.bento_card(48, 268, 594, 370, title="C0–C3 避障配置耗时对比", badge="113 有效轮消融", style="solid"),
        kit.chart_slot(66, 328, 558, 296, chart_png, "assets/chart_c0_c3.json"),

        kit.bento_card(662, 268, 570, 370, title="四组避障参数与间隙表（表 4-3）", badge="C3 综合最优", style="solid"),
        kit.three_line_table(
            682, 336, 530,
            headers=["配置 (TF/前瞻/v1)", "通过/有效", "完成率", "中位耗时", "重叠 n1(/ks)"],
            rows=[
                ["C0 (30/15, —, 0.57)", "10 / 10", "100.0%", "202.0 s", "4,553.6"],
                ["C1 (100/50, 1.6s, 0.57)", "34 / 51", "66.7%", "183.0 s", "2,466.0"],
                ["C2 (100/50, 1.2s, 0.57)", "16 / 20", "80.0%", "178.0 s", "5,476.4"],
                ["C3 (100/50, 1.2s, 0.40)", "28 / 32", "87.5%", "171.1 s", "1,351.3"],
            ],
            col_widths=[190, 84, 78, 86, 92],
            highlight_row=3,
            row_h=44,
            header_h=40,
            font_size=14,
        ),
        f'  <rect x="682" y="564" width="530" height="58" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(700, 592, "**通道余量对照：** 最小间隙 ≥0.50 m 占比由 C0 的 54.0% 升至 C3 的 **60.0%**；全量 236 有效轮通过 178 轮（75.4%）。", box_w=494, font_size=16, line_h=24),

        kit.takeaway_banner("高频 TF (100/50 Hz) + 前瞻限速 (1.2 s) 使 C3 **耗时中位数降至 171.1 s**，并大幅降低碰撞重叠率。", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body))


def build_slide_10(kit: DeckKit) -> str:
    tok = kit.tok
    body = [
        kit.nav_header(
            "全链路闭环达成搬运目标，迈向实机传感与具身协同",
            active_chapter_idx=3,
            sub_tabs=["01 仿真基准对比", "02 总结与展望"],
            active_sub_idx=1,
            chapters=CHAPTERS,
            chapter_no="04",
        ),
        kit.bento_card(48, 114, 572, 520, title="三大设计成果闭环总结", badge="仿真验证通过", style="highlight"),
        # Balanced 3 achievement rows paired with KPI chips (zero bottom void!)
        kit.pill(74, 186, 152, 32, "[0.35, 0.48] m", bg=tok["card_bg"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        kit.rich_text(74, 240, "**1. 工作空间锚定停靠分析：** 由 5,200 组采样推导出核心抓取区与 0.22 m 硬限，串联双位姿无碰撞逆解与 98% 覆盖门控。", box_w=520, font_size=19, line_h=29),

        kit.pill(74, 332, 166, 32, "158.79 s · 5/5 核验", bg=tok["card_bg"], border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=14),
        kit.rich_text(74, 386, "**2. 多阶段平滑交接控制链：** 在 [0.50, 0.85] m 核验零速与时效后移交 50 Hz 近场对接，顺利完成 5 件搬运与核验。", box_w=520, font_size=19, line_h=29),

        kit.pill(74, 478, 168, 32, "C3 完成率 87.5%", bg="#E8F5EE", border=tok["semantic_positive"], fg=tok["semantic_positive"], font_size=14),
        kit.rich_text(74, 532, "**3. 大规模多批次量化评估：** 基于 15 批 288 轮仿真（509 项中位 33.4 s），证明 C3 配置兼顾效率与避碰余量。", box_w=520, font_size=19, line_h=29),

        kit.bento_card(640, 114, 592, 520, title="Sim-to-Real 实机迁移三步补全", badge="下一步演进路线", style="solid"),

        f'  <rect x="664" y="182" width="544" height="122" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_primary"]}" stroke-width="1.2"/>',
        kit.pill(682, 198, 134, 30, "01 抓得住", bg=tok["accent_primary"], border=tok["accent_primary"], fg="#FFFFFF", font_size=14),
        kit.rich_text(682, 248, "以 **真实夹爪开度/电流与滑移检测** 替代仿真刚体绑定，统计真实夹持成功与滑落率。", box_w=508, font_size=18, line_h=27),

        f'  <rect x="664" y="324" width="544" height="122" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_secondary"]}" stroke-width="1.2"/>',
        kit.pill(682, 340, 134, 30, "02 验得出", bg=tok["accent_secondary"], border=tok["accent_secondary"], fg="#FFFFFF", font_size=14),
        kit.rich_text(682, 390, "用 **槽位在线视觉/传感观测** 替代仿真模型真值判定，配合配对试验测量端到端制动余量。", box_w=508, font_size=18, line_h=27),

        f'  <rect x="664" y="466" width="544" height="122" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["semantic_positive"]}" stroke-width="1.2"/>',
        kit.pill(682, 482, 134, 30, "03 看得稳", bg=tok["semantic_positive"], border=tok["semantic_positive"], fg="#FFFFFF", font_size=14),
        kit.rich_text(682, 532, "完成实体 **手眼标定与跨光照/遮挡深度滤波测试**，降低背景深度混叠并探索具身协同。", box_w=508, font_size=18, line_h=27),

        kit.takeaway_banner("感谢各位老师聆听 · 敬请批评指正", y=658, h=62),
    ]
    return kit.svg_wrap("\n".join(body))


def build_all(render_subs: bool = True) -> None:
    assets_dir = DECK_DIR / "assets"
    sub_dir = DECK_DIR / "sub_figures"
    slides_dir = DECK_DIR / "slides"
    render_dir = DECK_DIR / "rendered"
    assets_dir.mkdir(parents=True, exist_ok=True)
    sub_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)

    tokens_path = DECK_DIR / "05_design_tokens.json"
    theme = get_theme("academic-nature")
    tokens_path.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    kit = DeckKit("academic-nature", tokens_path=tokens_path, chapters=CHAPTERS)
    fig = FigureKit("academic-nature", tokens_path=tokens_path)
    tok = kit.tok

    # 1. Render 4 formal 300 DPI STIX mathematical equations (clean homogeneous RGB-D & stacked DP)
    math_dp_png = assets_dir / "math_dp.png"
    render_expr(
        "$J(i,\\ell,S) = \\min_{b \\in S \\cap B_i}$\n"
        "$\\left[\\,c(i,\\ell,b) + J(i{+}1,\\,\\ell_{i}^{\\prime},\\,S\\setminus\\{b\\})\\right]$",
        color=tok["accent_primary"], out_path=math_dp_png, fontsize=24, dpi=300,
    )
    math_rgbd_png = assets_dir / "math_rgbd.png"
    render_expr(
        "$\\tilde{\\mathbf{p}}_{\\mathrm{arm}} = \\mathbf{T}_{\\mathrm{cam}}^{\\mathrm{arm}}(t)\\,\\tilde{\\mathbf{p}}_{\\mathrm{cam}}$\n"
        "$\\tilde{\\mathbf{p}}_{\\mathrm{cam}} = [x_c,\\,y_c,\\,Z_{\\mathrm{med}},\\,1]^{\\mathsf{T}}$",
        color=tok["accent_tertiary"], out_path=math_rgbd_png, fontsize=24, dpi=300,
    )
    math_jac_png = assets_dir / "math_jac.png"
    render_expr(
        "$\\left[\\mathbf{v}_{\\mathrm{TCP}}^{\\mathsf{T}},\\,\\boldsymbol{\\omega}_{\\mathrm{TCP}}^{\\mathsf{T}}\\right]^{\\mathsf{T}} = \\mathbf{J}(\\mathbf{q})\\dot{\\mathbf{q}},$"
        "\n$w(\\mathbf{q}) = \\sqrt{\\det(\\mathbf{J}(\\mathbf{q})\\mathbf{J}(\\mathbf{q})^{\\mathsf{T}})}$",
        color=tok["accent_primary"], out_path=math_jac_png, fontsize=24, dpi=300,
    )
    math_obs_png = assets_dir / "math_obs.png"
    render_expr(
        "$x_{\\mathrm{obs},m}(t) = x_{0,m} + A_m\\sin(\\omega_m t + \\varphi_m),$"
        "\n$v_{\\max,1}=0.400\\ \\mathrm{m/s},\\quad v_{\\max,2}=0.094\\ \\mathrm{m/s}$",
        color=tok["accent_secondary"], out_path=math_obs_png, fontsize=24, dpi=300,
    )

    # Lock Slide 04 math scale between DP and RGB-D
    dp_w_px, dp_h_px = Image.open(math_dp_png).size
    rgbd_w_px, rgbd_h_px = Image.open(math_rgbd_png).size
    dp_scale = min(204.0 / dp_w_px, 60.0 / dp_h_px)
    rgbd_scale = min(176.0 / rgbd_w_px, 56.0 / rgbd_h_px)
    shared_scale = min(dp_scale * 1.04, rgbd_scale)
    dp_dw, dp_dh = dp_w_px * dp_scale, dp_h_px * dp_scale
    rgbd_dw, rgbd_dh = rgbd_w_px * shared_scale, rgbd_h_px * shared_scale

    # 2. Generate SciencePlots native-editable chart preview
    chart_spec = json.loads((assets_dir / "chart_c0_c3.json").read_text(encoding="utf-8"))
    chart_out = render_chart(chart_spec, theme, assets_dir / "chart_c0_c3")
    chart_png = Path(chart_out["png"])

    # 3. Trim PDF white margins cleanly for Slide 01 hero photo & Slide 07 nav map
    pdfs = assets_dir / "pdf_figs"
    p08_trimmed = trim_white_margin(pdfs / "p08_img01.png", assets_dir / "p08_trimmed.png", pad=8)
    p23_cropped = crop_pdf_top_strip(pdfs / "p23_img01.png", assets_dir / "p23_cropped.png", frac_bottom_cut=0.06)

    # 4. Build 4 independent modular sub-figures for Slide 04 first!
    subs = {
        "task_dp": build_s04_sub_task_dp(fig, math_dp_png, dp_dw, dp_dh),
        "nav_dock": build_s04_sub_nav_dock(fig),
        "vision_grasp": build_s04_sub_vision_grasp(fig, math_rgbd_png, rgbd_dw, rgbd_dh),
        "verify_loop": build_s04_sub_verify_loop(fig),
    }
    for name, (sw, sh, sbody) in subs.items():
        fig.save_subfigure(
            name, sw, sh, sbody,
            svg_dir=sub_dir,
            render_dir=(render_dir if render_subs else None),
        )

    slides = {
        1: build_slide_01(kit, p08_trimmed),
        2: build_slide_02(kit),
        3: build_slide_03(kit, fig),
        4: build_slide_04(kit, fig, subs),
        5: build_slide_05(kit, fig, pdfs / "p13_img01.png", math_jac_png),
        6: build_slide_06(kit, fig, pdfs / "p18_img01.png", math_dp_png),
        7: build_slide_07(kit, fig, p23_cropped, math_obs_png),
        8: build_slide_08(kit, fig, pdfs / "p20_img01.png", math_rgbd_png),
        9: build_slide_09(kit, chart_png),
        10: build_slide_10(kit),
    }

    for num, svg_txt in slides.items():
        out_svg = slides_dir / f"slide_{num:02d}.svg"
        out_svg.write_text(svg_txt, encoding="utf-8")
    print(f"Built 4 independent sub-figures + 10 slides -> {slides_dir}")


if __name__ == "__main__":
    build_all(render_subs=True)
