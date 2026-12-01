#!/usr/bin/env python3
"""Generate the flagship GitHub README product hero banner (`docs/ppt_agent_hero.png`).

Uses real PowerPoint COM-rendered PEMFC slides + crisp SVG architecture layout,
rendered via Headless Chrome at HiDPI so Chinese typography is 100% razor-sharp.
"""

from __future__ import annotations

import base64
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "skills" / "ppt-agent" / "scripts"))
from render_and_qa import find_browser

FONT_SANS = "'Microsoft YaHei', 'Noto Sans SC', 'PingFang SC', 'Segoe UI', Arial, sans-serif"


def b64_png(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def build_hero_html() -> str:
    demo_dir = REPO_ROOT / "examples" / "academic_nature_demo" / "rendered_pptx"
    s1 = b64_png(demo_dir / "slide_01.png")
    s4 = b64_png(demo_dir / "slide_04.png")
    s5 = b64_png(demo_dir / "slide_05.png")

    stages = [
        ("01", "需求调研 & 联网事实核查", "01_brief.md · 03_research_notes.md"),
        ("02", "金字塔大纲 & 黑白线框稿", "02_outline.json · 04_wireframe.html"),
        ("03", "锁色配图 · STIX 公式 · 科学图表", "ΔE 像素验色 · 零 TeX 依赖"),
        ("04", "预览阶段两轮大模型视觉微调", "独立 Visual Critic 收敛字号与饱满度"),
        ("05", "原生 PPTX 编译 & COM 真机验收", "PowerPoint / WPS 开箱即改"),
    ]

    stage_cards = []
    for i, (num, title, sub) in enumerate(stages):
        y = 148 + i * 94
        accent = "#0F4D92" if i in (0, 2, 4) else "#42949E"
        bg = "#EBF2FA" if i == 3 else "#FFFFFF"
        bd = "#0F4D92" if i == 3 else "#D8DEE9"
        stage_cards.append(
            f'  <rect x="44" y="{y}" width="416" height="76" rx="12" fill="{bg}" stroke="{bd}" stroke-width="1.3"/>\n'
            f'  <rect x="58" y="{y + 16}" width="44" height="44" rx="10" fill="{accent}"/>\n'
            f'  <text x="80" y="{y + 45}" text-anchor="middle" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#FFFFFF">{num}</text>\n'
            f'  <text x="116" y="{y + 35}" font-family="{FONT_SANS}" font-size="18" font-weight="700" fill="#1E293B">{escape(title)}</text>\n'
            f'  <text x="116" y="{y + 60}" font-family="{FONT_SANS}" font-size="14" fill="#54657A">{escape(sub)}</text>'
        )
        if i < len(stages) - 1:
            stage_cards.append(
                f'  <line x1="80" y1="{y + 76}" x2="80" y2="{y + 94}" stroke="#94A3B8" stroke-width="2" stroke-dasharray="3,3"/>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1440 760" width="1440" height="760">
  <defs>
    <linearGradient id="topGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0F4D92"/>
      <stop offset="55%" stop-color="#3775BA"/>
      <stop offset="100%" stop-color="#42949E"/>
    </linearGradient>
    <filter id="cardShadow" x="-8%" y="-8%" width="118%" height="122%">
      <feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#0F294A" flood-opacity="0.14"/>
    </filter>
    <clipPath id="clipS1"><rect x="516" y="148" width="442" height="249" rx="12"/></clipPath>
    <clipPath id="clipS4"><rect x="976" y="148" width="420" height="236" rx="12"/></clipPath>
    <clipPath id="clipS5"><rect x="640" y="346" width="596" height="335" rx="14"/></clipPath>
  </defs>

  <!-- Outer rounded light canvas so it pops cleanly on both GitHub Light & Dark modes -->
  <rect x="0" y="0" width="1440" height="760" rx="20" fill="#F8FAFC"/>
  <rect x="0" y="0" width="1440" height="10" fill="url(#topGrad)"/>

  <!-- Header -->
  <rect x="44" y="34" width="136" height="32" rx="16" fill="#E8F0F8" stroke="#0F4D92" stroke-width="1.2"/>
  <text x="112" y="55" text-anchor="middle" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#0F4D92">PPT AGENT</text>
  <text x="196" y="59" font-family="{FONT_SANS}" font-size="30" font-weight="700" fill="#0F172A">面向答辩大屏与学术汇报的原生可编辑 PPT 生产流水线</text>
  <text x="44" y="96" font-family="{FONT_SANS}" font-size="17" fill="#475569">五阶段确定性工程链路  ×  SciencePlots / Nature 锁色  ×  两轮预览多模态视觉微调  ×  PowerPoint / WPS 原生即改</text>
  <line x1="44" y1="118" x2="1396" y2="118" stroke="#CBD5E1" stroke-width="1.2"/>

  <!-- Left Column: 5-Stage Pipeline -->
  <text x="44" y="138" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#0F4D92">END-TO-END DETERMINISTIC PIPELINE</text>
{chr(10).join(stage_cards)}

  <!-- Bridge Arrow -->
  <polygon points="472,366 492,366 492,354 508,378 492,402 492,390 472,390" fill="#0F4D92"/>

  <!-- Right Column: Real COM-Rendered Slide Showcase -->
  <text x="516" y="138" font-family="{FONT_SANS}" font-size="14" font-weight="700" fill="#42949E">REAL POWERPOINT COM OUTPUTS · ZERO MANUAL EDITING</text>

  <!-- Back-left slide: Cover -->
  <g filter="url(#cardShadow)">
    <rect x="516" y="148" width="442" height="249" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>
    <image x="516" y="148" width="442" height="249" clip-path="url(#clipS1)" preserveAspectRatio="xMidYMid slice" xlink:href="{s1}"/>
  </g>

  <!-- Back-right slide: Pain -> STIX Math -->
  <g filter="url(#cardShadow)">
    <rect x="976" y="148" width="420" height="236" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2"/>
    <image x="976" y="148" width="420" height="236" clip-path="url(#clipS4)" preserveAspectRatio="xMidYMid slice" xlink:href="{s4}"/>
  </g>

  <!-- Hero foreground slide: Three-line table + Native SciencePlots chart -->
  <g filter="url(#cardShadow)">
    <rect x="640" y="346" width="596" height="335" rx="14" fill="#FFFFFF" stroke="#0F4D92" stroke-width="2.0"/>
    <image x="640" y="346" width="596" height="335" clip-path="url(#clipS5)" preserveAspectRatio="xMidYMid slice" xlink:href="{s5}"/>
  </g>

  <!-- Crisp Callout Pills around Showcase -->
  <rect x="516" y="424" width="110" height="34" rx="17" fill="#0F4D92"/>
  <text x="571" y="446" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">锁色科研配图</text>

  <rect x="516" y="472" width="110" height="34" rx="17" fill="#42949E"/>
  <text x="571" y="494" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">两级导航门禁</text>

  <rect x="516" y="520" width="110" height="34" rx="17" fill="#2E8B57"/>
  <text x="571" y="542" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">原生三线总评</text>

  <rect x="1252" y="424" width="144" height="34" rx="17" fill="#0F4D92"/>
  <text x="1324" y="446" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">STIX 规范上下分式</text>

  <rect x="1252" y="472" width="144" height="34" rx="17" fill="#42949E"/>
  <text x="1324" y="494" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">双击改数原生图表</text>

  <rect x="1252" y="520" width="144" height="34" rx="17" fill="#2E8B57"/>
  <text x="1324" y="542" text-anchor="middle" font-family="{FONT_SANS}" font-size="13" font-weight="700" fill="#FFFFFF">框字合一 · 段落回流</text>

  <!-- Bottom Capability Strip -->
  <rect x="0" y="704" width="1440" height="56" fill="#0F4D92"/>
  <text x="720" y="739" text-anchor="middle" font-family="{FONT_SANS}" font-size="19" font-weight="700" fill="#FFFFFF">
    <tspan fill="#F2C94C">零手工修图</tspan> · <tspan fill="#FFFFFF">纯模型端到端生成与两轮视觉微调</tspan> · <tspan fill="#F2C94C">100% PowerPoint / WPS 原生可编辑</tspan> · <tspan fill="#FFFFFF">本机 COM 真机导图验收</tspan>
  </text>
</svg>
"""

    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1440px; height: 760px; overflow: hidden; background: transparent; }}
  svg {{ width: 1440px; height: 760px; display: block; }}
</style>
</head>
<body>
{svg}
</body>
</html>
"""


def main() -> None:
    browser = find_browser()
    out_png = REPO_ROOT / "docs" / "ppt_agent_hero.png"
    out_png.parent.mkdir(parents=True, exist_ok=True)
    html = build_hero_html()
    with tempfile.TemporaryDirectory(prefix="ppt_agent_hero_") as tmpdir:
        html_file = Path(tmpdir) / "hero.html"
        html_file.write_text(html, encoding="utf-8")
        user_data = Path(tmpdir) / "profile"
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--user-data-dir={user_data}",
            "--window-size=1440,760",
            "--force-device-scale-factor=1.5",
            f"--screenshot={out_png.resolve()}",
            html_file.resolve().as_uri(),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if proc.returncode != 0 or not out_png.exists():
            raise RuntimeError(f"Hero render failed: {proc.stderr[:400]}")
    print(f"Generated README hero banner -> {out_png}")


if __name__ == "__main__":
    main()
