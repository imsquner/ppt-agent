# PPT Agent (`ppt-agent`)

<p align="center">
  <strong>让 AI 做的 PPT 真正配得上答辩大屏与学术汇报——告别不可改字的死图盲盒、撞色白底贴图与 ASCII 伪公式</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Output-Native%20Editable%20PPTX-0F4D92?style=flat-square" alt="Native Editable PPTX"/>
  <img src="https://img.shields.io/badge/Charts-SciencePlots%20%C3%97%20Nature-42949E?style=flat-square" alt="SciencePlots"/>
  <img src="https://img.shields.io/badge/Math-STIX%20Fractions%20%26%20Matrices-484878?style=flat-square" alt="STIX Math"/>
  <img src="https://img.shields.io/badge/QA-Static%20%2B%20Headless%20%2B%20Office%20COM-2E8B57?style=flat-square" alt="Triple QA"/>
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License"/>
</p>

大多数 AI PPT 工具只做“一步抽卡”：套个花哨模板、塞满 10pt 小字、贴上默认蓝橙图表或白底死图、把数学公式写成 `1/(0.08s+1)`，打开 WPS 改两个字就全页散架。

**PPT Agent** 是一套面向 **课程/毕业答辩、科研组会、国赛路演与工程汇报** 的开源演示文稿生产流水线与 Agent Skill。它把顶级设计团队的 **五阶段工程方法论** 固化为确定性脚本链，直出在 **PowerPoint / WPS 中开箱即改** 的出版级 16:9 原生 `.pptx` 与离线演播网页：

- **文字自动回流** · **胶囊框字合一** · **图表双击改底层数据** · **STIX 期刊级上下分式与长括号矩阵**
- **单行顶部章节导航栏（跨页自动防错）** · **底部通栏结论金句条** · **原生学术三线表联排** · **本机 Office/WPS COM 真机导图验收**

---

## 实测成品画廊（零人工修图 · 流水线全自动直出）

以下 6 页展示图全部由本仓库闭环流水线**零手工微调直出**，并经本机 **PowerPoint COM 直接导出真实渲染图**（非 PS 效果图）：

- **直接打开原生可编辑 PPTX**：[`examples/closed_loop_demo/demo_deck.pptx`](examples/closed_loop_demo/demo_deck.pptx)（含 `71` 个原生矢量形状、`19` 个框字合一胶囊、`125` 个自动回流文本框、`1` 个双击可改数据的 SciencePlots 原生图表、`1` 张 STIX 数学公式图与 `1` 张原生学术三线表）
- **交互式离线演播器**：[`examples/closed_loop_demo/preview.html`](examples/closed_loop_demo/preview.html) ｜ **黑白线框策划稿**：[`examples/closed_loop_demo/04_storyboard_wireframe.html`](examples/closed_loop_demo/04_storyboard_wireframe.html) ｜ **真机色板审计报告**：[`examples/closed_loop_demo/qa_pptx.json`](examples/closed_loop_demo/qa_pptx.json)（**6/6 PASS**，顶栏导航跨页一致 **PASS**，和谐度 **99.3–100/100**）

| 01 · 无框开放封面（融色悬浮主视觉 + 框字合一胶囊） | 02 · 顶栏章节导航 + 左痛点右解法 + 底部金句条 |
| :---: | :---: |
| ![Slide 01](examples/closed_loop_demo/rendered_pptx/slide_01.png) | ![Slide 02](examples/closed_loop_demo/rendered_pptx/slide_02.png) |
| **03 · 五阶段确定性链路 + 三大号数字锚点** | **04 · SciencePlots 原生可改数图表 + STIX 公式引擎** |
| ![Slide 03](examples/closed_loop_demo/rendered_pptx/slide_03.png) | ![Slide 04](examples/closed_loop_demo/rendered_pptx/slide_04.png) |
| **05 · 原生学术三线总评表 + 编译与静态门禁** | **06 · 开放高冲击力封底与一键启动** |
| ![Slide 05](examples/closed_loop_demo/rendered_pptx/slide_05.png) | ![Slide 06](examples/closed_loop_demo/rendered_pptx/slide_06.png) |

---

## 为什么选择 PPT Agent？

