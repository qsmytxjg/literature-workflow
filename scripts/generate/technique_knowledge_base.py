#!/usr/bin/env python3
"""
technique_knowledge_base.py
技术知识库管理脚本：
1. 检测论文中的技术
2. 创建/更新技术页面
3. 生成知识库索引
"""

import re
import os
import json
from datetime import datetime
from pathlib import Path

# 知识库根目录
KB_ROOT = Path("/mnt/d/1-PhD_Research/technique-knowledge-base")
KB_TECHNIQUES = KB_ROOT / "Techniques"
KB_INDEX = KB_ROOT / "technique_index.json"

# 已知技术及其别名（用于检测）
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
    "Site-Specific Mutagenesis": ["位点特异性突变", "alanine scan", "alanine scanning"],
    "In Vitro Transcription": ["体外转录", "in vitro transcription", "IVT"],
    "RNA Immunoprecipitation": ["RNA免疫沉淀", "RIP", "RNA immunoprecipitation"],
    "Northern Blot": ["Northern Blot", "RNA印迹"],
    "RT-qPCR": ["RT-qPCR", "实时定量PCR", "quantitative PCR"],
    "CRISPR-Cas9": ["CRISPR", "Cas9", "基因编辑"],
    "RNA-seq": ["RNA-seq", "转录组测序", "transcriptomics"],
    "Polysome Profiling": ["多核糖体分析", "polysome profiling"],
    "Ribosome Profiling": ["核糖体分析", "ribosome profiling", "Ribo-seq"],
    "Mfold": ["Mfold", "RNA折叠预测"],
    "SHAPE": ["SHAPE", "selective 2′-hydroxyl acylation"],
}

# 技术模板
TECHNIQUE_TEMPLATE = """---
title: {title}
created: {created}
updated: {updated}
tags:
  - technique
  - #{category}
---

# {title}

## 通用信息
- **全称**: {full_name}
- **类别**: {category}
- **首次收录**: {created}

## 原理 (Principle)
{principle}

## 通俗解释 (Plain Language)
{plain_explanation}

## 常见应用 (Common Applications)
{applications}

## 相关技术 (Related Techniques)
{related}

---

## 论文应用记录 (Paper Records)

{paper_records}

---

## 参考文献 (References)
{references}

---

> 💡 此页面由 AI 自动创建/更新。内容需人工审核。
> 📝 如有错误或补充，欢迎修改。
"""

# 默认技术原理
DEFAULT_PRINCIPLES = {
    "Dual-Luciferase Reporter": """利用两种荧光素酶（Firefly luciferase和Renilla luciferase）的发光特性，通过发光强度比值计算基因表达效率。fLuc的发光强度代表目标基因的翻译水平，nLuc作为内参标准化转染效率。比值法可消除细胞数量、转染效率等系统误差。""",
    "Western Blot": """通过SDS-PAGE根据分子量分离蛋白，转膜后用特异性抗体识别目标蛋白，化学发光或荧光检测条带强度，实现蛋白表达的定性/半定量分析。""",
    "Site-Directed Mutagenesis": """通过设计含目标突变位点的PCR引物，扩增质粒模板，DpnI消化甲基化原始模板，转化后筛选突变克隆。用于验证特定碱基/氨基酸对基因功能的影响。""",
    "IRES": """内部核糖体进入位点（Internal Ribosome Entry Site），一种特殊的RNA结构元件，可折叠成特定构象直接结合核糖体40S亚基，不依赖5'帽结构启动翻译。对环状RNA尤为重要。""",
    "IRES-Cargo Crosstalk": """IRES与下游cargo序列之间的异常碱基配对现象。当cargo序列与IRES互补时，会形成碱基配对，破坏IRES的天然构象（特别是Domain IV的cruciform结构），阻碍核糖体结合，导致翻译效率下降。""",
    "circSHAPE-MaP": """在活细胞内用化学探针（NAI）标记未配对的RNA核苷酸，被标记的核苷酸在反转录时产生突变，通过高通量测序分析突变位点计算SHAPE反应性。将SHAPE信号作为约束输入RNAfold，可获得高置信度的细胞内RNA实际二级结构模型。""",
    "RNA Secondary Structure Prediction": """基于最小自由能原理，通过动态规划算法预测RNA二级结构。输入序列，算法计算所有可能的配对方式，找出自由能最低的结构。适用于初步筛选，但无法反映细胞内真实环境（离子、蛋白结合等）。""",
    "Circular RNA": """环状RNA（Circular RNA），是一类闭合环状的非编码RNA分子，由于没有游离的5'和3'端，对核酸外切酶具有天然抗性，因此比线性RNA更稳定。在真核细胞中具有调控基因表达等生物学功能。""",
    "Codon Optimization": """同一氨基酸的不同密码子在细胞内tRNA丰度不同。密码子优化（codon optimization）用高丰度同义密码子替换稀有密码子，旨在提高翻译效率和蛋白折叠质量。但本研究发现，密码子优化可能引入与IRES的结构冲突。""",
}

