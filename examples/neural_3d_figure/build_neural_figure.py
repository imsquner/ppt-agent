#!/usr/bin/env python3
"""Build Showcase B: 100% natively editable 3D/2.5D Neural Network Architecture Figure.

Highlights:
  - Panel A (`sub_3d_cuboids`): 3D isometric cuboid neural layers (CONV + nested MaxPool + FC bars)
    where each Conv/Pool/FC layer is compiled as a native PowerPoint Group (<p:grpSp>)
  - Panel B (`sub_25d_pipeline`): 2.5D offset feature tensor stacks + bipartite dense FC links + Softmax bars
  - All channel dimensions, layer names, and Softmax probabilities are directly double-click editable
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


def build_sub_3d_cuboids(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 1208, 256
    parts = [
        kit.swimlane_box(0, 0, w, h, "三维等轴立体卷积—池化结构视图", badge="3D 立体块流", accent="primary", dashed=True, title_size=17),
        # Shifted downward so top_labels stay >= 10px clear below the swimlane title
        kit.iso_cuboid_layer(34, 80, 44, 116, depth_x=28, depth_y=18, accent="tertiary", inner_accent=None,
                             top_label="3 ch", bottom_label="Input", sub_label="224×224×3", group_id="layer3d_input"),
        kit.arrow_line(112, 137, 168, 137, color="primary", stroke_w=2.2),
        kit.iso_cuboid_layer(172, 78, 42, 118, depth_x=26, depth_y=16, accent="gold", inner_accent="negative",
                             inner_ratio=0.66, top_label="MaxPool1", bottom_label="CONV1", sub_label="112×112×32", group_id="layer3d_conv1"),
        kit.arrow_line(246, 137, 312, 137, color="primary", stroke_w=2.2),
        kit.iso_cuboid_layer(316, 86, 36, 102, depth_x=22, depth_y=14, accent="gold", inner_accent="negative",
                             inner_ratio=0.64, top_label="MaxPool2", bottom_label="CONV2", sub_label="56×56×64", group_id="layer3d_conv2"),
        kit.arrow_line(380, 137, 456, 137, color="primary", stroke_w=2.2),
        kit.iso_cuboid_layer(460, 96, 30, 82, depth_x=18, depth_y=12, accent="gold", inner_accent="negative",
                             inner_ratio=0.62, top_label="MaxPool3", bottom_label="CONV3", sub_label="28×28×128", group_id="layer3d_conv3"),
        kit.arrow_line(514, 137, 606, 137, color="purple", stroke_w=2.2),
        kit.iso_cuboid_layer(610, 82, 22, 110, depth_x=40, depth_y=22, accent="purple", inner_accent=None,
                             top_label="d=512", bottom_label="FC1", sub_label="全连接映射", group_id="layer3d_fc1"),
        kit.arrow_line(678, 137, 774, 137, color="purple", stroke_w=2.2),
        kit.iso_cuboid_layer(778, 94, 20, 86, depth_x=32, depth_y=18, accent="purple", inner_accent=None,
                             top_label="d=128", bottom_label="FC2", sub_label="特征压缩", group_id="layer3d_fc2"),
        kit.arrow_line(836, 137, 926, 137, color="positive", stroke_w=2.2),
        kit.iso_cuboid_layer(930, 115, 22, 44, depth_x=22, depth_y=14, accent="positive", inner_accent=None,
                             top_label="K cls", bottom_label="Logits", sub_label="分类输出", group_id="layer3d_out"),
        kit.module_box(1008, 78, 174, 118, "成组立体层", sublabel="整层拖拽 · 双击改维", accent="primary", style="tinted", title_size=15, sub_size=13),
    ]
    return w, h, "\n".join(parts)


def build_sub_25d_pipeline(kit: FigureKit) -> tuple[int, int, str]:
    w, h = 1208, 282
    parts = [
        kit.swimlane_box(0, 0, w, h, "2.5D 叠层多通道张量与全连接分类视图", badge="2.5D 张量流", accent="secondary", dashed=True, title_size=17),
        kit.tensor_stack(24, 86, 54, 116, count=5, dx=5, dy=4, accent="primary",
                         top_label="112×112×32", bottom_label="Conv 3×3", sub_label="32 通道", group_id="tstack_1"),
        kit.arrow_line(104, 148, 140, 148, color="primary", stroke_w=2.0),
        kit.tensor_stack(144, 94, 48, 102, count=5, dx=5, dy=4, accent="positive",
                         top_label="56×56×32", bottom_label="MaxPool 2×2", sub_label="降采样", group_id="tstack_2"),
        kit.arrow_line(218, 148, 254, 148, color="positive", stroke_w=2.0),
        kit.tensor_stack(258, 102, 42, 88, count=5, dx=5, dy=4, accent="purple",
                         top_label="28×28×64", bottom_label="Conv 3×3", sub_label="64 通道", group_id="tstack_3"),
        kit.arrow_line(326, 148, 362, 148, color="purple", stroke_w=2.0),
        kit.tensor_stack(366, 110, 36, 74, count=5, dx=5, dy=4, accent="gold",
                         top_label="14×14×64", bottom_label="MaxPool 2×2", sub_label="深层特征", group_id="tstack_4"),
        kit.arrow_line(428, 148, 462, 148, color="gold", stroke_w=2.0),

        # Flatten + FC 256 + FC 64 with crisp 64px bipartite dense link spans
        kit.dense_links(498, 72, 152, 6, 562, 80, 136, 5, color="muted", stroke_w=0.9, opacity=0.45),
        kit.dense_links(592, 80, 136, 5, 656, 94, 108, 4, color="muted", stroke_w=0.9, opacity=0.45),

        kit.fc_column(466, 72, 32, 152, nodes=6, accent="muted", top_label="12,544", bottom_label="Flatten", group_id="fc_flatten"),
        kit.fc_column(562, 80, 30, 136, nodes=5, accent="primary", top_label="256", bottom_label="FC-1", group_id="fc_256"),
        kit.fc_column(656, 94, 28, 108, nodes=4, accent="positive", top_label="64", bottom_label="FC-2", group_id="fc_64"),

        kit.arrow_line(688, 148, 736, 148, color="primary", stroke_w=2.2),

        # Expanded width Softmax probability output panel (zero label-bar overlap)
        kit.prob_bars(
            740, 62, 444, 178,
            items=[
                ("Class 1 (正常工况)", 0.72, "negative"),
                ("Class 2 (轻微衰减)", 0.18, "gold"),
                ("Class 3 (水淹扰动)", 0.07, "secondary"),
                ("Class K (膜干告警)", 0.03, "primary"),
            ],
            title="Softmax 多分类置信输出",
        ),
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
        "3d_cuboids": build_sub_3d_cuboids(kit),
        "25d_pipeline": build_sub_25d_pipeline(kit),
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
        f'  <text x="52" y="44" font-family="{kit.font_sans}" font-size="25" font-weight="700" fill="{tok["text_primary"]}">深度卷积神经网络 3D 立体块与 2.5D 叠层张量提取架构</text>',
        kit.deck.pill(1016, 18, 228, 34, "3D 立体块 × 2.5D 张量流", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=14),
        f'  <line x1="36" y1="64" x2="1244" y2="64" stroke="{tok["accent_primary"]}" stroke-width="1.6"/>',
    ])

    placements = [
        ("3d_cuboids", 36, 80, subs["3d_cuboids"][2]),
        ("25d_pipeline", 36, 352, subs["25d_pipeline"][2]),
    ]

    extra = kit.legend_bar(
        36, 652, 1208,
        items=[
            ("box", "gold", "卷积特征体：3D 等轴卷积块"),
            ("box", "negative", "池化子块：嵌套 MaxPool 降维"),
            ("box", "primary", "2.5D 切片：多通道叠层特征图"),
            ("dot", "purple", "神经元列：全连接权重与输出"),
        ],
        h=46,
    )

    master_svg = kit.compose_master(placements, extra_body=extra, title_bar=title_bar)
    (slides_dir / "slide_01.svg").write_text(master_svg, encoding="utf-8")
    print(f"Built Neural 3D/2.5D Figure -> {slides_dir / 'slide_01.svg'}")


if __name__ == "__main__":
    build_all(render_subs=True)
