---
name: ppt-agent
description: >-
  Plan, research, storyboard, design, audit, and package publication-grade 16:9
  presentations in dual mode (document/PDF-grounded or topic-only), automatically
  embedding 1-2 modular FigureKit paper main figures for academic/technical
  decks alongside SciencePlots charts, extracted PDF real figures, palette-locked
  illustrations, headless visual QA, priority local GPT (`gpt-6.2-astra` &
  `gpt-6.2-sol` via Codex MCP/CLI) research & verification synthesized by the
  main model, automatic tiered AGY Swarm visual critique (Neon orchestrator +
  Claude Opus critic), and editable PPTX export. Use when the user asks to
  create, design, or overhaul a PPT, presentation deck, slide deck,
  defense/keynote slides, or visual report.
---

# PPT Agent — 五阶段专家演示文稿生产流水线

将顶级咨询与设计团队的 **需求调研 → 便利贴大纲 → 资料检索 → 线框策划稿 → Bento Grid 设计稿 + 闭环质检** 固化为确定性工程流程，并融合 **SciencePlots / Nature 色盲友好配色体系** 与 **图片配色一致性硬约束**。

> **核心原则**：先定逻辑，再定版式，最后定视觉；所有图表、SVG 插图与 AI 配图必须严格锁定在当前主题的 Design Token 色板内，禁止白底贴图或撞色混搭。

---

## 工作流总览（5 阶段 + 质检门禁）

```text
Stage 1: 双模式调研与路由 (Briefing)  ──▶ 01_brief.md (document | topic) + assets/pdf_figs/*
Stage 2: 便利贴大纲 (Pyramid Outline) ──▶ 02_outline.json (含 1–2 页强制 paper-figure 规划)
Stage 3: 本地 GPT 优先检索与主模型汇总 ──▶ 03_research_notes.md (gpt-6.2-astra/sol + 原文/联网核验)
Stage 4: 线框策划稿 (Wireframe Draft)  ──▶ 04_storyboard_wireframe.html [解耦内容与样式]
Stage 5: 四路锁色资产 + 分层 Swarm 闭环 ──▶ 05_design_tokens.json + sub_figures/sub_*.svg
                                          assets/* (PDF真图/图表/STIX公式/锁色配图)
                                          slides/slide_01..N.svg + rendered/*.png
                                          qa_report.json + preview.html + <deck>.pptx
```

---

## Stage 1：需求调研与双模式自动路由（禁止跳过直接“一键生成”）

1. **自动识别输入模式（兼容“文档锚定”与“纯主题直出”两种输入）**：
   - **Mode A · 文档驱动模式（用户提供了 PDF/Word/Markdown 论文、技术报告或本地实验素材目录）**：
     优先锁定文档原文的结构、方程、表格参数与实验结果；若为 PDF，提前运行 `python scripts/extract_pdf_figures.py --pdf <doc.pdf> --out-dir assets/pdf_figs/` 抽取真实仿真图/实验照片与图注清单，禁止用 AI 编造虚假实验结果图或数据。**注意：有参照文档也绝不省略 Stage 3 外部资料搜查**（仍需对照领域 SOTA、相关工作与局限展望）。
   - **Mode B · 纯主题驱动模式（用户仅给出主题、答辩提纲或汇报目标，无现成论文/文档）**：
     先执行快速联网检索摸底最新技术、版本与基准事实，避免凭空构想过时结论；全套配图由 `paper-figure` 概念架构图 + `scienceplots-chart` + 锁色 `ai-illustration` 组成（严格声明示意图与已核验事实边界，绝不编造实验指标）。
2. 若用户未给出完整约束，**仅追问会实质影响结构的 3–5 个关键问题**（目标受众、演示目的/核心结论、建议页数、主题风格、交付侧重“PPT 可编辑”或“HTML 直接路演”）。若用户已给全、直接给论文 PDF，或明确要求全自动跑通，则公开声明默认假设并继续。
3. 选定 1 套主题预设（见 `references/design-tokens.md`）：
   - `tech-dark`（科技暗黑 · Paul Tol Vibrant）
   - `contest-blue`（竞赛深蓝 · 挑战杯 / 互联网+ 路演）
   - `apple-minimal`（苹果极简 · Paul Tol Bright）
   - `mckinsey-consulting`（麦肯锡咨询 · Paul Tol High-Contrast）
   - `academic-nature`（学术汇报 · Nature × SciencePlots）
   - `nmi-pastel`（顶刊柔彩 · NMI × Paul Tol Light）
   - `warm-editorial`（人文暖调 · Paul Tol Muted）
