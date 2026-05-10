#!/usr/bin/env python3
"""组装 final_synthesis_prompt，并自动更新技术知识库"""

import re
import os
import sys
import json
from pathlib import Path
from datetime import datetime

# 知识库根目录
KB_ROOT = Path("/mnt/d/1-PhD_Research/technique-knowledge-base")
KB_TECHNIQUES = KB_ROOT / "Techniques"
KB_INDEX = KB_ROOT / "technique_index.json"

# 已知技术及其别名
KNOWN_TECHNIQUES = {
    "Dual-Luciferase Reporter": ["双荧光素酶报告基因实验", "双荧光素酶", "dual-luciferase", "fluc nluc", "luciferase reporter"],
    "Western Blot": ["Western Blot", "蛋白免疫印迹", "western blot", "immunoblot"],
    "Site-Directed Mutagenesis": ["定点突变", "site-directed mutagenesis", "SDM", "点突变"],
    "IRES": ["IRES", "内部核糖体进入位点", "internal ribosome entry site"],
    "IRES-Cargo Crosstalk": ["IRES-cargo串扰", "IRES cargo crosstalk", "IRES crosstalk"],
    "circSHAPE-MaP": ["circSHAPE-MaP", "SHAPE-MaP", "SHAPE", "selective 2'-hydroxyl acylation"],
    "RNA Secondary Structure Prediction": ["RNA二级结构预测", "RNAfold", "RNA structure prediction", "RNA structure"],
    "Circular RNA": ["环状RNA", "circular RNA", "circRNA", "ivcRNA"],
    "Codon Optimization": ["密码子优化", "codon optimization", "codon usage"],
    "circular ivcRNA": ["ivcRNA", "体外环化RNA", "in vitro circularized RNA"],
}

PAPER_DIR = sys.argv[1] if len(sys.argv) > 1 else "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"
WORK_DIR = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
OBS_TEMPLATE = f"{WORK_DIR}/templates/obsidian_template.md"

# 找论文 md 文件
md_files = [f for f in os.listdir(PAPER_DIR) if f.endswith('.md')]
paper_md_file = None
for f in md_files:
    if not any(k in f for k in ['figure_analysis', 'figure_legend', 'prompt', 'final_prompt', 'literature_note']):
        paper_md_file = os.path.join(PAPER_DIR, f)
        break

fig_result = os.path.join(PAPER_DIR, "figure_analysis_result.md")

print(f">>> 生成综合 Prompt")
print(f"论文目录: {PAPER_DIR}")
print(f"论文文件: {paper_md_file}")

# ====== 技术知识库更新 ======
def detect_techniques(text):
    detected = []
    text_lower = text.lower()
    for tech_name, aliases in KNOWN_TECHNIQUES.items():
        for alias in aliases:
            if alias.lower() in text_lower:
                if tech_name not in detected:
                    detected.append(tech_name)
                break
    return detected

def technique_exists(tech_name):
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    return (KB_TECHNIQUES / f"{safe_name}.md").exists()

def create_technique_page(tech_name, paper_info):
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    page_path = KB_TECHNIQUES / f"{safe_name}.md"
    now = datetime.now().strftime("%Y-%m-%d")
    
    paper_record = f"### {paper_info['title']} ({paper_info['year']})\n- **本文应用**: {paper_info.get('application', '待补充')}\n- **DOI**: {paper_info.get('doi', 'N/A')}\n"
    reference = f"- {paper_info['citation']} ({paper_info['year']}). {paper_info['title']}. *{paper_info.get('journal', 'N/A')}*. DOI: {paper_info.get('doi', 'N/A')}\n"
    
    content = f"""---
title: {tech_name}
created: {now}
updated: {now}
tags:
  - technique
---

# {tech_name}

## 原理 (Principle)
待补充（请人工审核并补充）

## 通俗解释 (Plain Language)
待补充（请人工审核并补充）

## 论文应用记录 (Paper Records)

{paper_record}

## 参考文献 (References)

{reference}

> 💡 此页面由 AI 自动创建。请人工审核并补充原理说明。
"""
    
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return page_path

