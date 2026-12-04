# PPT Agent (`ppt-agent`)

<p align="center">
  <strong>让 AI 做的 PPT 真正配得上答辩大屏与学术汇报——告别不可改字的死图盲盒、撞色白底贴图与 ASCII 伪公式</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Output-Native%20Editable%20PPTX-0F4D92?style=flat-square" alt="Native Editable PPTX"/>
  <img src="https://img.shields.io/badge/Paper%20Figure-Modular%20FigureKit%20Engine-3775BA?style=flat-square" alt="Modular FigureKit"/>
  <img src="https://img.shields.io/badge/Charts-SciencePlots%20%C3%97%20Nature-42949E?style=flat-square" alt="SciencePlots"/>
  <img src="https://img.shields.io/badge/Math-STIX%20Fractions%20%26%20Matrices-484878?style=flat-square" alt="STIX Math"/>
  <img src="https://img.shields.io/badge/Swarm-Astra%2FSol%20%2B%20Neon%20%2B%20Opus-9A4D8E?style=flat-square" alt="Multi-Model Swarm"/>
  <img src="https://img.shields.io/badge/QA-Static%20%2B%20Headless%20%2B%20Office%20COM-2E8B57?style=flat-square" alt="Triple QA"/>
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="MIT License"/>
</p>

大多数 AI PPT 工具只做“一步抽卡”：套个花哨模板、塞满 10pt 小字、贴上默认蓝橙图表或白底死图、把数学公式写成 `1/(0.08s+1)`，打开 WPS 改两个字就全页散架。

**PPT Agent** 是一套面向 **课程/毕业答辩、科研组会、国赛路演与工程汇报** 的开源演示文稿生产流水线与 Antigravity 插件套件（内含 **`ppt-agent` + `paper-figure`** 双技能）。它支持 **文档/PDF 锚定 + 纯主题直出双模式**，将本地 GPT（`gpt-6.2-astra` / `gpt-6.2-sol`）优先级检索核验、主模型归纳整合、`FigureKit` 论文级可编辑主架构图引擎与 **AGY Swarm 常驻 `Claude Opus` 分层视觉闭环** 固化为确定性工程链，直出在 **PowerPoint / WPS 中开箱即改** 的出版级 16:9 原生 `.pptx` 与离线演播网页：

- **文字自动回流 · 胶囊框字合一** · **图表双击改底层数据** · **STIX 期刊级上下分式与长括号矩阵**
- **学术 PPT 强制内置 1–2 页 `paper-figure` 主架构图**（先拆独立子图预览 → 拼装进正文区 → 框/箭头/分组/张量 100% 原生可改）
- **双模式输入兼容**（支持 `extract_pdf_figures.py` 自动抽取论文仿真真图，也支持无文档纯主题联网生成）
- **四权协同多模型闭环**（本地 Astra/Sol 优先查证 → 主模型统一拍板 → 常驻 Opus 分层审图 → COM 真机导图验收）

<p align="center">
  <img src="docs/ppt_agent_hero.png" alt="PPT Agent 产品全景图：五阶段确定性流水线与原生可编辑 PPTX 实测成品" width="100%"/>
</p>

---

## 实测成品画廊

### 1. 全流程四权协同 10 页学术答辩 PPT（PDF 文档驱动 + 内置 `paper-figure`）

基于真实机器人专题报告《动态仓储移动机械臂的导航与抓取协同控制》，完整跑通 **Stage 1–5 双模式全流程**（**零手工修图**，直接由本机 **PowerPoint COM 导出真实渲染图**）：

- **驱动模型与真实过程标注**：
  - **规划与蓝图**：**Gemini 4 Neon** + `extract_pdf_figures.py`（从 33 页 PDF 抽取 16 张原图，筛选 5 张实拍/仿真图，色板审计 **90.1–100/100**）；
  - **Priority-1 资料搜查与校对**：本机 **`gpt-6.2-astra`**（SOTA 边界对照与 Sim-to-Real 补盲） + **`gpt-6.2-sol`**（5 组核心方程量纲与表 4-2/4-3/4-4 数值验算），随后由主模型 **Gemini 4 Hydrogen** 统一汇总写稿与生成 SVG；
  - **AGY Swarm 分层审图**：单一常驻 **`Claude Opus 5.5`（`opus-critic-deck`）** 连跑 **Tier A（第 4 页 `paper-figure` + 4 子图 2 轮至 4.8/5）** 与 **Tier B（全套 10 页连审至 `ready_for_pptx: true`）**，全程 **0 次 AI 生图**；
