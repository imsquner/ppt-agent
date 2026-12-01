---
name: ppt-agent
description: >-
  Plan, research, storyboard, design, audit, and package publication-grade 16:9
  presentations using a 5-stage expert workflow (briefing, pyramid sticky-note
  outline, per-page research, wireframe storyboard, Bento Grid SVG/HTML design),
  fused with SciencePlots & Nature color palettes, palette-locked image/chart
  generation, headless visual QA, and editable PPTX export. Use when the user
  asks to create, design, or overhaul a PPT, presentation deck, slide deck,
  defense/keynote slides, or visual report.
---

# PPT Agent — 五阶段专家演示文稿生产流水线

将顶级咨询与设计团队的 **需求调研 → 便利贴大纲 → 资料检索 → 线框策划稿 → Bento Grid 设计稿 + 闭环质检** 固化为确定性工程流程，并融合 **SciencePlots / Nature 色盲友好配色体系** 与 **图片配色一致性硬约束**。

> **核心原则**：先定逻辑，再定版式，最后定视觉；所有图表、SVG 插图与 AI 配图必须严格锁定在当前主题的 Design Token 色板内，禁止白底贴图或撞色混搭。

---

## 工作流总览（5 阶段 + 质检门禁）

```text
Stage 1: 需求调研 (Briefing)         ──▶ 01_brief.md
Stage 2: 便利贴大纲 (Pyramid Outline) ──▶ 02_outline.json  [用户确认/可调序]
Stage 3: 逐页资料检索 (Fact Grounding) ──▶ 03_research_notes.md
Stage 4: 线框策划稿 (Wireframe Draft)  ──▶ 04_storyboard_wireframe.html [解耦内容与样式]
Stage 5: 主题锁色 + 视觉设计 + 闭环质检 ──▶ 05_design_tokens.json
                                          assets/* (配色锁定图表与配图)
                                          slides/slide_01..N.svg (PPT兼容原生SVG)
                                          rendered/slide_01..N.png (无头渲染自检)
                                          qa_report.json (静态+色板和谐度审计)
                                          preview.html + <deck>.pptx (原生矢量可编辑)
```

---

## Stage 1：需求调研（禁止跳过直接“一键生成”）

1. 若主题涉及最新技术、公司、数据或行业事实，先执行快速联网检索摸底，避免凭空构想过时结论。
2. 若用户未给出完整约束，**仅追问会实质影响结构的 3–5 个关键问题**（目标受众、演示目的/核心结论、建议页数、主题风格、交付侧重“PPT 可编辑”或“HTML 直接路演”）。若用户已给全或明确要求全自动跑通，则公开声明默认假设并继续。
3. 选定 1 套主题预设（见 `references/design-tokens.md`）：
   - `tech-dark`（科技暗黑 · Paul Tol Vibrant）
   - `contest-blue`（竞赛深蓝 · 挑战杯 / 互联网+ 路演）
   - `apple-minimal`（苹果极简 · Paul Tol Bright）
   - `mckinsey-consulting`（麦肯锡咨询 · Paul Tol High-Contrast）
   - `academic-nature`（学术汇报 · Nature × SciencePlots）
   - `nmi-pastel`（顶刊柔彩 · NMI × Paul Tol Light）
   - `warm-editorial`（人文暖调 · Paul Tol Muted）
