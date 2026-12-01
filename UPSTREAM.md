# 上游来源与致谢说明（Upstream Credits & Synthesis Statement）

## 一、仓库定位声明

本仓库（`ppt-agent`）是一个**面向个人与社区学习复用的方法论归纳与工程化整合项目**。

我们明确声明：
- **我们并非“五阶段 PPT Agent 工作流”、“便利贴大纲法”、“Bento Grid 卡片式 PPT 设计”或“色盲友好科学色轮”的原创提出者**；
- 我们只是站在以下优秀创作者与开源项目的肩膀上，将大家公开发布的方法论、提示词思路与开源配色体系**归纳整合到同一个工作流中**，并补充了本地工程脚本（Design Token 锁色、CIE Lab 像素级配图和谐度审计、SVG→WPS/PowerPoint 原生可编辑对象编译器、真机 COM 导图验收等），使其能够在 Antigravity / Codex 等 Agent 环境中开箱复用；
- 本仓库不包含任何闭源商业项目源码或受版权保护的私有模板；如任何上游作者对引用方式有调整建议，欢迎提 Issue，我们会第一时间配合修改或下架相关表述。

---

## 二、核心上游来源清单

### 1. 五阶段 PPT Agent 工作流与 Bento Grid 思路（方法论上游）
- **原作者**：**三顿（Sandun）** — <https://linux.do/u/sandun>
- **原始分享帖**：[《应该是目前最强的PPT Agent，附上完整思路分享》](https://linux.do/t/topic/1782304)（发布于 Linux.do 社区，2026-03-19）
- **借鉴的核心思路**：
  1. 摒弃“输入主题一键套模板”，前置**顾问式需求调研**与**背景资料检索**；
  2. 引入**金字塔原理 + 便利贴大纲法**，让每一页结构在生成视觉前可清晰增删调序；
  3. 引入专业 PPT 咨询团队的**策划稿（线框初稿）与视觉设计稿分离**范式；
  4. 采用 **Bento Grid（便当网格）1280×720 卡片式布局** 作为 AI 最易理解与掌控的演示版式语言；
  5. 以原生 SVG 作为中间矢量表达以兼顾清晰度与可编辑性。
- **使用边界说明**：本仓库仅基于原作者在帖子中公开分享的设计思路与方法论重新编写了工程化 Skill 规范与 Python 工具链，未逆向或搬运任何商业产品代码。

### 2. 科学出版配色体系（色板上游）
- **上游仓库**：[garrettj403/SciencePlots](https://github.com/garrettj403/SciencePlots)（参考版本 `v2.2.1`，commit `b9b1695`）
- **原作者**：John D. Garrett（`Copyright (c) 2018 John Garrett`）
- **开源协议**：**MIT License**（完整协议见 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)）
- **整合内容**：通过 `palettes/scienceplots_sync.py` 解析并融合了 `bright`、`vibrant`、`muted`、`high-contrast`、`light`、`retro`、`std-colors`、`high-vis` 及 `discrete-rainbow-4/6/8/10/12` 等 13 套科学色轮，映射为本仓库 6 套 PPT Design Token 主题的数据可视化色轮。

### 3. 色盲友好科学色轮理论（上游色彩研究）
- **原作者**：Paul Tol（SRON Netherlands Institute for Space Research）
- **原始站点**：<https://sronpersonalpages.nl/~pault/>
- **说明**：`SciencePlots` 中所收录的 `bright`、`vibrant`、`muted`、`high-contrast`、`light`、`discrete-rainbow` 色盲安全配色方案均源自 Paul Tol 的色彩科学研究成果。

### 4. 学术语义配色纪律参考（上游参考）
- **参考项目**：`originplot`（`Copyright (c) 2026 Xiaoou`，**MIT License**）与 Nature / NMI 学术图表语义配色规范（主方法、基线、正向增益、中性参考跨页语义锁定思想）。
- **完整协议**：见 [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)。

---

## 三、本仓库新增的工程整合部分

在归纳上述上游思路的基础上，本仓库自行编写并按 MIT 协议开源了以下工程胶水与质量闭环模块：
1. **统一配色引擎与配图锁色审计**（`palette_engine.py`）：将 SciencePlots 科学色轮与 6 套演示主题绑定，生成 AI 生图锁色 Prompt 合同，并用 CIE Lab $\Delta E$ + 明暗极性 + 边缘融色算法对所有图表与配图做自动门禁审计；
2. **投影级排版规范与静态红线审计**（`audit_svg.py`）：落地投影安全字号（正文 $\ge 14\text{pt}$）、无框开放页与 Bento 页节奏交替规范，并静态拦截 WPS/PowerPoint 不兼容的 SVG 写法（如 `<foreignObject>`、`var(--*)`、高斯模糊、缺 `xlink:href`）；
3. **SVG → WPS / PowerPoint 原生对象编译器**（`build_pptx.py`）：将 `1280×720` 矢量页直接编译为开箱即改的原生 PPTX 对象（框字合一胶囊、自动回流无硬回车段落、东亚 `Microsoft YaHei` 锁字、双击可改数据的原生 SciencePlots Chart）；
4. **真机 COM 导图闭环验收**（`verify_pptx_visual.py`）与**离线交互演播器**（`build_preview.py`）。
