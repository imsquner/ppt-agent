# PowerPoint / WPS 兼容 SVG 红线与防溢出计算规范

直接把普通网页 SVG 拖进 PowerPoint/WPS（或点击“转换为形状”）会遇到大量兼容坑。所有页面 SVG 必须严格遵守以下白名单与字宽数学规则，并由 `scripts/audit_svg.py` 强制门禁。

---

## 一、绝对禁止（PPT 导入必翻车）

1. **禁止 `<foreignObject>`**：PowerPoint 转形状时直接丢弃其中全部 HTML 文本。
2. **禁止 CSS 变量 `var(--*)` 与复杂 `<style>` 选择器**：颜色、字号、字体、描边全部写成显式内联 XML 属性（`fill="..."`、`stroke="..."`、`font-size="..."`）。
3. **禁止 CSS `backdrop-filter`、复杂 `<filter>`（如高斯模糊阴影 `feGaussianBlur`）**：WPS/Office 转形状时常渲染为黑框或栅格马赛克。需要卡片层次感时，请用 **1px 精细描边 (`stroke`) + 层级背景色差 (`canvas_bg` vs `card_bg` vs `card_alt_bg`) + 极淡底部投影矩形（无滤镜纯色 `opacity="0.12"`）** 替代。
4. **禁止外部 http/https 图片链接与相对本地路径**：嵌入 PNG 图表或 AI 配图时必须转为 `data:image/png;base64,...` 内联，确保单页 `.svg` 脱离目录拖拽进 PPT 依然完好显示。
5. **禁止使用非标准/仅网页字体**：Windows 端默认统一使用：
   `font-family="'Microsoft YaHei', 'Noto Sans SC', 'Segoe UI', Arial, sans-serif"`
   等宽代码/数字标签使用：
   `font-family="'Consolas', 'Source Code Pro', monospace"`
   这能保证无头 Chrome 渲染截图与 PowerPoint/WPS 打开时的字宽几乎 1:1 一致。

---

## 二、允许使用的安全图元白名单

- 容器与裁剪：`<svg>`, `<g>`, `<defs>`, `<clipPath>`, `<linearGradient>`, `<radialGradient>`（简单 2–3 stop）
- 几何形状：`<rect>`（带 `rx`/`ry` 圆角）, `<circle>`, `<ellipse>`, `<line>`, `<polyline>`, `<polygon>`, `<path>`
- 文本：`<text>` 与 `<tspan>`（严禁依赖自动换行，必须手动折行）
- 媒体：`<image xlink:href="data:image/png;base64,..." href="data:image/png;base64,..." preserveAspectRatio="xMidYMid slice|meet" />`（根 `<svg>` 必须声明 `xmlns:xlink="http://www.w3.org/1999/xlink"`）

> **WPS 365 / Office SVG 1.1 实测避坑**：WPS 与部分 Office 版本的 SVG 解析器不支持 SVG 2.0 裸 `href` 或在 `svgBlip` 内解析嵌入位图，容易导致图片框显示空白。为此：`audit_svg.py` 强制要求 `<image>` 同时写 `xlink:href`；且 `build_pptx.py` 打包 `.pptx` 时会自动把所有 `<image data:image/...>` 抽离为**独立原生 PowerPoint 图片对象**精确叠加在对应坐标上，既 100% 消除 WPS 空白框，又让图表/主图可在 PPT 中单独选中拖拽。

---

## 三、中文/英文文本防溢出宽度估算公式

SVG `<text>` 不会自动换行，必须在生成时精确计算行宽：

- **1 个中文字符（全角 CJK）估算宽度** $\approx 1.02 \times \text{font\_size}$
- **1 个英文/数字/半角标点估算宽度** $\approx 0.56 \times \text{font\_size}$
- **卡片可用文本宽度**：`usable_w = card_w - 2 * padding`（留出至少 `12px` 右侧安全余量）
- **单行最大等效汉字数**：`max_cjk = floor((usable_w - 12) / (font_size * 1.04))`

### 速查表（Padding = 24px 时每行安全汉字上限）

| 卡片宽度 `card_w` | 可用宽度 `usable_w` | 19px 卡片标题上限 | 14px 正文上限 | 12px 注释上限 |
| :--- | :--- | :--- | :--- | :--- |
| `342px`（混合小卡） | `294px` | 14 字 | 19 字 | 22 字 |
| `381px`（三栏卡） | `333px` | 16 字 | 22 字 | 25 字 |
| `460px`（左竖卡） | `412px` | 20 字 | 27 字 | 32 字 |
| `582px`（双栏卡） | `534px` | 26 字 | 36 字 | 42 字 |
| `704px`（右宽卡） | `656px` | 32 字 | 44 字 | 51 字 |
| `1184px`（全宽卡） | `1136px` | 56 字 | 77 字 | 89 字 |

### 垂直高度与行距规则

- 正文行高固定为 `1.55 × font_size`（例如 `14px` 正文用 `dy="22"`；`13px` 用 `dy="20"`）。
- 最后一行文本的基线 `y` 必须满足：`y_last <= card_y + card_h - 18`，绝不贴底或越界。
- 禁止文字落在其他图形/图标/圆角徽章内部重叠区；徽章宽度必须根据文字估算宽度动态留足左右各 `12px` 内边距。
