# 研究思路图 / 技术路线图 — 提示词模板

> 适用场景：任意论文/项目的技术路线图、多维调控网络图、研究逻辑论证图生成。
> 使用方式：替换 `[...]` 中的内容，其他照抄，直接喂给图像生成模型（如 Midjourney、DALL·E、Flux 等）。

---

## 方向A：实验技术路线图（Pipeline Flow）

**适用**：步骤清晰、方法驱动的研究（分子/细胞/动物/临床均适用）

```
Create a clean, professional, horizontal scientific flowchart for a research presentation, in the style of BioRender or Nature journal figures. White background, consistent blue and teal color scheme (#0072B2, #00A0B0), bold sans-serif font (Arial), thick arrows, rectangular boxes with rounded corners, subtle drop shadow.

Title at top bold Chinese and English: "研究技术路线图 / Technical Route"

Pipeline left to right, 5 stages:

Stage 1: [数据/样本获取] — [具体获取了什么，如测序数据/临床样本/化合物库]
Stage 2: [筛选/分析] — [用什么方法，如差异分析/网络分析/功能筛选]
Stage 3: [机制探索] — [用什么方法，如分子实验/结构解析/组学分析]
Stage 4: [验证] — [用什么方法，如体内外验证/分子对接/临床样本验证]
Stage 5: [结论/模型] — [最终产出，如机制模型/靶点/生物标志物]

Each box: Chinese label (top) + English (bottom). Add minimalist vector icons inside boxes. Legend: "→ 表示实验流程顺序". 16:9, high resolution, vector, no text overlap, academic formal.
```

**Negative prompt**：`cartoon, 3D, realistic photo, messy lines, hand-drawn, extra text, watermark, low resolution, cluttered layout, bright neon colors, decorative elements`

---

## 方向C：多维度整合图（Multi-layer Network）

**适用**：多层级调控关系（轴向研究、组学整合、信号通路、网络药理均适用）

```
Create a professional multi-layer scientific network diagram for a research presentation, in the style of BioRender or Cell journal pathway figures. White background, subtle grid, color-coded by layer: Layer 1 deep green (#006400), Layer 2 orange (#FF8C00), Layer 3 blue (#0072B2), Layer 4 purple (#8A2BE2), Layer 5 red (#DC143C). Bold sans-serif font, directed arrows.

Title at top bold: "多维度调控网络 / Multi-layer Regulatory Network"

5 horizontal layers top to bottom (universally applicable):

Layer 1: [层级1：最上游调控因子] — [具体要素，如转录因子/环境因素/上游信号]
Layer 2: [层级2：中间介质] — [具体要素，如非编码RNA/代谢物/信号分子]
Layer 3: [层级3：核心效应分子] — [具体要素，如靶基因/蛋白/酶]
Layer 4: [层级4：细胞/组织响应] — [具体要素，如细胞功能变化/组织反应]
Layer 5: [层级5：表型/结局] — [具体要素，如疾病表型/临床指标/生物学结局]

Connect layers with labeled arrows: "促进↑ / 抑制↓ / 介导→". Color legend on right. Vector icons per layer. 16:9, centered, high visual hierarchy, academic formal.
```

**Negative prompt**：`cartoon, 3D render, realistic, cluttered nodes, too many arrows, hand-drawn style, bright rainbow colors, low contrast, text too small, decorative background`

---

## 方向B：逻辑论证图（Logic Chain）

**适用**：假设驱动型研究，强调"为什么做"而非纯技术步骤

```
Create a clean, professional vertical logic chain diagram for a research presentation, in the style of BioRender or Nature Reviews figures. White background, navy and gold color scheme (#001F3F, #D4A017), bold sans-serif font, thick sequential arrows, rounded rectangular boxes.

Title at top bold Chinese and English: "研究逻辑论证图 / Research Logic Chain"

Vertical flow top to bottom, 5 steps:

Step 1: [背景Gap] — [领域内未解决的科学问题]
Step 2: [研究假设] — [本文提出的核心假设]
Step 3: [实验设计] — [验证假设所采用的关键实验]
Step 4: [核心发现] — [主要实验结论]
Step 5: [科学意义] — [对领域知识的拓展或临床应用前景]

Each box: Chinese label (top) + English (bottom) + one-sentence explanation in parentheses. Legend: "→ 表示逻辑递进". 16:9, vector, perfect alignment, academic formal.
```

**Negative prompt**：`cartoon, 3D, messy layout, hand-drawn, extra decorative arrows, low resolution, cluttered text`

---

## 使用说明

### 3步生成任意论文的图

1. **识别层级**：读论文时标出最上游→最下游的调控关系（一般3-5层）
2. **替换模板**：只改 `[]` 里的内容，其他一字不改
3. **跑图**：喂给图像生成模型，首先生成再根据效果调整

### 方向选择建议

| 方向 | 什么时候用 |
|------|-----------|
| **方向A** | 技术流程清晰、步骤驱动（如筛药、测序分析流程） |
| **方向C** | 多层级互作、轴向研究（如肠-卵轴、炎症信号网络） |
| **方向B** | 假设驱动、逻辑复杂、需要讲清"为什么做" |

### 调优技巧

- 布局偏了 → 追加："Improve alignment and spacing, ensure equal box sizes"
- 颜色太艳 → 追加："Use only muted pastel tones, academic color palette"
- 文字重叠 → 追加："Enlarge text labels, ensure minimum 20px font size"
