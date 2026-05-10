#!/usr/bin/env python3
"""
rename_figures_v3.py - 交互式分组重命名（用户只需命名 1.jpeg 2.jpeg...）
"""

import argparse
from pathlib import Path

def interactive_rename(directory: Path):
    image_extensions = {".jpeg", ".jpg", ".png"}
    images = sorted([f for f in directory.iterdir() 
                     if f.stem.isdigit() and f.suffix.lower() in image_extensions])
    
    if not images:
        print("✅ 目录中没有需要重命名的图片（必须是 1.jpeg、2.jpeg… 格式）")
        return

    print(f"📁 检测到 {len(images)} 张图片（按顺序：1 → {len(images)}）")
    print(" 请按论文中实际出现的顺序输入分组信息\n")

    # 正文大图
    try:
        main_figs = int(input("正文有多少张大图 (Fig1、Fig2...)？ "))
        current_idx = 0

        for fig_num in range(1, main_figs + 1):
            sub = int(input(f" Fig{fig_num} 有多少个子图？ "))
            for s in range(sub):
                if current_idx >= len(images):
                    print("⚠️ 图片数量不足！")
                    return
                old = images[current_idx]
                suffix = chr(ord('a') + s) if sub > 1 else ""
                new_name = f"Fig_{fig_num}{suffix}{old.suffix}"
                new_path = directory / new_name
                old.rename(new_path)
                print(f" ✅ {old.name} → {new_name}")
                current_idx += 1
    except ValueError:
        print("❌ 输入必须是数字，请重新运行")
        return

    # 补充图
    supp_input = input("\n有没有补充图 (y/n)？ ").lower().strip()
    if supp_input == "y":
        try:
            supp_groups = int(input("补充材料有多少组 (S1、S2...)？ "))
            for s_num in range(1, supp_groups + 1):
                sub = int(input(f" S{s_num} 有多少个子图？ "))
                for s in range(sub):
                    if current_idx >= len(images):
                        print("⚠️ 图片数量不足！")
                        return
                    old = images[current_idx]
                    suffix = chr(ord('a') + s) if sub > 1 else ""
                    new_name = f"Supp_Fig_S{s_num}{suffix}{old.suffix}"
                    new_path = directory / new_name
                    old.rename(new_path)
                    print(f" ✅ {old.name} → {new_name}")
                    current_idx += 1
        except ValueError:
            print("❌ 输入必须是数字")

    if current_idx < len(images):
        print(f"⚠️ 还有 {len(images) - current_idx} 张图片未处理（可能是未分组的）")
    print("\n🎉 重命名完成！现在目录里是标准 Fig_1a.jpeg、Supp_Fig_S1a.jpeg 格式")
    print(" 可直接复制文件名列表到图片专用 prompt 里循环解读。")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", help="提取目录路径")
    args = parser.parse_args()
    interactive_rename(Path(args.directory))