- **直接打开原生可编辑 PPTX**：[`examples/mobile_manipulator_deck/mobile_manipulator_defense.pptx`](examples/mobile_manipulator_deck/mobile_manipulator_defense.pptx)（10 页共 `491` 个顶层原生对象、`2` 个原生 PowerPoint 分组、`50` 根矢量箭头连接器、`322` 个可改字框、`1` 个可双击改数 SciencePlots 原生柱状图、`5` 张 PDF 抽取真图与 `6` 张 300 DPI STIX 公式 PNG）
- **全套过程工件**：[`preview.html`](examples/mobile_manipulator_deck/preview.html) ｜ [`03_research_notes.md`](examples/mobile_manipulator_deck/03_research_notes.md) ｜ [`qa_pptx.json`](examples/mobile_manipulator_deck/qa_pptx.json)（COM 真机全 10 页 **PASS 96.5–100/100**）

| 01 · 封面（PDF 抽取真图 `p08` + 关键词胶囊） | 04 · 内置 4 子图拼接 `paper-figure` 协同总架构 |
| :---: | :---: |
| ![Deck Slide 01](examples/mobile_manipulator_deck/rendered_pptx/slide_01.png) | ![Deck Slide 04](examples/mobile_manipulator_deck/rendered_pptx/slide_04.png) |
| **07 · MPPI 避障、STIX 方程、50 Hz 三线表与代价地图** | **08 · 眼在手上 RGB-D 分割实拍、齐次式与四态分组流** |
| ![Deck Slide 07](examples/mobile_manipulator_deck/rendered_pptx/slide_07.png) | ![Deck Slide 08](examples/mobile_manipulator_deck/rendered_pptx/slide_08.png) |
| **09 · KPI 卡片 + 原生可改数 SciencePlots 柱状图 + 表 4-3** | **10 · 三大闭环成果与 Astra 校准 Sim-to-Real 三步路线** |
| ![Deck Slide 09](examples/mobile_manipulator_deck/rendered_pptx/slide_09.png) | ![Deck Slide 10](examples/mobile_manipulator_deck/rendered_pptx/slide_10.png) |

---

### 2. 论文级 100% 原生可编辑主演示图引擎（`paper-figure` · 四大原型实测）

`paper-figure` 遵循 **“先独立渲染子图（`sub_*.svg/png`） → `<g transform="translate">` 拼装总图 → 最多 5 轮 Swarm `Claude Opus` 视觉闭环 → 一次性导出含原生 `<p:grpSp>` 分组与 `<a:tailEnd>` 箭头的 `.pptx`”**，图内每一层底板、图标、3D 立体块、2.5D 张量、箭头和公式在 WPS / PowerPoint 中均可直接点击编辑：

| 机制与注意力端到端双泳道（PEMFC 电压预测） | 电力/能源 CPS 多层堆叠拓扑（含 5 类成组矢量图标） |
| :---: | :---: |
| ![PEMFC Figure 1](examples/pemfc_paper_figure/rendered_pptx/slide_01.png) | ![Energy Multilayer](examples/energy_multilayer_figure/rendered_pptx/slide_01.png) |
| [`pemfc_figure1_editable.pptx`](examples/pemfc_paper_figure/pemfc_figure1_editable.pptx)（4 子图 · 130 形状 · COM 97.8/100） | [`energy_multilayer_editable.pptx`](examples/energy_multilayer_figure/energy_multilayer_editable.pptx)（3 子图 · 5 原生图标组 · COM 97.8/100） |
| **神经网络 3D 立方体与 2.5D 叠层张量流水线** | **移动机械臂导航抓取协同架构（Swarm Opus 4 轮实测）** |
| ![Neural 3D](examples/neural_3d_figure/rendered_pptx/slide_01.png) | ![Mobile Manipulator Figure](examples/mobile_manipulator_figure/rendered_pptx/slide_01.png) |
| [`neural_3d_editable.pptx`](examples/neural_3d_figure/neural_3d_editable.pptx)（2 子图 · 14 原生 3D 分组 · COM 97.8/100） | [`mobile_manipulator_figure1_editable.pptx`](examples/mobile_manipulator_figure/mobile_manipulator_figure1_editable.pptx)（4 子图 · Opus 4.8–4.9/5 · COM 97.8/100） |

---

### 3. 纯主题/研究简报闭环样例（`academic-nature` & `tech-dark` 6 页答辩成品）

