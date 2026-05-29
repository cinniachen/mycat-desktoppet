#!/usr/bin/env python3
"""
生成果果.app 的简笔画风格 ICNS 图标。
从 idle_f1.png 提取猫猫剪影 → 生成所有尺寸 → 打包 .icns
"""
import os, subprocess, shutil
from PIL import Image, ImageFilter, ImageOps

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(SCRIPT_DIR, "assets", "transparent", "idle_f1.png")
ICONSET = os.path.join(SCRIPT_DIR, "guoguo.iconset")
ICNS = os.path.join(SCRIPT_DIR, "guoguo.icns")

# 图标尺寸（macOS iconset 要求）
ICON_SIZES = [16, 32, 128, 256, 512]
ICON_SIZES_2X = [32, 64, 256, 512]

def make_simplified_icon(img, size):
    """生成简笔画风格的猫猫图标"""
    # 1. 缩放到目标尺寸
    img = img.resize((size, size), Image.LANCZOS)

    # 2. 从 RGBA 中提取 alpha 通道作为蒙版
    r, g, b, a = img.split()

    # 3. 用 alpha 通道生成剪影（不透明区域 = 猫猫轮廓）
    silhouette = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    
    # 将 alpha > 128 的像素设为猫猫的颜色，其他透明
    pixels_main = img.load()
    pixels_sil = silhouette.load()
    for y in range(size):
        for x in range(size):
            _, _, _, alpha = pixels_main[x, y]
            if alpha > 80:
                # 保留原色但稍微加深，增加对比度
                r, g, b, _ = pixels_main[x, y]
                pixels_sil[x, y] = (r, g, b, 255)

    # 4. 轻微边缘检测，增加简笔感
    edges = silhouette.filter(ImageFilter.FIND_EDGES)
    edges = edges.filter(ImageFilter.SMOOTH)

    # 5. 在浅灰圆角背景上放置剪影
    bg = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    
    # 画圆角方形背景（macOS app icon 风格）
    from PIL import ImageDraw
    draw = ImageDraw.Draw(bg)
    corner = size // 5
    padding = size // 10
    draw.rounded_rectangle(
        [padding, padding, size - padding, size - padding],
        radius=corner,
        fill=(245, 242, 235, 255),   # 暖米色背景
        outline=None,
    )

    # 合成：背景 + 剪影
    result = Image.alpha_composite(bg, silhouette)
    
    # 6. 外发光效果（浅白描边）
    result = result.filter(ImageFilter.SMOOTH)
    
    return result


def main():
    print(f"🐱 源图: {SRC}")
    img = Image.open(SRC).convert("RGBA")
    print(f"   原始尺寸: {img.size}")

    # 清理旧文件
    if os.path.exists(ICONSET):
        shutil.rmtree(ICONSET)
    os.makedirs(ICONSET)

    # 生成各尺寸图标
    for size in ICON_SIZES:
        icon = make_simplified_icon(img, size)
        name = f"icon_{size}x{size}.png"
        path = os.path.join(ICONSET, name)
        icon.save(path, "PNG")
        print(f"   ✓ {name}")

        # 有 2x 的尺寸
        if size in [16, 32, 128, 256]:
            icon2x = make_simplified_icon(img, size * 2)
            name2x = f"icon_{size}x{size}@2x.png"
            path2x = os.path.join(ICONSET, name2x)
            icon2x.save(path2x, "PNG")
            print(f"   ✓ {name2x}")

    # 用 macOS iconutil 生成 .icns
    print(f"\n🔧 正在用 iconutil 打包...")
    result = subprocess.run(
        ["iconutil", "-c", "icns", ICONSET, "-o", ICNS],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        icns_size = os.path.getsize(ICNS)
        print(f"✅ 完成！guoguo.icns ({icns_size // 1024} KB)")
    else:
        print(f"❌ iconutil 失败: {result.stderr}")

    # 清理 iconset 中间文件夹
    shutil.rmtree(ICONSET)
    print(f"   已清理临时文件夹")


if __name__ == "__main__":
    main()