# 默认通俗解释
DEFAULT_PLAIN_EXPLANATIONS = {
    "Dual-Luciferase Reporter": """想象给细胞装两个灯开关：一个是目标灯（fLuc），一个是校准灯（nLuc）。如果目标灯亮说明基因在工作，校准灯用来确保每次实验的细胞数量差不多。两个灯的亮度比值就是基因表达的真实水平。""",
    "Western Blot": """像用"分子筛子"分离不同大小的蛋白，然后用"专用钥匙"（抗体）去找目标蛋白，找到就发光显示。""",
    "Site-Directed Mutagenesis": """像用"基因剪刀"精确剪掉一个碱基，然后让细胞自己修复，修复时就会带上我们想要的突变。""",
    "IRES": """正常翻译像从门口（5'帽）进房间，但环形RNA没有门（无5'帽），所以需要一扇窗户（IRES）让核糖体进去。IRES就是那扇窗户。""",
    "IRES-Cargo Crosstalk": """IRES像一把钥匙（需要特定形状才能开锁），cargo像绑在钥匙上的一根绳子。如果绳子缠住钥匙，钥匙就变形开不了锁了。IRES-cargo串扰就是这种情况。""",
    "circSHAPE-MaP": """给活细胞里的RNA喂"结构探针"，只有伸出来的部分会被标记。然后提取RNA，用特殊方法追踪哪些位置被标记了，就能推断出RNA的真实形状。""",
    "RNA Secondary Structure Prediction": """就像给一根绳子拍照片，计算这根绳子最可能以什么形状折叠。但这只是"预测"，实际情况可能更复杂。""",
    "Circular RNA": """就像一根绳子打了死结，没有头尾，所以不容易散开或被剪断，比散开的绳子保存得更久。""",
    "Codon Optimization": """就像换一批更常见的螺丝刀——虽然功能一样，但更容易找到配套的螺丝（tRNA），工作起来更顺畅。""",
}


def detect_techniques(text):
    """从文本中检测提到的技术"""
    detected = []
    text_lower = text.lower()
    
    for tech_name, aliases in KNOWN_TECHNIQUES.items():
        for alias in aliases:
            if alias.lower() in text_lower:
                if tech_name not in detected:
                    detected.append(tech_name)
                break
    
    return detected


def get_technique_info(tech_name):
    """获取技术的详细信息"""
    return {
        "title": tech_name,
        "full_name": tech_name,
        "category": tech_name.split()[0] if " " in tech_name else "General",
        "principle": DEFAULT_PRINCIPLES.get(tech_name, "见各论文应用记录。"),
        "plain_explanation": DEFAULT_PLAIN_EXPLANATIONS.get(tech_name, "待补充。"),
        "applications": "- 待补充",
        "related": "- 待补充",
    }


def technique_exists(tech_name):
    """检查技术页面是否已存在"""
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    page_path = KB_TECHNIQUES / f"{safe_name}.md"
    return page_path.exists()


def create_technique_page(tech_name, paper_info=None):
    """创建新的技术页面"""
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    page_path = KB_TECHNIQUES / f"{safe_name}.md"
    
    info = get_technique_info(tech_name)
    now = datetime.now().strftime("%Y-%m-%d")
    
    paper_record = ""
    references = ""
    if paper_info:
        paper_record = f"### {paper_info['title']} ({paper_info['year']})\n- **本文应用**: {paper_info.get('application', '待补充')}\n- **DOI**: {paper_info.get('doi', 'N/A')}\n"
        references = f"- {paper_info['citation']} ({paper_info['year']}). {paper_info['title']}. *{paper_info.get('journal', 'N/A')}*. DOI: {paper_info.get('doi', 'N/A')}\n"
    
    content = TECHNIQUE_TEMPLATE.format(
        title=tech_name,
        created=now,
        updated=now,
        full_name=info["full_name"],
        category=info["category"],
        principle=info["principle"],
        plain_explanation=info["plain_explanation"],
        applications=info["applications"],
        related=info["related"],
        paper_records=paper_record or "暂无论文记录。",
        references=references or "暂无参考文献。",
    )
    
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return page_path


