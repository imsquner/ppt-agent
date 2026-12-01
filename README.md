# PPT Agent (`ppt-agent`)

> **定位说明 & 上游致谢**：本仓库是一个**方法论归纳与工程化整合项目**，旨在将社区公开分享的优秀 PPT Agent 工作流思路与开源科学配色体系融为一体，形成可复用的 Agent Skill 与本地自动化工具链。  
> 我们**并未原创**其中的五阶段策划思路或科学配色理论，而是站在上游创作者与开源项目的肩膀上做系统归纳与工程补齐。完整来源与许可边界请务必阅读 **[UPSTREAM.md](UPSTREAM.md)** 与 **[THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)**。

---

## 上游致谢一览（Upstream Credits）

| 模块 | 上游来源 | 作者 / 社区 | 协议 / 性质 |
| :--- | :--- | :--- | :--- |
| **五阶段 PPT 工作流 & Bento Grid 思路** | [《应该是目前最强的PPT Agent，附上完整思路分享》](https://linux.do/t/topic/1782304)（2026-03-19） | 三顿（[Sandun](https://linux.do/u/sandun)） @ Linux.do | 社区公开方法论启发（未搬运任何商业代码） |
| **科学数据可视化色轮** | [garrettj403/SciencePlots](https://github.com/garrettj403/SciencePlots) | John D. Garrett（收录 [Paul Tol](https://sronpersonalpages.nl/~pault/) 色盲友好色轮） | MIT License |
| **学术语义配色参考** | `originplot` / Nature 语义配色纪律 | Xiaoou 等 | MIT License |

---

## 实测闭环效果展示（零人工修图 · 流水线直出）

以下 6 页展示图全部来自本仓库闭环测试**零人工手工微调、全自动直出**的原生可编辑 PPTX（经本机 Office/WPS COM 直接导出的真实渲染图，非 PS 效果图）：

- **直接下载/打开原生可编辑 PPTX**：[`examples/closed_loop_demo/demo_deck.pptx`](examples/closed_loop_demo/demo_deck.pptx)（含 63 个原生圆角形状、15 个框字合一胶囊、108 个原生可编辑文本框、1 个 WPS 双击可改数据的 SciencePlots 原生图表、1 张无框融色主图）
- **交互式离线演播器**：[`examples/closed_loop_demo/preview.html`](examples/closed_loop_demo/preview.html) ｜ **黑白线框策划稿**：[`examples/closed_loop_demo/04_storyboard_wireframe.html`](examples/closed_loop_demo/04_storyboard_wireframe.html) ｜ **真机色板审计报告**：[`examples/closed_loop_demo/qa_pptx.json`](examples/closed_loop_demo/qa_pptx.json)（6/6 页 PASS，和谐度 99.3–100/100）

| 01 · 无框开放封面（融色悬浮主视觉 + 框字合一胶囊） | 02 · 开放双栏对比（3 秒关键词扫视） |
| :---: | :---: |
| ![Slide 01](examples/closed_loop_demo/rendered_pptx/slide_01.png) | ![Slide 02](examples/closed_loop_demo/rendered_pptx/slide_02.png) |
| **03 · 五阶段开放流程图 + 三大号数字锚点** | **04 · SciencePlots 原生可改数据图表 + 色板实景** |
| ![Slide 03](examples/closed_loop_demo/rendered_pptx/slide_03.png) | ![Slide 04](examples/closed_loop_demo/rendered_pptx/slide_04.png) |
| **05 · 经典 1+3 Bento Grid 架构与编译特性** | **06 · 开放高冲击力封底与行动指引** |
| ![Slide 05](examples/closed_loop_demo/rendered_pptx/slide_05.png) | ![Slide 06](examples/closed_loop_demo/rendered_pptx/slide_06.png) |

---

## 我们做了哪些归纳与工程补齐？

在整合上述上游思路的基础上，本仓库补齐了 4 块从“能跑通提示词”到“WPS / PowerPoint 真能顺手改稿”的工程闭环：

1. **五阶段专家流水线固化为 Agent Skill（`skills/ppt-agent/`）**
   - `Stage 1 需求调研 (01_brief.md)` → `Stage 2 金字塔便利贴大纲 (02_outline.json)` → `Stage 3 逐页资料检索 (03_research_notes.md)` → `Stage 4 黑白线框策划稿 (04_storyboard_wireframe.html)` → `Stage 5 锁色视觉设计 + 质检交付`。
   - 升级为 **v1.1 投影演讲规范**：正文默认 `18–20px`（PPT `13.5–15pt`），强调“开放留白页与 Bento 卡片页节奏交替”及“3 秒关键词扫视”，避免全套变成 10pt 小字的监控面板。

2. **SciencePlots × Nature 融合配色系统与“图片必过配色审计”**
   - 固化 6 套 Design Token 主题（`tech-dark` / `apple-minimal` / `mckinsey-consulting` / `academic-nature` / `nmi-pastel` / `warm-editorial`）并绑定 13 套 SciencePlots 科学色轮。
   - `palette_engine.py image-brief`：为 AI 生图输出带精确背景融色 Hex、主辅色比例与禁色清单的锁色合同。
   - `palette_engine.py audit-image`：基于 CIE Lab $\Delta E$、明暗极性与边缘融色检测，对所有图表、配图和成页自动打分（0–100），拒绝“暗黑页贴白底图”或撞色贴图。

3. **SVG → WPS / PowerPoint 开箱即改原生编译器（`build_pptx.py`）**
   - 默认 `--mode native` 直接将 `1280×720` 矢量页编译为原生 PowerPoint / WPS 对象：
     - **框字合一胶囊**：圆角徽章与文字合并为单个原生形状，拖动不散架；
     - **段落自动回流**：合并 SVG 折行 `<tspan>` 为单段连续文本 + `word_wrap`，增删字不留硬回车孤字；
     - **东亚字体锁定**：同时写入 `<a:latin>` 与 `<a:ea typeface="Microsoft YaHei"/>`，防止 WPS 回退成宋体；
     - **原生可改数据图表**：带 `data-chart-spec` 的常规图表直接编译为套用 SciencePlots 锁色的原生 PPTX Chart，在 WPS 里双击即可改数；
     - 同步保留 `--mode svg`（OOXML `svgBlip` + 独立原生图片提取）供复杂路径按需切换。

4. **三重质检闭环（消除“Chrome 好看、WPS 打开歪”盲区）**
   - `audit_svg.py`：静态拦截 `<foreignObject>`、CSS 变量、高斯模糊滤镜、缺失 `xlink:href`、文字越界与 off-palette 色值；
   - `render_and_qa.py`：无头 Chrome/Edge 导出 1080p SVG 预览图 + 全资产色板和谐度审计；
   - `verify_pptx_visual.py`：在 Windows 上通过本机 PowerPoint / WPS COM（或 LibreOffice）导出**最终 `.pptx` 的真实渲染截图**做二次核验。

---

## 仓库目录结构

```text
ppt-agent/
├── LICENSE                          # MIT License（仅适用于本仓库自研脚本与规范）
├── UPSTREAM.md                      # 详细上游来源、致谢与整合边界声明
├── THIRD_PARTY_LICENSES.md          # SciencePlots / Paul Tol / originplot 等第三方许可全文
├── requirements.txt                 # Python 依赖清单
├── palettes/
│   ├── themes.json                  # 6套投影级主题 Design Tokens + 13套 SciencePlots/Nature 色轮
│   └── scienceplots_sync.py         # 从本地 SciencePlots 仓库一键同步最新色轮
├── skills/ppt-agent/
│   ├── SKILL.md                     # 五阶段 SOP 核心技能文档（v1.1）
│   ├── references/                  # 配色体系、节奏与Bento坐标食谱、SVG兼容红线、配图锁色规范
│   └── scripts/                     # palette_engine / generate_chart / audit_svg / render_and_qa / build_pptx / verify_pptx_visual / build_preview
├── scripts/
│   └── install_skill.py             # 一键同步 Skill 到 ~/.agents/skills/ppt-agent
└── examples/
    └── closed_loop_demo/            # 完整 6 页闭环验收样例（含过程工件、原生 PPTX、离线 HTML 与 COM 实测截图）
```

---

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 安装/同步 Skill 到本地 ~/.agents/skills/ppt-agent
python scripts/install_skill.py

# 3. （可选）从你本地克隆的 SciencePlots 仓库刷新色轮
python palettes/scienceplots_sync.py --scienceplots /path/to/SciencePlots

# 4. 查看可用主题与色轮
python skills/ppt-agent/scripts/palette_engine.py list

# 5. 生成 AI 配图锁色合同 / 审计任意配图和谐度
python skills/ppt-agent/scripts/palette_engine.py image-brief --theme tech-dark --subject "Modular system architecture"
python skills/ppt-agent/scripts/palette_engine.py audit-image --theme tech-dark --image path/to/image.png
```

安装完成后，在 Antigravity / Codex 对话中直接说“帮我做一份关于 XXX 的 PPT”，即可自动调用 `ppt-agent` 按五阶段流水线完成交付。

---

## 开源协议

本仓库原创编写的脚本、规范与整合代码采用 **[MIT License](LICENSE)** 开源。上游方法论与第三方科学配色方案的版权归各自原作者所有，详见 [UPSTREAM.md](UPSTREAM.md) 与 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)。
