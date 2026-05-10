#!/usr/bin/env python3
"""Generate v4 literature note via MiniMax-M2.7 official API.

6步生成，每部分独立：
  Step 1: Section 1 (Background) — 单独，15000 tokens
  Step 2: Section 2 (Method)  — 单独，8000 tokens
  Step 3: Section 3 (Key Mechanisms) — 单独，8000 tokens
  Step 4: Section 4 (Critical Eval) — 单独，8000 tokens
  Step 5: Section 5 + Roadmap + Appendix — 合并，10000 tokens

Usage:
    python3 generate_note_v4.py "<paper_dir>"
"""

import requests, os, datetime, re

API_URL = "https://api.minimaxi.com/anthropic/v1/messages"
API_KEY = "sk-cp-EjF5sBNtiTybQBpdh9QTc2wF5aVn3Fg5tu4vA0GcsXLCjFe92MGVebDRUj7CrqupiDYJ2U4FXT0gn2hMGERdtrDTit-6HFSTdVYFXDqJr26LUnH9i5Jazns"
MODEL   = "MiniMax-M2.7"
WORK_DIR = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
TEMPLATE = f"{WORK_DIR}/templates/obsidian_template.md"

def call(msg, label, max_tokens=8000):
    r = requests.post(API_URL,
        headers={"Content-Type":"application/json","Authorization":f"Bearer {API_KEY}","anthropic-version":"2023-06-01"},
        json={"model":MODEL,"messages":msg,"max_tokens":max_tokens}, timeout=600)
    if r.status_code != 200:
        print(f"  HTTP {r.status_code}: {r.text[:300]}"); return None
    txt = [b["text"] for b in r.json()["content"] if b.get("type")=="text"][0]
    u = r.json().get("usage",{})
    print(f"  [{label}] in={u.get('input_tokens')} out={u.get('output_tokens')} ({len(txt)} chars)")
    return txt

# ---- Prompt building blocks ----

S1_PROMPT = """严格按以下格式生成 Section 1（Background Dissection）。

## 格式（必须完全照此，不要偏离）：

### Sentence 1
> "{{论文 Introduction 第1句原文}}"

**核心概念**:
- {{核心概念1}}
- {{核心概念2}}
- {{核心概念3}}

**Why1（现象）**: {{一句话描述实验现象或发现}}

**Why2（机制）**:
- {{机制要点1}} → {{生物/分子结果}}
- {{机制要点2}} → {{生物/分子结果}}

**Why3（外行理解）**: {{5岁小孩能懂的比喻}}

**引用**:
- {{完整引用1}}
- {{完整引用2}}

**子概念**: {{术语1}} / {{术语2}} / {{术语3}}

**这句话说明了**: {{一句话总结}}

{{按论文 Introduction 实际句子数重复以上格式，一般5-10句}}

---

【逻辑聚合 - {{主题名称}}】
**相关句子**: Sentence {{N}}, {{M}}
**共同论证**: {{2-3句话总结这些句子的共同论点}}
**逻辑关系**: {{点1 → 点2 → 点3}}

{{按论文实际论点分组（一般3-7个逻辑聚合块）}}

### 段落核心论证链

**（先用3-5句话写一段完整段落，不要受下面箭头框图限制）：**
{{用完整句子（3-5句）概括 Introduction 的完整论证逻辑，包括背景→问题→假设→实验→结论的完整链条}}

**（再以结构化箭头格式摘要，方便可视化阅读）：**
> **背景** → {{已知现象/已有知识}}
> ↓
> **问题** → {{研究空白/矛盾之处}}
> ↓
> **假设** → {{核心假设/预测}}
> ↓
> **实验** → {{关键实验设计}}
> ↓
> **结论** → {{主要发现/贡献}}

---

要求：
- 对 Introduction 的**每一句**都生成 `### Sentence N`（必须加这个标题）
- 逻辑聚合按论点分组，不是按句子数量（一般3-7个聚合块）
- Wiki-links: [[technique-knowledge-base/Techniques/技术名]]

论文 Introduction：
"""

S2_PROMPT = """严格按以下格式生成 Section 2（Method Dissection）。

## 格式（必须完全照此）：

### Key Techniques

> 格式说明：每项技术含 **原理 / Protocol / 为什么选这个** 三项。
> 只用以下已存在的知识库页面链接，不要自创：
> [[technique-knowledge-base/Techniques/IRES]]
> [[technique-knowledge-base/Techniques/Dual-Luciferase Reporter]]
> [[technique-knowledge-base/Techniques/Western Blot]]
> [[technique-knowledge-base/Techniques/circSHAPE-MaP]]
> [[technique-knowledge-base/Techniques/Codon Optimization]]
> [[technique-knowledge-base/Techniques/Site-Directed Mutagenesis]]
> [[technique-knowledge-base/Techniques/Circular RNA]]
> [[technique-knowledge-base/Techniques/RNA Secondary Structure Prediction]]

**1. [[technique-knowledge-base/Techniques/{{RealTechnique}}]]**
- **原理**: {{技术通用原理}}
- **Protocol**: {{本文特定Protocol}}
- **为什么选这个**: {{排除干扰/优于替代方案的理由}}

{{按需添加更多技术，每项技术格式同上}}

要求：
- Wiki-links 只用上面列出的已存在页面
- 不要自创不存在的知识库链接

论文 Method 部分：
"""