4. 输出 `01_brief.md`（写明 `input_mode: document | topic`），并用脚本导出当前主题的锁定色板：
   ```bash
   python scripts/palette_engine.py export --theme <theme-id> --out 05_design_tokens.json
   ```

---

## Stage 2：金字塔便利贴大纲

遵循 **金字塔原理**（结论先行、以上统下、归类分组、逻辑递进）构建大纲，每一页是一张可独立增删调序的“数字便利贴”。

输出 `02_outline.json`（严格结构）：
```json
{
  "deck_title": "主标题",
  "theme": "tech-dark",
  "cover": { "title": "主标题", "sub_title": "副标题", "meta": "汇报人 / 日期" },
  "table_of_contents": { "title": "目录", "items": ["第一部分", "第二部分"] },
  "parts": [
    {
      "part_title": "第一部分：章节标题",
      "pages": [
        {
          "page_no": 3,
          "title": "结论式页面标题（一句话讲清核心观点）",
          "takeaway": "本页唯一核心结论",
          "layout_archetype": "asymmetric-2col | top-hero-grid | 3col | mixed-bento | single-focus",
          "visual_asset": "none | scienceplots-chart | pdf-figure | ai-illustration | paper-figure | svg-diagram",
          "key_points": ["要点1", "要点2"]
        }
      ]
    }
  ],
  "end_page": { "title": "总结与行动呼吁", "takeaway": "收尾金句" }
}
```
在交互式任务中，此处先向用户呈现便利贴清单确认结构后再进入资料检索与设计。

> **论文主图嵌入硬规则（学术 / 技术类 PPT 强制触发）**：
> 只要本套演示属于**学术论文、课程/毕业答辩、科研组会、开题结题或工程技术架构汇报**，无论处于 Mode A（有文档）还是 Mode B（纯主题），**`02_outline.json` 中都必须自动规划 1–2 页 `visual_asset: "paper-figure"`**（通常安排在“总体技术路线 / 系统协同控制架构 / 核心算法框架”页）。这类页面在 Stage 5 **严禁**退化为简陋的普通 `svg-diagram`，必须严格调用 `FigureKit` 先拆独立子图再组装进页面，并进入 Stage 5.3 的分层视觉闭环！

> **答辩 / 竞赛汇报框架规范**：针对课程实践答辩、毕业答辩或学科竞赛汇报，推荐启用 `references/defense-deck-patterns.md` 规范：
> 1. 封面后采用**清爽目录页**（左色块锚点 + 右 4–5 条编号横条）建立全局框架；
> 2. 正文页启用**单行顶部章节导航栏**（左简短页名 + 右 4–5 章横向胶囊并高亮当前章，标注 `data-role="nav-item"` 接受跨页一致校验）；
> 3. 核心论证页遵循**“左痛点/问题 → 右解法/公式/实证 → 底部通栏金句条”**叙事逻辑，完整呈现题目要求、仿真/实验处理过程与最终达成度。

---

## Stage 3：逐页资料检索与原文档锚定（本地 GPT 优先 + 主模型统一总结）

> **两条铁律**：
> 1. **有参照文档也不丢资料搜查**：Mode A 抽取完原文公式、实验表项与 `assets/pdf_figs/manifest.json` 后，**仍必须执行一轮外部资料检索**（补充研究背景、同类 SOTA 基线对照、行业定位与未来演进方向），绝不只做文档复读；
> 2. **主模型统一总结拍板**：本地 GPT（`gpt-6.2-astra` / `gpt-6.2-sol`）与联网检索仅产出原始调研材料与红队补充意见，**最终的交叉核实、去重取舍、金句提炼与 `03_research_notes.md` 落盘必须由主模型统一完成**。

### 资料搜查优先级链路

1. **Priority 1 · 调用本机 GPT（优先 `codex` MCP；未加载 MCP 时回退 `codex exec` CLI）**：
   - 先调用 `codex_models` 确认本机缓存可用，默认固定 `sandbox: "read-only"`、`reasoning_effort: "high"`，优先指派 **`gpt-6.2-astra`** 与 **`gpt-6.2-sol`**：
     - **`gpt-6.2-astra`（`codex_ask(model="gpt-6.2-astra")` / `codex_critique_plan(model="gpt-6.2-astra")`）**：负责**前沿文献与同类 SOTA 方法对照、行业趋势与研究空白补充**，并对 `02_outline.json` 的叙事漏洞与论证缺失做红队补盲；
     - **`gpt-6.2-sol`（`codex_ask(model="gpt-6.2-sol")`）**：负责**技术细节与标准核验、数学公式符号与物理量纲一致性校对、开源协议/框架版本与工程参数复核**；
   - **实时联网协同**：若需检索最新实时网页动态且 Codex 只读沙箱无外网，由主模型同步调用 `search_web` 抓取一手实时页面/基准信息，再交由 `gpt-6.2-astra` / `gpt-6.2-sol` 做交叉研判。