同时保留 **6 页浅白学术演示**（`academic-nature`，**《PEMFC 电压衰退预测与剩余寿命精准评估》**，由 **Gemini 4 Neon** 全自动规划、设计、两轮视觉精修，并由 **Gemini 图像生成模型** 生成 100/100 锁色 PEMFC 剖面配图）与 **6 页科技暗黑闭环样例**（`tech-dark`）：

- **PEMFC 6 页成品**：[`examples/academic_nature_demo/pemfc_voltage_prediction.pptx`](examples/academic_nature_demo/pemfc_voltage_prediction.pptx) ｜ [`preview.html`](examples/academic_nature_demo/preview.html) ｜ [`qa_pptx.json`](examples/academic_nature_demo/qa_pptx.json)
- **Tech-Dark 6 页样例**：[`examples/closed_loop_demo/demo_deck.pptx`](examples/closed_loop_demo/demo_deck.pptx) ｜ [`preview.html`](examples/closed_loop_demo/preview.html)

| 01 · 浅白开放封面（锁色 PEMFC 电堆剖面 + 胶囊） | 04 · 虚线痛点卡 → 过渡箭头 → STIX 极化方程解法卡 | 05 · 原生学术三线总评表 + Nature 可改数柱状图 |
| :---: | :---: | :---: |
| ![PEMFC Slide 01](examples/academic_nature_demo/rendered_pptx/slide_01.png) | ![PEMFC Slide 04](examples/academic_nature_demo/rendered_pptx/slide_04.png) | ![PEMFC Slide 05](examples/academic_nature_demo/rendered_pptx/slide_05.png) |

---

## 为什么选择 PPT Agent？

| 痛点维度 | 普通一键 AI PPT | 传统手工模板 | **PPT Agent（本项目）** |
| :--- | :--- | :--- | :--- |
| **全局框架感** | 单步堆字，缺目录与进度定位 | 手改页眉易漏改错字 | **清爽锚点目录 + 两级顶栏章节导航**（跨页一致校验 0 漂移） |
| **文档/主题双模式** | 有 PDF 也瞎编图；无文档易胡诌 | 手工截图裁图费时 | **Mode A 自动抽 PDF 真图 + Mode B 联网生成，且有文档也不跳过 SOTA 搜查** |
| **论文级架构主图** | 一整张糊字 AI 死图无法改字 | 自己拉框对齐耗时数小时 | **内置 `paper-figure`（`FigureKit` 子图拆解 + 原生分组/箭头/张量）** |
| **数学公式与矩阵** | `1/(0.08s+1)`、`[0 0 0]` ASCII 凑合 | 逐个手敲公式耗时极长 | **内置 STIX 公式渲染器**，零 TeX 依赖直出上下分式与长括号矩阵 |
| **实验图表与三线表** | 静态死图或默认丑蓝橙 | 反复调对齐与配色 | **SciencePlots 双击可改数原生图表 + 学术三线表（最优行自动高亮）** |
| **PPTX 改稿体验** | 整图不可改或文本框散架 | 图层错乱、字体回退宋体 | **框字合一胶囊 + 原子分词回流 + 强制微软雅黑东亚锁字** |
| **多模型质量闭环** | 单模型盲盒出图 | 靠肉眼排雷 | **Astra/Sol 核查 + 主模型拍板 + Swarm Opus 分层审图 + COM 真机三检** |

---

## 核心工程能力一览

### 1. 五阶段双模式流水线 + 强制 `paper-figure` 路由
- **Stage 1 · 双模式自动路由 (`01_brief.md`)**：支持 **Mode A（PDF/Word/Markdown 论文驱动）** 与 **Mode B（纯主题驱动）**。Mode A 自动调用 `extract_pdf_figures.py` 抽取原文档仿真/实验真图并配对页面图注；学术/技术类 PPT 在 `02_outline.json` 中**强制规划 1–2 页 `paper-figure`**。
- **Stage 3 · 本地 GPT 优先级检索 + 主模型统一汇总 (`03_research_notes.md`)**：无论 Mode A 或 Mode B 均不跳过资料搜查。若本机配置了 `codex` MCP / CLI，优先以 `read-only` 调度 **`gpt-6.2-astra`**（前沿对照与大纲红队补盲）与 **`gpt-6.2-sol`**（公式符号、物理量纲与实验算术核验），再由主模型统一筛选拍板。

