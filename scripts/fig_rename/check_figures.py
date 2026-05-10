#!/usr/bin/env python3
"""
check_figures.py - 检查图片命名是否有问题
用法：python3 check_figures.py <图片目录>
"""

import os
import sys
from pathlib import Path
from datetime import datetime


def check_figures(directory: Path):
    image_extensions = {".png", ".jpg", ".jpeg", ".PNG", ".JPG", ".JPEG"}
    
    # 获取所有图片
    images = sorted([f for f in directory.iterdir() 
                     if f.suffix.lower() in image_extensions],
                    key=lambda x: int(x.stem) if x.stem.isdigit() else 0)
    
    if not images:
        print(f"❌ 目录中没有找到图片：{directory}")
        return False
    
    print(f"📁 目录：{directory}")
    print(f"📊 检测到 {len(images)} 张图片\n")
    
    issues = []
    warnings = []
    
    # 检查1: 序号格式
    numeric_images = [f for f in images if f.stem.isdigit()]
    non_numeric_images = [f for f in images if not f.stem.isdigit()]
    
    if non_numeric_images:
        print(f"⚠️  发现 {len(non_numeric_images)} 张非序号格式图片：")
        for img in non_numeric_images[:5]:
            print(f"   - {img.name}")
        if len(non_numeric_images) > 5:
            print(f"   ... 还有 {len(non_numeric_images) - 5} 张")
        print("   提示：建议先运行 rename_by_time.py 或手动重命名为 1.png, 2.png...\n")
        issues.append("部分图片不是序号格式")
    
    # 检查2: 序号连续性
    if numeric_images:
        nums = sorted([int(f.stem) for f in numeric_images])
        expected = list(range(1, len(numeric_images) + 1))
        missing = set(expected) - set(nums)
        
        if missing:
            print(f"❌ 序号不连续，缺少：{sorted(missing)}")
            issues.append("序号不连续")
        else:
            print(f"✅ 序号连续完整（1 → {len(numeric_images)}）")
    
    # 检查3: 时间顺序 vs 数字顺序
    if numeric_images:
        time_order = sorted(numeric_images, key=lambda x: x.stat().st_mtime)
        num_order = sorted(numeric_images, key=lambda x: int(x.stem))
        
        if time_order != num_order:
            print(f"\n⚠️  时间顺序与数字顺序冲突：")
            for i, (t, n) in enumerate(zip(time_order, num_order)):
                if t != n:
                    t_time = datetime.fromtimestamp(t.stat().st_mtime).strftime("%H:%M:%S")
                    n_time = datetime.fromtimestamp(n.stat().st_mtime).strftime("%H:%M:%S")
                    print(f"   第{i+1}张：数字顺序={n.name} (创建:{n_time}) vs 时间顺序={t.name} (创建:{t_time})")
            warnings.append("时间顺序与数字顺序不一致，请确认图片顺序是否正确")
        else:
            print(f"✅ 时间顺序与数字顺序一致")
    
    # 检查4: 扩展名
    extensions = set(f.suffix.lower() for f in images)
    if len(extensions) > 1:
        print(f"\nℹ️  扩展名：{extensions}（混用无影响，已处理）")
    else:
        print(f"✅ 扩展名统一：{list(extensions)[0]}")
    
    # 总结
    print("\n" + "="*50)
    if issues:
        print("❌ 发现问题：")
        for issue in issues:
            print(f"   - {issue}")
        print("\n请修复后再继续")
        return False
    elif warnings:
        print("⚠️  警告（可继续）：")
        for w in warnings:
            print(f"   - {w}")
        print("\n如确认无误，可继续执行下一步")
        return True
    else:
        print("✅ 所有检查通过，图片命名正确！")
        return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：python3 check_figures.py <图片目录>")
        sys.exit(1)
    
    directory = Path(sys.argv[1])
    if not directory.exists():
        print(f"❌ 目录不存在：{directory}")
        sys.exit(1)
    
    ok = check_figures(directory)
    sys.exit(0 if ok else 1)
