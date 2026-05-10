#!/bin/bash
# workflow.sh - 文献阅读统一入口
# 用法：./workflow.sh <论文目录>

PAPER_DIR="$1"
WORK_DIR="/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
SCRIPT_DIR="$WORK_DIR/scripts"

if [ -z "$PAPER_DIR" ]; then
    echo "用法：./workflow.sh <论文目录>"
    echo ""
    echo "示例：./workflow.sh \"/mnt/d/1-PhD_Research/deepread/Huang et al_2026\""
    exit 1
fi

echo "=========================================="
echo "📚 文献阅读工作流"
echo "=========================================="
echo "论文目录：$PAPER_DIR"
echo ""

# Step 0: 检查图片目录
IMAGES_DIR="$PAPER_DIR/images"
if [ -d "$IMAGES_DIR" ]; then
    echo "📷 检测到图片目录：$IMAGES_DIR"
    echo ""
    echo ">>> Step 0: 检查图片命名..."
    python3 "$SCRIPT_DIR/fig_rename/check_figures.py" "$IMAGES_DIR"
    
    if [ $? -ne 0 ]; then
        echo ""
        read -p "图片检查未通过，是否继续？(y/n)：" confirm
        if [ "$confirm" != "y" ]; then
            echo "已退出，请先修复图片命名问题"
            exit 1
        fi
    fi
    echo ""
fi

# Step 1: 选择处理方式
echo "=========================================="
echo "请选择处理方式："
echo ""
echo "  [1] 自己处理（先生成 final_prompt.md）"
echo "  [2] 交给老师（调用 vLLM API）"
echo "  [3] 自动模式（分 chunk 调用 API）"
echo ""
read -p "请选择 [1/2/3]： " choice
echo ""

case $choice in
    1)
        echo ">>> 步骤：生成 final_prompt.md"
        echo ""
        
        # Step 2a: 检查 prompt.md 是否存在
        if [ ! -f "$PAPER_DIR/prompt.md" ]; then
            echo "❌ 未找到 prompt.md，请先运行：phd-deepread extract <PDF路径>"
            exit 1
        fi
        echo "✅ prompt.md 存在"
        
        # Step 2b: 生成 prompt_enhanced.md
        echo ""
        echo ">>> 生成 prompt_enhanced.md..."
        bash "$SCRIPT_DIR/prompt_build/enhance_prompt.sh" "$PAPER_DIR"
        
        # Step 2c: 生成 final_prompt.md
        echo ""
        echo ">>> 生成 final_prompt.md..."
        bash "$SCRIPT_DIR/prompt_build/literature_synthesis.sh" "$PAPER_DIR"
        
        echo ""
        echo "=========================================="
        echo "✅ 完成！"
        echo "=========================================="
        echo "输出文件："
        echo "  - $PAPER_DIR/prompt_enhanced.md"
        echo "  - $PAPER_DIR/final_prompt.md"
        echo ""
        echo "请打开 final_prompt.md 复制内容到 Claude 进行分析"
        ;;
        
    2)
        echo ">>> 交给老师处理（vLLM API）..."
        echo ""
        bash "$SCRIPT_DIR/prompt_build/literature_full_synthesis.sh" "$PAPER_DIR"
        ;;
        
    3)
        echo ">>> 自动模式（分 chunk 调用 API）..."
        echo ""
        
        # 先生成 final_prompt
        if [ ! -f "$PAPER_DIR/prompt.md" ]; then
            echo "❌ 未找到 prompt.md"
            exit 1
        fi
        bash "$SCRIPT_DIR/prompt_build/literature_synthesis.sh" "$PAPER_DIR"
        
        # 然后分 chunk 调用
        echo ""
        echo ">>> 分 chunk 调用 API..."
        python3 "$SCRIPT_DIR/generate/import_prompt.py"
        ;;
        
    *)
        echo "❌ 无效选择，请输入 1、2 或 3"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
