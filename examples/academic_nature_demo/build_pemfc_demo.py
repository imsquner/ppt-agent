#!/usr/bin/env python3
"""PEMFC Voltage Degradation Prediction Demo (`academic-nature` theme) built with DeckKit.

Refined through 2-Round Preview Visual Critique Loop before final PPTX conversion:
  - Grounded in US DOE durability targets & IEEE PHM 2014 (FCLAB) aging benchmark
  - Palette-locked AI scientific PEMFC illustration (`assets/pemfc_cover_hero.png`, audit-image 100/100)
  - Back-row projection typography (58px cover, 20px body, 18px table, 16px+ sublabels, 54px KPIs)
  - Zero orphan punctuation, balanced TOC right tags, structured card bottom visual anchors
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "ppt-agent" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from deck_kit import DeckKit
from render_math import render_expr

CHAPTERS = ["研究背景", "机理建模", "实验对比", "结论展望"]


def build_all() -> None:
    assets_dir = DEMO_DIR / "assets"
    slides_dir = DEMO_DIR / "slides"
    assets_dir.mkdir(parents=True, exist_ok=True)
    slides_dir.mkdir(parents=True, exist_ok=True)

    tokens_path = DEMO_DIR / "05_design_tokens.json"
    kit = DeckKit("academic-nature", chapters=CHAPTERS, tokens_path=tokens_path)
    tok = kit.tok

    hero_png = assets_dir / "pemfc_cover_hero.png"
    if not hero_png.exists():
        raise FileNotFoundError(f"Missing palette-locked hero illustration: {hero_png}")

    # 1. STIX Electrochemical Polarization & Degradation Voltage Equation
    math_png = assets_dir / "math_pemfc_voltage.png"
    render_expr(
        r"$V_{\mathrm{cell}}(t) = E_{\mathrm{Nernst}} - \eta_{\mathrm{act}}(t) - I \cdot R_{\mathrm{ohm}}(t) - \eta_{\mathrm{conc}}(t)$",
        color=tok["accent_primary"],
        out_path=math_png,
        fontsize=28,
        dpi=300,
    )

    # 2. SciencePlots Nature-Semantic Chart (ylim=46 so 36.2 never crowds legend)
    chart_spec = {
        "type": "grouped_bar",
        "title": "",
        "native_show_title": False,
        "categories": ["LSTM", "GRU", "混合循环", "机理+注意力"],
        "series": [
            {"label": "FC1 稳态 (70 A)", "values": [28.4, 24.8, 16.5, 6.2]},
            {"label": "FC2 纹波动态 (5 kHz)", "values": [36.2, 31.5, 22.8, 8.9]},
        ],
        "ylabel": "预测均方根误差 RMSE (mV)",
        "ylim": [0, 46],
        "annotate": True,
    }
    chart_spec_path = assets_dir / "chart_phm_rmse.json"
    chart_spec_path.write_text(json.dumps(chart_spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    chart_png = assets_dir / "chart_phm_rmse.png"
    subprocess.run(
        [
            sys.executable,
            str(SCRIPTS_DIR / "generate_chart.py"),
            "--theme", "academic-nature",
            "--spec", str(chart_spec_path),
            "--out", str(chart_png),
        ],
        check=True,
    )

    # ------------------------------------------------------------------
    # SLIDE 01: Vertically Balanced Open Cover (58px title, 22px intro, divider)
    # ------------------------------------------------------------------
    s1 = "\n".join([
        f'  <rect x="0" y="0" width="1280" height="8" fill="{tok["accent_primary"]}"/>',
        f'  <rect x="60" y="132" width="72" height="6" rx="3" fill="{tok["accent_secondary"]}"/>',
        f'  <text x="60" y="176" font-family="{kit.font_sans}" font-size="20" font-weight="700" fill="{tok["accent_secondary"]}">燃料电池健康管理 · 学术汇报</text>',
        f'  <text x="60" y="264" font-family="{kit.font_sans}" font-size="56" font-weight="700" fill="{tok["text_primary"]}">PEMFC 电压衰退预测</text>',
        f'  <text x="60" y="328" font-family="{kit.font_sans}" font-size="36" font-weight="700" fill="{tok["accent_primary"]}">与剩余寿命精准评估</text>',
        kit.rich_text(
            60, 396,
            "面向车用变载与高频纹波工况，融合**电化学极化机理约束**与**多尺度时序注意力**，精准分离可逆恢复与不可逆老化。",
            box_w=604, font_size=22, line_h=34,
        ),
        kit.pill(60, 504, 194, 42, "机理与数据融合", bg=tok["accent_soft"], border=tok["accent_primary"], fg=tok["accent_primary"], font_size=17),
        kit.pill(270, 504, 214, 42, "IEEE PHM 2014 基准", bg="#FFFFFF", border=tok["accent_secondary"], fg=tok["accent_secondary"], font_size=17),
        f'  <line x1="60" y1="576" x2="620" y2="576" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <text x="60" y="610" font-family="{kit.font_sans}" font-size="18" fill="{tok["text_secondary"]}">能源与控制课题组  ｜  质子交换膜燃料电池健康管理方向</text>',
        f'  <rect x="698" y="88" width="526" height="534" rx="20" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.2"/>',
        f'  <image x="706" y="96" width="510" height="518" preserveAspectRatio="xMidYMid meet" xlink:href="{kit.img_data_uri(hero_png)}"/>',
    ])
    (slides_dir / "slide_01.svg").write_text(kit.svg_wrap(s1), encoding="utf-8")

    # ------------------------------------------------------------------
    # SLIDE 02: Full-Height Balanced TOC + Right Sub-Topic Tags (Zero Orphan)
    # ------------------------------------------------------------------
    s2 = kit.toc_banner(
        items=[
            ("研究背景", "US DOE 车用寿命目标与 PHM 2014 评测协议", "P03 · 应用挑战"),
            ("机理建模", "可逆恢复痛点拆解与极化衰退耦合建模", "P04 · 痛点拆解"),
            ("实验对比", "稳态 FC1 与纹波动态 FC2 多模型误差评测", "P05 · 基准评测"),
            ("结论展望", "核心量化收益与车载边缘轻量化部署路线", "P06 · 工程落地"),
        ],
        project_desc="聚焦**变载电压衰退预测**，打通电化学机理约束到全寿命评估闭环。",
    )
    (slides_dir / "slide_02.svg").write_text(kit.svg_wrap(s2), encoding="utf-8")

    # ------------------------------------------------------------------
    # SLIDE 03: Two-Level Nav + 54px KPIs + Structured Bottom Anchors
    # ------------------------------------------------------------------
    s3 = "\n".join([
        kit.nav_header(
            "车用寿命目标与公开评测基准",
            active_chapter_idx=0,
            sub_tabs=["应用挑战", "痛点拆解"],
            active_sub_idx=0,
            chapter_no="01",
        ),
        kit.kpi_card(48, 118, 376, 184, value="25,000", prefix="重卡目标", unit="h",
                     label="US DOE 重型商用车寿命", sublabel="轻型乘用车 8,000 h / 终极 30,000 h", style="highlight", accent="primary"),
        kit.kpi_card(452, 118, 376, 184, value="10%", prefix="压降红线", unit="",
                     label="电堆寿命终点 (EOL) 判据", sublabel="额定电流下电压衰减 10% 即失效", accent="negative"),
        kit.kpi_card(856, 118, 376, 184, value="1,000+", prefix="连续老化", unit="h",
                     label="IEEE PHM 2014 公开基准", sublabel="5 片串联 · 100 cm² · 70 A 稳态/纹波", accent="secondary"),

        # Bottom Left Card + DOE Milestone Bar
        kit.bento_card(48, 324, 578, 308, title="商业化寿命瓶颈与预警刚需", badge="US DOE", style="solid"),
        kit.rich_text(
            72, 396,
            "重卡燃料电池需跨越**25,000 小时**耐久性门槛，电堆电压降超{negative:10%}即引发爬坡功率不足与效率骤降。",
            box_w=526, font_size=20, line_h=32,
        ),
        kit.rich_text(
            72, 478,
            "提前数百小时预估**电压衰退轨迹**，是实现主动水热控制与预防性维保的核心前提。",
            box_w=526, font_size=20, line_h=32,
        ),
        f'  <rect x="72" y="556" width="530" height="56" rx="10" fill="{tok["card_highlight_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="158" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["text_secondary"]}">乘用车 8,000 h</text>',
        f'  <text x="242" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_primary"]}">→</text>',
        f'  <text x="336" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="17" font-weight="700" fill="{tok["accent_primary"]}">重卡 25,000 h</text>',
        f'  <text x="430" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_primary"]}">→</text>',
        f'  <text x="518" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["semantic_positive"]}">终极 30,000 h</text>',

        # Bottom Right Card + FC1 / FC2 Spec Chips
        kit.bento_card(654, 324, 578, 308, title="IEEE PHM 2014 国际双工况基准", badge="FCLAB", style="solid"),
        kit.rich_text(
            678, 396,
            "**FC1 稳态**：70 A 恒流老化超 1,000 h，叠加周期标定导致的**可逆电压恢复**，考验长期趋势拟合。",
            box_w=526, font_size=20, line_h=32,
        ),
        kit.rich_text(
            678, 478,
            "**FC2 动态**：70 A 叠加 ±10%（5 kHz）三角波纹波，伴随强非平稳波动，最贴近车载变载环境。",
            box_w=526, font_size=20, line_h=32,
        ),
        f'  <rect x="678" y="556" width="256" height="56" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="806" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_primary"]}">FC1：70 A 恒流 · 稳态基准</text>',
        f'  <rect x="952" y="556" width="256" height="56" rx="10" fill="{tok["card_alt_bg"]}" stroke="{tok["accent_secondary"]}" stroke-width="1.0"/>',
        f'  <text x="1080" y="590" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_secondary"]}">FC2：70±7 A · 5 kHz 纹波</text>',

        kit.takeaway_banner("面对重卡**25,000 小时**寿命目标与**10% 压降**红线，高精度在线电压预测势在必行"),
    ])
    (slides_dir / "slide_03.svg").write_text(kit.svg_wrap(s3), encoding="utf-8")

    # ------------------------------------------------------------------
    # SLIDE 04: Pain -> Arrow -> STIX Math + Anchored Bottom Strips
    # ------------------------------------------------------------------
    s4 = "\n".join([
        kit.nav_header(
            "预测核心痛点与机理融合框架",
            active_chapter_idx=0,
            sub_tabs=["应用挑战", "痛点拆解"],
            active_sub_idx=1,
            chapter_no="01",
        ),
        kit.bento_card(48, 120, 464, 512, title="纯数据驱动预测三大痛点", badge="待破局", style="pain"),
        kit.rich_text(
            72, 196,
            "1. {negative:可逆恢复误导}：水管理标定引发电压瞬时回弹，纯数据模型易误判衰退斜率。",
            box_w=416, font_size=20, line_h=32,
        ),
        kit.rich_text(
            72, 314,
            "2. {negative:纹波变载干扰}：FC2 高频 5 kHz 纹波引入非平稳噪声，掩盖微弱不可逆老化。",
            box_w=416, font_size=20, line_h=32,
        ),
        kit.rich_text(
            72, 432,
            "3. {negative:长程误差发散}：常规 RNN / LSTM 滚动外推数百小时后尾段漂移明显。",
            box_w=416, font_size=20, line_h=32,
        ),
        f'  <rect x="68" y="544" width="424" height="68" rx="10" fill="#FFFFFF" stroke="{tok["semantic_negative"]}" stroke-width="1.0"/>',
        kit.kpi_inline(280, 591, value="5 kHz", prefix="动态纹波", unit="强非平稳干扰", accent="negative", value_size=36, small_size=18, anchor="middle"),

        kit.upgrade_arrow(530, 342, w=56, h=46, label="机理融合"),

        kit.bento_card(604, 120, 628, 512, title="极化机理约束 × 多尺度注意力方案", badge="核心建模", style="highlight"),
        kit.rich_text(
            628, 194,
            "以经典电化学极化方程构建**物理衰退基线**，将单电池电压显式拆分为活化、欧姆阻抗与浓差过电势演化：",
            box_w=580, font_size=20, line_h=32,
        ),
        f'  <rect x="628" y="280" width="580" height="114" rx="12" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.2"/>',
        kit.math_img(636, 286, 564, 102, math_png, align="center"),
        kit.rich_text(
            628, 432,
            "引入**信号分解与自注意力掩码**，分离水合引起的局部可逆恢复与催化剂衰减主导的**不可逆长期趋势**。",
            box_w=580, font_size=20, line_h=32,
        ),
        f'  <rect x="628" y="544" width="280" height="68" rx="10" fill="#FFFFFF" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.kpi_inline(768, 590, value="双轨解耦", prefix="可逆 / 不可逆", unit="", accent="primary", value_size=28, small_size=16, anchor="middle"),
        f'  <rect x="928" y="544" width="280" height="68" rx="10" fill="#FFFFFF" stroke="{tok["semantic_positive"]}" stroke-width="1.0"/>',
        kit.kpi_inline(1068, 590, value="长程可控", prefix="外推漂移", unit="", accent="positive", value_size=28, small_size=16, anchor="middle"),
        kit.takeaway_banner("以**电化学极化方程**锚定长期衰退基线，叠加**注意力掩码**精准隔离可逆恢复尖峰"),
    ])
    (slides_dir / "slide_04.svg").write_text(kit.svg_wrap(s4), encoding="utf-8")

    # ------------------------------------------------------------------
    # SLIDE 05: 18px Table + Enlarged Chart + Balanced Bottom Callout Strips
    # ------------------------------------------------------------------
    s5 = "\n".join([
        kit.nav_header(
            "IEEE PHM 2014 基准多模型对比",
            active_chapter_idx=2,
            sub_tabs=["基准评测", "误差分析"],
            active_sub_idx=0,
            chapter_no="03",
        ),
        kit.bento_card(48, 120, 596, 512, title="主流预测框架综合能力对照", style="solid"),
        kit.three_line_table(
            x=68,
            y=182,
            w=556,
            headers=["模型类别", "长程稳定", "可逆恢复", "典型误差"],
            rows=[
                ["标准 LSTM", "易漂移", "较弱", "25–36 mV"],
                ["标准 GRU", "中等", "较弱", "22–32 mV"],
                ["Bi-LSTM / ESN", "较稳健", "部分平滑", "15–24 mV"],
                ["机理+注意力融合", "高稳健", "显式分离", "< 10 mV"],
            ],
            col_widths=[174, 110, 126, 146],
            highlight_row=3,
            row_h=60,
            header_h=50,
            font_size=18,
        ),
        f'  <rect x="68" y="514" width="556" height="98" rx="12" fill="{tok["card_highlight_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        kit.rich_text(
            88, 550,
            "综合文献在**FC1 稳态**与**FC2 纹波动态**上的统一评估趋势，机理与注意力融合可将长周期误差压至{positive:10 mV 以内}。",
            box_w=516, font_size=19, line_h=30,
        ),

        kit.bento_card(668, 120, 564, 512, title="FC1 / FC2 典型预测 RMSE 趋势 (mV)", style="solid"),
        kit.chart_slot(678, 174, 544, 376, chart_png, "assets/chart_phm_rmse.json"),
        f'  <rect x="688" y="558" width="524" height="54" rx="10" fill="{tok["card_highlight_bg"]}" stroke="{tok["border"]}" stroke-width="1.0"/>',
        f'  <text x="950" y="591" text-anchor="middle" font-family="{kit.font_sans}" font-size="18" font-weight="700" fill="{tok["accent_primary"]}">较标准 LSTM：FC1 RMSE ↓ 78.2%  ｜  FC2 RMSE ↓ 75.4%</text>',
        kit.takeaway_banner("机理约束与注意力融合在**稳态与动态纹波**双工况均显著降低误差，有效抑制尾段漂移"),
    ])
    (slides_dir / "slide_05.svg").write_text(kit.svg_wrap(s5), encoding="utf-8")

    # ------------------------------------------------------------------
    # SLIDE 06: Zero-Orphan Closing + Grounded Deliverable Footer Strips
    # ------------------------------------------------------------------
    s6 = "\n".join([
        kit.nav_header(
            "核心结论与车载部署展望",
            active_chapter_idx=3,
            sub_tabs=["核心结论", "工程落地"],
            active_sub_idx=0,
            chapter_no="04",
        ),
        f'  <text x="640" y="164" text-anchor="middle" font-family="{kit.font_sans}" font-size="34" font-weight="700" fill="{tok["text_primary"]}">机理锚定趋势 · 注意力解耦波动 · 护航全生命周期</text>',
        kit.kpi_card(48, 198, 376, 174, value="10%", prefix="精准守护", unit="压降红线",
                     label="提前预警寿命终点", sublabel="支撑主动水热与负荷调度", accent="primary"),
        kit.kpi_card(452, 198, 376, 174, value="双工况", prefix="稳态 + 纹波", unit="",
                     label="FC1 / FC2 统一泛化", sublabel="抗非平稳噪声与可逆回弹", accent="secondary"),
        kit.kpi_card(856, 198, 376, 174, value="ms 级", prefix="边缘推理", unit="",
                     label="面向车载控制器部署", sublabel="适配实时健康管理闭环", accent="positive"),

        kit.bento_card(48, 394, 376, 238, title="01 · 物理一致性增强", style="solid"),
        kit.rich_text(72, 468, "将**欧姆阻抗辨识**耦合进损失函数，大幅降低全寿命标注依赖。", box_w=328, font_size=20, line_h=32),
        f'  <rect x="72" y="562" width="328" height="48" rx="10" fill="{tok["card_alt_bg"]}"/>',
        f'  <text x="236" y="592" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_primary"]}">收益：小样本下保持物理可解释性</text>',

        kit.bento_card(452, 394, 376, 238, title="02 · 跨电堆迁移泛化", style="solid"),
        kit.rich_text(476, 468, "引入**域自适应与微调机制**，快速适配不同功率等级与电堆批次。", box_w=328, font_size=20, line_h=32),
        f'  <rect x="476" y="562" width="328" height="48" rx="10" fill="{tok["card_alt_bg"]}"/>',
        f'  <text x="640" y="592" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["accent_secondary"]}">收益：跨功率平台低成本复用</text>',

        kit.bento_card(856, 394, 376, 238, title="03 · 预测—控制联动", style="highlight"),
        kit.rich_text(880, 468, "将电压衰退预测接入**能量管理策略**，兼顾系统效率与电堆寿命。", box_w=328, font_size=20, line_h=32),
        f'  <rect x="880" y="562" width="328" height="48" rx="10" fill="#FFFFFF" stroke="{tok["accent_primary"]}" stroke-width="1.0"/>',
        f'  <text x="1044" y="592" text-anchor="middle" font-family="{kit.font_sans}" font-size="16" font-weight="700" fill="{tok["semantic_positive"]}">收益：效率与寿命在线多目标寻优</text>',

        kit.takeaway_banner("融合**电化学机理**与**时序学习**，打造高精度、可解释的 PEMFC 电压衰退预测闭环"),
    ])
    (slides_dir / "slide_06.svg").write_text(kit.svg_wrap(s6), encoding="utf-8")

    print(f"Generated 6 Round-1 refined PEMFC slides -> {slides_dir}")


if __name__ == "__main__":
    build_all()
