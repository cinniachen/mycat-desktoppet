#!/usr/bin/env python3
"""抠除抻懒腰帧的背景，输出 stretch_f1~f5.png 到 assets/transparent/"""
import os
from PIL import Image
from rembg import remove

SRC_DIR = "/Users/cc/Downloads/抻懒腰"
DST_DIR = os.path.join(os.path.dirname(__file__), "assets", "transparent")

FILES = [
    ("Image 23.png", "stretch_f1.png"),
    ("Image 24.png", "stretch_f2.png"),
    ("Image 25.png", "stretch_f3.png"),
    ("Image 26.png", "stretch_f4.png"),
    ("Image 27.png", "stretch_f5.png"),
]

os.makedirs(DST_DIR, exist_ok=True)

for src_name, dst_name in FILES:
    src = os.path.join(SRC_DIR, src_name)
    dst = os.path.join(DST_DIR, dst_name)
    print(f"Processing {src_name} → {dst_name} ...", end=" ", flush=True)
    with open(src, "rb") as f:
        data = f.read()
    result = remove(data)
    img = Image.open(__import__("io").BytesIO(result)).convert("RGBA")
    img.save(dst, "PNG")
    # 透明度检查
    pixels = list(img.getdata())
    transparent = sum(1 for p in pixels if p[3] < 128)
    total = len(pixels)
    print(f"OK — 透明像素 {transparent/total*100:.1f}%")

print("全部完成！")
