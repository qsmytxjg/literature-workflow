#!/bin/bash
# literature_full_synthesis.sh
# 一键：从 PDF → literature_note.md
# 用法：./literature_full_synthesis.sh "<论文目录>"

PAPER_DIR="$1"
WORK_DIR="/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
GENERATE_PY="/home/ubuntu22/.local/lib/python3.10/site-packages/scripts/generate.py"

if [ -z "$PAPER_DIR" ]; then
    echo "用法: $0 <论文目录路径>"
    exit 1
fi

echo "========== 一键文献综合 =========="
echo "论文目录: ${PAPER_DIR}"

# Step 1: 验证 prompt.md
echo ""
echo ">>> Step 1: 验证 prompt.md"
if [ ! -f "${PAPER_DIR}/prompt.md" ]; then
    echo "❌ 未找到 prompt.md，请先运行: phd-deepread generate <论文目录>"
    exit 1
fi
echo "✅ prompt.md 存在"

# Step 2: 生成 prompt_enhanced.md
echo ""
echo ">>> Step 2: 生成 prompt_enhanced.md"

python3 - << 'EOF2'
import re, os

paper_dir = "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"
framework_path = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit/templates/analysis_framework.md"
obs_template_path = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit/templates/obsidian_template.md"

with open(paper_dir + '/prompt.md', 'r', encoding='utf-8') as f:
    original = f.read()

framework = open(framework_path, 'r', encoding='utf-8').read()
obs_template = open(obs_template_path, 'r', encoding='utf-8').read()

enhanced = original

# 插入框架（在双版本输出要求之前）
if "**双版本输出要求**" in enhanced:
    enhanced = enhanced.replace(
        "**双版本输出要求**",
        "---\n\n" + framework + "\n\n---\n\n**双版本输出要求**"
    )
    print("✅ 步骤2a: 框架已插入")
else:
    enhanced += "\n\n" + framework
    print("⚠️  步骤2a: 未找到双版本输出要求")

# 替换 Obsidian 模板
if "Use this specific Markdown Template:\n\n" in enhanced:
    pos = enhanced.find("Use this specific Markdown Template:\n\n") + len("Use this specific Markdown Template:\n\n")
    enhanced = enhanced[:pos] + obs_template
    print("✅ 步骤2b: Obsidian 模板已替换")
else:
    print("⚠️  步骤2b: 未找到模板位置")

with open(paper_dir + '/prompt_enhanced.md', 'w', encoding='utf-8') as f:
    f.write(enhanced)
print(f"✅ prompt_enhanced.md 已生成 ({len(enhanced)} 字符)")

EOF2

# Step 3: 生成 final_prompt.md（注入图片分析）
echo ""
echo ">>> Step 3: 生成 final_prompt.md（注入图片分析）"

python3 - << 'EOF3'
import re, os, glob

paper_dir = "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"
framework_path = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit/templates/analysis_framework.md"
obs_template_path = "/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit/templates/obsidian_template.md"

# 找论文 md
paper_md = None
for f in glob.glob(paper_dir + '/*.md'):
    fname = os.path.basename(f)
    if not any(k in fname for k in ['figure_analysis', 'figure_legend', 'prompt', 'final_prompt', 'literature_note']):
        paper_md = f
        break

# 读取图片分析
fig_result = paper_dir + '/figure_analysis_result.md'
try:
    with open(fig_result, 'r', encoding='utf-8') as f:
        fig_results = f.read()
    print(f"✅ 图片分析已加载 ({len(fig_results)} 字符)")
except:
    fig_results = "[图片分析未找到]"
    print("⚠️  图片分析未找到")

# 读取正文
try:
    with open(paper_md, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    title_match = re.search(r'^# (.+)$', content, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "Unknown"
    year_match = re.search(r'\((\d{4})\)', content)
    year = year_match.group(1) if year_match else "Unknown"
    text_snippet = content[:30000]
    print(f"✅ 论文: {title}")
except:
    text_snippet = "[文本未找到]"
    title = "Unknown"
    year = "Unknown"
    print("⚠️  正文读取失败")

framework = open(framework_path, 'r', encoding='utf-8').read()
obs_template = open(obs_template_path, 'r', encoding='utf-8').read()

output = f"""# Structured Literature Note Generation

## Paper Information
- **Title**: {title}
- **Year**: {year}

## Extracted PDF Content
```markdown
{text_snippet}
[... 完整内容见原始 PDF ...]
```

---

{framework}

---

## 🖼️ Figure-by-Figure Deep Analysis（辅助理解用，非独立分析）

**用途说明**：以下为论文各 Figure 的结构化解读，作为理解论文的辅助参考材料。在撰写笔记时，请将图片分析结果与正文逻辑结合使用。

{fig_results}

---

{obs_template}
"""

with open(paper_dir + '/final_prompt.md', 'w', encoding='utf-8') as f:
    f.write(output)
print(f"✅ final_prompt.md 已生成 ({len(output)} 字符)")

EOF3

# Step 4: 发送给 Claude Opus 4
echo ""
echo ">>> Step 4: 发送给 Claude Opus 4"

python3 - << 'EOF4'
import json, urllib.request, urllib.error

paper_dir = "/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation"

# 读取增强框架
with open(paper_dir + '/prompt_enhanced.md', 'r', encoding='utf-8') as f:
    enhanced_prompt = f.read()

# 读取图片分析
with open(paper_dir + '/figure_analysis_result.md', 'r', encoding='utf-8') as f:
    fig_results = f.read()

# 读取 Obsidian 模板
with open("/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit/templates/obsidian_template.md", 'r', encoding='utf-8') as f:
    obs_template = f.read()

# 构建 prompt：增强框架头部 + 图片分析 + 模板
template_pos = enhanced_prompt.find("## Template to Follow")
if template_pos > 0:
    enhanced_head = enhanced_prompt[:template_pos]
else:
    enhanced_head = enhanced_prompt[:5000]

prompt_text = (enhanced_head + "\n\n## 🖼️ 完整图片分析结果\n\n" +
                fig_results + "\n\n" + obs_template)

print(f"Prompt 长度: {len(prompt_text)} 字符")

payload = json.dumps({
    "model": "claude-opus-4-6",
    "messages": [{"role": "user", "content": prompt_text}],
    "max_tokens": 16384,
    "stream": False
}).encode("utf-8")

req = urllib.request.Request(
    "http://1.95.142.151:3000/v1/chat/completions",
    data=payload,
    headers={
        "Authorization": "Bearer sk-JNnrFZlQG3e8KN67CVuP1kCizUQYNtjFVi6ck7HWSE94KOFI",
        "Content-Type": "application/json"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(req, timeout=180) as resp:
        result = json.loads(resp.read())
        raw_content = result["choices"][0]["message"]["content"]
        print(f"✅ Claude 回复已收到 ({len(raw_content)} 字符)")
        
        with open(paper_dir + '/literature_note_raw.md', 'w', encoding='utf-8') as f:
            f.write(raw_content)
        print(f"✅ 原始回复已保存: literature_note_raw.md")

except urllib.error.HTTPError as e:
    print(f"❌ HTTP {e.code}: {e.read().decode()}")
except Exception as e:
    print(f"❌ 错误: {e}")

EOF4

echo ""
echo "========== 完成 =========="
echo "输出文件："
echo "  - ${PAPER_DIR}/prompt_enhanced.md     (增强框架)"
echo "  - ${PAPER_DIR}/final_prompt.md        (综合prompt)"
echo "  - ${PAPER_DIR}/literature_note_raw.md (Claude原始回复)"
echo ""
echo "✅ 全部完成！"