### 2. SciencePlots × Nature 配色锁死 + `FigureKit` 原生主图引擎
- **7 套投影级主题 × 13 套科学色轮**：涵盖 `academic-nature`、`nmi-pastel`、`tech-dark`、`contest-blue`、`apple-minimal`、`mckinsey-consulting`、`warm-editorial`。
- **`deck_kit.py` & `figure_kit.py`**：内置两级页眉导航（`nav_header`）、标题防撞自动缩放、原子分词防数字拆行回流、多行三线表（`three_line_table`）、STIX 公式引擎（`render_math.py`）、CIE Lab 像素级色板审计（`palette_engine.py`），以及平行四边形底座、`3D`/`2.5D` 神经网络成组块、5 类成组矢量能源图标和虚线泳道原语。

### 3. SVG → PowerPoint / WPS 原生可编辑编译器（`build_pptx.py`）
- **原生分组与连接器**：支持 `<g data-pptx-group="true">` 编译为带精确 union 包围盒（`sync_group_bounds`）的原生 `<p:grpSp>` 分组，`<line>`/`<polyline>` 编译为原生 `<a:tailEnd type="triangle"/>` 箭头，平行四边形编译为 `MSO_SHAPE.PARALLELOGRAM`。
- **框字合一 + 可改数图表 + 东亚锁字**：胶囊、标签框字合一；`data-chart-spec` 直接编译为原生 PowerPoint Clustered Column/Line Chart；同时写入 `<a:latin>` 与 `<a:ea typeface="Microsoft YaHei"/>`。

### 4. AGY Swarm 分层跨模型闭环 + 三重自动化质检
1. **`audit_svg.py --strict-audience`**：拦截不兼容标签、文字溢出、off-palette 色值、`[nav-consistency]` / `[nav-sub-consistency]`、`[ascii-math]` 与 `[meta-leak]`；
2. **AGY Swarm 自动分层审图**：自动调用 `swarm(action="models", all=true)` 拉起常驻 **`Claude Opus`**（`opus-critic`）：先执行 **Tier A**（独立子图 `sub_*.png` + `paper-figure` 最多 5 轮精修至 `>= 4.8/5`），再保留上下文唤醒同一 worker 执行 **Tier B**（全套 `rendered/slide_*.png` 2 轮精修）；
3. **`verify_pptx_visual.py` 真机 COM 验收**：调用本机 PowerPoint / WPS COM 导出全页成品图并人工视觉复核，实现真正的所见即所得。

---

## 30 秒快速开始

```bash
# 1. 克隆并安装 Python 依赖
git clone https://github.com/imsquner/ppt-agent.git
cd ppt-agent
pip install -r requirements.txt

# 2. 一键安装 AGY 完整插件与双技能（同时同步到 ~/.agents/skills/ 与 ~/.gemini/config/plugins/ppt-agent/）
python scripts/install_agy_plugin.py
# （如仅需独立同步 ~/.agents/skills/*，可运行 python scripts/install_skill.py）

# 3. 查看内置 7 套主题与 13 套 SciencePlots 科学色轮
python skills/ppt-agent/scripts/palette_engine.py list

# 4. （可选）从论文 PDF 抽取原图 / 生成 STIX 数学公式 / 审计配图色板
python skills/ppt-agent/scripts/extract_pdf_figures.py --pdf paper.pdf --out-dir assets/pdf_figs/
python skills/ppt-agent/scripts/render_math.py --expr "$G_t(s)=\frac{1}{0.08s+1}$" --color "#0F4D92" --out formula.png
python skills/ppt-agent/scripts/palette_engine.py audit-image --theme academic-nature --image path/to/figure.png
```

安装完成后，在 Antigravity / Codex 对话中直接发一句话即可自动触发全流程（自动调度本地 `gpt-6.2-astra` / `gpt-6.2-sol` 查证 + 内置 `paper-figure` + 拉起 AGY Swarm Opus 分层审图）：

> **论文/报告转全套答辩 PPT 示例（Mode A）**：  
> “基于我的论文 PDF 用 `ppt-agent` 制作一套 `academic-nature` 答辩 PPT：自动规划 1–2 页 `paper-figure` 主架构图、抽取 PDF 原文仿真真图，并用本地 Astra/Sol 查证后走完 Swarm Opus 分层精修输出原生 `.pptx`。”
>
> **单独生成论文 Figure 1 主架构图示例（`paper-figure`）**：  
> “用 `paper-figure` 为我的论文画一张 100% 原生可编辑 Figure 1 主架构图（先独立渲染子图，再拼装并跑完最多 5 轮 Opus Swarm 视觉闭环转 `.pptx`）。”
>
> **纯主题直出技术汇报示例（Mode B）**：  
> “只按我给出的主题用 `ppt-agent` 制作一套 10 页技术汇报 PPT（自动联网+Astra/Sol 核验、规划概念级 `paper-figure` 并导出原生可编辑 PPTX）。”