def update_technique_page(tech_name, paper_info):
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    page_path = KB_TECHNIQUES / f"{safe_name}.md"
    now = datetime.now().strftime("%Y-%m-%d")
    
    with open(page_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 更新日期
    content = re.sub(r'^updated: .+$', f'updated: {now}', content, flags=re.MULTILINE)
    
    # 追加论文记录
    new_paper = f"\n### {paper_info['title']} ({paper_info['year']})\n- **本文应用**: {paper_info.get('application', '待补充')}\n- **DOI**: {paper_info.get('doi', 'N/A')}\n"
    if '## 论文应用记录' in content:
        content = re.sub(r'(## 论文应用记录 \(Paper Records\)\n\n)', r'\1' + new_paper, content)
    else:
        content += f"\n\n## 论文应用记录 (Paper Records)\n\n{new_paper}"
    
    new_ref = f"- {paper_info['citation']} ({paper_info['year']}). {paper_info['title']}. *{paper_info.get('journal', 'N/A')}*. DOI: {paper_info.get('doi', 'N/A')}\n"
    if '## 参考文献' in content:
        content = re.sub(r'(## 参考文献 \(References\)\n\n)', r'\1' + new_ref, content)
    else:
        content += f"\n\n## 参考文献 (References)\n\n{new_ref}"
    
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return page_path

def build_index():
    techniques = sorted([f.stem for f in KB_TECHNIQUES.glob("*.md")])
    index = {
        "last_updated": datetime.now().strftime("%Y-%m-%d"),
        "total_techniques": len(techniques),
        "techniques": techniques,
    }
    with open(KB_INDEX, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return index

# 读取论文内容用于检测技术
try:
    with open(paper_md_file, 'r', encoding='utf-8', errors='ignore') as f:
        paper_content = f.read()
    
    # 提取元信息
    title_match = re.search(r'^# (.+)$', paper_content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "Unknown"
    year_match = re.search(r'\((\d{4})\)', paper_content)
    year = year_match.group(1) if year_match else "Unknown"
    doi_match = re.search(r'https://doi\.org/(.+?)\s', paper_content)
    doi = doi_match.group(1) if doi_match else "N/A"
    
    paper_info = {
        "title": title,
        "year": year,
        "doi": doi,
        "journal": "待补充",
        "citation": title.split()[0] + " et al." if title else "Unknown",
        "application": f"见论文笔记 {os.path.basename(PAPER_DIR)}",
    }
    
    # 检测技术
    detected_techniques = detect_techniques(paper_content)
    print(f"\n📚 检测到 {len(detected_techniques)} 种技术:")
    for t in detected_techniques:
        print(f"   - {t}")
    
    # 创建/更新技术页面
    print("\n📝 更新技术知识库：")
    for tech in detected_techniques:
        if technique_exists(tech):
            update_technique_page(tech, paper_info)
            print(f"   ✅ 更新: {tech}")
        else:
            create_technique_page(tech, paper_info)
            print(f"   🆕 创建: {tech}")
    
    # 构建索引
    index = build_index()
    print(f"\n📊 知识库：共 {index['total_techniques']} 种技术")
    
except Exception as e:
    print(f"⚠️  知识库更新失败: {e}")

# ====== 组装 prompt ======

# 读取图片分析结果
try:
    with open(fig_result, 'r', encoding='utf-8') as f:
        fig_results = f.read()
except:
    fig_results = "[图片分析结果未找到]"

# 读取论文正文
try:
    with open(paper_md_file, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 提取标题
    title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "Unknown Title"
    
    # 提取作者
    author_match = re.search(r'\*\*First Author\*\*:\s*(.+)', content)
    first_author = author_match.group(1).strip() if author_match else "Unknown"
    
    # 提取年份
    year_match = re.search(r'\((\d{4})\)', content)
    year = year_match.group(1) if year_match else "Unknown"
    
    metadata = f"""## Paper Information
- **Title**: {title}
- **First Author**: {first_author}
- **Year**: {year}
- **Journal**: Cell Research"""
    
    # 提取 Abstract
    abstract_match = re.search(r'Dear Editor[,\s]*(.+?)(?=Received:)', content, re.DOTALL)
    abstract = abstract_match.group(1).strip() if abstract_match else ""
    abstract = re.sub(r'www\.(cell-research|cnature)\.com[^\n]*\n', '', abstract)
    abstract = re.sub(r'Cell Research[^\n]*\n', '', abstract)
    abstract = re.sub(r'1234567890\(\);,:', '', abstract)
    abstract = re.sub(r'-\n', '', abstract)
    abstract = re.sub(r'\n{2,}', ' ', abstract)
    
    # 按句子分割
    sentences = re.split(r'(?<=[.;])\s+(?=[A-Z])', abstract)
    
    sentence_blocks = []
    for i, s in enumerate(sentences):
        s = s.strip()
        s = re.sub(r'-\s*', '', s)
        if len(s) > 30:
            sentence_blocks.append(f"### Sentence {i+1}\n\n{s}")
    
    selected_sentences = sentence_blocks[:20]
    structured_text = "\n\n".join(selected_sentences)
    
    print(f"\n✅ 论文元信息: {title}")
    print(f"   提取了 {len(sentences)} 个句子，展示前 {len(selected_sentences)} 个")
    
except Exception as e:
    import traceback
    metadata = "## Paper Information\n- **Title**: Unknown\n- **First Author**: Unknown\n- **Year**: Unknown"
    structured_text = "[文本内容未找到]"
    abstract = ""
    print(f"⚠️  论文正文读取失败: {e}")
    traceback.print_exc()

# 读取模板
try:
    with open(OBS_TEMPLATE, 'r', encoding='utf-8') as f:
        obs_template = f.read()
    print("✅ Obsidian模板已加载")
except Exception as e:
    obs_template = "[Obsidian模板未找到]"
    print(f"⚠️  Obsidian模板读取失败: {e}")

# 生成技术链接列表
technique_links = ""
for tech in detected_techniques if 'detected_techniques' in dir() else []:
    technique_links += f"- [[{tech}]]\n"

# 组装完整 prompt
output = f"""# Structured Literature Note Generation

{metadata}

---

## 📖 Abstract

{abstract}

---

## 📝 Background Dissection (逐句深度拆解 + 逻辑聚合)

请仔细阅读以下论文Introduction/Background部分的**每一句话**，进行深度分析。

**分析要求**：
1. 对**每一句**独立分析，不要跳跃
2. 每句分析必须包含：
   - **核心概念**：这句话最核心的生物学概念是什么？
   - **3轮 Why 迭代**：
     * **Why1（现象）**：这句话描述了什么实验现象或发现了什么结果？
     * **Why2（机制）**：这个现象背后的**分子/细胞/生物机制**是什么？
     * **Why3（外行理解）**：用一个**5岁小孩也能懂的比喻**来解释
   - **PubMed 引用**：这句话涉及的关键研究
   - **子概念拆解**：这句话涉及哪些子概念？
   - **这句话说明了**：用一句话总结这句话的核心信息
3. 在所有句子分析完后，给出：
   - **段落核心逻辑链**：这些句子是如何一步步推到出研究问题的？
   - **研究空白（Gap）**：目前领域里还不知道什么？
   - **本文假设/解决方案**：本文打算如何解决这个问题？

---

{structured_text}

---

## 🖼️ Figure-by-Figure Deep Analysis

{fig_results}

---

{obs_template}

---

## 📚 技术知识库链接

> 以下是本论文涉及的技术，已自动添加到知识库。点击链接可查看详情。

{technique_links if technique_links else "（运行知识库脚本以生成链接）"}
"""

output_path = os.path.join(PAPER_DIR, "final_prompt.md")
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(output)

print(f"\n✅ Prompt已生成: {output_path}")
print(f"   大小: {len(output)} 字符")
