# 论文级原生可编辑主演示图规范与 5 轮评审量表

## 一、4 类标杆论文主图原型映射

| 原型 | 典型结构 | `FigureKit` 核心原语组合 |
| :--- | :--- | :--- |
| **1. 等轴多层耦合拓扑** | 3 层斜切平行四边形平面 + 层内节点连线 + 跨层垂直映射虚线 + 底部图例 | `iso_layer`, `circle`, `arrow_line(..., dashed=True)`, `legend_bar` |
| **2. 端到端全景泳道图** | 左多源特征列 → 中间 2–3 条横向虚线泳道（内部模块+箭头）→ 右多端输出列 | `swimlane_box`, `module_box`, `block_arrow`, `ortho_arrow` |
| **3. 3D 立体神经网络块流** | 透视立方体层序列（尺寸逐层缩小）+ 穿心箭头 + 底层名/维度标注 | `iso_block`, `arrow_line`, `text` |
| **4. 2.5D 叠层张量 + 全连接** | 输入切片 → 多组平移叠层特征图 + 展开神经元列 + 密集连线 + 概率条 | `tensor_stack`, `fc_column`, `dense_links`, `prob_bars` |

---

## 二、子图模块化与坐标安全规范

1. **必须先出独立子图，再拼总图**：
   - 每个功能区先通过 `kit.save_subfigure(name, w, h, body, sub_dir, render_dir)` 输出 `sub_<name>.svg` 与 `sub_<name>.png`；
   - 子图内部坐标系从 `(0, 0)` 开始，留出 `>= 14px` 四周内边距，确保单独放大审阅时任何标注都不裁边。
2. **总图使用 `<g transform="translate(x, y)">` 组装**：
   - `kit.compose_master(sub_placements, extra_body, title_bar)` 将子图原封不动包进 `<g>` 偏移节点；
   - 主图中的连接箭头（`block_arrow` / `ortho_arrow` / `arrow_line`）与底部 `legend_bar` 写在 `extra_body` 层，与子图边界保持 `>= 8px` 呼吸间隙。
3. **色板严格锁定**：
   - 仅使用主题 Token 与 `kit.tint(color_key, 0.15|0.35|0.65)`，保证 `audit_svg.py` 零 `[off-palette]` 告警，且实心块与底色对比度清晰。
4. **数学公式一律走 `render_math.py`**：
   - 框图中的机理方程（如极化过电势方程、损失函数）严禁用 ASCII 斜杠凑合，必须用 `render_math.py` 输出 300 DPI STIX 透明图后嵌入。

---

## 三、预览阶段 5 轮 Visual Critique 闭环（AGY Swarm 默认启用：Neon 编排 + Opus 审图）

在调用 `build_pptx.py` 转 `.pptx` **之前**，在 AGY 环境中默认自动拉起 `swarm`（先 `swarm(action="models", all=true)` 动态选取最强 Claude Opus，设置 `swarm(action="title", ...)`，再 `swarm(action="add", name="opus-critic", model="<opus>", workspace="inherit", brief="...")`），在预览 PNG 上最多执行 **5 轮** 定向评审微调：
- 每轮改完脚本并重跑 `audit_svg.py` / `render_and_qa.py` 后，在协作面板 `@opus-critic` 唤醒同一个 `waiting` 评审 worker 复审（绝不在轮次间 `kill` 重建）；
- 若 4 项评分全部 `>= 4.8/5` 且 `ready_for_pptx: true`（无阻断瑕疵），可提前收敛；
- 完成最终 `.pptx` 编译及 `verify_pptx_visual.py` COM 真机核验后，调用 `swarm(action="kill", name="opus-critic")` 清理 worker。

| 轮次 | 本轮主审焦点 | 必查细节与微调动作 |
| :--- | :--- | :--- |
| **Round 1** | **宏观骨架与子图边界** | 检查 4 张子图独立 PNG 与总图拼合后的空间比例；确认无子图越界、无上下左右重量严重失衡。 |
| **Round 2** | **箭头路由与防碰撞** | 逐根检查箭头起止点是否精准贴合模块边缘；绝不允许连接线穿过文字、公式或压住虚线框标题。 |
| **Round 3** | **字号梯度与维度标清** | 检查模块标题（`>= 15px`）、副标/维度（`>= 13px`）、箭头标签（`>= 13px`）是否清晰易读，消除行尾孤字或换行挤出框外。 |
| **Round 4** | **立体层次与色板权重** | 核查 2.5D 张量切片错位节奏、虚线泳道与实心模块层次感、主辅色比例是否克制清晰、图例是否完整对应图中元素。 |
| **Round 5** | **终局精修与交付对齐** | 复核最后 1–2px 像素对齐、整体居中感与图注完整性；签发 `ready_for_pptx: true` 后一次性编译 `.pptx` 并做 COM 真机复核。 |