def update_technique_page(tech_name, paper_info):
    """更新已有的技术页面，追加新论文应用"""
    safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech_name)
    page_path = KB_TECHNIQUES / f"{safe_name}.md"
    
    with open(page_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 更新日期
    now = datetime.now().strftime("%Y-%m-%d")
    content = re.sub(r'^updated: .+$', f'updated: {now}', content, flags=re.MULTILINE)
    
    # 追加论文记录
    new_paper_record = f"\n### {paper_info['title']} ({paper_info['year']})\n- **本文应用**: {paper_info.get('application', '待补充')}\n- **DOI**: {paper_info.get('doi', 'N/A')}\n"
    
    if '## 论文应用记录' in content:
        content = re.sub(
            r'(## 论文应用记录 \(Paper Records\)\n\n)',
            r'\1' + new_paper_record,
            content
        )
    
    # 追加参考文献
    new_reference = f"- {paper_info['citation']} ({paper_info['year']}). {paper_info['title']}. *{paper_info.get('journal', 'N/A')}*. DOI: {paper_info.get('doi', 'N/A')}\n"
    if '## 参考文献' in content:
        content = re.sub(
            r'(## 参考文献 \(References\)\n\n)',
            r'\1' + new_reference,
            content
        )
    
    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return page_path


def get_all_techniques():
    """获取知识库中所有技术"""
    techniques = []
    if KB_TECHNIQUES.exists():
        for f in KB_TECHNIQUES.glob("*.md"):
            techniques.append(f.stem)
    return sorted(techniques)


def build_index():
    """构建知识库索引"""
    techniques = get_all_techniques()
    index = {
        "last_updated": datetime.now().strftime("%Y-%m-%d"),
        "total_techniques": len(techniques),
        "techniques": techniques,
    }
    with open(KB_INDEX, 'w', encoding='utf-8') as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    return index


def main():
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python3 technique_knowledge_base.py <论文目录>")
        sys.exit(1)
    
    paper_dir = Path(sys.argv[1])
    
    # 找论文md文件
    md_files = [f for f in paper_dir.glob("*.md") 
                if not any(k in f.name for k in ['figure_analysis', 'figure_legend', 'prompt', 'final_prompt', 'literature_note'])]
    
    if not md_files:
        print("❌ 未找到论文文件")
        sys.exit(1)
    
    paper_md = md_files[0]
    
    # 读取论文内容
    with open(paper_md, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    
    # 检测技术
    detected = detect_techniques(content)
    print(f"📚 检测到 {len(detected)} 种技术：")
    for tech in detected:
        print(f"   - {tech}")
    
    # 提取论文元信息
    title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "Unknown"
    year_match = re.search(r'\((\d{4})\)', content)
    year = year_match.group(1) if year_match else "Unknown"
    doi_match = re.search(r'https://doi\.org/(.+?)\s', content)
    doi = doi_match.group(1) if doi_match else "N/A"
    
    paper_info = {
        "title": title,
        "year": year,
        "doi": doi,
        "journal": "待补充",
        "citation": title.split()[0] + " et al." if title else "Unknown",
        "application": f"见论文笔记 {paper_dir.name}",
    }
    
    # 创建/更新技术页面
    print("\n📝 创建/更新技术页面：")
    for tech in detected:
        if technique_exists(tech):
            update_technique_page(tech, paper_info)
            print(f"   ✅ 更新: {tech}")
        else:
            create_technique_page(tech, paper_info)
            print(f"   🆕 创建: {tech}")
    
    # 构建索引
    index = build_index()
    print(f"\n📊 知识库索引已更新：共 {index['total_techniques']} 种技术")
    
    # 输出链接供复制
    print("\n🔗 技术页面链接：")
    for tech in detected:
        safe_name = re.sub(r'[<>:"/\\|?*]', '_', tech)
        print(f"   - [[{tech}]] → {KB_TECHNIQUES}/{safe_name}.md")


if __name__ == "__main__":
    main()
