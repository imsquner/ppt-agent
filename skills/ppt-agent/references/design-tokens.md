# Design Tokens & SciencePlots 融合配色体系

本色板系统融合了两类权威来源：
1. **SciencePlots (`garrettj403/SciencePlots`)**：Paul Tol 色盲友好色轮（`bright` / `vibrant` / `muted` / `high-contrast` / `light` / `discrete-rainbow`）及期刊排版约束；
2. **Nature / OriginPlot 语义配色纪律**：主方法、对比基线、正向增益、中性参考语义角色跨页一致。

所有机读色值统一保存在 `themes.json`，通过 `scripts/palette_engine.py` 导出并作为全套 PPT 的唯一真相源。

---

## 7 套预设主题速查表

| Theme ID | 中文风格 | 模式 | 融合 SciencePlots 色轮 | 适用场景 | 核心色（Canvas / Card / Accent1 / Accent2） |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `tech-dark` | 科技暗黑 · 极客发布会 | Dark | `vibrant` (Paul Tol) | AI 架构、产品发布、硬核技术 | `#0B1020` / `#131B2E` / `#33BBEE` / `#EE7733` |
| `contest-blue` | 竞赛深蓝 · 挑战杯 / 互联网+ | Dark | `vibrant` (Paul Tol) | 挑战杯/国创路演、工程竞赛、高对比大屏 | `#071A40` / `#0D2759` / `#22D3EE` / `#FFC83D` |
| `apple-minimal` | 苹果极简 · 现代产品 | Light | `bright` (Paul Tol) | 产品介绍、年度复盘、极简路演 | `#F5F5F7` / `#FFFFFF` / `#0077BB` / `#4477AA` |
| `mckinsey-consulting` | 麦肯锡咨询 · 战略决策 | Light | `high-contrast` (Paul Tol) | 商业计划、行业研究、管理层汇报 | `#FFFFFF` / `#F5F7FA` / `#004488` / `#DDAA33` |
| `academic-nature` | 学术汇报 · Nature×SciencePlots | Light | `nature-semantic` | 论文答辩、组会、科研结题、竞赛 | `#FAFBFC` / `#FFFFFF` / `#0F4D92` / `#42949E` |
| `nmi-pastel` | 顶刊柔彩 · NMI×Paul Tol | Light | `nmi-pastel` + `light` | AI/ML 论文、多模型消融对比 | `#FAF9FC` / `#FFFFFF` / `#484878` / `#7884B4` |
| `warm-editorial` | 人文暖调 · 品牌叙事 | Light | `muted` + `retro` | 品牌故事、教育导论、人文设计 | `#FBF8F3` / `#FFFFFF` / `#C85A32` / `#2A6F6B` |

---

## 配色使用黄金法则（60-30-10 + 语义锁）

1. **60% 背景与呼吸空间**：`canvas_bg` + `card_bg` 承担绝大部分面积，确保页面清透不喧宾夺主。
2. **30% 结构与文字层级**：`card_alt_bg`、`border`、`text_primary`、`text_secondary`、`text_muted` 构成清晰信息层级。
3. **10% 焦点与数据强调**：`accent_primary` 仅用于最核心结论、主指标、主方法；`accent_secondary` 用于对比维度或行动点；红绿仅用于正向增益 / 负向告警或严格基线对比。
4. **跨页语义锁定**：若第 3 页用 `accent_primary` 表示“本方案”、用 `text_muted` 或 `accent_secondary` 表示“传统基线”，整套 PPT 后续所有图表和卡片都必须保持相同映射。
5. **单页色相节制**：每页非图表区域的强调色不超过 **2 种**（主强调 + 辅助强调）；数据图表使用主题绑定的 `chart_cycle` 按序取色，保证色盲友好与家族统一。

---

## 从本地 SciencePlots 仓库同步最新色板

当本地 `SciencePlots` 仓库更新时，可一键刷新 `themes.json` 中的 SciencePlots 色轮：

```bash
python palettes/scienceplots_sync.py --scienceplots /path/to/SciencePlots
```
