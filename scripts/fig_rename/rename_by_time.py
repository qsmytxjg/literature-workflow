#!/usr/bin/env python3
from pathlib import Path

img_dir = Path("/mnt/d/1-PhD_Research/deepread/Huang et al_2026_IRES–cargo interplay structurally modulates circular RNA translation/images")
images = sorted(img_dir.glob("*.png"), key=lambda x: x.stat().st_mtime)

for i, img in enumerate(images, 1):
    new_name = f"{i}.png"
    print(f"{img.name} -> {new_name}")
    img.rename(img_dir / new_name)

print(f"\n✅ 完成！共 {len(images)} 张图片")