2. **Priority 2 · 通用回退（无本机 GPT / Codex 不可用时）**：
   - 由主模型直接使用 `search_web` + 只读 `research` 子代理完成逐页资料搜查与大纲页按章并行汇总。
3. **Mode A + Mode B 汇总输出 `03_research_notes.md`（由主模型统一执笔）**：
   - **Mode A**：合并“原文档抽取锚点（注明章/节/表/图号）”与“本地 GPT（Astra/Sol）+ 联网补充的背景/SOTA 资料”；
   - **Mode B**：合并“本地 GPT（Astra/Sol）调研补盲”与“联网核验事实”；
   - 全文严格区分标记：**文档原文数据 / 本地 GPT 与联网核验事实 / 用户提供数据 / 示意性概念框架**，禁止编造实验数值、市场份额或虚假引用。

---

## Stage 4：黑白线框策划稿（信息架构与视觉解耦）

进入视觉设计前，先生成低保真黑白灰线框稿 `04_storyboard_wireframe.html`（或结构化页面策划表），锁定：
- 每页的 **Bento Grid 网格划分**（见 `references/bento-grid-guide.md`）；
- 每张卡片的**精确文案与字数上限**（杜绝文字溢出）；
- 每张图表/配图在页面中的精确坐标槽位（`x, y, w, h`）与宽高比。

---

## Stage 5：配色锁定视觉生产 + 闭环质检 + 交付

### 5.1 生成四路视觉资产（论文主图 × 原文真图 × 图表 × 锁色配图）

在写页面 SVG 前，按 `02_outline.json` 的 `visual_asset` 分流生产各页资产（详规见 `references/image-palette-rules.md` 与同插件 `paper-figure` 技能）：

1. **论文级主演示图（`paper-figure` · 学术/技术类 PPT 必配 1–2 页）**：
   - 必须调用 `scripts/figure_kit.py` 并遵循 `paper-figure` 的“**独立子图先出图 → 拼装进正文内容区**”规范；
   - 每个模块先通过 `kit.save_subfigure(name, w, h, body, svg_dir="sub_figures/", render_dir="rendered/")` 输出 `sub_<name>.svg` / `sub_<name>.png`，确认局部无文字碰撞后，再以 `<g transform="translate(x, y)">` 拼合进该页 `slides/slide_XX.svg` 的**内容主区**（严密避开顶部 `deck_kit.nav_header` 与底部 `deck_kit.takeaway_banner`）；
   - 图内所有框、2.5D/3D 张量、状态胶囊、原生 `<a:tailEnd>` 箭头与 STIX 公式在导出的整套 `.pptx` 中必须 **100% 独立可选中改字**。
2. **原文档真实配图（`pdf-figure` · Mode A 优先选用）**：
   - 运行 `python scripts/extract_pdf_figures.py --pdf <doc.pdf> --out-dir assets/pdf_figs/` 抽取论文自带的仿真截图、实验照片、硬件平台图并生成 `manifest.json`；
   - 用 `read_file` 人工核验候选图片清晰度后，运行 `python scripts/palette_engine.py audit-image --theme <theme-id> --image assets/pdf_figs/<fig>.png`，优先将真实场景/仿真图嵌入封面右侧、实验对比页或平台展示页。
3. **数据图表（`scienceplots-chart` · 优先于贴图）**：
   - 用 `scripts/generate_chart.py` 基于当前主题的 SciencePlots 色板生成高分辨率图表，并在 `<image>` 上附 `data-chart-spec="assets/<spec>.json"` 以便编译为**双击可改底层数据的原生 PPT 图表**；画布背景锁定为 `card_bg`（或透明），严禁使用 matplotlib 默认蓝橙配色。
4. **AI 配图 / 概念插画（`ai-illustration` · Mode B 纯主题或缺少实拍图时使用）**：
   - 先运行以下命令拿到严格配色指令，再交给图像生成工具：
     ```bash
     python scripts/palette_engine.py image-brief --theme <theme-id> --subject "<画面主题>" --aspect 16:9
     ```
   - 画面背景色必须与所在 Bento 卡片的 `seamless_bg_hex` 无缝融为一体；**严禁生成文字或伪造数字**；
   - 必须通过 `python scripts/palette_engine.py audit-image --theme <theme-id> --image assets/hero.png`（和谐度 `>= 70` 且无刺眼白底/偏色）方可使用。

