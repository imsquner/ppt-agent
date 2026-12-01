# PPT Agent (`ppt-agent`)

一套把**顶级 PPT 咨询公司五阶段工作流**与 **SciencePlots / Nature 色盲友好配色体系** 深度融合的工程化演示文稿生产仓库与 Antigravity / Codex Skill。

## 核心特性

1. **五阶段专家流水线（告别“一键粗糙套模板”）**
   - `Stage 1` 需求调研（`01_brief.md`）→ `Stage 2` 金字塔便利贴大纲（`02_outline.json`）→ `Stage 3` 逐页资料检索（`03_research_notes.md`）→ `Stage 4` 黑白线框策划稿（`04_storyboard_wireframe.html`）→ `Stage 5` Bento Grid 视觉稿 + 闭环质检交付。
2. **SciencePlots × Nature 融合配色系统**
   - 完整融合本地克隆的 [`SciencePlots`](https://github.com/garrettj403/SciencePlots)（Paul Tol `bright` / `vibrant` / `muted` / `high-contrast` / `light` / `discrete-rainbow`）与 Nature/OriginPlot 语义色板，固化 6 套开箱即用的 Design Token 预设：
     - `tech-dark`（科技暗黑 · Paul Tol Vibrant）
     - `apple-minimal`（苹果极简 · Paul Tol Bright）
     - `mckinsey-consulting`（麦肯锡咨询 · Paul Tol High-Contrast）
     - `academic-nature`（学术汇报 · Nature × SciencePlots）
     - `nmi-pastel`（顶刊柔彩 · NMI × Paul Tol Light）
     - `warm-editorial`（人文暖调 · Paul Tol Muted）
3. **配图与图表强制锁色 + 像素级和谐度审计**
   - `generate_chart.py`：用当前主题的卡片背景色、文字色与 SciencePlots 色轮生成零割裂感的 300 DPI PNG + 可编辑 SVG 图表。
   - `palette_engine.py image-brief`：自动输出带精确背景融色 Hex、主辅色比例与禁色清单的 AI 生图 Prompt 合同。
   - `palette_engine.py audit-image`：基于 CIE Lab $\Delta E$ 与明暗极性/边缘融色检测，对每张配图与成页打出 0–100 的色板和谐度评分，拒绝“暗黑页面贴白底图”或撞色图。
4. **PowerPoint / WPS 开箱即改原生可编辑导出**
   - `audit_svg.py` 静态拦截 `<foreignObject>`、CSS 变量、高斯模糊滤镜、越界溢出文本与跑偏色值。
   - `render_and_qa.py` 调用无头 Chrome/Edge 渲染 `1920×1080` PNG 供逐页视觉验收。
   - `build_pptx.py` 默认（`--mode native`）直接将 `1280×720` SVG 编译为 **PowerPoint / WPS 原生圆角形状 + 原生可编辑文本框（同时锁定 Latin 与东亚 `<a:ea>` 字体）+ 原生圆角图片对象**，打开 `.pptx` 即可直接点击改字、挪卡片、换图，无需“转换为形状”；同时也保留 `--mode svg`（OOXML `svgBlip` + PNG 回退）供按需切换。

## 目录结构

```text
ppt-agent/
├── palettes/
│   ├── themes.json                  # 6套主题 Design Tokens + SciencePlots/Nature 色轮
│   └── scienceplots_sync.py         # 从本地 SciencePlots 仓库同步最新色轮
├── skills/ppt-agent/
│   ├── SKILL.md                     # 核心五阶段 SOP 技能文档
│   ├── references/                  # 配色规范、Bento 坐标食谱、SVG 红线、配图锁色规则
│   └── scripts/                     # palette_engine / generate_chart / audit_svg / render_and_qa / build_pptx / build_preview
├── scripts/
│   └── install_skill.py             # 一键同步 Skill 到 ~/.agents/skills/ppt-agent
└── examples/
    └── closed_loop_demo/            # 完整五阶段闭环验收样例（含图表、AI锁色配图、SVG、PNG、HTML、PPTX）
```

## 快速开始

```bash
# 1. 从本地 SciencePlots 同步色轮（可选）
python palettes/scienceplots_sync.py --scienceplots "D:\桌面\SciencePlots"

# 2. 安装/同步 Skill 到本地 ~/.agents/skills/ppt-agent
python scripts/install_skill.py

# 3. 查看所有预设主题与色轮
python skills/ppt-agent/scripts/palette_engine.py list

# 4. 为任意选题生成 AI 配图锁色合同
python skills/ppt-agent/scripts/palette_engine.py image-brief --theme tech-dark --subject "Modular AI agent orchestration architecture"
```