4. 输出 `01_brief.md`，并用脚本导出当前主题的锁定色板：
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
          "visual_asset": "none | scienceplots-chart | ai-illustration | svg-diagram",
          "key_points": ["要点1", "要点2"]
        }
      ]
    }
  ],
  "end_page": { "title": "总结与行动呼吁", "takeaway": "收尾金句" }
}
```
在交互式任务中，此处先向用户呈现便利贴清单确认结构后再进入资料检索与设计。

> **答辩 / 竞赛汇报框架规范**：针对课程实践答辩、毕业答辩或学科竞赛汇报，推荐启用 `references/defense-deck-patterns.md` 规范：
> 1. 封面后采用**清爽目录页**（左色块锚点 + 右 4–5 条编号横条）建立全局框架；
> 2. 正文页启用**单行顶部章节导航栏**（左简短页名 + 右 4–5 章横向胶囊并高亮当前章，标注 `data-role="nav-item"` 接受跨页一致校验）；
> 3. 核心论证页遵循**“左痛点/问题 → 右解法/公式/实证 → 底部通栏金句条”**叙事逻辑，完整呈现题目要求、仿真/实验处理过程与最终达成度。

---

## Stage 3：逐页资料检索（Fact Grounding）

1. 针对大纲中的每一页，检索真实数据、架构事实、版本与基准指标；大纲页数 ≥ 6 页时可按章节并行派发 `research` 子代理汇总。
2. 写入 `03_research_notes.md`，**严格区分**：已验证外部事实、用户提供数据、示意性概念框架；禁止编造实验数值、市场份额或虚假引用。

---

## Stage 4：黑白线框策划稿（信息架构与视觉解耦）

进入视觉设计前，先生成低保真黑白灰线框稿 `04_storyboard_wireframe.html`（或结构化页面策划表），锁定：
- 每页的 **Bento Grid 网格划分**（见 `references/bento-grid-guide.md`）；
- 每张卡片的**精确文案与字数上限**（杜绝文字溢出）；
- 每张图表/配图在页面中的精确坐标槽位（`x, y, w, h`）与宽高比。

---

## Stage 5：配色锁定视觉生产 + 闭环质检 + 交付

### 5.1 生成配色锁定的图表与配图（硬性规定）

在写页面 SVG 前，先生产该页所需的视觉资产（详规见 `references/image-palette-rules.md`）：

1. **数据图表（优先）**：用 `scripts/generate_chart.py` 基于当前主题的 SciencePlots 色板生成高分辨率图表，画布背景强制锁定为 `card_bg`（或透明），字体与坐标轴锁定为 `text_secondary`，严禁使用 matplotlib 默认蓝橙配色。
2. **AI 配图 / 概念插画**：先运行以下命令拿到严格配色指令，再交给图像生成工具：
   ```bash
   python scripts/palette_engine.py image-brief --theme <theme-id> --subject "<画面主题>" --aspect 16:9
   ```
   - 画面背景色必须与所在 Bento 卡片的 `seamless_bg_hex` 无缝融为一体；
   - 画面中**严禁生成文字或伪造数字**，文字一律交由外层原生 SVG `<text>` 渲染以保证中文清晰与可编辑性。
3. **配图色板合规自检**：每张生成或引入的图片必须通过色板和谐度检查：
   ```bash
   python scripts/palette_engine.py audit-image --theme <theme-id> --image assets/hero.png
   ```
   若和谐度评分 `< 70` 或出现严重偏色（如暗黑主题出现大片纯白底），必须重生成或做背景融合/重新着色，**不得直接贴图**。

### 5.2 生成 PPT 兼容的 1280×720 原生 SVG（投影级 + 答辩导航 + 原生编译规范）

严格遵循 `references/bento-grid-guide.md`、`references/defense-deck-patterns.md` 与 `references/svg-ppt-compat.md`：
- **投影可读与 3 秒扫视**：正文固定 **`18–20px`（PPT 13.5–15pt）**、卡片标题 `20–22px`、页标题 `28–32px`；每条要点采用“加粗关键词 + ≤16 字短句”，避免大段文档腔；交替使用**无框开放页、左痛点右解法页、数据图表+三线表联排页、Bento 信息页**，封面严禁套外框盒子。
- **画布与红线**：`viewBox="0 0 1280 720"`，卡片间距 `>= 20px`；禁止 `<foreignObject>`、CSS 变量 `var(--*)`、`feGaussianBlur`；所有 `<image>` 必须声明 `xmlns:xlink` + `xlink:href="data:image/png;base64,..."`。
- **正式 STIX 数学排版（硬约束）**：凡涉及上下分式、状态矩阵、带帽/带点变量（$\hat{\mathbf{x}}, \dot{\mathbf{e}}$）或逆矩阵，**严禁**使用 `1/(0.08s+1)`、ASCII 堆叠方括号矩阵或 `dx_hat/dt` 代码写法；必须通过 `scripts/render_math.py` 导出 300 DPI STIX 透明公式图嵌入。
- **零元话术与纯净底栏（硬约束）**：幻灯片标题、胶囊与页脚面向观众，**严禁泄露** `可双击改数`、`左右翻转`、`破节奏`、`无框开放`、`提示词`、`实跑结果` 等内部过程术语（对外汇报可加 `--strict-audience` 同时拦截 `SciencePlots`/`Bento Grid`/`原生可编辑`）；核心论证页优先用底部通栏结论金句条收束，禁止页脚堆砌“补充说明”。
- **PPTX 原生编辑语义与组件复用**：优先调用 `scripts/deck_kit.py`（内置两级页眉导航 `nav_header`、四段式 `kpi_card`、行内关键词高亮 `rich_text`、虚线痛点卡 `bento_card(style="pain")`、`upgrade_arrow`、`takeaway_banner`、`three_line_table`、`math_img`、`chart_slot`）。连续正文标 `data-flow="paragraph" data-box-w="<卡片内宽>"`；常规柱状/折线图在 `<image>` 上附 `data-chart-spec="assets/<spec>.json"`；一级章节导航标 `data-role="nav-item"`，二级子页签标 `data-role="nav-sub"`，由 `audit_svg.py` 跨页自动校验。

### 5.3 预览阶段两轮大模型视觉微调闭环 → 最终转换与真机兜底（未通过禁止交付）

**核心原则**：脚本负责守硬红线与产出客观遥测，**美学饱满度与投影字号体感由多模态大模型在预览阶段连调 2 轮收敛**，美观定稿后再一次性转换 PPTX 并做 COM 真机兜底（详规见 `references/visual-critique-rubric.md`）：

```bash
# Step 1. 静态红线 + 客观字号/字数遥测
python scripts/audit_svg.py --slides slides/ --theme <theme-id> --out qa_static.json

