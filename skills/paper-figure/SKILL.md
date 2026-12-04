---
name: paper-figure
description: >-
  Design, modularize, refine, and export 100% natively editable publication-grade
  paper main figures (Figure 1 architectures, isometric multi-layer topologies,
  end-to-end swimlanes, 2.5D stacked tensor + FC node pipelines) for Antigravity
  (AGY). Builds independent sub-figures first, composes them into a master SVG,
  automatically invokes AGY Swarm to pair the Neon orchestrator with a dedicated
  Claude Opus visual critic for up to 5 rounds of preview critique, and compiles
  once into native PowerPoint/WPS shapes and connectors verified via Office COM.
---

# Paper Figure — 论文级原生可编辑主演示图引擎（AGY 多步应用）

针对**顶会/顶刊论文 Figure 1 架构图、答辩机理框图、控制系统闭环图**，彻底告别“AI 生成糊字死图”与“不可点击编辑的一整张截图”。通过 `FigureKit` 原语引擎与模块化子图流水线，输出在 **PowerPoint / WPS 中每个框、箭头、张量切片、节点和公式都可单独点选修改** 的出版级矢量主图与 `.pptx`。

---

## 核心工程架构（子图独立出图 → 总图组装 → 最多 5 轮预览闭环 → 一次转换）

```text
Step 1 · 论文结构拆解（Neon Architect）
         选定原型（等轴分层 / 泳道全景 / 3D立体块 / 叠层张量+全连接）→ 输出蓝图 JSON
Step 2 · 独立子图生成与单图渲染（Sub-Figures First）
         每个子模块独立输出 sub_<name>.svg + sub_<name>.png，确保局部无文字碰撞/拥挤
Step 3 · 总图组装与静态/色板遥测
         使用 <g transform="translate(x, y)"> 拼合为 1280×720 主图 → audit_svg + render_and_qa
Step 4 · 预览阶段最多 5 轮 Visual Critique 反馈闭环（推荐 Neon 编排 + Opus 审图）
         Round 1 骨架边界 → Round 2 箭头路由与防碰撞 → Round 3 字号与维度标清
         Round 4 立体层次与色板权重 → Round 5 终局精修（全维 >= 4.8/5 可提前收口）
Step 5 · 最终一次性双向交付 + COM 真机验收
         导出高清矢量 SVG/PNG + 原生可编辑 PPTX（含 <a:tailEnd> 原生箭头与虚线泳道）→ verify_pptx_visual
```

---

## AGY Swarm 自动跨模型编排（默认启用：Neon Orchestrator + Opus Visual Critic）

在 Antigravity 中运行本技能制作论文主图时，只要当前环境提供 `swarm` 工具且用户未明确要求“单模型模式”，**每次都必须自动启动 `swarm`**（无需等待用户手动输入 `/swarm`），由 **Neon** 统筹几何构建与编译，**Claude Opus** 担任专职 5 轮视觉审图官：

1. **动态选取 Opus 模型**：调用 `swarm(action="models", all=true)`，从可用列表选取最强的 **Claude Opus** 模型（禁止写死版本快照 ID；若 Opus 不可用或配额不足，选取最强多模态审图模型，后续需要换模时使用 `swarm(action="model", ...)`）。
2. **设置 Swarm 标题**：调用 `swarm(action="title", title="Paper Figure · Neon + Opus 5轮视觉闭环")`。
3. **派发 Opus 评审 Worker**：调用 `swarm(action="add", name="opus-critic", model="<selected-opus-model>", workspace="inherit", brief="...")`。`brief` 需写明任务范围与完成标准：
   - 同时读取独立子图 `rendered/sub_*.png`、拼装总图 `rendered/slide_01.png`、以及遥测文件 `qa_static.json` / `qa_report.json`；
   - 对照 `references/paper-figure-guide.md` 四维量表打分（1–5 分），输出精确到**子图名 + 像素坐标/字号/箭头调整值**的微调清单与 `ready_for_pptx: true/false`。
4. **最多 5 轮预览闭环（同一 Worker 持续复审）**：
   - 按 **Round 1 骨架边界 → Round 2 箭头路由与防碰撞 → Round 3 字号与维度标清 → Round 4 立体层次与色板权重 → Round 5 终局精修** 推进；
   - 每轮修改脚本并重新生成 `sub_*.png` 与 `slide_01.png`（同时跑通 `audit_svg.py` / `render_and_qa.py`）后，在协作面板 `@opus-critic` 唤醒处于 `waiting` 状态的同一个评审 worker 复审（**严禁**在轮次间 `kill` 后重新 `add`）；
   - 一旦 4 项评分全部 `>= 4.8/5` 且 `ready_for_pptx: true`（无阻断瑕疵）即可提前收敛。