S3_PROMPT = """严格按以下格式生成 Section 3（Key Mechanisms & Findings）。

## 格式（必须完全照此）：

### {{主题名称1}}（Fig. {{编号}}）
- **Concept**：{{一句话描述核心概念}}
- **Findings**：
  - {{关键结果1（包括具体数据：数值/p值/n数）}}
  - {{关键结果2}}
  - {{关键结果3}}
- **Why this step**：{{发现在论证链中的作用}}
- **说明了**：{{一句话总结发现的意义}}

### {{主题名称2}}（Fig. {{编号}}）
...（格式同上）

{{按论文实际主题数添加}}

要求：
- 每个主题对应一个科学发现或实验组
- Wiki-links: [[technique-knowledge-base/Techniques/技术名]]

论文 Results 部分：
"""

S4_PROMPT = """严格按以下格式生成 Section 4（Critical Evaluation & Integration）。

## 格式（必须完全照此）：

### Strengths（优势）
1. **{{Strength 1}}**: {{描述}}
2. **{{Strength 2}}**: {{描述}}
3. **{{Strength 3}}**: {{描述}}
4. **{{Strength 4}}**: {{描述}}

### 研究局限性（Limitations）
1. **{{Limitation 1}}**: {{描述}}
2. **{{Limitation 2}}**: {{描述}}
3. **{{Limitation 3}}**: {{描述}}
4. **{{Limitation 4}}**: {{描述}}

### 与其他研究的对比
| 比较项 | {{Smith 2019}} | {{Chen 2019}} | 本研究 |
|--------|----------------|---------------|--------|
| 核心发现 | {{...}} | {{...}} | {{...}} |
| 方法/技术 | {{...}} | {{...}} | {{...}} |

### 链接到自己的项目
- **{{如果做...}}**：{{这篇论文对你的研究的启发}}

### 立即可执行的行动项
- [ ] {{立即可执行的研究行动}}
- [ ] {{待验证的假设}}

要求：
- Strengths/Limitations 用**编号列表**（1. 2. 3. 4.），不是表格
- 其他研究的对比用表格

论文内容：
"""