### 5.2 生成 PPT 兼容的 1280×720 原生 SVG（投影级 + 答辩导航 + 原生编译规范）

严格遵循 `references/bento-grid-guide.md`、`references/defense-deck-patterns.md` 与 `references/svg-ppt-compat.md`：
- **投影可读与 3 秒扫视**：正文固定 **`18–20px`（PPT 13.5–15pt）**、卡片标题 `20–22px`、页标题 `28–32px`；每条要点采用“加粗关键词 + ≤16 字短句”，避免大段文档腔；交替使用**无框开放页、左痛点右解法页、数据图表+三线表联排页、Bento 信息页**，封面严禁套外框盒子。
- **画布与红线**：`viewBox="0 0 1280 720"`，卡片间距 `>= 20px`；禁止 `<foreignObject>`、CSS 变量 `var(--*)`、`feGaussianBlur`；所有 `<image>` 必须声明 `xmlns:xlink` + `xlink:href="data:image/png;base64,..."`。
- **正式 STIX 数学排版（硬约束）**：凡涉及上下分式、状态矩阵、带帽/带点变量（$\hat{\mathbf{x}}, \dot{\mathbf{e}}$）或逆矩阵，**严禁**使用 `1/(0.08s+1)`、ASCII 堆叠方括号矩阵或 `dx_hat/dt` 代码写法；必须通过 `scripts/render_math.py` 导出 300 DPI STIX 透明公式图嵌入。
- **零元话术与纯净底栏（硬约束）**：幻灯片标题、胶囊与页脚面向观众，**严禁泄露** `可双击改数`、`左右翻转`、`破节奏`、`无框开放`、`提示词`、`实跑结果` 等内部过程术语（对外汇报可加 `--strict-audience` 同时拦截 `SciencePlots`/`Bento Grid`/`原生可编辑`）；核心论证页优先用底部通栏结论金句条收束，禁止页脚堆砌“补充说明”。
- **PPTX 原生编辑语义与组件复用**：优先调用 `scripts/deck_kit.py`（内置两级页眉导航 `nav_header`、四段式 `kpi_card`、行内关键词高亮 `rich_text`、虚线痛点卡 `bento_card(style="pain")`、`upgrade_arrow`、`takeaway_banner`、`three_line_table`、`math_img`、`chart_slot`）。连续正文标 `data-flow="paragraph" data-box-w="<卡片内宽>"`；常规柱状/折线图在 `<image>` 上附 `data-chart-spec="assets/<spec>.json"`；一级章节导航标 `data-role="nav-item"`，二级子页签标 `data-role="nav-sub"`，由 `audit_svg.py` 跨页自动校验。

### 5.3 分层单一 Swarm 跨模型视觉微调闭环 → 最终转换与真机兜底（未通过禁止交付）

**核心原则**：脚本负责守硬红线与产出客观遥测，**美学饱满度、主图拓扑精度与投影字号体感由多模态大模型在预览阶段收敛**，定稿后再一次性转换 PPTX 并做 COM 真机兜底（详规见 `references/visual-critique-rubric.md`）。

#### AGY Swarm 分层跨模型审图协议（默认启用 · 单一常驻 `opus-critic`）

只要当前环境提供 `swarm` 工具且用户未明确要求“单模型极速模式”，每次制作 PPT 进入本阶段都**必须自动调用 `swarm`** 拉起 **1 个常驻 Claude Opus 评审官**（`opus-critic`），同时覆盖 **Tier A（`paper-figure` 主架构页精修）** 与 **Tier B（全套 PPT 联审）**，无需用户手打 `/swarm`：

1. **查询模型清单**：调用 `swarm(action="models", all=true)`，动态挑选当前可用且最强的 **Claude Opus** 模型（若暂无 Opus 或遇到配额不足，降级选择最强视觉模型或用 `swarm(action="model", ...)` 切换）。
2. **初始化共享面板与常驻 `opus-critic`**：调用 `swarm(action="title", title="PPT Agent · Neon + Opus 分层精修")`，再调用 `swarm(action="add", name="opus-critic", model="<selected-opus-model>", workspace="inherit", brief="...")`。
3. **Tier A · 论文主图页精细闭环（若大纲包含 `paper-figure` 页，最多 5 轮）**：
   - 先将 `paper-figure` 页的独立子图截图 `rendered/sub_*.png` 与该页拼装图 `rendered/slide_XX.png` 交给 `opus-critic`（对照 `paper-figure/references/paper-figure-guide.md` 专查边界、箭头路由、公式/字号与立体层次）；
   - 按最多 **5 轮** 唤醒同一 `waiting` 状态的 `@opus-critic` 迭代修改脚本并重渲，直到主图四维全部 `>= 4.8/5` 达标收口（达标即提前进入 Tier B）。
