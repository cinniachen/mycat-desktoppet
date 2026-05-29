#!/usr/bin/env python3
"""
傲娇黑靴果 · 桌面宠物 v5.9
Pure PyObjC Cocoa — macOS native transparent window.
NSWindow + PetView (NSView subclass with mouse events) + NSImageView + NSTimer.

v5.9: 替换歪头帧（5帧体型统一），idle 改单帧静态.
v5.8: 默认状态切回 idle，修复呼吸浮动累积漂移（锚定 base_x/base_y）.
v5.7: 默认主状态从 idle 改为 hop，果果持续蹦跶.
v5.6: 兼容 py2app 打包 — 资源路径自动适配开发/打包模式.
"""
import sys
import math, random, time, os

# ── 资源路径：兼容开发模式 & py2app 打包模式 ──
def resource_path(relative_path):
    """返回资源的绝对路径，兼容开发模式和 py2app 打包模式。"""
    if hasattr(sys, '_MEIPASS'):
        # Nuitka 打包（如有使用）
        base = sys._MEIPASS
    elif os.path.dirname(sys.executable).endswith('Contents/MacOS'):
        # py2app 打包后：sys.executable = .../Contents/MacOS/guoguo_pet
        base = os.path.join(os.path.dirname(sys.executable), '..', 'Resources')
        base = os.path.abspath(base)
    else:
        # 开发模式：脚本所在目录
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path)

ASSETS_DIR = resource_path(os.path.join('assets', 'transparent'))

from Cocoa import (
    NSApplication, NSWindow, NSView, NSImageView, NSImage,
    NSTextField, NSMenu, NSMenuItem,
    NSBorderlessWindowMask, NSFloatingWindowLevel, NSScreen,
    NSMakeRect, NSBackingStoreBuffered, NSImageScaleProportionallyUpOrDown,
    NSColor, NSFont, NSPoint, NSTimer,
    NSApplicationActivationPolicyAccessory,
)
import objc

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(SCRIPT_DIR, "assets", "transparent")

WIN_W, WIN_H = 180, 240
TICK_MS = 50

FRAME_GROUPS = {
    "idle":    ["idle_f1.png"],  # 单帧静态 — v5.9
    "sleep":   ["sleep_f1.png", "sleep_f2.png", "sleep_f3.png"],
    "poke":    ["poke_f1.png", "poke_f2.png", "poke_f3.png"],
    "tilt":    ["tilt_f1.png", "tilt_f2.png", "tilt_f3.png", "tilt_f4.png", "tilt_f5.png"],
    "hop":     ["hop_f1.png", "hop_f2.png", "hop_f3.png", "hop_f4.png", "hop_f5.png", "hop_f6.png"],
    "stretch": ["stretch_f1.png", "stretch_f2.png", "stretch_f3.png", "stretch_f4.png", "stretch_f5.png"],
}

IDLE_PHRASES = [
    "哼，我才不是在等你呢。",
    "戳我干嘛？手痒啊？",
    "看什么看，没见过这么帅的猫？",
    "这个家没我早散了。",
    "喂，该休息一下了吧。",
    "（假装没看见你）",
    "喵？你叫我？...算了。",
    "今天的我依然很帅。",
    "黑靴子穿好，准备出门！",
]

HOURLY_PHRASES = {
    0: "这么晚了还不睡？果果都困了喵…",
    6: "早安！果果比你起得早，哼。",
    7: "早上七点，速速起床！",
    8: "八点了，上班要迟到啦！",
    9: "九点，开始干活喵～",
    12: "十二点！午饭时间！果果也饿了。",
    15: "三点，下午茶时间！",
    18: "六点啦！下班下班！",
    21: "九点，夜深了…",
    23: "十一点，再不睡果果要生气了！",
}


class PetView(NSView):
    """Custom NSView that forwards mouse events to the GuoguoPet instance."""

    def initWithFrame_(self, frame):
        self = objc.super(PetView, self).initWithFrame_(frame)
        if self is None:
            return None
        self.pet = None
        return self

    def mouseDown_(self, event):
        if self.pet:
            self.pet._on_mouse_down(event)

    def mouseDragged_(self, event):
        if self.pet:
            self.pet._on_mouse_drag(event)

    def mouseUp_(self, event):
        if self.pet:
            self.pet._on_mouse_up(event)

    def rightMouseDown_(self, event):
        if self.pet:
            self.pet._on_right_click(event)

    def acceptsFirstResponder(self):
        return True