S5_PROMPT = """严格按以下格式生成 Section 5（Overall Logic Summary）+ Article Logic Flow Mermaid + Research Roadmap。

## 格式：

### 一句话概括
{{1-2句话}}

### 完整逻辑链
```
背景：{{circRNA/IRES已知背景}}
     ↓
问题：{{领域内未解决的关键问题}}
     ↓
假设：{{本文提出的核心假设}}
     ↓
实验：{{验证假设所采用的关键实验}}
     ↓
发现：{{主要实验结论}}
     ↓
结论：{{对领域知识或临床应用的意义}}
```

### Article Logic Flow Mermaid（用 <br> 换行）：
```mermaid
graph TD
    A["🔬 Background & Gap"] --> B["🧪 Methods"]
    B --> C["Fig 1a: 建立实验系统"]
    C --> D["Fig 1b-c: IRES筛选，Type V SV-A最优"]
    D --> E["Fig 1d-e: gE_jcat密码子优化后意外低表达"]
    E --> F["Fig 1f-h: circSHAPE-MaP揭示Domain IV被破坏"]
    F --> G["Fig 1i-k: Domain IV突变体验证"]
    G --> H["Fig 1l-m: IRES Crosstalk Ratio定量"]
    H --> I["Fig 1n: mut3/4恢复翻译"]
    I --> J["🎯 Conclusion"]
    style A fill:#ff6b6b,color:#fff
    style B fill:#4ECDC4,color:#fff
    style C fill:#45B7D1,color:#fff
    style D fill:#96CEB4,color:#fff
    style E fill:#FFEAA7,color:#333
    style F fill:#DDA0DD,color:#fff
    style G fill:#98D8C8,color:#333
    style H fill:#F7DC6F,color:#333
    style I fill:#BB8FCE,color:#fff
    style J fill:#51cf66,color:#fff
```

### Research Roadmap

#### 方向A：实验技术路线图（Pipeline Flow）（用 <br> 换行）：
```mermaid
graph LR
    A["📥 Stage 1:<br>{{本文Stage1}}"] --> B["🔍 Stage 2:<br>{{本文Stage2}}"]
    B --> C["⚙️ Stage 3:<br>{{本文Stage3}}"]
    C --> D["✅ Stage 4:<br>{{本文Stage4}}"]
    D --> E["🎯 Stage 5:<br>{{本文Stage5}}"]
    style A fill:#006400,color:#fff
    style B fill:#FF8C00,color:#fff
    style C fill:#0072B2,color:#fff
    style D fill:#8A2BE2,color:#fff
    style E fill:#DC143C,color:#fff
```

#### 方向B：逻辑论证图（Logic Chain）（用 <br> 换行）：
```mermaid
graph TD
    A["❓ Gap:<br>{{研究空白}}"] --> B["💡 Hypothesis:<br>{{核心假设}}"]
    B --> C["🧪 Experiment:<br>{{关键实验}}"]
    C --> D["📊 Finding:<br>{{核心发现}}"]
    D --> E["🌟 Significance:<br>{{科学意义}}"]
    style A fill:#001F3F,color:#fff
    style B fill:#D4A017,color:#333
    style C fill:#FF4136,color:#fff
    style D fill:#2ECC40,color:#fff
    style E fill:#0074D9,color:#fff
```

#### 方向C：多维度整合图（Multi-layer Network）（用 <br> 换行）：
```mermaid
graph TD
    L1["🌿 Layer 1:<br>{{上游要素}}"] -->|"干扰↓"| L2
    L2["🔗 Layer 2:<br>{{中介要素}}"] -->|"破坏→"| L3
    L3["🎯 Layer 3:<br>{{核心分子}}"] -->|"下降↓"| L4
    L4["🏠 Layer 4:<br>{{下游响应}}"] -->|"导致↓"| L5
    L5["📌 Layer 5:<br>{{表型/结局}}"]
    style L1 fill:#006400,color:#fff
    style L2 fill:#FF8C00,color:#fff
    style L3 fill:#0072B2,color:#fff
    style L4 fill:#8A2BE2,color:#fff
    style L5 fill:#DC143C,color:#fff
```

要求：
- Article Logic Flow Mermaid：填入论文**实际具体内容**（不是模板占位符）
- 方向A/B/C：填入论文**实际内容**，不要编造未来研究方向
- 每个 Mermaid 节点用 <br> 换行
- Wiki-links: [[technique-knowledge-base/Techniques/技术名]]

论文全文（提取 Section 5 和 Roadmap 填充内容）：
"""

APPENDIX_PROMPT = """直接输出以下 figure_analysis_result.md 原文，不要改写，不要总结。

{fig_text}

直接输出原文。"""