| 痛点维度 | 普通一键 AI PPT | 传统手工模板 | **PPT Agent（本项目）** |
| :--- | :--- | :--- | :--- |
| **全局框架感** | 单步堆字，缺目录与进度定位 | 手改页眉易漏改错字 | **清爽锚点目录 + 单行顶栏章节导航胶囊**（脚本跨页校验 0 漂移） |
| **叙事与结论** | 平铺直叙，评委抓不住重点 | 靠人工反复删改提炼 | **左痛点 → 右解法 → 底部通栏金句条**，3 秒扫视直击结论 |
| **数学公式与矩阵** | `1/(0.08s+1)`、`[0 0 0]` ASCII 凑合 | 逐个手敲公式耗时极长 | **内置 STIX 公式渲染器**，零 TeX 依赖直出上下分式与长括号矩阵 |
| **实验图表与仿真图** | 静态死图或默认丑蓝橙 | 贴图常带生硬白底框 | **SciencePlots 原生可双击改数图表 + 300 dpi 实跑科研图双轨融合** |
| **学术总评表格** | 杂乱花哨网格表 | 反复调对齐与字体 | **原生可编辑学术三线表**（最优行自动高亮）+ 右侧图表联动 |
| **PPTX 改稿体验** | 整图不可改或文本框散架 | 图层错乱、字体回退宋体 | **框字合一胶囊 + 段落自动回流 + 强制微软雅黑东亚锁字** |
| **视觉质量兜底** | 盲盒交付，全靠肉眼排雷 | 跨电脑打开常见文字溢出 | **静态红线 + 无头 1080p 审色 + 本机 Office/WPS COM 真机导图三检** |

---

## 核心工程能力一览

### 1. 五阶段专家流水线 + 答辩/竞赛专属版式库
- **确定性五阶段**：`Stage 1 需求调研 (01_brief.md)` → `Stage 2 金字塔便利贴大纲 (02_outline.json)` → `Stage 3 逐页资料检索 (03_research_notes.md)` → `Stage 4 黑白线框策划稿 (04_storyboard_wireframe.html)` → `Stage 5 锁色视觉生产与三检交付`。
- **答辩与国赛实战版式（`references/defense-deck-patterns.md`）**：内置单行顶栏章节导航、左斜切锚点目录页、底部通栏结论金句条、左痛点右解法双栏、原生三线表联排与双轨实跑仿真图规范；正文严守 `18–20px`（PPT `13.5–15pt`）投影可读底线。

### 2. SciencePlots × Nature 配色锁死 + STIX 规范公式引擎
- **6 套投影级主题 × 13 套科学色轮**：涵盖 `academic-nature`（学术汇报 · Nature 蓝绿）、`nmi-pastel`（顶刊柔彩 · NMI 靛紫灰粉）、`tech-dark`（科技暗黑）、`apple-minimal`（苹果极简）、`mckinsey-consulting`（咨询决策）、`warm-editorial`（人文暖调）。
- **`render_math.py` STIX 公式与矩阵引擎**：基于 Matplotlib 内置 STIX MathText 与矢量长括号绘制器，无需安装 TeX，一键生成锁死当前主题文字色的 300 dpi 透明公式与矩阵，彻底消灭 ASCII 伪公式。
- **`palette_engine.py` 像素级色板审计**：前置生成 AI 生图锁色合同（`image-brief`），事后基于 CIE Lab $\overline{\Delta E}$、明暗极性与边缘融色自动打分（`audit-image`），绝不放行撞色贴图或暗底白框。

### 3. SVG → PowerPoint / WPS 原生可编辑编译器（`build_pptx.py`）
- **框字合一胶囊**：顶栏导航胶囊、标签徽章自动合并为单个原生形状，拖动不散架；
- **连续段落自动回流**：消除硬回车孤字，增删文字按卡片真实内宽自动重排；
- **原生可改数据图表**：声明 `data-chart-spec` 的柱状/折线/横柱图直接编译为套用 SciencePlots 主题配色的原生 PowerPoint Chart，在 WPS / PowerPoint 中双击即可改底层数据表；
- **东亚字体强制锁定**：同时写入 `<a:latin>` 与 `<a:ea typeface="Microsoft YaHei"/>`，杜绝 WPS 回退成宋体。

### 4. 三重自动化质检闭环
1. **`audit_svg.py` 静态红线门禁**：拦截不兼容 SVG 标签、文字溢出、off-palette 色值，并强制校验 **顶栏章节导航跨页一致（`[nav-consistency]`）**、**禁止 ASCII 伪公式/矩阵（`[ascii-math]`）** 与 **零过程元话术泄露（`[meta-leak]`）**；
2. **`render_and_qa.py` 无头浏览器审色**：Headless Chrome/Edge 导出 1080p 渲染图并逐页、逐资产执行 CIE Lab 和谐度审计；
3. **`verify_pptx_visual.py` 真机 COM 验收**：直接调用本机 PowerPoint / WPS COM（或 LibreOffice）导出最终 `.pptx` 真实成品截图，彻底消灭“预览好看、打开跑偏”的兼容盲区。

---

## 30 秒快速开始

