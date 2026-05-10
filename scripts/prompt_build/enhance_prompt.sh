#!/bin/bash
# enhance_prompt.sh
# 用途：将 phd-deepread 生成的原始 prompt.md 自动增强
#       1. 替换图片占位符
#       2. 注入用户分析框架
# 用法：./enhance_prompt.sh "<论文目录路径>"

PAPER_DIR="$1"
WORK_DIR="/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
FRAMEWORK="${WORK_DIR}/templates/analysis_framework.md"
CUSTOM_OBS_TEMPLATE="${WORK_DIR}/templates/obsidian_template.md"

if [ -z "$PAPER_DIR" ]; then
    echo "用法: $0 <论文目录路径>"
    exit 1
fi

ORIGINAL_PROMPT="${PAPER_DIR}/prompt.md"
BACKUP_PROMPT="${PAPER_DIR}/prompt.md.bak"

if [ ! -f "$ORIGINAL_PROMPT" ]; then
    echo "❌ 未找到原始 prompt.md: ${ORIGINAL_PROMPT}"
    exit 1
fi

# 备份原始
cp "$ORIGINAL_PROMPT" "$BACKUP_PROMPT"
echo "✅ 备份原始 prompt.md -> prompt.md.bak"

# 注入用户框架和模板
python3 << PYEOF
import re

paper_dir = "$PAPER_DIR"
framework_path = "$FRAMEWORK"
obs_template_path = "$CUSTOM_OBS_TEMPLATE"

# 读取原始 prompt
with open(f"{paper_dir}/prompt.md", 'r', encoding='utf-8') as f:
    original = f.read()

# 读取用户框架
with open(framework_path, 'r', encoding='utf-8') as f:
    framework = f.read()

# 读取 Obsidian 模板（只需要后半部分 .clauderules）
with open(obs_template_path, 'r', encoding='utf-8') as f:
    obs_template = f.read()

# 找到 ## Instructions 的位置，后面替换成用户版本
# 原始模板在 "## Instructions" 之后有完整的 .clauderules

# 替换图片占位符
placeholder = "[此处待单独运行图片解析 prompt 补充细节]"
enhanced = original.replace(
    placeholder,
    "## 🖼️ Figure-by-Figure Deep Analysis\n\n[运行 MiniMax 图片分析后，此处由 figure_analysis_result.md 自动注入]\n\n---\n\n## 📋 用户增强框架（5步深度解读）\n\n" + framework
)

# 替换 Obsidian 模板部分（在 ## Instructions 之后）
# 找到 "## Instructions" 并用用户增强版本替换后面的内容
instructions_match = re.search(r'(## Instructions\n)', enhanced)
if instructions_match:
    split_point = instructions_match.end()
    enhanced = enhanced[:split_point] + "\n[用户增强模板已自动注入 - 见上方 🖼️ Figure-by-Figure Deep Analysis]\n\n" + obs_template.split("## Instructions")[1]
else:
    # 如果找不到，追加到末尾
    enhanced += "\n\n---\n\n## 用户增强内容\n\n" + framework + "\n\n" + obs_template

# 保存增强版
output_path = f"{paper_dir}/prompt_enhanced.md"
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(enhanced)

print(f"✅ 增强版 prompt 已生成: {output_path}")
print(f"   大小: {len(enhanced)} 字符")

PYEOF