---

## 仓库目录结构

```text
ppt-agent/
├── LICENSE                             # MIT License
├── UPSTREAM.md                         # 上游方法论与开源配色来源致谢与边界说明
├── THIRD_PARTY_LICENSES.md             # SciencePlots / Paul Tol / originplot 第三方许可全文
├── requirements.txt                    # Python 依赖清单
├── palettes/
│   ├── themes.json                     # 7 套投影级主题 Design Tokens + 13 套 SciencePlots 色轮
│   └── scienceplots_sync.py            # 从本地 SciencePlots 仓库刷新色轮
├── plugins/ppt-agent/                  # AGY 原生插件包（plugin.json + figure-critic 评审官角色）
├── skills/
│   ├── ppt-agent/                      # 五阶段双模式专家 PPT 流水线（含本地 GPT 检索 + 分层 Swarm）
│   │   ├── SKILL.md
│   │   ├── references/                 # design-tokens / bento-grid / defense-deck-patterns / svg-ppt-compat / image-palette-rules / visual-critique-rubric
│   │   └── scripts/                    # extract_pdf_figures / figure_kit / deck_kit / palette_engine / generate_chart / render_math / audit_svg / render_and_qa / build_pptx / verify_pptx_visual / build_preview
│   └── paper-figure/                   # 论文级原生可编辑主演示图独立技能（含 4 大原型规范与 run_workflow 脚本）
├── scripts/
│   ├── install_agy_plugin.py           # 一键同步双技能 + AGY 插件到本地目录
│   ├── install_skill.py                # 同步双技能到 ~/.agents/skills/
│   └── generate_readme_hero.py         # 生成 README 产品全景图
└── examples/
    ├── mobile_manipulator_deck/        # 最新四权协同 10 页答辩全流程样例（PDF真图 + 内置 FigureKit + Swarm Opus）
    ├── mobile_manipulator_figure/      # 移动机械臂协同控制论文主图（Opus 4 轮 Swarm 闭环实测）
    ├── pemfc_paper_figure/             # PEMFC 机理×多尺度注意力双泳道+2.5D 张量主图
    ├── energy_multilayer_figure/       # 电力/能源 CPS 三层堆叠+成组矢量图标主图
    ├── neural_3d_figure/               # 神经网络 3D 立体块 + 2.5D 叠层流水线主图
    ├── academic_nature_demo/           # 6 页浅白学术答辩样例（PEMFC）
    └── closed_loop_demo/               # 6 页深色科技风闭环样例（tech-dark）
```

---

## 后续优化方向（Roadmap）

- **实体台架与实物照片精裁融合**：支持针对实验室硬件实拍图、产品样机照片进行自动主体识别、统一圆角描边/阴影底座化处理，进一步强化工程答辩与路演现场感。
- **编译器原生对象扩展**：支持原生 PowerPoint 表格对象（`<a:tbl>`）、可选原生可编辑 OMML 数学公式（`<a14:m>`）以及更多科研图表类型（散点图、误差棒图、雷达图、双轴图）。
- **多端跨软件回归测试**：扩充 WPS Office COM 与 LibreOffice Impress 自动化渲染回归，覆盖更多开源中文字体兼容场景。

---

## 上游致谢与开源协议

本项目是一个**方法论归纳与工程化整合项目**，站在社区优秀方法论与开源科学可视化体系的肩膀上完成全链路工具化补齐（详见 **[UPSTREAM.md](UPSTREAM.md)** 与 **[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)**）：

| 模块 | 上游来源 | 作者 / 社区 | 协议 / 性质 |
| :--- | :--- | :--- | :--- |
| **五阶段 PPT 工作流 & Bento Grid 思路** | [《应该是目前最强的PPT Agent，附上完整思路分享》](https://linux.do/t/topic/1782304) | 三顿（[Sandun](https://linux.do/u/sandun)） @ Linux.do | 社区公开方法论启发（未搬运任何商业代码） |
| **科学数据可视化色轮** | [garrettj403/SciencePlots](https://github.com/garrettj403/SciencePlots) | John D. Garrett（收录 [Paul Tol](https://sronpersonalpages.nl/~pault/) 色盲友好色轮） | MIT License |
| **学术语义配色参考** | `originplot` / Nature 语义配色纪律 | Xiaoou 等 | MIT License |

本仓库原创编写的脚本、规范与整合代码采用 **[MIT License](LICENSE)** 开源，欢迎 Star、Fork 与二次定制！
