#!/usr/bin/env python3
"""Build Showcase A: 100% natively editable Energy/Power Multi-Layer Topology Figure.

Highlights:
  - Native PowerPoint MSO_SHAPE.PARALLELOGRAM stacked 3-tier topology bases
  - 5 preset vector icons (Wind Turbine, Solar PV, Power Tower, Fuel Cell Stack, Tree)
    each compiled as an independent selectable/draggable PowerPoint Group (<p:grpSp>)
  - Vertical dashed cross-layer mapping arrows & bidirectional cyber-physical labels
  - Modular sub-figures (sub_layer_info, sub_layer_cps, sub_layer_phys) -> Master SVG -> PPTX
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ppt-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from figure_kit import FigureKit
from palette_engine import get_theme


def build_layer_info(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 804, 162
    tok = kit.tok
    parts = [
        kit.iso_layer(
            4, 8, 796, 146, skew=92,
            fill=kit.tint("warning", 0.15),
            stroke=tok["semantic_warning"],
            label="信息与智能调度网络",
            stroke_w=1.8,
            label_size=15,
        ),
        # Compact 4-tier protocol stack positioned cleanly above the bottom-right layer title
        kit.module_box(580, 15, 136, 21, "应用调度层", accent="warning", style="solid", rx=5, title_size=12),
        kit.module_box(564, 39, 136, 21, "广域传输层", accent="warning", style="solid", rx=5, title_size=12),
        kit.module_box(548, 63, 136, 21, "协议互联层", accent="warning", style="solid", rx=5, title_size=12),
        kit.module_box(532, 87, 136, 21, "边缘接口层", accent="warning", style="solid", rx=5, title_size=12),
    ]
    # Staggered cyber topology nodes (no shared x between top/bottom rows)
    nodes = [
        (154, 46, "primary"),   # 0: Channel 1
        (256, 46, "warning"),   # 1
        (358, 48, "positive"),  # 2: Channel 3
        (462, 46, "negative"),  # 3
        (132, 106, "primary"),  # 4
        (234, 100, "secondary"),# 5: Channel 2
        (336, 106, "warning"),  # 6
        (440, 102, "purple"),   # 7: Channel 4
    ]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (6, 7), (1, 5), (2, 6), (3, 7)]
    for a, b in edges:
        x1, y1, _ = nodes[a]
        x2, y2, _ = nodes[b]
        parts.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{tok["semantic_warning"]}" stroke-width="1.6" stroke-opacity="0.75"/>')
    for nx, ny, acc in nodes:
        col = kit.resolve_color(acc)
        parts.append(f'  <circle cx="{nx}" cy="{ny}" r="7.5" fill="{kit.tint(acc, 0.28)}" stroke="{col}" stroke-width="1.6"/>')
    return w, h, "\n".join(parts)


def build_layer_cps(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 804, 162
    tok = kit.tok
    parts = [
        kit.iso_layer(
            4, 8, 796, 146, skew=92,
            fill=kit.tint("secondary", 0.15),
            stroke=tok["accent_secondary"],
            label="能源 CPS 耦合感知层",
            stroke_w=1.8,
            label_size=15,
        ),
        kit.module_box(526, 30, 152, 34, "区域控制中心", accent="negative", style="tinted", rx=8, title_size=14),
        kit.module_box(504, 80, 152, 34, "备用边缘网关", accent="purple", style="tinted", rx=8, title_size=14),
    ]
    nodes = [
        (154, 46, "primary"),   # 0: Channel 1
        (256, 46, "secondary"), # 1
        (358, 48, "positive"),  # 2: Channel 3
        (462, 46, "negative"),  # 3
        (132, 106, "primary"),  # 4
        (234, 100, "secondary"),# 5: Channel 2
        (336, 106, "secondary"),# 6
        (440, 102, "purple"),   # 7: Channel 4
    ]
    edges = [(0, 1), (1, 2), (2, 3), (0, 4), (4, 5), (5, 6), (6, 7), (1, 5), (2, 6), (3, 7), (3, 6)]
    for a, b in edges:
        x1, y1, _ = nodes[a]
        x2, y2, _ = nodes[b]
        parts.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{tok["accent_secondary"]}" stroke-width="1.6" stroke-opacity="0.75"/>')
    parts.append(kit.arrow_line(462, 46, 524, 47, color="negative", stroke_w=1.6))
    parts.append(kit.arrow_line(440, 102, 502, 97, color="purple", stroke_w=1.6))
    for nx, ny, acc in nodes:
        col = kit.resolve_color(acc)
        parts.append(f'  <circle cx="{nx}" cy="{ny}" r="7.5" fill="{kit.tint(acc, 0.28)}" stroke="{col}" stroke-width="1.6"/>')
    return w, h, "\n".join(parts)


def build_layer_phys(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 804, 162
    tok = kit.tok
    parts = [
        kit.iso_layer(
            4, 8, 796, 146, skew=92,
            fill=kit.tint("positive", 0.15),
            stroke=tok["semantic_positive"],
            label="多源物理能源网络",
            stroke_w=1.8,
            label_size=15,
        ),
        # Clean horizontal trunk busbar (y=84) + drop stubs below icon labels (y=74..84) + bus feeders
        f'  <line x1="154" y1="84" x2="517" y2="84" stroke="{tok["accent_primary"]}" stroke-width="2.2"/>',
        f'  <line x1="154" y1="74" x2="154" y2="84" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
        f'  <line x1="271" y1="74" x2="271" y2="84" stroke="{tok["accent_secondary"]}" stroke-width="1.6"/>',
        f'  <line x1="394" y1="74" x2="394" y2="84" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
        f'  <line x1="517" y1="74" x2="517" y2="84" stroke="{tok["accent_tertiary"]}" stroke-width="1.6"/>',
        f'  <line x1="264" y1="84" x2="264" y2="104" stroke="{tok["accent_primary"]}" stroke-width="1.8"/>',
        f'  <line x1="416" y1="84" x2="416" y2="104" stroke="{tok["semantic_positive"]}" stroke-width="1.8"/>',
        f'  <line x1="322" y1="121" x2="352" y2="121" stroke="{tok["semantic_positive"]}" stroke-width="1.8"/>',
        # 5 preset natively-grouped vector energy icons aligned cleanly at y=14
        kit.icon_wind_turbine(136, 14, scale=0.82, accent="primary", label="风电基地", group_id="icon_wind"),
        kit.icon_solar_panel(252, 14, scale=0.80, accent="secondary", label="光伏阵列", group_id="icon_solar"),
        kit.icon_power_tower(376, 14, scale=0.82, accent="primary", label="输电铁塔", group_id="icon_tower"),
        kit.icon_fuel_cell_stack(498, 14, scale=0.82, accent="tertiary", label="氢能电堆", group_id="icon_fc"),
        kit.icon_tree(614, 14, scale=0.82, accent="positive", label="低碳生态", group_id="icon_tree"),
        # Bottom busbar nodes (clear of icons & open corridor for vertical dashed lines)
        kit.module_box(206, 104, 116, 34, "源端汇流母线", accent="primary", style="solid", rx=8, title_size=13),
        kit.module_box(352, 104, 128, 34, "储能微网节点", accent="positive", style="solid", rx=8, title_size=13),
    ]
    return w, h, "\n".join(parts)


def build_all(render_subs: bool = True) -> None:
    sub_dir = DEMO_DIR / "sub_figures"
    slides_dir = DEMO_DIR / "slides"
    render_dir = DEMO_DIR / "rendered"
    sub_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)

    theme = get_theme("academic-nature")
    tokens_path = DEMO_DIR / "05_design_tokens.json"
    tokens_path.write_text(json.dumps(theme, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    kit = FigureKit("academic-nature", tokens_path=tokens_path)
    tok = kit.tok

    subs = {
        "layer_info": build_layer_info(kit),
        "layer_cps": build_layer_cps(kit),
        "layer_phys": build_layer_phys(kit),
    }
    for name, (sw, sh, body) in subs.items():
        kit.save_subfigure(
            name, sw, sh, body,
            svg_dir=sub_dir,
            render_dir=(render_dir if render_subs else None),
        )

    title_bar = "\n".join([
        f'  <rect x="0" y="0" width="1280" height="6" fill="{tok["accent_primary"]}"/>',
        f'  <rect x="36" y="20" width="6" height="30" rx="3" fill="{tok["accent_primary"]}"/>',
        f'  <text x="52" y="44" font-family="{kit.font_sans}" font-size="25" font-weight="700" fill="{tok["text_primary"]}">多源信息—物理耦合能源网络三层拓扑架构</text>',
        kit.deck.pill(1016, 18, 228, 34, "源网荷储 CPS 分层模型", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        f'  <line x1="36" y1="64" x2="1244" y2="64" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
    ])

    ox, iy_info, iy_cps, iy_phys = 238, 82, 268, 454
    placements = [
        ("layer_info", ox, iy_info, subs["layer_info"][2]),
        ("layer_cps", ox, iy_cps, subs["layer_cps"][2]),
        ("layer_phys", ox, iy_phys, subs["layer_phys"][2]),
    ]

    # Collision-free staggered cross-layer dashed connectors aligned with open physical corridors
    cross_arrows = [
        # Ch 1 (x = ox+154): Info(154,46) -> CPS(154,46) -> Phys Wind tip (iy_phys + 12)
        kit.arrow_line(ox + 154, iy_info + 54, ox + 154, iy_cps + 38, color="primary", stroke_w=1.8, dashed=True),
        kit.arrow_line(ox + 154, iy_cps + 54, ox + 154, iy_phys + 12, color="primary", stroke_w=1.8, dashed=True),
        # Ch 2 (x = ox+234, gap between Wind & Solar): Info(234,100) -> CPS(234,100) -> Phys 源端汇流母线
        kit.arrow_line(ox + 234, iy_info + 108, ox + 234, iy_cps + 92, color="secondary", stroke_w=1.8, dashed=True),
        kit.arrow_line(ox + 234, iy_cps + 108, ox + 234, iy_phys + 102, color="secondary", stroke_w=1.8, dashed=True),
        # Ch 3 (x = ox+358, gap between Solar & Tower): Phys 储能微网 -> CPS(358,48) -> Info(358,48)
        kit.arrow_line(ox + 358, iy_phys + 102, ox + 358, iy_cps + 56, color="positive", stroke_w=1.8, dashed=True),
        kit.arrow_line(ox + 358, iy_cps + 40, ox + 358, iy_info + 56, color="positive", stroke_w=1.8, dashed=True),
        # Ch 4 (x = ox+440, gap between Tower & Fuel Cell): Phys 储能微网 -> CPS(440,102) -> Info(440,102)
        kit.arrow_line(ox + 440, iy_phys + 102, ox + 440, iy_cps + 110, color="purple", stroke_w=1.8, dashed=True),
        kit.arrow_line(ox + 440, iy_cps + 94, ox + 440, iy_info + 110, color="purple", stroke_w=1.8, dashed=True),
    ]

    # Left & Right swimlanes (w=166) with clean skewed horizontal entry/exit arrows & haloed vertical labels
    extra_items = [
        *cross_arrows,
        kit.swimlane_box(36, 136, 166, 412, "外部环境输入", accent="primary", dashed=False, fill=tok["card_bg"], title_size=16),
        kit.module_box(48, 194, 142, 76, "气象与风光预测", sublabel="光照 / 风速扰动", accent="primary", style="tinted", title_size=14, sub_size=12),
        kit.module_box(48, 294, 142, 76, "电力市场电价", sublabel="分时动态出清", accent="secondary", style="tinted", title_size=14, sub_size=12),
        kit.module_box(48, 394, 142, 76, "碳排与安全约束", sublabel="N-1 越限边界", accent="positive", style="tinted", title_size=14, sub_size=12),
        kit.arrow_line(202, 168, 282, 168, color="primary", stroke_w=2.2),
        kit.arrow_line(202, 514, 299, 514, color="positive", stroke_w=2.2),
        # Left vertical dispatch arrow + canvas-colored halo for vertical 4-char label
        kit.arrow_line(220, 188, 220, 502, color="primary", stroke_w=2.0),
        f'  <rect x="209" y="302" width="22" height="84" rx="6" fill="{tok["canvas_bg"]}"/>',
        f'  <text x="220" y="320" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["accent_primary"]}">下<tspan x="220" dy="18">达</tspan><tspan x="220" dy="18">指</tspan><tspan x="220" dy="18">令</tspan></text>',

        kit.swimlane_box(1078, 136, 166, 412, "调控与负荷响应", accent="secondary", dashed=False, fill=tok["card_bg"], title_size=16),
        kit.module_box(1090, 194, 142, 76, "多能互补优化", sublabel="经济安全调度", accent="warning", style="tinted", title_size=14, sub_size=12),
        kit.module_box(1090, 294, 142, 76, "可控负荷响应", sublabel="源网荷储互动", accent="secondary", style="tinted", title_size=14, sub_size=12),
        kit.module_box(1090, 394, 142, 76, "状态健康预警", sublabel="故障快速隔离", accent="negative", style="tinted", title_size=14, sub_size=12),
        kit.arrow_line(991, 168, 1078, 168, color="warning", stroke_w=2.2),
        kit.arrow_line(1007, 514, 1078, 514, color="secondary", stroke_w=2.2),
        # Right vertical upload arrow + canvas-colored halo for vertical 4-char label
        kit.arrow_line(1060, 502, 1060, 188, color="positive", stroke_w=2.0),
        f'  <rect x="1049" y="302" width="22" height="84" rx="6" fill="{tok["canvas_bg"]}"/>',
        f'  <text x="1060" y="320" text-anchor="middle" font-family="{kit.font_sans}" font-size="13" font-weight="700" fill="{tok["semantic_positive"]}">上<tspan x="1060" dy="18">传</tspan><tspan x="1060" dy="18">状</tspan><tspan x="1060" dy="18">态</tspan></text>',

        # Bottom Legend Bar
        kit.legend_bar(
            36, 646, 1208,
            items=[
                ("dot", "primary", "耦合节点：物理与信息实体"),
                ("box", "positive", "矢量图标：风/光/塔/氢能/生态"),
                ("dashed", "secondary", "垂直虚线：跨层空间映射关系"),
                ("arrow", "primary", "矢量连线：指令下达与状态上传"),
            ],
            h=48,
        ),
    ]

    master_svg = kit.compose_master(placements, extra_body="\n".join(extra_items), title_bar=title_bar)
    (slides_dir / "slide_01.svg").write_text(master_svg, encoding="utf-8")
    print(f"Built Energy Multi-Layer Figure -> {slides_dir / 'slide_01.svg'}")


if __name__ == "__main__":
    build_all(render_subs=True)
