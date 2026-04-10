#!/bin/bash
# lit_workflow.sh - 文献阅读完整工作流
# 用法：./lit_workflow.sh "<论文PDF路径或目录>"

set -e

PAPER_INPUT="$1"
WORK_DIR="/mnt/d/AI_Assistants/OpenClaw_Master/workspace-lit"
SCRIPT_DIR="$WORK_DIR/scripts"
PAPER_DIR=""
DATE=$(date +%Y-%m-%d)

if [ -z "$PAPER_INPUT" ]; then
    echo "用法: ./lit_workflow.sh <论文PDF路径或目录>"
    exit 1
fi

echo "=========================================="
echo "📚 文献阅读完整工作流"
echo "=========================================="
echo "日期: $DATE"
echo ""

# ========== Step 1: 提取论文 ==========
echo ">>> Step 1: 提取论文文本"
echo ""

# 如果输入是PDF，找出输出目录
if [[ "$PAPER_INPUT" == *.pdf ]]; then
    PAPER_NAME=$(basename "$PAPER_INPUT" .pdf)
    OUTPUT_DIR="/mnt/d/1-PhD_Research/deepread/${PAPER_NAME}"
    mkdir -p "$OUTPUT_DIR"
    
    echo "PDF: $PAPER_INPUT"
    echo "输出目录: $OUTPUT_DIR"
    
    # 运行 phd-deepread extract
    echo ""
    echo "运行 phd-deepread extract..."
    cd "$WORK_DIR"
    phd-deepread extract "$PAPER_INPUT" -o "$OUTPUT_DIR" || {
        echo "⚠️  phd-deepread extract 失败，尝试手动创建目录结构"
    }
    
    PAPER_DIR="$OUTPUT_DIR"
else
    PAPER_DIR="$PAPER_INPUT"
    PAPER_NAME=$(basename "$PAPER_DIR")
fi

# 检查论文目录
if [ ! -d "$PAPER_DIR" ]; then
    echo "❌ 论文目录不存在: $PAPER_DIR"
    exit 1
fi

echo "✅ 论文目录: $PAPER_DIR"

# ========== Step 2: 检查图片目录 ==========
echo ""
echo ">>> Step 2: 检查图片"
echo ""

IMAGES_DIR="$PAPER_DIR/images"
IMAGINE_DIR="$PAPER_DIR/imagine"

# 检查 imagine 目录
if [ -d "$IMAGINE_DIR" ]; then
    IMG_COUNT=$(ls -1 "$IMAGINE_DIR" 2>/dev/null | wc -l)
    echo "📁 发现 imagine 目录: $IMAGINE_DIR"
    echo "📊 图片数量: $IMG_COUNT"
    
    if [ "$IMG_COUNT" -gt 0 ]; then
        echo ""
        echo "✅ 发现 $IMG_COUNT 张图片待处理"
        echo ""
        echo "请确认：这些图片是否已按正确顺序命名？"
        echo "   1.png, 2.png, 3.png... 格式"
        echo ""
        read -p "是否运行图片检查和重命名脚本？(y/n): " confirm
        if [ "$confirm" = "y" ]; then
            echo ""
            echo ">>> 运行图片检查..."
            python3 "$SCRIPT_DIR/fig_rename/check_figures.py" "$IMAGINE_DIR"
            
            echo ""
            read -p "是否运行交互式重命名？(y/n): " rename_confirm
            if [ "$rename_confirm" = "y" ]; then
                echo ""
                echo ">>> 运行交互式重命名..."
                python3 "$SCRIPT_DIR/fig_rename/rename_interactive.py" "$IMAGINE_DIR"
            fi
        fi
    else
        echo "⚠️  imagine 目录为空"
    fi