# ---- Main ----
def main():
    paper_dir = sys.argv[1] if len(sys.argv) > 1 else \
        "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"

    paper_md = next(f for f in os.listdir(paper_dir)
                    if f.endswith(".md") and all(k not in f for k in ["figure","prompt","literature_note","final"]))
    with open(f"{paper_dir}/{paper_md}","r",encoding="utf-8",errors="ignore") as f: paper = f.read()
    with open(f"{paper_dir}/figure_analysis_result.md","r",encoding="utf-8",errors="ignore") as f: fig_text = f.read()
    with open(f"{paper_dir}/literature_note_2026-03-25_v3.md","r",encoding="utf-8") as f: v3 = f.read().split("\n")

    # Extract fixed parts from v3
    frontmatter = "\n".join(v3[:10])
    citation_start = next(i for i,l in enumerate(v3) if "> [!Citation]" in l)
    notes_line = next(i for i,l in enumerate(v3) if l.strip()=="# Notes")
    citation_block = "\n".join(v3[citation_start:notes_line])  # does NOT include "# Notes"
    algo_idx = next((i for i,l in enumerate(v3) if "## 🔧 Algorithm" in l), None)
    tech_footer = ("\n\n---\n\n" + "\n".join(v3[algo_idx:])) if algo_idx else ""

    # Step 1: Section 1
    part1_file = f"{paper_dir}/.v5_part1.txt"
    if os.path.exists(part1_file):
        with open(part1_file) as f: part1 = f.read()
        print(f"  [S1] loaded from cache ({len(part1)} chars)")
    else:
        print("Step 1: Section 1 (Background)...")
        p1 = S1_PROMPT + paper[:10000]
        part1 = call([{"role":"user","content":p1}], "S1", max_tokens=15000)
        if part1:
            with open(part1_file,"w") as f: f.write(part1)
        if not part1: sys.exit(1)

    # Step 2: Section 2
    part2_file = f"{paper_dir}/.v5_part2.txt"
    if os.path.exists(part2_file):
        with open(part2_file) as f: part2 = f.read()
        print(f"  [S2] loaded from cache ({len(part2)} chars)")
    else:
        print("\nStep 2: Section 2 (Method)...")
        p2 = S2_PROMPT + paper[:8000]
        part2 = call([{"role":"user","content":p2}], "S2", max_tokens=8000)
        if part2:
            with open(part2_file,"w") as f: f.write(part2)
        if not part2: sys.exit(1)

    # Step 3: Section 3
    part3_file = f"{paper_dir}/.v5_part3.txt"
    if os.path.exists(part3_file):
        with open(part3_file) as f: part3 = f.read()
        print(f"  [S3] loaded from cache ({len(part3)} chars)")
    else:
        print("\nStep 3: Section 3 (Key Mechanisms)...")
        p3 = S3_PROMPT + paper[:8000]
        part3 = call([{"role":"user","content":p3}], "S3", max_tokens=8000)
        if part3:
            with open(part3_file,"w") as f: f.write(part3)
        if not part3: sys.exit(1)

    # Step 4: Section 4
    part4_file = f"{paper_dir}/.v5_part4.txt"
    if os.path.exists(part4_file):
        with open(part4_file) as f: part4 = f.read()
        print(f"  [S4] loaded from cache ({len(part4)} chars)")
    else:
        print("\nStep 4: Section 4 (Critical Eval)...")
        p4 = S4_PROMPT + paper[:6000]
        part4 = call([{"role":"user","content":p4}], "S4", max_tokens=8000)
        if part4:
            with open(part4_file,"w") as f: f.write(part4)
        if not part4: sys.exit(1)

    # Step 5: Section 5 + Roadmap
    part5_file = f"{paper_dir}/.v5_part5.txt"
    if os.path.exists(part5_file):
        with open(part5_file) as f: part5 = f.read()
        print(f"  [S5] loaded from cache ({len(part5)} chars)")
    else:
        print("\nStep 5: Section 5 + Roadmap...")
        p5 = S5_PROMPT + paper[:8000]
        part5 = call([{"role":"user","content":p5}], "S5-Roadmap", max_tokens=10000)
        if part5:
            with open(part5_file,"w") as f: f.write(part5)
        if not part5: sys.exit(1)

    # Step 6: Appendix
    part6_file = f"{paper_dir}/.v5_part6.txt"
    if os.path.exists(part6_file):
        with open(part6_file) as f: part6 = f.read()
        print(f"  [App] loaded from cache ({len(part6)} chars)")
    else:
        print("\nStep 6: Appendix...")
        p6 = APPENDIX_PROMPT.format(fig_text=fig_text[:10000])
        part6 = call([{"role":"user","content":p6}], "Appendix", max_tokens=6000)
        if part6:
            with open(part6_file,"w") as f: f.write(part6)
        if not part6: sys.exit(1)

    # ---- Combine ----
    def clean(text):
        return "\n".join(l for l in text.strip().split("\n")
                        if not re.match(r"^# Section \d+:", l.strip())
                        and not re.match(r"^## \d+\.", l.strip()))

    # Insert image refs into Appendix
    app_lines = []
    for line in part6.strip().split("\n"):
        app_lines.append(line)
        for fig in [f"Fig_1{a}.png" for a in "abcdefghijklmn"]:
            if re.match(rf"^## 📷 {fig}", line.strip()) or re.match(rf"^## 📷 {fig} →", line.strip()):
                app_lines.append(f"![[images/{fig}]]")
                break

    body = ("## 1. 🔬 Background Dissection (逐句深度拆解 + 逻辑聚合)\n\n" +
            clean(part1) + "\n\n" +
            "## 2. 🧪 Method Dissection (Protocol Mindset)\n\n" +
            clean(part2) + "\n\n" +
            "## 3. 🔬 Key Mechanisms & Findings\n\n" +
            clean(part3) + "\n\n" +
            "## 4. ⚖️ Critical Evaluation & Integration\n\n" +
            clean(part4) + "\n\n" +
            "## 5. 🧭 Overall Logic Summary\n\n" +
            clean(part5))

    combined = (frontmatter + "\n" + citation_block + "\n\n# Notes\n\n" +
                body + "\n\n## 📇 Appendix: 完整图片分析结果\n\n" +
                "\n".join(app_lines) + tech_footer)

    output = f"{paper_dir}/literature_note_{datetime.date.today().isoformat()}_v9.md"
    with open(output,"w",encoding="utf-8") as f:
        f.write(combined)
    print(f"\n✅ Done → {output}  ({len(combined)} chars)")

    # Cleanup cache files
    for pf in [part1_file, part2_file, part3_file, part4_file, part5_file, part6_file]:
        if os.path.exists(pf):
            os.remove(pf)
            print(f"  Cleaned up {pf}")

if __name__ == "__main__":
    import sys
    main()