5. **一次编译 + COM 验收后清理**：完成 `build_pptx.py` 与 `verify_pptx_visual.py`（并用 `read_file` 核对 `rendered_pptx/slide_01.png` 与 SVG 预览一致）后，调用 `swarm(action="kill", name="opus-critic")` 结束评审 worker。
6. **兼容与回退路径**：
   - 无 `swarm` 工具（如非 AGY 客户端）或用户显式要求单模型运行时，改派只读 `research` 子代理完成同等 5 轮预览闭环；
   - 若通过 `run_workflow` 自动化运行（[workflows/paper_figure_workflow.py](workflows/paper_figure_workflow.py)），可将主对话切到强视觉模型配合 `critic_model="inherit"`，或结合外层 Swarm 协同执行。

### 嵌入整套答辩 PPT 模式（Embedded Deck Mode）

当由 `ppt-agent` 主流程（如论文答辩、开题结题、工程架构汇报）在 Stage 5.1/5.2 自动调度本技能时：
- 各子图先按相同流程独立生成并渲染 `rendered/sub_*.png` 确认无碰撞；
- 总图以 `<g transform="translate(x, y)">` 直接嵌入目标幻灯片正文区（严格避开顶部两级页眉 `deck_kit.nav_header` 与底部结论条 `deck_kit.takeaway_banner`），保持与整套 PPT 相同的 `05_design_tokens.json` 色板；
- **复用同一个常驻 Swarm 评审官 `opus-critic`**：先完成本页的 Tier A 精修（最多 5 轮至 `>= 4.8/5`），随后不 `kill` 重建，直接由同一 `opus-critic` 进入整套幻灯片的 Tier B（2 轮全局审图）并统一在全页 COM 验收后退场。

### Step 1 本地 GPT 优先术语与 SOTA 校核（可选协同）

在 **Step 1（论文结构拆解）** 阶段，若本机已配置 `codex` MCP 或 `codex` CLI（`codex-collab`），优先以 `sandbox: "read-only"` 调用 **`gpt-6.2-astra`** 与 **`gpt-6.2-sol`** 辅助核查领域术语、SOTA 基线定位及公式/物理量纲一致性（即使有参考论文 PDF 也保留交叉核验），最终架构蓝图仍由主模型统一汇总拍板，视觉审美闭环仍交由 Swarm `Claude Opus` 把关。

---

## 4 类内置论文主图原型（见 `references/paper-figure-guide.md`）

1. **等轴多层耦合拓扑图**：`iso_layer` + `iso_block` + 跨层垂直虚线与图例条（适用 CPS / 多网络 / 分层架构）；
2. **端到端全景虚线泳道图**：`swimlane_box` + `module_box` + `block_arrow` + `ortho_arrow`（适用多源输入 → 多分支融合 → 多端输出）；
3. **3D 等轴神经网络立体块流**：`iso_block` + 串联箭头 + 维度标注（适用卷积/特征降维/立体模块流）；
4. **2.5D 叠层张量 + 全连接节点流**：`tensor_stack` + `fc_column` + `dense_links` + `prob_bars`（适用深度学习/注意力/健康评估流水线）。

> 可用任意 2 种原型组合（例如：**左多维工况输入 → 中间双虚线泳道【物理机理 + 2.5D 多尺度张量与注意力】→ 右融合输出与置信度条**）。

---

## 必备脚本与参考文档

- **原语与子图组装库**：`../ppt-agent/scripts/figure_kit.py`
- **原生 PPTX 编译器（支持 `<g translate>`、`<a:tailEnd>` 箭头与 `<polyline>`）**：`../ppt-agent/scripts/build_pptx.py`
- **静态红线门禁与遥测**：`../ppt-agent/scripts/audit_svg.py`
- **无头渲染与色板审计**：`../ppt-agent/scripts/render_and_qa.py`
- **COM 真机验收**：`../ppt-agent/scripts/verify_pptx_visual.py`
- **版式原型、5 轮评审量表与子图规范**：[references/paper-figure-guide.md](references/paper-figure-guide.md)
- **AGY 动态工作流脚本**：[workflows/paper_figure_workflow.py](workflows/paper_figure_workflow.py)