```bash
# 1. 克隆并安装 Python 依赖
git clone https://github.com/imsquner/ppt-agent.git
cd ppt-agent
pip install -r requirements.txt

# 2. 一键安装/同步 Skill 到本地 Agent 目录（~/.agents/skills/ppt-agent）
python scripts/install_skill.py

# 3. 查看内置 6 套主题与 13 套 SciencePlots 科学色轮
python skills/ppt-agent/scripts/palette_engine.py list

# 4. （可选）一键生成规范 STIX 数学公式 / 检查任意配图色板和谐度
python skills/ppt-agent/scripts/render_math.py --expr "$G_t(s)=\frac{1}{0.08s+1}$" --color "#0F4D92" --out formula.png
python skills/ppt-agent/scripts/palette_engine.py audit-image --theme academic-nature --image path/to/figure.png
```

安装完成后，在 Antigravity / Codex 等支持 Agent Skills 的对话中直接发一句话即可触发全自动流水线：

> **课程/毕业答辩示例**：  
> “用 `ppt-agent` 把我的论文 PDF 和仿真 CSV 做成 12 页答辩 PPT，风格用 `academic-nature`，启用顶部章节导航栏和底部结论条，数学公式用 STIX 排版，实验对比全部做成可改数的原生图表。”
>
> **科研汇报 / 竞赛路演示例**：  
> “用 `ppt-agent` 为我的项目制作 10 页国赛路演 PPT，风格用 `nmi-pastel`（或 `tech-dark`），采用‘左痛点 → 右解法 → 三线表与图表联排’结构并导出可编辑 PPTX。”

---

## 仓库目录结构

```text
ppt-agent/
├── LICENSE                          # MIT License（适用于本仓库自研脚本与规范）
├── UPSTREAM.md                      # 上游方法论与开源配色来源致谢与边界说明
├── THIRD_PARTY_LICENSES.md          # SciencePlots / Paul Tol / originplot 等第三方许可全文
├── requirements.txt                 # Python 依赖清单
├── palettes/
│   ├── themes.json                  # 6 套投影级主题 Design Tokens + 13 套 SciencePlots/Nature 色轮
│   └── scienceplots_sync.py         # 从本地 SciencePlots 仓库一键刷新色轮
├── skills/ppt-agent/
│   ├── SKILL.md                     # 五阶段专家流水线核心技能文档
│   ├── references/
│   │   ├── design-tokens.md         # 配色体系与 60-30-10 语义锁色规范
│   │   ├── bento-grid-guide.md      # 投影级字号、视觉节奏与 Bento 坐标食谱
│   │   ├── defense-deck-patterns.md # 答辩与竞赛汇报版式规范（顶栏导航 / 目录 / 金句条 / 三线表）
│   │   ├── svg-ppt-compat.md        # PowerPoint / WPS 兼容 SVG 白名单与折行估算
│   │   └── image-palette-rules.md   # 图表、实跑科研图与 STIX 公式锁色审计规范
│   └── scripts/                     # palette_engine / generate_chart / render_math / audit_svg / render_and_qa / build_pptx / verify_pptx_visual / build_preview
├── scripts/
│   └── install_skill.py             # 一键同步 Skill 到 ~/.agents/skills/ppt-agent
└── examples/
    └── closed_loop_demo/            # 完整 6 页闭环样例（含过程工件、原生 PPTX、离线 HTML 与 COM 真机截图）
```

---

## 上游致谢与开源协议

本项目是一个**方法论归纳与工程化整合项目**，站在社区优秀方法论与开源科学可视化体系的肩膀上完成全链路工具化补齐（详见 **[UPSTREAM.md](UPSTREAM.md)** 与 **[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)**）：

| 模块 | 上游来源 | 作者 / 社区 | 协议 / 性质 |
| :--- | :--- | :--- | :--- |
| **五阶段 PPT 工作流 & Bento Grid 思路** | [《应该是目前最强的PPT Agent，附上完整思路分享》](https://linux.do/t/topic/1782304) | 三顿（[Sandun](https://linux.do/u/sandun)） @ Linux.do | 社区公开方法论启发（未搬运任何商业代码） |
| **科学数据可视化色轮** | [garrettj403/SciencePlots](https://github.com/garrettj403/SciencePlots) | John D. Garrett（收录 [Paul Tol](https://sronpersonalpages.nl/~pault/) 色盲友好色轮） | MIT License |
| **学术语义配色参考** | `originplot` / Nature 语义配色纪律 | Xiaoou 等 | MIT License |

本仓库原创编写的脚本、规范与整合代码采用 **[MIT License](LICENSE)** 开源，欢迎 Star、Fork 与二次定制！
