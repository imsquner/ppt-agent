# 图片与图表配色强制一致规范（Image-Palette Locking）

PPT 观感廉价的首要元凶是 **“页面一套色、图表一套默认蓝橙、AI 配图又是一套花哨白底/霓虹色”**。本规范把所有非文本视觉资产纳入同一套 Design Token 强约束。

---

## 一、三类视觉资产的选型优先级

| 资产类型 | 适用场景 | 生产工具 | 配色锁定机制 |
| :--- | :--- | :--- | :--- |
| **1. 数据图表（首选）** | 折线图、柱状图、消融对比、雷达、散点、热力图 | `scripts/generate_chart.py`（Matplotlib + SciencePlots 色轮） | 直接读取 `themes.json` 的 `card_bg`、`text_primary`、`text_secondary`、`border`、`chart_cycle`，实现 **100% 精确色值对齐** |
| **1b. 实跑科研/仿真原图** | 多子图仿真处理（归一化/追踪/频谱）、Simulink 框图、真实检测对比 | 300 DPI 原图直嵌于纯白/浅色卡片（双轨实证） | 浅色主题下通过 `audit-image`（`slot_bg="#FFFFFF"`）校验和谐度 `>= 80`，与同页原生可改数图表形成双轨互补 |
| **1c. STIX 数学公式与矩阵** | 传递函数上下分式、长方括号矩阵、带帽/带点方程 | `scripts/render_math.py`（Matplotlib STIX MathText） | 透明背景 + 锁死当前主题 `text_primary` / `accent_primary` 色值，彻底消灭 ASCII 伪公式 |
| **2. 原生矢量图解** | 系统分层架构、数据流管道、状态机、对比矩阵 | 原生 SVG 几何图元 | 直接使用 `05_design_tokens.json` 的 Hex Token |
| **3. AI 概念插画 / 视觉主图** | 封面视觉、硬件/场景概念、抽象隐喻 | `image-generator` + `palette_engine.py image-brief` | 注入锁定 Hex、背景无缝融色指令与禁色清单 + 事后像素级 $\Delta E$ 色板审计 |

---

## 二、SciencePlots 数据图表配图硬规则

通过 `scripts/generate_chart.py` 生成图表时，强制遵循：
1. **背景零色差**：图表 `figure.facecolor` 与 `axes.facecolor` 设为目标卡片的 `card_bg`（或透明背景），彻底消灭“白框贴在灰卡/黑卡上”的割裂感。
2. **坐标轴与文字融色**：关闭 `top` / `right` 边框（Nature 规范），`left` / `bottom` 边框用 `border`，刻度与标签用 `text_secondary`，主标题用 `text_primary`，虚线网格透明度 `<= 0.25`。
3. **色轮锁死**：系列颜色严格按主题绑定的 `chart_cycle`（源自 SciencePlots Paul Tol / Nature 语义色轮）顺序取值，严禁退回 Matplotlib 默认 `tab10` 配色。
4. **双格式输出**：同时保留可编辑 `.svg`（`svg.fonttype='none'`）和 `300 DPI` `.png`（便于安全内嵌进页面 SVG 并被 PowerPoint/WPS 100% 无损显示）。

---

## 三、AI 配图配色锁定合同（Prompt Contract）

调用任何生图工具（如 `image-generator`）前，**必须先运行**：

```bash
python scripts/palette_engine.py image-brief \
  --theme <theme-id> \
  --subject "<具体画面主体与构图>" \
  --slot-bg "<所在卡片背景Hex，默认取主题seamless_bg_hex>" \
  --aspect "16:9 | 4:3 | 1:1 | 3:4"
```

生成的提示词合同强制包含：
1. **背景融色锁定**：画面外缘与背景严格收敛到 `seamless_bg_hex`（暗色主题用深空黑蓝 `#0B1020`/`#131B2E`，浅色主题用 `#FFFFFF`/`#F5F5F7`/`#FBF8F3`），实现与 Bento 卡片的视觉无缝衔接。
2. **主辅色板锁定**：明确写出 2–3 个精确 Hex（`primary_hex`、`secondary_hex`、`tertiary_hex`）及其主次占比（70% 中性背景材质 + 20% 主色结构 + 10% 辅色点缀）。
3. **绝对禁止项**：禁止在图片中生成任何中英文文字、伪造图表数字、水印、杂乱高饱和彩虹色、破坏主题明暗极性的贴片边框。

---

## 四、自动像素级色板和谐度审计（Color Harmony Audit）

每张生成或外部引入的图片，必须运行 `palette_engine.py audit-image`（也会在 `render_and_qa.py` 中自动执行）：
- **算法**：将图片缩放后量化提取前 8 个主导色及其面积权重，在感知色彩空间（CIE Lab 近似）计算每个主导色到“当前主题允许色板（`tokens` + `chart_cycle` + 中间亮度中性灰）”的最小加权距离 $\overline{\Delta E}$ 与极性匹配度（暗色主题检查是否含大面积高亮度白底；浅色主题检查是否含大面积死黑块）。
- **门禁标准**：
  - `score >= 80`：`PASS`（高度和谐）
  - `70 <= score < 80`：`WARN`（需人工查看 rendered PNG 确认观感协调）
  - `score < 70` 或存在明暗极性严重冲突：`FAIL`（必须重新生成或调整配色，禁止直接交付）