else
    echo "⚠️  未发现 imagine 目录"
    echo "   请将图片放入: $IMAGINE_DIR"
    echo ""
    echo "创建 imagine 目录？"
    read -p "(y/n): " create_imagine
    if [ "$create_imagine" = "y" ]; then
        mkdir -p "$IMAGINE_DIR"
        echo "✅ 已创建: $IMAGINE_DIR"
        echo "请将图片放入此目录，然后重新运行此脚本"
        exit 0
    fi
fi

# 移动/复制图片到 images 目录
if [ -d "$IMAGINE_DIR" ] && [ "$(ls -A "$IMAGINE_DIR" 2>/dev/null)" ]; then
    echo ""
    read -p "是否将图片复制到 images/ 目录？(y/n): " copy_confirm
    if [ "$copy_confirm" = "y" ]; then
        mkdir -p "$IMAGES_DIR"
        cp "$IMAGINE_DIR"/*.png "$IMAGINE_DIR"/*.jpg "$IMAGINE_DIR"/*.jpeg "$IMAGES_DIR/" 2>/dev/null || true
        echo "✅ 图片已复制到: $IMAGES_DIR"
    fi
fi

# ========== Step 3: 生成图片分析 ==========
echo ""
echo ">>> Step 3: 检查图片分析"
echo ""

if [ -f "$PAPER_DIR/figure_analysis_result.md" ]; then
    echo "✅ 图片分析结果已存在: figure_analysis_result.md"
    read -p "是否重新分析图片？(y/n): " reanalyze
    if [ "$reanalyze" != "y" ]; then
        echo "跳过图片分析，使用现有结果"
        USE_EXISTING_FIG=true
    else
        USE_EXISTING_FIG=false
    fi
else
    USE_EXISTING_FIG=false
fi

if [ "$USE_EXISTING_FIG" = "false" ]; then
    # 检查图片是否存在
    if [ -d "$IMAGES_DIR" ]; then
        FIG_COUNT=$(ls -1 "$IMAGES_DIR"/Fig_*.png 2>/dev/null | wc -l)
        if [ "$FIG_COUNT" -gt 0 ]; then
            echo "📊 发现 $FIG_COUNT 张图片待分析"
            echo ""
            echo "图片分析需要使用 MiniMax-M2.7 的 image 工具"
            echo ""
            echo "分析命令示例："
            echo "  读取 $SCRIPT_DIR/prompt_build/figure_analysis_prompt.md"
            echo "  然后用 MiniMax-M2.7 逐张分析图片"
            echo ""
            echo "或者我可以生成图片分析 prompt，你手动运行"
            read -p "是否生成图片分析 prompt？(y/n): " gen_prompt
            if [ "$gen_prompt" = "y" ]; then
                # 生成图片分析 prompt
                python3 << EOF
import os

paper_dir = """$PAPER_DIR"""
images_dir = """$IMAGES_DIR"""

# 获取图片列表
images = sorted([f for f in os.listdir(images_dir) 
                  if f.endswith('.png') and f.startswith('Fig_')],
                 key=lambda x: (len(x), x))

# 生成 prompt
prompt = """# Figure Analysis Prompt

## 图片列表

"""

for i, img in enumerate(images):
    prompt += f"- {img}\n"

prompt += f"""

## 分析框架

请用 MiniMax-M2.7 或支持 image 工具的模型分析每张图片：

### 分析格式

\`\`\`
### 📷 Fig_X.png → 类型: [QUANT|STRUCT|FLOW|GEL|HEAT|MICRO|SEQ|PHYLO|TABLE|COMBO|OTHER]

**详细分析**：

1. **关键元素**：
   - [列出图片中的关键信息]

2. **数据解读**：
   - [解读图表数据、柱子含义、统计显著性等]

3. **核心发现**：
   - [这张图最核心的结论是什么]

📌 **Figure角色**：[这张图在论文中的作用]
🔗 **关联图片**：[与其他图的关联]
💡 **一句话总结**：[核心信息]
\`\`\`

## 输出要求

1. 逐张分析每张图片
2. 输出保存到 `{paper_dir}/figure_analysis_result.md`
3. 使用上述格式

"""

output_path = os.path.join(paper_dir, "figure_analysis_prompt.md")
with open(output_path, 'w', encoding='utf-8') as f:
    f.write(prompt)
print(f"✅ 图片分析 prompt 已生成: {output_path}")
EOF
            fi
        else
            echo "⚠️  images 目录中没有 Fig_*.png 格式的图片"
        fi
    else
        echo "⚠️  未发现 images 目录"
    fi
fi

# ========== Step 4: 询问生成 final_prompt ==========
echo ""
echo ">>> Step 4: 生成 final_prompt.md"
echo ""
echo "请选择 final_prompt.md 的生成方式："
echo ""
echo "  [1] 自动生成 - 运行脚本生成（自动检测技术+更新知识库）"
echo "  [2] AI 生成 - 让我直接生成（我会读取论文内容来生成）"
echo "  [3] 跳过 - 先不生成，稍后再说"
echo ""
read -p "请选择 [1/2/3]: " choice
echo ""

case $choice in
    1)
        echo ">>> 自动生成 final_prompt.md..."
        cd "$WORK_DIR"
        bash "$SCRIPT_DIR/prompt_build/literature_synthesis.sh" "$PAPER_DIR"
        echo ""
        echo "✅ final_prompt.md 已生成"
        ;;
    2)
        echo ">>> AI 生成模式"
        echo ""
        echo "请将以下信息告诉我："
        echo "  1. 论文目录: $PAPER_DIR"
        echo "  2. 告诉我论文PDF或md文件的路径"
        echo "  我会读取内容并直接生成 final_prompt"
        ;;
    3)
        echo "跳过 final_prompt.md 生成"
        echo ""
        echo "稍后可手动运行："
        echo "  bash $SCRIPT_DIR/prompt_build/literature_synthesis.sh $PAPER_DIR"
        ;;
    *)
        echo "❌ 无效选择"
        exit 1
        ;;
esac

# ========== Step 6: 阅读复盘 Self-Assessment ==========
echo ""
echo ">>> Step 6: 阅读复盘 Self-Assessment"
echo ""
echo "请在生成笔记后，对照笔记完成以下自检（5项）："
echo ""
echo "  [ ] 我能向5岁小孩解释这篇论文的核心发现吗？"
echo "  [ ] 我能说清楚 Fig1 → FigN 的完整逻辑链吗？"
echo "  [ ] 我能列举论文中至少3个关键实验方法及其目的吗？"
echo "  [ ] 我能指出论文的一个主要局限性吗？"
echo "  [ ] 这篇论文对我的研究有什么直接关联？"
echo ""
echo "✅ 通过标准：至少 4/5 项通过才算完成阅读"
echo "   如有 ❌，返回对应 Section 重读，修正后再继续"
echo ""

# ========== Step 7: 总结 ==========
echo ""
echo "=========================================="
echo "✅ 工作流暂停"
echo "=========================================="
echo ""
echo "📋 当前状态："
echo "   论文目录: $PAPER_DIR"
[ -d "$IMAGES_DIR" ] && echo "   图片目录: $IMAGES_DIR"
[ -f "$PAPER_DIR/figure_analysis_result.md" ] && echo "   图片分析: ✅ 已完成"
[ -f "$PAPER_DIR/final_prompt.md" ] && echo "   Final Prompt: ✅ 已生成"
echo ""
echo "📝 下一步："
echo "   1. 如需图片分析 → 手动运行 MiniMax-M2.7 分析图片"
echo "   2. 生成笔记 → 发送 final_prompt.md 内容给我"
echo "   3. 我会生成带逻辑聚合的完整笔记（含阅读复盘 Section 6）"
echo "   4. 生成笔记后 → 完成上面的 Self-Assessment 自检"
echo ""
