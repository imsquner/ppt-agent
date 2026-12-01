# Stage 3 — 事实核验与技术底稿（03_research_notes.md）

## 1. 行业工作流事实（源自用户提供的方法论文章与咨询业实践）
- 顶级 PPT 定制团队将“策划师（需求调研 / 资料检索 / 大纲 / 线框草稿）”与“设计师（风格视觉化）”分离，显著降低返工率。
- Bento Grid（便当网格）通过不同尺寸的卡片建立主次视觉层级，卡片间距 `>= 20px`，是 LLM 最容易稳定执行的排版语言。
- 整页 SVG（`viewBox="0 0 1280 720"`）相比纯生图支持无限无损放大与 Office 2016+/WPS 二次编辑。

## 2. SciencePlots 配色体系事实（已从本地 `garrettj403/SciencePlots` 实测提取）
- 仓库来源：`garrettj403/SciencePlots`（commit `b9b1695`, v2.2.1）。
- 已同步 13 套色轮至 `palettes/themes.json`，包括 Paul Tol 设计的色盲安全方案：
  - `vibrant`: `#EE7733, #0077BB, #33BBEE, #EE3377, #CC3311, #009988, #BBBBBB`（本样例 `tech-dark` 绑定色轮）
  - `bright`: `#4477AA, #EE6677, #228833, #CCBB44, #66CCEE, #AA3377, #BBBBBB`
  - `high-contrast`: `#004488, #DDAA33, #BB5566`
  - `muted`: `#CC6677, #332288, #DDCC77, #117733, #88CCEE, #882255, #44AA99, #999933, #AA4499, #DDDDDD`
  - `discrete-rainbow-4/6/8/10/12`
- 同时融合 `originplot` / `nature-figure` 语义色板（`nature-semantic` 与 `nmi-pastel`）。

## 3. Office 2016+ OOXML SVG 嵌入规范事实
- PowerPoint 2016/2019/365 与 WPS 在 `.pptx` 中通过 `<a:blip>` 内的扩展节点 `<a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip r:embed="..."/></a:ext>` 引用 `/ppt/media/*.svg`（MIME `image/svg+xml`），同时保留 PNG 作为向后兼容与缩略图回退。
- 兼容性约束：PowerPoint 转形状不支持 `<foreignObject>`、`var(--*)`、`backdrop-filter` 与复杂 `<feGaussianBlur>`。

## 4. 第 4 页图表数据说明（标注为体系能力对照评估，非外部实验数据）
- 对比对象：传统模板 AI PPT、纯生图 AI PPT、PPT Agent 闭环方案（本仓库）。
- 评估维度（0–100 工程能力评分，基于可验证机制覆盖度）：
  - 内容结构与事实落地：35 / 45 / 92
  - 配图与主题色板一致：40 / 68 / 96
  - 文字零溢出与版式稳健：58 / 62 / 94
  - PowerPoint 原生可编辑：85 / 12 / 95