# Step 2. 无头浏览器渲染 1920x1080 预览图 + 色板和谐度与像素覆盖率遥测
python scripts/render_and_qa.py --slides slides/ --assets assets/ --theme <theme-id> --out-dir rendered/ --report qa_report.json

# Step 3. 【核心美学闭环 · 预览阶段微调 2 轮】（先调美观，暂不转 PPTX）
#   - Round 1：将 rendered/slide_*.png + qa_static.json / qa_report.json 交给独立视角的 Visual Critic
#     （可派发只读 research 子代理）按 references/visual-critique-rubric.md 逐页挑刺（字号、饱满度、重心、图文平衡）
#     → 主 Agent 定向微调 SVG → 重跑 Step 1 & Step 2 刷新预览图；
#   - Round 2：将更新后的 rendered/slide_*.png 再次交 Visual Critic 二轮精修（抠孤字、对齐、比例、节奏）
#     → 主 Agent 收口微调 → 重跑 Step 1 & Step 2 确认全绿且美观达标。

# Step 4. 【最终一次性转换】预览美观定稿后，编译开箱即改原生 PPTX 与离线 HTML 演播器
python scripts/build_pptx.py --slides slides/ --tokens 05_design_tokens.json --outline 02_outline.json --out deck.pptx
python scripts/build_preview.py --slides slides/ --tokens 05_design_tokens.json --wireframe 04_storyboard_wireframe.html --out preview.html

# Step 5. 【真机兼容兜底】调用本机 PowerPoint/WPS COM 导出最终成品图，并用 read_file 复核跨端零偏移/零截断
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
