#!/bin/bash
# literature_synthesis.sh
# 用途：组装 final_synthesis_prompt
# 用法：./literature_synthesis.sh "<论文目录路径>"

PAPER_DIR="$1"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PY_SCRIPT="${SCRIPT_DIR}/literature_synthesis_v2.py"

if [ -z "$PAPER_DIR" ]; then
    echo "用法: $0 <论文目录路径>"
    exit 1
fi

echo ">>> 生成综合 Prompt"
echo "论文目录: ${PAPER_DIR}"

python3 "$PY_SCRIPT" "$PAPER_DIR"

echo ""
echo "========== 完成 =========="
