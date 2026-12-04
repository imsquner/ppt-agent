#!/usr/bin/env python3
"""Build a 100% natively editable publication-grade Figure 1 for PEMFC Voltage Degradation Prediction.

Workflow:
  1. Generate crisp STIX electrochemical polarization formula via `render_math.py`
  2. Build 4 independent modular sub-figures (`sub_inputs`, `sub_physics`, `sub_tensor_attn`, `sub_output`)
     and render each sub-figure individually to `rendered/sub_*.png`
  3. Compose into `slides/slide_01.svg` via `<g transform="translate(x, y)">` + native cross-arrows + legend
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from xml.sax.saxutils import escape

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ppt-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from figure_kit import FigureKit
from palette_engine import get_theme
from render_math import render_expr


def build_sub_inputs(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 216, 540
    tok = kit.tok
    parts = [
        kit.swimlane_box(0, 0, w, h, "多源工况输入", accent="primary", dashed=False, fill=tok["card_bg"], title_size=17),
    ]
    # Uniform 104px boxes with 14px gaps (y=54..512)
    items = [
        ("输出电压序列", "U_tot 与 U1..U5", "primary", [(30, 82), (56, 84), (82, 83), (108, 88), (134, 85), (160, 91), (186, 95)]),
        ("变载电流与纹波", "70 A ± 7 A (5 kHz)", "secondary", [(30, 86), (44, 76), (58, 96), (72, 76), (86, 96), (100, 76), (114, 96), (128, 76), (142, 96), (156, 76), (170, 96), (186, 86)]),
        ("热管理与流率", "T_in / P_gas / RH", "tertiary", []),
        ("周期电化学标定", "极化曲线 + EIS 谱", "positive", []),
    ]
    bh = 104
    gap = 14
    for idx, (title, sub, acc, wave) in enumerate(items):
        iy = 54 + idx * (bh + gap)
        sc = kit.resolve_color(acc)
        if wave:
            fc = kit.tint(acc, 0.15)
            parts.append(
                f'  <rect x="14" y="{iy}" width="{w - 28}" height="{bh}" rx="10" '
                f'fill="{fc}" stroke="{sc}" stroke-width="1.4"/>\n'
                f'  <text x="{w / 2:.1f}" y="{iy + 26}" text-anchor="middle" font-family="{kit.font_sans}" '
                f'font-size="15" font-weight="700" fill="{tok["text_primary"]}">{escape(title)}</text>\n'
                f'  <text x="{w / 2:.1f}" y="{iy + 46}" text-anchor="middle" font-family="{kit.font_sans}" '
                f'font-size="13" fill="{tok["text_secondary"]}">{escape(sub)}</text>\n'
                f'  <rect x="24" y="{iy + 58}" width="{w - 48}" height="36" rx="6" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="0.9"/>'
            )
            pts = " ".join(f"{px},{iy + py - 10}" for px, py in wave)
            parts.append(f'  <polyline points="{pts}" fill="none" stroke="{sc}" stroke-width="2.0"/>')
        else:
            parts.append(
                kit.module_box(14, iy, w - 28, bh, title, sublabel=sub, accent=acc, style="tinted", title_size=15, sub_size=13)
            )
    return w, h, "\n".join(parts)


def build_sub_physics(kit: FigureKit, math_png: Path) -> tuple[int, int, str]:
    w, h = 626, 222
    tok = kit.tok
    parts = [
        kit.swimlane_box(0, 0, w, h, "电化学极化机理约束分支", badge="物理趋势基线", accent="primary", dashed=True, title_size=17),
        # Left formula card (x=16..280, center=148)
        f'  <rect x="16" y="50" width="264" height="152" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <text x="148" y="74" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["accent_primary"]}">单电池输出电压极化分解方程</text>',
        f'  <rect x="24" y="84" width="248" height="68" rx="8" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.deck.math_img(28, 88, 240, 60, math_png, align="center"),
        f'  <text x="148" y="182" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">耦合活化 · 欧姆 · 浓差三类过电势</text>',
        # Arrow into middle decomposition blocks
        kit.arrow_line(280, 125, 314, 125, color="primary", stroke_w=2.0),
        kit.module_box(316, 50, 148, 44, "活化损耗 η_act", accent="primary", style="tinted", title_size=15),
        kit.module_box(316, 103, 148, 44, "欧姆阻抗 R_ohm(t)", accent="secondary", style="tinted", title_size=15),
        kit.module_box(316, 156, 148, 44, "浓差极化 η_conc", accent="tertiary", style="tinted", title_size=15),
        # Converging arrows touching physics baseline x=506
        kit.arrow_line(464, 72, 504, 108, color="primary", stroke_w=1.8),
        kit.arrow_line(464, 125, 504, 125, color="secondary", stroke_w=1.8),
        kit.arrow_line(464, 178, 504, 142, color="tertiary", stroke_w=1.8),
        kit.module_box(506, 86, 104, 78, "物理基线", sublabel="V_phy(t)", accent="primary", style="highlight", title_size=15, sub_size=13),
    ]
    return w, h, "\n".join(parts)


def build_sub_tensor_attn(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 626, 302
    tok = kit.tok
    parts = [
        kit.swimlane_box(0, 0, w, h, "多尺度时序张量与注意力解耦分支", badge="双轨分离", accent="secondary", dashed=True, title_size=17),
        # 2.5D stacked tensors with uniform bottom label baseline y=252 / sub y=272
        kit.tensor_stack(22, 86, 56, 118, count=5, dx=6, dy=5, accent="primary", top_label="L × 64"),
        f'  <text x="62" y="254" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">多尺度卷积</text>',
        f'  <text x="62" y="274" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">纹波局部特征</text>',

        kit.arrow_line(106, 154, 144, 154, color="primary", stroke_w=2.2),

        kit.tensor_stack(146, 94, 48, 102, count=5, dx=6, dy=5, accent="secondary", top_label="L/2 × 128"),
        f'  <text x="182" y="254" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">时序降维块</text>',
        f'  <text x="182" y="274" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">长程退化表征</text>',

        kit.arrow_line(222, 154, 266, 154, color="secondary", stroke_w=2.2),

        # FC / Self-attention columns + dense links
        kit.dense_links(296, 86, 138, 5, 354, 92, 126, 4, color="muted", stroke_w=1.0, opacity=0.55),
        kit.fc_column(268, 86, 28, 138, nodes=5, accent="primary", top_label="Q·Kᵀ"),
        f'  <text x="282" y="254" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">注意力权重</text>',
        f'  <text x="282" y="274" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">时间步加权</text>',

        kit.fc_column(354, 92, 28, 126, nodes=4, accent="secondary", top_label="Mask"),
        f'  <text x="368" y="254" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">解耦投影</text>',
        f'  <text x="368" y="274" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["text_secondary"]}">趋势 / 恢复</text>',

        # Split arrows touching target boxes at x=460
        kit.ortho_arrow([(382, 130), (424, 130), (424, 102), (458, 102)], color="primary", stroke_w=2.0),
        kit.ortho_arrow([(382, 180), (424, 180), (424, 214), (458, 214)], color="negative", stroke_w=2.0, dashed=True),
        kit.module_box(460, 68, 148, 68, "不可逆老化残差", sublabel="催化剂 / 膜退化主导", accent="primary", style="tinted", title_size=15, sub_size=13),
        kit.module_box(460, 180, 148, 68, "可逆恢复尖峰", sublabel="水合 / 启停波动隔离", accent="negative", style="tinted", title_size=15, sub_size=13),
    ]
    return w, h, "\n".join(parts)


def build_sub_output(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 278, 540
    tok = kit.tok
    parts = [
        kit.swimlane_box(0, 0, w, h, "双轨融合与寿命评估", accent="positive", dashed=False, fill=tok["card_bg"], title_size=17),
        kit.module_box(18, 54, w - 36, 66, "门控融合与趋势外推", sublabel="V_pred = V_phy + ΔV_res", accent="primary", style="highlight", title_size=15, sub_size=13),
        kit.arrow_line(w / 2, 120, w / 2, 150, color="primary", stroke_w=2.0),
        # Native editable predicted trajectory mini-plot
        f'  <rect x="18" y="152" width="{w - 36}" height="156" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <text x="{w / 2:.1f}" y="176" text-anchor="middle" font-family="{kit.font_sans}" font-size="14" font-weight="700" fill="{tok["text_primary"]}">电压衰退轨迹外推与阈值预警</text>',
        f'  <line x1="36" y1="276" x2="246" y2="276" stroke="{tok["text_muted"]}" stroke-width="1.2"/>',
        f'  <line x1="36" y1="190" x2="36" y2="276" stroke="{tok["text_muted"]}" stroke-width="1.2"/>',
        # Vertical window divider separating measured vs prediction horizon
        f'  <line x1="154" y1="192" x2="154" y2="276" stroke="{tok["border"]}" stroke-width="1.2" stroke-dasharray="3,3"/>',
        # 10% EOL threshold with non-colliding left-aligned label above red line
        f'  <line x1="36" y1="254" x2="246" y2="254" stroke="{tok["semantic_negative"]}" stroke-width="1.4" stroke-dasharray="5,3"/>',
        f'  <text x="42" y="246" text-anchor="start" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_negative"]}">10% EOL 红线</text>',
        # Measured + predicted curves
        f'  <polyline points="40,198 68,204 94,209 112,202 132,216 154,224" fill="none" stroke="{tok["accent_primary"]}" stroke-width="2.2"/>',
        f'  <polyline points="154,224 184,234 214,246 242,264" fill="none" stroke="{tok["semantic_positive"]}" stroke-width="2.4" stroke-dasharray="4,3"/>',
        f'  <text x="95" y="297" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" fill="{tok["accent_primary"]}">实测历史窗</text>',
        f'  <text x="200" y="297" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">长程预测窗</text>',
        kit.arrow_line(w / 2, 308, w / 2, 338, color="positive", stroke_w=2.0),
        # Health confidence bars
        kit.prob_bars(
            18, 340, w - 36, 180,
            items=[
                ("拟合精度", 0.94, "primary"),
                ("纹波鲁棒", 0.89, "secondary"),
                ("EOL 预警", 0.96, "positive"),
            ],
            title="综合健康状态置信评估",
        ),
    ]
    return w, h, "\n".join(parts)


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

    math_png = assets_dir / "math_pemfc_polar.png"
    render_expr(
        r"$V_{\mathrm{cell}}(t) = E_{\mathrm{Nernst}} - \eta_{\mathrm{act}}(t) - I \cdot R_{\mathrm{ohm}}(t) - \eta_{\mathrm{conc}}(t)$",
        color=tok["accent_primary"],
        out_path=math_png,
        fontsize=28,
        dpi=300,
    )

    subs = {
        "inputs": build_sub_inputs(kit),
        "physics": build_sub_physics(kit, math_png),
        "tensor_attn": build_sub_tensor_attn(kit),
        "output": build_sub_output(kit),
    }

    for name, (sw, sh, body) in subs.items():
        kit.save_subfigure(
            name, sw, sh, body,
            svg_dir=sub_dir,
            render_dir=(render_dir if render_subs else None),
        )

    title_bar = "\n".join([
        f'  <rect x="0" y="0" width="1280" height="6" fill="{tok["accent_primary"]}"/>',
        f'  <rect x="36" y="22" width="6" height="30" rx="3" fill="{tok["accent_primary"]}"/>',
        f'  <text x="52" y="46" font-family="{kit.font_sans}" font-size="25" font-weight="700" fill="{tok["text_primary"]}">面向变载工况的机理约束 × 多尺度注意力 PEMFC 电压衰退预测架构</text>',
        kit.deck.pill(1018, 20, 226, 34, "IEEE PHM 2014 双工况框架", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        f'  <line x1="36" y1="68" x2="1244" y2="68" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
    ])

    placements = [
        ("inputs", 36, 88, subs["inputs"][2]),
        ("physics", 296, 88, subs["physics"][2]),
        ("tensor_attn", 296, 326, subs["tensor_attn"][2]),
        ("output", 966, 88, subs["output"][2]),
    ]

    extra = "\n".join([
        # Clean straight arrows Inputs -> Physics & Tensor branches
        kit.arrow_line(252, 199, 294, 199, color="primary", stroke_w=2.4),
        kit.arrow_line(252, 476, 294, 476, color="secondary", stroke_w=2.4),
        # Separated orthogonal channels: Physics (x=936) & Tensor (x=950) -> Output fusion gate
        kit.ortho_arrow([(922, 213), (936, 213), (936, 165), (964, 165)], color="primary", stroke_w=2.4),
        kit.ortho_arrow([(922, 428), (950, 428), (950, 189), (964, 189)], color="secondary", stroke_w=2.4),
        # Reversible recovery drop-out stub pointing down & away from output fusion
        kit.ortho_arrow([(922, 540), (944, 540), (944, 574)], color="negative", stroke_w=1.8, dashed=True, arrow="end"),
        f'  <text x="944" y="528" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_negative"]}">剔除</text>',
        # Bottom Legend Bar
        kit.legend_bar(
            36, 650, 1208,
            items=[
                ("dashed", "primary", "虚线泳道：物理与数据双分支"),
                ("box", "secondary", "2.5D 叠层：多尺度时序特征"),
                ("dot", "primary", "节点连线：自注意力与双轨解耦"),
                ("arrow", "positive", "矢量箭头：特征流向与轨迹外推"),
            ],
            h=46,
        ),
    ])

    master_svg = kit.compose_master(placements, extra_body=extra, title_bar=title_bar)
    (slides_dir / "slide_01.svg").write_text(master_svg, encoding="utf-8")
    print(f"Built 4 sub-figures + master figure -> {slides_dir / 'slide_01.svg'}")


if __name__ == "__main__":
    build_all(render_subs=True)