class GuoguoPet:
    def __init__(self):
        self.app = NSApplication.sharedApplication()
        self.app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)

        screen = NSScreen.mainScreen()
        sf = screen.frame()
        self.scr_w = sf.size.width
        self.scr_h = sf.size.height

        # State
        self.state = "idle"
        self.frame_idx = 0
        self.tick = 0
        self.breath = random.random() * math.pi * 2
        self.next_frame = 0
        self.idle_next = 600  # 30s 后开始闲时事件
        self.wake_tick = -1
        self.speech_end = -1
        self.poke_end = -1
        self.poke_f = 0
        self.hour_ck = 40
        self.drag = False
        self._hour_ok = False

        # Micro-animation state
        self.micro_type = None   # None | "tilt" | "hop" | "stretch"
        self.micro_tick = 0
        self.micro_total = 0

        # Load images
        self.imgs = {}
        for g, files in FRAME_GROUPS.items():
            arr = []
            for fn in files:
                p = os.path.join(ASSETS_DIR, fn)
                arr.append(NSImage.alloc().initWithContentsOfFile_(p))
            self.imgs[g] = arr

        # Window
        wx = self.scr_w - WIN_W - 30
        wy = 60
        self.base_x = wx   # 锚定位置，防止呼吸浮动累积漂移
        self.base_y = wy
        self.window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            NSMakeRect(wx, wy, WIN_W, WIN_H),
            NSBorderlessWindowMask, NSBackingStoreBuffered, False
        )
        self.window.setOpaque_(False)
        self.window.setBackgroundColor_(NSColor.clearColor())
        self.window.setHasShadow_(False)  # 关闭矩形阴影，改用 image layer shadow 跟随猫的形状
        self.window.setLevel_(NSFloatingWindowLevel + 2)
        self.window.setIgnoresMouseEvents_(False)
        self.window.setCollectionBehavior_(1 << 3)

        # Content view — custom PetView with mouse forwarding
        cv = PetView.alloc().initWithFrame_(NSMakeRect(0, 0, WIN_W, WIN_H))
        cv.pet = self
        cv.setWantsLayer_(True)
        self.window.setContentView_(cv)
        self.content_view = cv

        # Image view
        self.iv = NSImageView.alloc().initWithFrame_(NSMakeRect(0, 0, WIN_W, WIN_H))
        self.iv.setImageScaling_(NSImageScaleProportionallyUpOrDown)
        self.iv.setEditable_(False)
        cv.addSubview_(self.iv)

        # Image layer shadow — follows cat's alpha, not the window rectangle
        self.iv.setWantsLayer_(True)
        iv_layer = self.iv.layer()
        iv_layer.setShadowOpacity_(0.35)
        iv_layer.setShadowOffset_((0, -4))
        iv_layer.setShadowRadius_(10.0)

        # Speech
        self.speech = NSTextField.alloc().initWithFrame_(
            NSMakeRect(5, WIN_H - 38, WIN_W - 10, 33)
        )
        self.speech.setEditable_(False)
        self.speech.setBezeled_(False)
        self.speech.setDrawsBackground_(False)
        self.speech.setSelectable_(False)
        self.speech.setFont_(NSFont.fontWithName_size_("PingFang SC", 11.0))
        self.speech.setTextColor_(NSColor.whiteColor())
        self.speech.setStringValue_("")
        self.speech.setHidden_(True)
        cv.addSubview_(self.speech)

        # Show first frame
        self.iv.setImage_(self.imgs["idle"][0])

        # Timer
        self.timer = NSTimer.scheduledTimerWithTimeInterval_target_selector_userInfo_repeats_(
            TICK_MS / 1000.0, self, "tick:", None, True
        )

        # Show
        self.window.makeKeyAndOrderFront_(None)
        print(f"🐾 果果 v5.5 就位 ({wx:.0f},{wy:.0f})", flush=True)

    # --- Mouse ---

    def _on_mouse_down(self, event):
        self.drag = True
        loc = self.window.convertPointToScreen_(event.locationInWindow())
        o = self.window.frame().origin
        self._dox = loc.x - o.x
        self._doy = loc.y - o.y

    def _on_mouse_drag(self, event):
        if self.drag:
            loc = self.window.convertPointToScreen_(event.locationInWindow())
            nx = max(0, min(loc.x - self._dox, self.scr_w - WIN_W))
            ny = max(22, min(loc.y - self._doy, self.scr_h - WIN_H - 22))
            self.window.setFrameOrigin_(NSPoint(nx, ny))

    def _on_mouse_up(self, event):
        if self.drag:
            self.drag = False
            loc = self.window.convertPointToScreen_(event.locationInWindow())
            o = self.window.frame().origin
            self.base_x = o.x   # 同步锚点到新位置
            self.base_y = o.y
            if abs(loc.x - self._dox - o.x) < 5 and abs(loc.y - self._doy - o.y) < 5:
                self._poke()

    def _on_right_click(self, event):
        menu = NSMenu.alloc().initWithTitle_("")

        item = menu.addItemWithTitle_action_keyEquivalent_("戳一下", "pokeAction:", "")
        item.setTarget_(self)
        if self.state == "sleeping":
            item = menu.addItemWithTitle_action_keyEquivalent_("唤醒", "wakeAction:", "")
        else:
            item = menu.addItemWithTitle_action_keyEquivalent_("睡觉", "sleepAction:", "")
        item.setTarget_(self)
        menu.addItem_(NSMenuItem.separatorItem())
        item = menu.addItemWithTitle_action_keyEquivalent_("歪头", "tiltAction:", "")
        item.setTarget_(self)
        item = menu.addItemWithTitle_action_keyEquivalent_("蹦跶", "hopAction:", "")
        item.setTarget_(self)
        item = menu.addItemWithTitle_action_keyEquivalent_("伸懒腰", "stretchAction:", "")
        item.setTarget_(self)
        menu.addItem_(NSMenuItem.separatorItem())
        item = menu.addItemWithTitle_action_keyEquivalent_("现在几点", "timeAction:", "")
        item.setTarget_(self)
        menu.addItem_(NSMenuItem.separatorItem())
        item = menu.addItemWithTitle_action_keyEquivalent_("退出果果", "quitAction:", "")
        item.setTarget_(self)

        NSMenu.popUpContextMenu_withEvent_forView_(
            menu, event, self.content_view
        )

    def pokeAction_(self, s): self._poke()
    def wakeAction_(self, s):
        if self.state == "sleeping":
            self.state = "idle"; self.frame_idx = 0; self.wake_tick = -1
            self.idle_next = self.tick + random.randint(600, 1200)
            self.iv.setImage_(self.imgs["idle"][0])
            self._say("呼…睡醒了喵。", 50)

    def sleepAction_(self, s):
        if self.state != "sleeping": self._sleep()

    def tiltAction_(self, s):
        """右键 → 歪头"""
        if self.state == "sleeping": return
        self._end_micro_anim()
        self._start_micro_anim("tilt")

    def hopAction_(self, s):
        """右键 → 蹦跶"""
        if self.state == "sleeping": return
        self._end_micro_anim()
        self._start_micro_anim("hop")

    def stretchAction_(self, s):
        """右键 → 伸懒腰"""
        if self.state == "sleeping": return
        self._end_micro_anim()
        self._start_micro_anim("stretch")

    def timeAction_(self, s):
        now = time.localtime()
        self._say(f"现在是 {now.tm_hour}点{now.tm_min:02d}分喵。", 60)

    def quitAction_(self, s):
        NSApplication.sharedApplication().terminate_(None)

    # --- Actions ---

    def _poke(self):
        if self.state == "poke": return
        self._end_micro_anim()
        self.state = "poke"; self.poke_f = 0
        self.poke_end = self.tick + 20
        self.iv.setImage_(self.imgs["poke"][0])
        self._say("喵？！吓我一跳！", 40)

    def _sleep(self):
        self._end_micro_anim()
        self.state = "sleeping"; self.frame_idx = 0
        self.iv.setImage_(self.imgs["sleep"][0])
        self.wake_tick = self.tick + random.randint(600, 1800)
        self._say("zzZ…", 50)

    # --- Micro-Animations ---

    def _start_micro_anim(self, anim_type):
        """Start a micro-animation: tilt (head oscillation), hop (bounce), stretch (scale pulse)."""
        self.micro_type = anim_type
        self.micro_tick = 0
        if anim_type == "tilt":
            self.micro_total = 32   # 8+4+8+4+8 = 1.6s, 极值位停顿让人看清头偏
        elif anim_type == "hop":
            self.micro_total = 36   # 6帧 × 6ticks = ~1.8s (f1→f2→f3→f4→f5→f6)
        elif anim_type == "stretch":
            self.micro_total = 40   # 5帧 × 8ticks = ~2.0s，每帧停顿更长看清拉伸动作

    def _end_micro_anim(self):
        """Restore image view to normal after micro-animation."""
        if self.micro_type is None:
            return
        # Restore to current state (not hardcoded idle — may be hop now)
        self.iv.setFrame_(NSMakeRect(0, 0, WIN_W, WIN_H))
        self.iv.setImage_(self.imgs[self.state][0])
        self.micro_type = None
        self.micro_tick = 0
        self.micro_total = 0
        # Delay next idle event slightly to avoid chaining
        self.idle_next = self.tick + random.randint(300, 600)

    def _update_micro_anim(self):
        """Called each tick during a micro-animation."""
        if self.micro_type is None:
            return
        self.micro_tick += 1
        t = self.micro_tick
        total = self.micro_total

        if self.micro_type == "tilt":
            # 往返帧动画: 极值位停留更久，过渡位快速切换，模拟自然歪头
            # f2(左偏)8ticks → f3(过渡)4ticks → f4(右偏)8ticks → f3(过渡)4ticks → f2(左偏)8ticks
            TILT_KEYFRAMES = [
                (1, 8),   # f2: 头左偏, 停顿 0.4s 让人看清
                (2, 4),   # f3: 过渡, 快过
                (3, 8),   # f4: 头右偏, 停顿 0.4s
                (2, 4),   # f3: 过渡回
                (1, 8),   # f2: 回到左偏
            ]
            elapsed = 0
            for fi, dur in TILT_KEYFRAMES:
                if t < elapsed + dur:
                    self.iv.setImage_(self.imgs["tilt"][fi])
                    break
                elapsed += dur

        elif self.micro_type == "hop":
            # 帧动画: f1预备下蹲→f2起跳→f3最高点→f4下落→f5缓冲→f6站好
            # 每帧 6 ticks, 共 36 ticks (~1.8s)
            HOP_TICKS_PER_FRAME = 6
            frame_idx = min(t // HOP_TICKS_PER_FRAME, len(self.imgs["hop"]) - 1)
            self.iv.setImage_(self.imgs["hop"][frame_idx])

        elif self.micro_type == "stretch":
            # 帧动画: f1前爪伸出→f2深度拱背→f3打哈欠顶点→f4傲娇收回→f5坐正
            # 每帧 8 ticks, 共 40 ticks (~2.0s)，顿感更强
            STRETCH_TICKS_PER_FRAME = 8
            frame_idx = min(t // STRETCH_TICKS_PER_FRAME, len(self.imgs["stretch"]) - 1)
            self.iv.setImage_(self.imgs["stretch"][frame_idx])

        if t >= total:
            self._end_micro_anim()

    def _say(self, msg, ticks=60):
        self.speech.setStringValue_(msg)
        self.speech.setHidden_(False)
        self.speech_end = self.tick + ticks

    # --- Main Loop ---

    def tick_(self, _timer=None):
        self.tick += 1

        # Frame animation (skip for idle — now single frame static)
        if self.state not in ("poke", "idle") and self.tick >= self.next_frame:
            self.next_frame = self.tick + random.randint(10, 22)
            frames = self.imgs.get(self.state, [])
            if frames:
                self.frame_idx = (self.frame_idx + 1) % len(frames)
                self.iv.setImage_(frames[self.frame_idx])

        # Poke
        if self.state == "poke":
            if self.tick >= self.poke_end:
                self.state = "idle"; self.frame_idx = 0
                self.idle_next = self.tick + random.randint(600, 1200)
                self.iv.setImage_(self.imgs["idle"][0])
            elif self.tick % 3 == 0 and self.poke_f < 6:
                self.poke_f += 1
                self.iv.setImage_(self.imgs["poke"][(self.poke_f - 1) % 3])

        # Micro animation
        if self.micro_type is not None:
            self._update_micro_anim()

        # Breathing float — anchored to base_x/base_y, NOT cumulative
        if not self.drag and self.state == "idle" and self.micro_type is None:
            self.breath += 0.03
            bx = math.cos(self.breath * 0.7) * 0.5
            by = math.sin(self.breath) * 1.0
            self.window.setFrameOrigin_(NSPoint(self.base_x + bx, self.base_y + by))

        # Auto wake
        if self.state == "sleeping" and self.wake_tick > 0 and self.tick >= self.wake_tick:
            self.state = "idle"; self.frame_idx = 0
            self.idle_next = self.tick + random.randint(600, 1200)
            self.wake_tick = -1
            self.iv.setImage_(self.imgs["idle"][0])

        # Idle events
        if self.state == "idle" and self.micro_type is None and self.tick >= self.idle_next:
            self.idle_next = self.tick + random.randint(600, 1200)
            r = random.random()
            if r < 0.20:
                self._say(random.choice(IDLE_PHRASES), 60)
            elif r < 0.26:
                self._sleep()

        # Speech hide
        if self.speech_end > 0 and self.tick >= self.speech_end:
            self.speech.setHidden_(True)
            self.speech.setStringValue_("")
            self.speech_end = -1

        # Hourly
        self.hour_ck -= 1
        if self.hour_ck <= 0:
            self.hour_ck = 40
            now = time.localtime()
            if now.tm_min == 0:
                if not self._hour_ok:
                    msg = HOURLY_PHRASES.get(now.tm_hour, f"现在是{now.tm_hour}点整喵～")
                    self._say(msg, 80)
                    self._hour_ok = True
            else:
                self._hour_ok = False

    def run(self):
        self.app.run()


if __name__ == "__main__":
    GuoguoPet().run()
