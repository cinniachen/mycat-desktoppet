# 🐱 MyCat Desktop Pet

> 用你自己的猫，做一个 macOS 桌面宠物。

一只傲娇的银灰英短虎斑猫，黑靴特征，在你的桌面上呼吸、蹦跶、歪头、伸懒腰。右键菜单互动，整点报时，拖到哪里待在哪里。

---

## ✨ 效果预览

| 状态 | 说明 |
|------|------|
| 😴 **Idle** | 安静站姿，微微呼吸浮动 |
| 💤 **Sleep** | 蜷缩打盹，ZZz 飘起 |
| 👆 **Poke** | 被戳一下，受惊弹起 |
| 🐾 **Tilt** | 歪头杀，左摇右晃 |
| 🦘 **Hop** | 原地蹦跶，6帧流畅跳跃 |
| 🙆 **Stretch** | 伸懒腰打哈欠，全套猫式拉伸 |

---

## 🚀 快速开始

### 环境要求

- macOS 12+
- Python 3.12+（系统自带即可）
- PyObjC（系统 Python 3.12 自带）

### 开发模式运行

```bash
cd desktop-pet
python3 guoguo_pet.py
```

### 打包为 .app（推荐）

```bash
# 安装 py2app
pip3 install py2app

# 打包
python3 setup.py py2app

# 输出在 dist/果果桌面宠物.app
# 拖到 /Applications 就能用
open dist/果果桌面宠物.app
```

---

## 🎨 制作你自己的桌面猫

核心思路：**用 AI 生成统一风格的 PNG 帧图 → 放到 assets/transparent/ → 代码自动加载**。

### 你需要生成以下帧图

全部放在 `assets/transparent/` 目录，**透明背景 PNG，300×343 像素**：

| 动画 | 帧数 | 文件名 | 说明 |
|------|------|--------|------|
| **Idle 空闲** | 1帧 | `idle_f1.png` | 标准站姿，正面，傲娇表情 |
| **Sleep 睡觉** | 3帧 | `sleep_f1.png` `sleep_f2.png` `sleep_f3.png` | 闭眼 → 微蜷 → 深睡蜷缩 |
| **Poke 被戳** | 3帧 | `poke_f1.png` `poke_f2.png` `poke_f3.png` | 正常 → 受惊弹起 → 稍回落 |
| **Tilt 歪头** | 5帧 | `tilt_f1.png` `tilt_f2.png` `tilt_f3.png` `tilt_f4.png` `tilt_f5.png` | **左侧歪头** → 回正 → **右侧歪头** → 回正 → 再左歪 |
| **Hop 蹦跶** | 6帧 | `hop_f1.png` `hop_f2.png` `hop_f3.png` `hop_f4.png` `hop_f5.png` `hop_f6.png` | 预备下蹲 → 发力起跳 → 跳到最高 → 开始下落 → 落地缓冲 → 回弹站好 |
| **Stretch 伸懒腰** | 5帧 | `stretch_f1.png` `stretch_f2.png` `stretch_f3.png` `stretch_f4.png` `stretch_f5.png` | 前爪前伸 → 弓背拉长 → 打哈欠顶点 → 傲娇收回 → 恢复坐姿 |

### ⚡ 关键规则

1. **角色一致性**：所有帧的主角必须长一样 — 毛色、花纹、体型、比例完全一致
2. **帧间连贯**：相邻帧只有姿势微调，其余像素不变。可以用同一张底图，只修改身体部位
3. **透明背景**：必须 PNG 透明通道。如果你的 AI 工具不支持，用 `rembg` 抠除
4. **画布统一**：所有帧 300×343px，角色居中、底部对齐
5. **命名严格**：文件名必须和上表一致，差一个字符都不行

### 🛠 工具推荐

- **AI 生图**：Midjourney / DALL·E / Stable Diffusion → 生成后手动调一致性
- **背景抠除**：[rembg](https://github.com/danielgatis/rembg) — `pip install rembg`
- **帧间对齐**：Photoshop / Figma — 用参考线确保每帧角色位置一致

---

## 🧩 项目结构

```
desktop-pet/
├── guoguo_pet.py          # 主程序（PyObjC macOS 原生）
├── setup.py               # py2app 打包配置
├── build_icon.py           # 生成 .icns 图标（可选）
├── rembg_stretch.py        # rembg 批量抠图工具（可选）
├── prompts.txt             # AI 生图提示词（可直接用）
├── assets/
│   └── transparent/        # ← 你的帧图放这里
│       ├── idle_f1.png
│       ├── sleep_f1~f3.png
│       ├── poke_f1~f3.png
│       ├── tilt_f1~f5.png
│       ├── hop_f1~f6.png
│       └── stretch_f1~f5.png
├── main.js                 # Electron 版主进程（可选）
├── preload.js              # Electron preload
├── pet.html                # 网页版界面（可选）
├── pet.js                  # 网页版脚本（可选）
└── package.json            # Electron 依赖配置（可选）
```

---

## 🎮 操作指南

| 操作 | 效果 |
|------|------|
| **右键点击** | 弹出菜单：蹦跶 / 歪头 / 抻懒腰 / 睡觉 / 戳一下 / 退出 |
| **拖拽** | 把果果拖到桌面任意位置 |
| **不管它** | 30秒后随机说话，60秒后自动歪头/蹦跶，偶尔自己睡着 |
| **整点** | 整点时自动报时 |

---

## 🔧 自定义

### 换角色
1. 按上面的帧图清单生成新猫的帧图
2. 替换 `assets/transparent/` 里的 PNG
3. 修改 `guoguo_pet.py` 里的台词（搜索 `CUTES` 和 `SLEEP_CUTES`）

### 换台词
```python
# 在 guoguo_pet.py 中搜索这些数组，改成你想要的：
CUTES = [          # 闲时随机台词
    "哼，才不是在看你。",
    ...
]
SLEEP_CUTES = [    # 睡觉台词
    "Zzz…别吵…",
    ...
]
```

### 换图标
```bash
# 把 build_icon.py 里的 INPUT_PATH 改成你的 idle_f1.png，然后：
python3 build_icon.py
# 会在当前目录生成 guoguo.icns
```

---

## 📄 License

MIT — 随便改，随便玩。做出了好玩的记得 @ 我 😸

---

## 🙋 FAQ

**Q: 为什么果果不动？**
A: 检查 `assets/transparent/` 里的帧图数量是否对上（见上方帧图清单）。

**Q: 怎么让果果开机自启？**
A: 系统设置 → 通用 → 登录项与扩展 → 添加 `果果桌面宠物.app`。

**Q: 我能用 Electron 版吗？**
A: `npm install && npm start` 即可，但功能比 PyObjC 版少（只有 SVG 猫，无帧动画）。

**Q: 帧图背景不透明怎么办？**
A: 用 rembg 抠：`pip install rembg && python3 -c "from rembg import remove; from PIL import Image; ..."`，或者看 `rembg_stretch.py` 脚本的写法。