4. **Tier B · 全套 PPT 全局联审（2 轮 · 唤醒同一 `opus-critic`，严禁中途 `kill` 重建）**：
   - **Round 1**：在协作面板 `@opus-critic` 审阅整套 `rendered/slide_*.png` + `qa_static.json` / `qa_report.json`（字号、饱满度、重心、跨页节奏、导航一致）→ 主 Agent 定向微调 SVG → 重跑 `audit_svg.py` 与 `render_and_qa.py`；
   - **Round 2**：再次 `@opus-critic` 复审更新后的整套 `rendered/slide_*.png`（抠孤字、对齐、比例、图文平衡）→ 主 Agent 收口精修 → 确认全绿且签发 `ready_for_pptx: true`。
5. **一次转换 + COM 真机兜底后退场**：完成 `build_pptx.py`、`build_preview.py` 与 `verify_pptx_visual.py` 全页真机导图核验后，再调用 `swarm(action="kill", name="opus-critic")` 结束评审 worker。
6. **非 AGY / 极速降级路径**：若无 `swarm` 工具或用户明确要求单模型快速生成，改派只读 `research` 子代理完成同等闭环。

```bash
# Step 1. 静态红线 + 客观字号/字数遥测
python scripts/audit_svg.py --slides slides/ --theme <theme-id> --out qa_static.json

# Step 2. 无头浏览器渲染 1920x1080 预览图 + 色板和谐度与像素覆盖率遥测
python scripts/render_and_qa.py --slides slides/ --assets assets/ --theme <theme-id> --out-dir rendered/ --report qa_report.json

# Step 3. 【核心美学闭环 · 单一 Swarm 分层精修】（先调美观，暂不转 PPTX）
#   - swarm(action="models", all=true) -> 选最强 Opus -> swarm(action="title", ...) -> swarm(action="add", name="opus-critic", ...)
#   - Tier A（若含 paper-figure 页）：@opus-critic 审 rendered/sub_*.png + rendered/slide_XX.png，最多 5 轮至 >= 4.8/5
#   - Tier B（整套幻灯片 2 轮）：同一 @opus-critic 保留上下文连续 2 轮审阅全部 rendered/slide_*.png → 签发 ready_for_pptx: true

# Step 4. 【最终一次性转换】预览美观定稿后，编译开箱即改原生 PPTX 与离线 HTML 演播器
python scripts/build_pptx.py --slides slides/ --tokens 05_design_tokens.json --outline 02_outline.json --out deck.pptx
python scripts/build_preview.py --slides slides/ --tokens 05_design_tokens.json --wireframe 04_storyboard_wireframe.html --out preview.html

# Step 5. 【真机兼容兜底】调用本机 PowerPoint/WPS COM 导出最终成品图，并用 read_file 复核跨端零偏移/零截断
#          全部验证通过后调用 swarm(action="kill", name="opus-critic") 清理评审 worker
python scripts/verify_pptx_visual.py --pptx deck.pptx --theme <theme-id> --out-dir rendered_pptx/ --report qa_pptx.json
```

---

## 参考文档（按需加载）

- 7 套主题 Design Token 与 SciencePlots 融合规范：[references/design-tokens.md](references/design-tokens.md)
- Bento Grid 1280×720 坐标食谱与信息密度控制：[references/bento-grid-guide.md](references/bento-grid-guide.md)
- 答辩与竞赛汇报版式规范（顶栏导航 / 目录 / 底部金句条 / 三线表 / 双轨仿真图）：[references/defense-deck-patterns.md](references/defense-deck-patterns.md)
- PowerPoint/WPS 兼容 SVG 白名单与中文折行估算：[references/svg-ppt-compat.md](references/svg-ppt-compat.md)
- 配图/图表严格配色锁定与和谐度审计规范：[references/image-palette-rules.md](references/image-palette-rules.md)
- 多模态预览视觉评审与两轮微调闭环规范：[references/visual-critique-rubric.md](references/visual-critique-rubric.md)
- 论文级原生可编辑主演示图引擎（子图独立出图 + 5 轮闭环 + Neon/Opus 协作）：见同插件 `paper-figure` 技能与 `scripts/figure_kit.py`
