#!/usr/bin/env python3
"""Build a 100% natively editable publication-grade Figure 1 for:
'动态仓储移动机械臂的导航与抓取协同控制' (ROS 2 Humble + Gazebo Closed Loop).

Workflow:
  1. Generate crisp 300 DPI STIX formulas (Memoized DP & RGB-D arm-base transform)
     at matched point size & uniform display scale ratio
  2. Build 4 independent modular sub-figures (`sub_task_dp`, `sub_nav_dock`,
     `sub_vision_grasp`, `sub_verify_loop`) and render each standalone to `rendered/sub_*.png`
  3. Compose into `slides/slide_01.svg` via `<g transform="translate(x, y)">` + cross-arrows + legend
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ppt-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from deck_kit import estimate_width
from figure_kit import FigureKit
from palette_engine import get_theme
from render_math import render_expr


def four_line_box(
    kit: FigureKit,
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
    """Uniform-height architecture module card supporting 2 or 3 crisp body lines."""
    tok = kit.tok
    sc = kit.resolve_color(accent)
    if style == "highlight":
        fc = sc
        tc = "#FFFFFF"
        subc = "#F1F5F9"
    elif style == "solid":
        fc = tok["card_bg"]
        tc = tok["text_primary"]
        subc = tok["text_secondary"]
    else:
        fc = kit.tint(accent, 0.15)
        tc = tok["text_primary"]
        subc = tok["text_secondary"]

    cx = x + w / 2.0
    parts = [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
        f'fill="{fc}" stroke="{sc}" stroke-width="1.4"/>',
        f'  <text x="{cx:.1f}" y="{y + 26:.1f}" text-anchor="middle" font-family="{kit.font_sans}" '
        f'font-size="{title_size}" font-weight="700" fill="{tc}">{escape(title)}</text>',
    ]
    n = len(lines)
    if n == 2:
        ys = [y + 58, y + 84]
    else:
        ys = [y + 52, y + 77, y + 102]
    for ly, txt in zip(ys, lines):
        parts.append(
            f'  <text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="{kit.font_sans}" '
            f'font-size="{sub_size}" fill="{subc}">{escape(txt)}</text>'
        )
    return "\n".join(parts)


def build_sub_task_dp(
    kit: FigureKit,
    math_dp_png: Path,
    dp_draw_w: float,
    dp_draw_h: float,
) -> tuple[int, int, str]:
    w, h = 274, 522
    tok = kit.tok
    box_x, box_y, box_w, box_h = 24.0, 196.0, w - 48.0, 76.0
    mx = box_x + (box_w - dp_draw_w) / 2.0
    my = box_y + (box_h - dp_draw_h) / 2.0
    parts = [
        kit.swimlane_box(0, 0, w, h, "任务解析与全局调度", accent="primary", dashed=False, fill=tok["card_bg"], title_size=17),
        # Module 1: Task Parser
        kit.module_box(
            16, 52, w - 32, 66,
            "语义任务解析",
            sublabel="parser_node · 三重校核 JSON",
            accent="primary",
            style="tinted",
            title_size=15,
            sub_size=13,
        ),
        kit.arrow_line(w / 2, 118, w / 2, 142, color="primary", stroke_w=2.0),
        # Module 2: Memoized DP Sequence Card with >= 10u inner formula padding
        f'  <rect x="16" y="144" width="{w - 32}" height="162" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_primary"]}" stroke-width="1.3"/>',
        f'  <text x="{w / 2:.1f}" y="167" text-anchor="middle" font-family="{kit.font_sans}" font-size="15" font-weight="700" fill="{tok["text_primary"]}">记忆化动态规划排序</text>',
        f'  <text x="{w / 2:.1f}" y="187" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">57 节点 · 503 有向通行代价</text>',
        f'  <rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.deck.math_img(int(round(mx)), int(round(my)), int(round(dp_draw_w)), int(round(dp_draw_h)), math_dp_png, align="center"),
        f'  <text x="{w / 2:.1f}" y="294" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["accent_primary"]}">空载 + 带载 + 风险总耗时最小化</text>',
        kit.arrow_line(w / 2, 306, w / 2, 330, color="primary", stroke_w=2.0),
        # Module 3: 12-pose Docking Candidates
        four_line_box(
            kit, 16, 332, w - 32, 92,
            "12 方位环形停靠选位",
            [
                "r_nom = 0.35 m · 30° 交替展开",
                "净空初筛 → Nav2 估时排序",
            ],
            accent="secondary",
            style="tinted",
        ),
        kit.arrow_line(w / 2, 424, w / 2, 446, color="primary", stroke_w=2.0),
        # Module 4: Orchestrator State Machine
        kit.module_box(
            16, 448, w - 32, 58,
            "任务编排器状态机",
            sublabel="8 候选货源 · 15 目标槽位协同",
            accent="primary",
            style="highlight",
            title_size=15,
            sub_size=13,
        ),
    ]
    return w, h, "\n".join(parts)


def build_sub_nav_dock(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 592, 242
    tok = kit.tok
    parts = [
        kit.swimlane_box(
            0, 0, w, h,
            "跨区动态避障与近场精对接",
            badge="Nav2 → 近场交接",
            accent="secondary",
            dashed=True,
            title_size=17,
        ),
        four_line_box(
            kit, 14, 52, 128, 124,
            "Nav2 + MPPI",
            ["20 Hz · 1000 轨迹", "2.8 s 预测窗口", "双箱动态避障"],
            accent="secondary",
            style="tinted",
        ),
        kit.arrow_line(142, 114, 158, 114, color="secondary", stroke_w=2.0),
        four_line_box(
            kit, 160, 52, 132, 124,
            "速度平滑与监视",
            ["/cmd_vel 限幅", "TTC 前瞻估计", "动态降速安全滤波"],
            accent="primary",
            style="tinted",
        ),
        kit.arrow_line(292, 114, 308, 114, color="primary", stroke_w=2.0),
        four_line_box(
            kit, 310, 52, 114, 124,
            "交接门控",
            ["[0.50, 0.85] m", "取消活动导航", "0.10 s 零速核验"],
            accent="warning",
            style="tinted",
        ),
        kit.arrow_line(424, 114, 440, 114, color="secondary", stroke_w=2.0),
        four_line_box(
            kit, 442, 52, 136, 124,
            "50 Hz 近场对接",
            ["r ∈ [0.35, 0.48] m", "防撞硬下限 0.22 m", "稳停保持 0.60 s"],
            accent="secondary",
            style="highlight",
        ),
        # Bottom status strip
        f'  <rect x="14" y="188" width="{w - 28}" height="40" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="213" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["text_secondary"]}">AMCL 全局定位 · 25 Hz 足迹间隙探针 · 航向误差 ≤ 0.20 rad 终停放行</text>',
    ]
    return w, h, "\n".join(parts)


def build_sub_vision_grasp(
    kit: FigureKit,
    math_rgbd_png: Path,
    rgbd_draw_w: float,
    rgbd_draw_h: float,
) -> tuple[int, int, str]:
    w, h = 592, 242
    tok = kit.tok
    box_x, box_y, box_w, box_h = 24.0, 100.0, 184.0, 68.0
    mx = box_x + (box_w - rgbd_draw_w) / 2.0
    my = box_y + (box_h - rgbd_draw_h) / 2.0
    parts = [
        kit.swimlane_box(
            0, 0, w, h,
            "RGB-D 视觉定位与 MoveIt 2 抓取",
            badge="眼在手上 · 三重校验",
            accent="tertiary",
            dashed=True,
            title_size=17,
        ),
        # Card 1: RGB-D + scale-locked STIX transform formula matching DP base glyph height
        f'  <rect x="14" y="52" width="204" height="124" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_tertiary"]}" stroke-width="1.3"/>',
        f'  <text x="116" y="74" text-anchor="middle" font-family="{kit.font_sans}" font-size="15" font-weight="700" fill="{tok["text_primary"]}">RGB-D 定位 (20 Hz)</text>',
        f'  <text x="116" y="93" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">HSV 分割 + 中位深度</text>',
        f'  <rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w:.1f}" height="{box_h:.1f}" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.deck.math_img(int(round(mx)), int(round(my)), int(round(rgbd_draw_w)), int(round(rgbd_draw_h)), math_rgbd_png, align="center"),

        kit.arrow_line(218, 114, 234, 114, color="tertiary", stroke_w=2.0),

        four_line_box(
            kit, 236, 52, 154, 124,
            "预抓取三重校验",
            ["悬停 0.100 m", "接触 0.003 m", "球腕 IK · 覆盖 ≥ 98%"],
            accent="tertiary",
            style="tinted",
        ),

        kit.arrow_line(390, 114, 406, 114, color="purple", stroke_w=2.0),

        four_line_box(
            kit, 408, 52, 170, 124,
            "MoveIt 2 笛卡尔",
            ["步长 5 mm · 0.03 m/s", "跳变阈值 ≤ 0.15 rad", "/ATTACHLINK 夹持"],
            accent="purple",
            style="highlight",
        ),

        # Bottom status strip
        f'  <rect x="14" y="188" width="{w - 28}" height="40" rx="8" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="213" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["text_secondary"]}">tf2 时间戳同步 arm_base_link · 关节空间移位 + 笛卡尔直线下探融合</text>',
    ]
    return w, h, "\n".join(parts)


def build_sub_verify_loop(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 298, 522
    tok = kit.tok
    parts = [
        kit.swimlane_box(0, 0, w, h, "落点核验与仿真闭环评价", accent="positive", dashed=False, fill=tok["card_bg"], title_size=17),
        # Module 1: Release & settle wait
        four_line_box(
            kit, 16, 52, w - 32, 92,
            "槽位释放与稳定等待",
            [
                "参考距 0.40 m · /DETACHLINK",
                "等待 0.25 s 后核验目标区边界",
            ],
            accent="positive",
            style="tinted",
        ),
        kit.arrow_line(w / 2, 144, w / 2, 166, color="positive", stroke_w=2.0),
        # Module 2: Grouped 4-state slot verification FSM (editable PPTX Group)
        f'  <rect x="16" y="168" width="{w - 32}" height="106" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <text x="{w / 2:.1f}" y="191" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">槽位落点核验状态流转</text>',
        '  <g data-pptx-group="true" id="grp_slot_fsm">',
        kit.deck.pill(24, 204, 52, 28, "可用", bg=tok["card_bg"], border=tok["text_muted"], fg=tok["text_secondary"], font_size=13),
        kit.arrow_line(76, 218, 90, 218, color="muted", stroke_w=1.8),
        kit.deck.pill(91, 204, 52, 28, "预留", bg=kit.tint("secondary", 0.15), border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=13),
        kit.arrow_line(143, 218, 157, 218, color="secondary", stroke_w=1.8),
        kit.deck.pill(158, 204, 52, 28, "释放", bg=kit.tint("primary", 0.15), border=tok["accent_primary"], fg=tok["accent_primary"], font_size=13),
        kit.arrow_line(210, 218, 224, 218, color="positive", stroke_w=1.8),
        kit.deck.pill(225, 204, 50, 28, "核验", bg=tok["semantic_positive"], border=tok["semantic_positive"], fg="#FFFFFF", font_size=13),
        '  </g>',
        f'  <text x="{w / 2:.1f}" y="258" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">落点存疑转入待确认 (UNKNOWN) 复查</text>',

        kit.arrow_line(w / 2, 274, w / 2, 296, color="secondary", stroke_w=2.0),
        # Module 3: Obstacle writeback & exit
        kit.module_box(
            16, 298, w - 32, 68,
            "障碍地图回写与规划退离",
            sublabel="已放物块更新代价地图 · 触发 DP 重算",
            accent="secondary",
            style="tinted",
            title_size=15,
            sub_size=13,
        ),
        kit.arrow_line(w / 2, 366, w / 2, 388, color="positive", stroke_w=2.0),
        # Bottom KPI Evaluation Card (Real metrics from 15 batches / 288 simulation runs)
        f'  <rect x="16" y="390" width="{w - 32}" height="118" rx="10" fill="{kit.tint("positive", 0.12)}" stroke="{tok["semantic_positive"]}" stroke-width="1.3"/>',
        f'  <text x="{w / 2:.1f}" y="414" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["semantic_positive"]}">15 批 / 288 轮 Gazebo 仿真基准</text>',
        f'  <line x1="28" y1="424" x2="{w - 28}" y2="424" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="{w / 2:.1f}" y="446" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["text_primary"]}">代表轮 5 件搬运：158.79 s（5/5 核验）</text>',
        f'  <text x="{w / 2:.1f}" y="471" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["text_primary"]}">509 项作业：单件中位耗时 33.4 s</text>',
        f'  <text x="{w / 2:.1f}" y="496" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">C3 避障：171.1 s 中位 · 87.5% 完成</text>',
    ]
    return w, h, "\n".join(parts)


def build_legend_strip(kit: FigureKit, x: float, y: float, w: float, h: float = 46.0) -> str:
    """Symmetrically centered 6-item legend with equal visual gaps and left/right margins."""
    tok = kit.tok
    parts = [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="10" '
        f'fill="{tok["card_bg"]}" stroke="{tok["border"]}" stroke-width="1.2"/>'
    ]
    cy = y + h / 2.0
    specs = [
        ("box", "primary", "任务规划调度"),
        ("dashed", "secondary", "避障与近场对接"),
        ("vision_purple", "tertiary", "视觉与 MoveIt 执行"),
        ("box", "positive", "落点核验与基准"),
        ("arrow_solid", "primary", "前向控制流"),
        ("arrow_dashed", "positive", "闭环反馈流"),
    ]
    icon_w = 26.0
    icon_text_gap = 8.0
    item_widths = [icon_w + icon_text_gap + estimate_width(lbl, 14) for _, _, lbl in specs]
    side_pad = 36.0
    usable_w = w - 2.0 * side_pad
    gap = (usable_w - sum(item_widths)) / max(len(specs) - 1, 1)

    cur_x = x + side_pad
    for idx, (kind, col_key, lbl) in enumerate(specs):
        col = kit.resolve_color(col_key)
        if kind == "dashed":
            parts.append(
                f'  <rect x="{cur_x:.1f}" y="{cy - 8:.1f}" width="24" height="16" rx="4" '
                f'fill="{tok["card_bg"]}" stroke="{col}" stroke-width="1.6" stroke-dasharray="4,3"/>'
            )
        elif kind == "vision_purple":
            pcol = kit.resolve_color("purple")
            parts.append(
                f'  <rect x="{cur_x:.1f}" y="{cy - 8:.1f}" width="26" height="16" rx="4" '
                f'fill="{tok["card_bg"]}" stroke="{col}" stroke-width="1.6" stroke-dasharray="4,2"/>\n'
                f'  <rect x="{cur_x + 5:.1f}" y="{cy - 4:.1f}" width="16" height="8" rx="2" '
                f'fill="{pcol}"/>'
            )
        elif kind == "arrow_solid":
            parts.append(kit.arrow_line(cur_x, cy, cur_x + 26, cy, color=col_key, stroke_w=2.2))
        elif kind == "arrow_dashed":
            parts.append(kit.arrow_line(cur_x, cy, cur_x + 26, cy, color=col_key, stroke_w=2.2, dashed=True))
        else:
            parts.append(
                f'  <rect x="{cur_x:.1f}" y="{cy - 8:.1f}" width="24" height="16" rx="4" '
                f'fill="{kit.tint(col_key, 0.25)}" stroke="{col}" stroke-width="1.4"/>'
            )
        tx = cur_x + icon_w + icon_text_gap
        parts.append(
            f'  <text x="{tx:.1f}" y="{cy + 5:.1f}" font-family="{kit.font_sans}" '
            f'font-size="14" font-weight="700" fill="{tok["text_secondary"]}">{escape(lbl)}</text>'
        )
        cur_x += item_widths[idx] + gap
    return "\n".join(parts)


def build_all(render_subs: bool = True) -> None:
    assets_dir = DEMO_DIR / "assets"
    sub_dir = DEMO_DIR / "sub_figures"
    slides_dir = DEMO_DIR / "slides"
    render_dir = DEMO_DIR / "rendered"
    assets_dir.mkdir(parents=True, exist_ok=True)
    sub_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)

    theme = get_theme("academic-nature")
    tokens_path = DEMO_DIR / "05_design_tokens.json"
    tokens_path.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    kit = FigureKit("academic-nature", tokens_path=tokens_path)
    tok = kit.tok

    # Render both formulas at identical fontsize & dpi, stacking subscript+prime as \ell_{i}^{\prime}
    math_dp_png = assets_dir / "math_dp.png"
    render_expr(
        "$J(i,\\ell,S) = \\min_{b \\in S \\cap B_i}$\n"
        "$\\left[\\,c(i,\\ell,b) + J(i{+}1,\\,\\ell_{i}^{\\prime},\\,S\\setminus\\{b\\})\\right]$",
        color=tok["accent_primary"],
        out_path=math_dp_png,
        fontsize=24,
        dpi=300,
    )

    math_rgbd_png = assets_dir / "math_rgbd.png"
    render_expr(
        "$\\mathbf{p}_{\\mathrm{arm}} = \\mathbf{T}_{\\mathrm{cam}}^{\\mathrm{arm}}(t)$\n"
        "$\\cdot\\,\\mathbf{p}_{\\mathrm{cam}}(u,\\,v,\\,Z_{\\mathrm{med}})$",
        color=tok["accent_tertiary"],
        out_path=math_rgbd_png,
        fontsize=24,
        dpi=300,
    )

    # Lock both embedded math PNGs to the exact same display scale factor (SVG px / raw px)
    dp_w_px, dp_h_px = Image.open(math_dp_png).size
    rgbd_w_px, rgbd_h_px = Image.open(math_rgbd_png).size
    dp_scale = min(206.0 / dp_w_px, 64.0 / dp_h_px)
    dp_draw_w, dp_draw_h = dp_w_px * dp_scale, dp_h_px * dp_scale
    rgbd_draw_w, rgbd_draw_h = rgbd_w_px * dp_scale, rgbd_h_px * dp_scale
    print(
        f"Matched formula scale={dp_scale:.4f}: "
        f"DP=({dp_draw_w:.1f}x{dp_draw_h:.1f}), RGB-D=({rgbd_draw_w:.1f}x{rgbd_draw_h:.1f})"
    )

    subs = {
        "task_dp": build_sub_task_dp(kit, math_dp_png, dp_draw_w, dp_draw_h),
        "nav_dock": build_sub_nav_dock(kit),
        "vision_grasp": build_sub_vision_grasp(kit, math_rgbd_png, rgbd_draw_w, rgbd_draw_h),
        "verify_loop": build_sub_verify_loop(kit),
    }

    for name, (sw, sh, body) in subs.items():
        kit.save_subfigure(
            name, sw, sh, body,
            svg_dir=sub_dir,
            render_dir=(render_dir if render_subs else None),
        )

    title_bar = "\n".join([
        f'  <rect x="0" y="0" width="1280" height="6" fill="{tok["accent_primary"]}"/>',
        f'  <rect x="28" y="20" width="6" height="30" rx="3" fill="{tok["accent_primary"]}"/>',
        f'  <text x="44" y="44" font-family="{kit.font_sans}" font-size="25" font-weight="700" fill="{tok["text_primary"]}">动态仓储移动机械臂导航与抓取协同控制架构</text>',
        kit.deck.pill(1012, 18, 240, 34, "ROS 2 Humble · Gazebo 闭环", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        f'  <line x1="28" y1="66" x2="1252" y2="66" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
    ])

    placements = [
        ("task_dp", 28, 86, subs["task_dp"][2]),
        ("nav_dock", 332, 86, subs["nav_dock"][2]),
        ("vision_grasp", 332, 366, subs["vision_grasp"][2]),
        ("verify_loop", 954, 86, subs["verify_loop"][2]),
    ]

    extra = "\n".join([
        # task_dp -> nav_dock horizontal handoff
        kit.arrow_line(302, 200, 330, 200, color="primary", stroke_w=2.4),
        # nav_dock -> vision_grasp vertical handoff across 38px bridge (y=328..366) with >= 8px clearance
        kit.arrow_line(842, 328, 842, 364, color="secondary", stroke_w=2.4),
        f'  <rect x="742" y="336" width="90" height="22" rx="6" fill="{tok["canvas_bg"]}" stroke="{tok["accent_secondary"]}" stroke-width="1.1"/>',
        f'  <text x="787" y="352" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["accent_secondary"]}">终停放行</text>',
        # vision_grasp -> verify_loop horizontal handoff
        kit.arrow_line(924, 480, 952, 480, color="tertiary", stroke_w=2.4),
        # Closed-loop feedback path along y=628 from verify_loop back to task_dp
        kit.ortho_arrow(
            [(1103, 608), (1103, 628), (165, 628), (165, 610)],
            color="positive",
            stroke_w=2.2,
            dashed=True,
            arrow="end",
        ),
        f'  <rect x="444" y="616" width="380" height="24" rx="12" fill="{tok["canvas_bg"]}" stroke="{tok["semantic_positive"]}" stroke-width="1.2"/>',
        f'  <text x="634" y="633" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">落点核验与障碍更新闭环反馈 → 动态重规划剩余序列</text>',
        # Symmetrically centered 6-item Bottom Legend Bar
        build_legend_strip(kit, 28, 654, 1224, h=46.0),
    ])

    master_svg = kit.compose_master(placements, extra_body=extra, title_bar=title_bar)
    (slides_dir / "slide_01.svg").write_text(master_svg, encoding="utf-8")
    print(f"Built 4 sub-figures + master figure -> {slides_dir / 'slide_01.svg'}")


if __name__ == "__main__":
    build_all(render_subs=True)
