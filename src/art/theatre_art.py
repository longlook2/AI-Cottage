"""连载短剧的银幕画面和海报。剧本里的一串字在这里变成像素画：先画场景，再请人和东西上场。
银幕只有 46×22，小人十来格高，要认得出来就靠帽子、衣服颜色和手里拿的东西。放映时才加载。"""
import math

from src.art.art import Pixels
from src.activities.plays import EPISODES, PLAYS

W, H = 46, 22
SKIN, INK, WHITE = "#f2c9a4", "#1b1526", "#fff4dc"
ROLL = 24  # 走位在前八秒里走完，之后只剩风雪、灯火在动
SCENES, CAST = {}, {}


def scene(fn):
    SCENES[fn.__name__] = fn
    return fn


def actor(fn):
    CAST[fn.__name__] = fn
    return fn


class Stage:
    def __init__(self, t, w=W, h=H):
        self.p, self.t, self.w, self.h = Pixels(w, h), t, w, h
        self.r, self.moving = self.p.rect, False

    def sky(self, *colors):
        n = len(colors)
        for i, c in enumerate(colors):
            a, b = self.h * i // n, self.h * (i + 1) // n
            self.r(0, a, self.w, b - a, c)

    def stars(self, n=18, low=22, drift=0):
        for i in range(n):
            x, y = (i * 17 + 3 - self.t // 3 * drift) % self.w, (i * 7 + i // 5) % low
            self.r(x, y, 1, 1, "#ffe9bd" if (i + self.t // 3) % 7 else "#8c9bff")

    def disc(self, x, y, n, c):
        for j in range(-n, n + 1):
            w = int(math.sqrt(max(0, n * n + n * .6 - j * j)))
            self.r(x - w, y + j, 2 * w + 1, 1, c)

    def glow(self, x, y, n, c):
        """一圈一圈的光，c 是不带透明度的颜色。"""
        for k in range(3):
            self.disc(x, y, max(1, n - k * n // 3), c + ("1c", "2c", "48")[k])

    def line(self, x, y, u, v, c):
        n = max(abs(x - u), abs(y - v), 1)
        for j in range(round(n) + 1):
            self.r(x + (u - x) * j / n, y + (v - y) * j / n, 1, 1, c)

    def rain(self, c="#9cc4e888"):
        for i in range(14):
            self.r((i * 13 - self.t * 2) % (W + 4) - 2, (i * 9 + self.t * 5) % (H + 3) - 2, 1, 3, c)

    def snow(self, n=16, wind=1):
        for i in range(n):
            self.r((i * 19 - self.t * wind + i % 3) % W, (i * 7 + self.t * (1 + i % 2)) % H, 1, 1, "#ffffff" if i % 3 else "#c8d8f4")

    def fog(self):
        for i in range(4):
            self.r((i * 21 + self.t // 2) % (W + 24) - 24, 5 + i * 4, 24, 3, "#c4cfdc50")

    def bubbles(self, x=None, n=6):
        for i in range(n):
            at = (x + i % 3 - 1) if x is not None else (i * 11 + 4) % W
            self.r(at, (i * 7 - self.t) % H, 1, 1, "#c8f4ffaa")

    def folk(self, x, y, coat, hair="#4a3240", face=1, hat="", trim=None):
        """十一格高的小人，脚底中线在 (x, y)。"""
        r, step = self.r, self.moving and self.t % 2
        r(x - 2 + step, y - 2, 2, 2, INK), r(x + 1 - step, y - 2, 2, 2, INK)
        r(x - 2, y - 6, 5, 4, coat), r(x - 2, y - 3, 5, 1, trim or coat)
        r(x - 2, y - 10, 5, 4, SKIN), r(x - 2, y - 11, 5, 2, hair), r(x - 2 if face > 0 else x + 2, y - 9, 1, 2, hair)
        for e in ((0, 2) if face > 0 else (-2, 0)):
            r(x + e, y - 8, 1, 1, "#c08a6c" if (self.t + x) % 17 == 0 else INK)  # 隔一会儿眨一下
        r(x + 3 * face, y - 5, 1, 3, coat), r(x + 3 * face, y - 3 + step, 1, 1, SKIN)
        if hat == "cap":
            r(x - 2, y - 12, 5, 2, trim), r(x - 2 if face < 0 else x, y - 10, 4, 1, INK)
        elif hat == "chef":
            r(x - 2, y - 12, 5, 2, WHITE), r(x - 3, y - 14, 7, 2, WHITE), r(x - 2, y - 11, 5, 1, "#d8c8b8")
        elif hat == "top":
            r(x - 3, y - 11, 7, 1, "#2c2444"), r(x - 2, y - 15, 5, 4, "#3c3260"), r(x - 2, y - 12, 5, 1, "#e85c74")
        elif hat == "hood":
            r(x - 3, y - 11, 7, 2, coat), r(x - 3, y - 10, 1, 4, coat), r(x + 3, y - 10, 1, 4, coat)
        elif hat == "bun":
            r(x - 1, y - 13, 3, 2, hair)

    def paper(self, x, y, w, h, c="#fff0cc", rows=0, ink="#9a7a68"):
        self.r(x + 1, y + 1, w, h, "#00000050"), self.r(x, y, w, h, c), self.r(x, y + h - 1, w, 1, "#00000018")
        for i in range(rows):
            self.r(x + 3, y + 3 + i * 3, w - 6 - (i * 5) % 6, 1, ink)


# ---------- 字 ----------

DIGITS = {"1": "010110010010111", "2": "110001010100111", "3": "110001010001110", "4": "101101111001001", "5": "111100110001110",
          "6": "011100111101111", "7": "111001010010010", "8": "111101111101111", "?": "110001010000010", "0": "111101101101111"}
WAN = ("00010000", "01111111", "01000001", "00111110", "00000000", "01111111", "00010100", "00100101", "01000111")  # 「完」


def glyph(s, ch, x, y, c, z=1):
    for i, bit in enumerate(DIGITS[ch]):
        if bit == "1":
            s.r(x + i % 3 * z, y + i // 3 * z, z, z, c)


def strokes(s, x, y, n, c, seed=1):
    """假装成一行字：隔一格一个小方块。"""
    for i in range(n):
        s.r(x + i * 4, y, 3, 3, c), s.r(x + i * 4 + (i * seed) % 3, y + (i + seed) % 3, 1, 1, "#fff0cc")


# ---------- 慢船去火星 ----------

@scene
def port(s, f):
    s.sky("#262c4c", "#343a5e", "#4b4a6c", "#6a5a74")
    s.r(0, 19, W, 3, "#23202f"), s.r(0, 19, W, 1, "#55506a")
    for x in (9, 37):
        s.r(x, 7, 2, 12, "#1c2036"), s.r(x - 2, 9, 6, 1, "#1c2036"), s.r(x, 6, 2, 1, "#ff6a5e" if s.t // 3 % 2 else "#7a3040")
    for x in (2, 6, 41):
        s.r(x, 15, 3, 4, "#2c3150"), s.r(x + 1, 16, 1, 1, "#ffcf72")
    s.rain()


@scene
def hold(s, f):
    s.sky("#3a4158", "#434b64", "#4b5470")
    for x in range(0, W, 9):
        s.r(x, 0, 2, 17, "#2c3248"), s.r(x + 2, 0, 1, 17, "#58627e")
    s.r(0, 17, W, 5, "#2a2d3e"), s.r(0, 17, W, 1, "#6d7690")
    s.r(1, 9, 7, 8, "#6a5a50"), s.r(2, 10, 5, 6, "#80705e"), s.r(1, 12, 7, 1, "#54463e")
    s.r(20, 3, 9, 6, "#20253a"), s.r(21, 4, 7, 4, "#0c1026"), s.r(23, 5, 1, 1, "#ffe9bd"), s.r(26, 6, 1, 1, "#8c9bff")
    if "flour" in f:
        s.r(9, 18, 34, 4, "#e8e4dc")
        for i in range(9):
            s.r(10 + i * 7 % 31, 18 + i * 3 % 4, 2, 1, "#ffffff")
    if "prints" in f:
        for i in range(1 + min(6, s.t // 2)):
            s.r(13 + i * 3, 19 + i % 2, 2, 1, "#77728a")
    if "frost" in f:
        s.r(0, 0, W, H, "#7fb4ee48")
        for i in range(16):
            s.r(i * i * 7 % W, i * 5 % 17, 2, 1, "#ffffff" if (i + s.t) % 5 == 0 else "#d4ecfc"), s.r(i * i * 7 % W, i * 5 % 17 + 1, 1, 1, "#d4ecfc")
    if "dark" in f:
        s.r(0, 0, W, H, "#0c0e2490")
    if "warm" in f:
        s.glow(24, 12, 12, "#ffb050")


@scene
def bridge(s, f):
    s.sky("#2b3046", "#343a54"), s.r(3, 1, 40, 11, "#1b1f33"), s.r(4, 2, 38, 9, "#080b1e")
    for i in range(12):
        s.r(5 + (i * 13 - s.t // 2) % 36, 3 + i * 5 % 7, 1, 1, "#ffe9bd" if i % 3 else "#8c9bff")
    for x in (16, 29):
        s.r(x, 1, 1, 11, "#1b1f33")
    s.r(0, 14, W, 8, "#3c4460"), s.r(0, 14, W, 1, "#7f8bb0"), s.r(0, 20, W, 2, "#23273c")
    for i in range(9):
        s.r(3 + i * 5, 16, 2, 1, ("#ff8a70", "#83e7ba", "#ffda76")[(i + s.t // 4) % 3])


@scene
def space(s, f):
    s.sky("#070a1c", "#0c1028", "#141636")
    s.stars(20, 22, 1)
    if "mars" in f:
        s.disc(35, 12, 9, "#a8402f"), s.disc(34, 11, 7, "#cf5e3e"), s.r(29, 8, 6, 1, "#e58a5e"), s.r(32, 14, 7, 1, "#a8402f")
    if "dust" in f:
        for i in range(26):
            s.r((i * 13 - s.t * 3) % (W + 8) - 6, i * 5 % H, 6 + i % 4, 1, ("#c98a5688", "#a8663f88", "#e0b07a88")[i % 3])


@scene
def mars(s, f):
    s.sky("#5e2f3c", "#8c4744", "#c06a4e", "#e08e62")
    s.r(0, 18, W, 4, "#8e3f30"), s.r(0, 18, W, 1, "#c4603f")
    for x, w in ((3, 9), (17, 13), (36, 10)):
        s.r(x, 17, w, 2, "#a24a36")
    s.disc(41, 18, 6, "#9fd4e060"), s.r(34, 18, 12, 1, "#d9f4ff")
    s.r(6, 3, 1, 1, WHITE), s.r(27, 2, 1, 1, WHITE)


@scene
def dome(s, f):
    s.sky("#7a3e42", "#a85a4a", "#cc7a56")
    s.disc(22, 19, 20, "#a4dce840")
    for x in (10, 23, 36):
        s.r(x, 2 + abs(x - 23) // 3, 1, 16, "#d9f4ff70")
    s.r(0, 18, W, 4, "#6b4334"), s.r(0, 18, W, 1, "#8dbb74")
    if "bloom" in f:
        for x, tall in ((22, 13), (29, 9), (5, 8)):
            s.r(x, 19 - tall, 2, tall, "#7a5040")
            for i in range(12):
                a = i * 2.4
                s.r(x + math.cos(a) * (2 + i % 5), 19 - tall + math.sin(a) * (1 + i % 4), 3, 2, "#5da36c")
            for i in range(11):
                a = i * 2.1 + 1
                s.r(x + math.cos(a) * (1 + i % 6), 18 - tall + math.sin(a) * (1 + i % 4), 2, 2, "#ffffff" if i % 3 else "#ffd9e4")
        for i in range(5):
            s.r((i * 9 + s.t // 3) % W, (i * 5 + s.t // 2) % 18, 1, 1, "#ffffff")


@scene
def label(s, f):
    s.sky("#7b5c42"), s.r(0, 0, W, H, "#7b5c42")
    for y in (0, 7, 14, 21):
        s.r(0, y, W, 1, "#583e2e")
    for x in (4, 41):
        s.r(x, 3, 1, 1, "#3b2a22"), s.r(x, 17, 1, 1, "#3b2a22")
    if "twin" in f:
        for x in (2, 25):
            s.paper(x, 3, 19, 16)
            strokes(s, x + 3, 6, 3, "#3d4f86", 2), strokes(s, x + 3, 12, 3, "#3d4f86", 1)
        s.r(22, 10, 2, 1, "#ffda76"), s.r(22, 12, 2, 1, "#ffda76")
    elif "back" in f:
        s.paper(8, 3, 30, 16)
        strokes(s, 13, 9, 5, "#3d4f86", 2), s.r(35, 3, 3, 3, "#d8bd90")
    else:
        s.paper(8, 3, 30, 16)
        n = min(6, s.t // 2)  # 一个字一个字露出来
        strokes(s, 13, 6, min(2, n), "#c8433f", 2), strokes(s, 24, 6, max(0, min(2, n - 1)), "#c8433f", 1), strokes(s, 13, 12, max(0, min(5, n)), "#c8433f", 1)
        s.r(33, 6, 2, 4, "#c8433f"), s.r(33, 11, 2, 2, "#c8433f")


@scene
def beanface(s, f):
    off = "off" in f
    s.sky("#26304a" if off else "#38506a", "#2c3650" if off else "#456480")
    if off:
        s.glow(39, 6, 9, "#ffb050"), s.r(38, 4, 3, 4, "#ffdf90"), s.r(39, 0, 1, 4, INK)
    s.r(11, 3, 21, 14, "#6fa89a" if not off else "#4f6f74"), s.r(12, 4, 19, 11, "#a5dcc4" if not off else "#6c8f92")
    s.r(21, 0, 1, 3, "#6fa89a"), s.r(20, 0, 3, 1, "#ffda76" if not off else "#66667a")
    lid = max(1, 4 - s.t // 5) if off else 1 if s.t % 13 == 0 else 4
    for x in (15, 24):
        s.r(x, 7 + (4 - lid) // 2, 4, lid, INK), s.r(x + 1, 7 + (4 - lid) // 2, 1, 1, "#ffe9bd" if not off else "#8a8a70")
    s.r(20, 12, 3, 1, INK), s.r(14, 17, 15, 5, "#5b9184" if not off else "#42626a")
    if "tree" in f:
        for x in (12, 27):
            s.r(x, 15, 4, 3, "#83c4ae")
        s.r(18, 17, 8, 4, "#c4704e"), s.r(17, 16, 10, 2, "#e08e62"), s.r(21, 10, 1, 6, "#6b4a34")
        b = s.t // 6 % 2
        s.r(17, 10 + b, 4, 2, "#8fd86f"), s.r(22, 9 - b, 5, 2, "#6cc05e"), s.r(20, 8, 3, 2, "#a8ea80")


@scene
def watch(s, f):
    s.sky("#33283a", "#3d3044"), s.r(0, 17, W, 5, "#5e4438")
    s.r(16, 0, 9, 22, "#6d4634"), s.r(17, 0, 7, 22, "#8c5c42")
    s.disc(20, 11, 8, "#d8b45e"), s.disc(20, 11, 6, "#f6eed8")
    for i in range(12):
        a = i * math.pi / 6
        s.r(20 + math.cos(a) * 5, 11 + math.sin(a) * 5, 1, 1, "#8a7a68")
    s.line(20, 11, 20, 7, INK), s.line(20, 11, 23, 12, INK)
    x = 28 + min(6, s.t // 2)
    s.r(x, 10, 6, 5, "#c8d0dc"), s.r(x + 1, 11, 4, 3, "#f4f8ff"), s.r(x + 2, 12, 2, 1, "#ff8a70")
    s.r(x + 6, 11, 6, 4, SKIN), s.r(x + 9, 14, 8, 5, "#3b5c96")


@actor
def ship(s, x, y, t):
    r = s.r
    r(x - 8, y - 2, 15, 5, "#c8c0b4"), r(x - 6, y - 4, 10, 2, "#e4dccc"), r(x - 6, y + 3, 11, 1, "#8f8790")
    r(x + 7, y - 1, 2, 3, "#e4dccc"), r(x + 4, y - 3, 3, 2, "#67cdd9"), r(x - 8, y - 5, 3, 4, "#d15363"), r(x - 3, y - 1, 5, 3, "#d15363")
    for i in range(3):
        r(x - 4 + i * 3, y - 3, 1, 1, "#ffda76")
    r(x - 10 - t % 2, y, 2 + t % 2, 2, "#ffd16d"), r(x - 13 + t % 3, y, 2, 1, "#ee795788")


@actor
def fast(s, x, y, t):
    s.r(x - 5, y, 10, 2, "#f2f6ff"), s.r(x + 5, y, 3, 1, "#7fe0ff"), s.r(x - 5, y - 2, 3, 2, "#7fe0ff")
    s.r(x - 26, y, 21, 1, "#7fe0ff80"), s.r(x - 18, y + 1, 13, 1, "#ffffffa0")


@actor
def man(s, x, y, t):
    s.folk(x, y, "#ee8a45", "#3a2c3c", trim="#c46a2c")


@actor
def crouch(s, x, y, t):
    s.r(x - 3, y - 4, 7, 4, "#ee8a45"), s.r(x - 1, y - 8, 5, 4, SKIN), s.r(x - 1, y - 9, 5, 2, "#3a2c3c")
    c = INK if (t + x) % 9 else "#c08a6c"
    s.r(x + 1, y - 6, 1, 1, c), s.r(x + 3, y - 6, 1, 1, c)


@actor
def captain(s, x, y, t):
    s.folk(x, y, "#3b5c96", "#e8e4e0", hat="cap", trim="#2a3f70")
    s.r(x - 2, y - 7, 5, 2, "#f0ece4"), s.r(x, y - 7, 1, 1, "#c08070")


@actor
def box(s, x, y, t):
    s.r(x - 6, y - 9, 12, 9, "#6b4a34"), s.r(x - 5, y - 8, 10, 7, "#b8834f"), s.r(x - 6, y - 6, 12, 1, "#8a5e3c"), s.r(x - 6, y - 3, 12, 1, "#8a5e3c")
    s.r(x - 2, y - 7, 5, 4, "#fff0cc"), s.r(x - 1, y - 6, 3, 1, "#c8433f")


@actor
def knock(s, x, y, t):
    if t % 12 < 8:
        for i in range(t % 12 // 2):
            for side in (-1, 1):
                s.r(x + side * (8 + i * 2) - (side < 0), y - 10 - i, 1, 3, "#ffda76")
        s.r(x - 6 + t % 2 * 11, y - 10, 1, 1, "#ffda76")


@actor
def hand(s, x, y, t):
    n = min(5, t // 3)
    s.r(x + 6, y - 7, n + 1, 2, "#a5dcc4"), s.r(x + 6 + n, y - 8, 2, 4, "#c8f0dc"), s.r(x + 8 + n, y - 8 + t // 4 % 2, 1, 1, "#c8f0dc")


@actor
def openbox(s, x, y, t):
    s.r(x - 8, y - 8, 16, 8, "#6b4a34"), s.r(x - 7, y - 7, 14, 6, "#b8834f"), s.r(x - 8, y - 5, 16, 1, "#8a5e3c")
    s.line(x + 8, y - 8, x + 13, y - 15, "#b8834f"), s.line(x + 9, y - 8, x + 14, y - 15, "#6b4a34")


@actor
def bean(s, x, y, t):
    on = s.lit
    s.r(x - 3, y - 2, 2, 2, "#4f7f74"), s.r(x + 2, y - 2, 2, 2, "#4f7f74")
    s.r(x - 4, y - 9, 9, 7, "#6fa89a"), s.r(x - 3, y - 8, 7, 5, "#a5dcc4"), s.r(x, y - 12, 1, 3, "#6fa89a"), s.r(x - 1, y - 12, 3, 1, "#ffda76" if on else "#66667a")
    for e in (-2, 2):
        s.r(x + e, y - 7, 1, 2 if on and (t + x) % 17 else 1, INK)
    s.r(x + 5, y - 6, 2, 1, "#6fa89a")


@actor
def sapling(s, x, y, t):
    cold = s.cold
    s.r(x - 3, y - 4, 7, 4, "#c4704e"), s.r(x - 4, y - 5, 9, 2, "#e08e62"), s.r(x, y - 12, 1, 7, "#6b4a34")
    a, b = ("#8fa86f", "#6f8a60") if cold else ("#8fd86f", "#5cb058")
    dy = 2 if cold else t // 6 % 2
    s.r(x - 4, y - 11 + dy, 4, 2, a), s.r(x + 1, y - 12 + dy, 4, 2, b), s.r(x - 1, y - 14 + dy, 3, 2, a), s.r(x + 1, y - 9 + dy, 3, 1, a)


@actor
def wrapped(s, x, y, t):
    sapling(s, x, y, t)
    s.r(x - 5, y - 7, 11, 7, "#ee8a45"), s.r(x - 5, y - 7, 5, 7, "#3b5c96"), s.r(x - 4, y - 8, 9, 1, "#c46a2c")
    s.r(x - 3, y - 14, 7, 2, "#2a3f70"), s.r(x - 2, y - 15, 5, 1, "#3b5c96")


@actor
def drops(s, x, y, t):
    for i in range(4):
        s.r(x - 2 + i % 3, y - 14 + (t + i * 3) % 9, 1, 2, "#8fdcff")


@actor
def lamp(s, x, y, t):
    s.r(x - 1, y - 3, 3, 3, "#54463e"), s.r(x, y - 8, 1, 5, "#54463e"), s.r(x - 2, y - 11, 5, 4, "#ffe08a"), s.r(x - 1, y - 12, 3, 1, "#ffb050")
    s.line(x - 7, y - 2, x - 2, y - 1, "#ff8a70")


@actor
def tank(s, x, y, t):
    s.r(x - 6, y - 17, 13, 17, "#59647e"), s.r(x - 5, y - 16, 11, 15, "#1f2a44")
    top = 5 + min(5, t // 3)
    s.r(x - 5, y - 16 + top + 5, 11, 10 - top, "#4fb0e0"), s.r(x - 5 + t % 9, y - 11 + top, 3, 1, "#bdeeff")
    for i in range(5):
        s.r(x + 4, y - 15 + i * 3, 2, 1, "#ffda76")
    s.r(x - 3, y, 2, 1, "#59647e"), s.r(x + 2, y, 2, 1, "#59647e")


@actor
def photo(s, x, y, t):
    s.r(x - 4, y - 14, 9, 8, "#8a5e3c"), s.r(x - 3, y - 13, 7, 6, "#f0d8a8"), s.r(x - 1, y - 12, 3, 2, "#5a3a35"), s.r(x - 1, y - 10, 3, 3, "#58a880")


@actor
def ahe(s, x, y, t):
    s.folk(x, y, "#58a880", "#f4f0ea", face=-1, hat="bun", trim="#3f8060")


@actor
def lantern(s, x, y, t):
    s.glow(x, y - 5, 6, "#ffc860"), s.r(x - 1, y - 7, 3, 4, "#ffe9a0"), s.r(x - 1, y - 8, 3, 1, "#54463e"), s.r(x - 1, y - 3, 3, 1, "#54463e")


@actor
def puff(s, x, y, t):
    n = max(0, min(14, t - 6))
    for i in range(n):
        side = 1 if i % 2 else -1
        s.r(x + side * (3 + (i + t) % 15), 16 + i % 4 - (t + i) % 3, 4, 2, "#e8a07aa0")


@actor
def blink(s, x, y, t):
    """短，短，长。"""
    if t % 16 in (0, 1, 4, 5, 8, 9, 10, 11, 12):
        s.glow(x, y, 4, "#ffe08a"), s.r(x - 1, y, 3, 1, "#fff6c8"), s.r(x, y - 1, 1, 3, "#fff6c8")
    else:
        s.r(x, y, 1, 1, "#8a7a58")


@actor
def rings(s, x, y, t):
    n = 2 + t // 2 % 7
    for a in range(0, 360, 24):
        s.r(x + math.cos(math.radians(a)) * n * 1.5, y + math.sin(math.radians(a)) * n, 1, 1, "#ffe08a90")


@actor
def spark(s, x, y, t):
    if t % 16 in (0, 1, 4, 5, 8, 9, 10, 11, 12):
        s.glow(x, y, 4, "#fff0b0"), s.r(x - 2, y, 5, 1, WHITE), s.r(x, y - 2, 1, 5, WHITE)


# ---------- 灯塔守夜人 ----------

def tower(s, x, base, on=True):
    for i in range(12):
        w = 5 + i // 4
        s.r(x - w // 2, base - 12 + i, w, 1, "#e85c5c" if i // 3 % 2 else "#f4ead8")
    s.r(x - 3, base - 13, 7, 1, "#3b3550"), s.r(x - 2, base - 16, 5, 3, "#ffe08a" if on else "#454a66"), s.r(x - 3, base - 17, 7, 1, "#c04858"), s.r(x - 1, base - 18, 3, 1, "#c04858")


def sea_rows(s, y, a, b, wild=0):
    s.r(0, y, W, H - y, a)
    for i in range(14):
        s.r((i * 13 + s.t * (1 + wild) // (2 - bool(wild))) % (W + 5) - 4, y + 1 + i * 3 % max(1, H - y), 3 + i % 3, 1, b)


@scene
def cliff(s, f):
    storm, dusk, off = "storm" in f, "dusk" in f, "off" in f
    s.sky(*(("#141626", "#1e2238", "#2a3048") if storm else ("#3c3a68", "#8a567a", "#e08a78") if dusk else ("#0e1330", "#182044", "#243058")))
    if not storm and "fog" not in f:
        s.stars(12, 12)
    if "beam" in f and not off:
        a = s.t * .16
        for n in range(6, 46):
            wide = 1 + n // 7
            s.r(10 + n * abs(math.cos(a)) * (1 if math.cos(a) > 0 else -1), 5 + n * .12 * math.sin(a) - wide / 2, 2, wide, "#ffe9a030")
        s.r(12, 3, 34, 3 + s.t // 4 % 3, "#ffe9a030")
    sea_rows(s, 15, "#1c2a50" if not dusk else "#5a4a78", "#5272a8" if not dusk else "#ffb890", int(storm))
    s.r(0, 17, 17, 5, "#2c2636"), s.r(0, 16, 14, 2, "#3e3648"), s.r(0, 16, 14, 1, "#5e5468")
    tower(s, 8, 17, not off)
    if "beam" in f and not off:
        s.glow(8, 2, 5, "#ffe08a")
    if "fog" in f:
        s.fog()
    if storm:
        s.rain("#a8c8f090")
        if s.t % 17 in (3, 4):
            s.r(0, 0, W, H, "#e8f0ff50"), s.line(30, 0, 27, 6, WHITE), s.line(27, 6, 31, 7, WHITE), s.line(31, 7, 28, 14, WHITE)


@scene
def stairs(s, f):
    s.sky("#3b3448", "#443c52", "#4c4458")
    for y in range(0, H, 5):
        for x in range(y % 2 * 5, W, 10):
            s.r(x, y, 9, 4, "#ffffff08")
    for i in range(8):
        s.r(3 + i * 5, 21 - i * 2, 6, 3 + i * 2, "#6d6074"), s.r(3 + i * 5, 21 - i * 2, 6, 1, "#a894a0")
    s.r(4, 4, 6, 7, "#22253e"), s.r(5, 5, 4, 5, "#141a38"), s.r(7, 6, 1, 1, "#ffe9bd")
    s.glow(42, 4, 6, "#ffe08a"), s.r(40, 2, 5, 2, "#ffe9a0")


@scene
def lamproom(s, f):
    off = "off" in f
    s.sky("#101632", "#16203f", "#20294a")
    if "storm" in f:
        s.rain()
    else:
        s.stars(10, 14)
    for x in (0, 11, 34, 45):
        s.r(x, 0, 1, 17, "#4a4258")
    s.r(0, 16, W, 6, "#54444c"), s.r(0, 16, W, 1, "#947480")
    s.r(5, 17, 1, 1, "#ffda76")
    if "shine" in f and s.t > 6:
        s.r(0, 5, W, 5, "#ffe9a040"), s.glow(26, 7, 11, "#ffe08a")
    lit = not off and ("shine" not in f or s.t > 6)
    s.r(22, 13, 9, 3, "#3b3550"), s.r(21, 2, 11, 11, "#c8943e")
    for i in range(5):
        s.r(22, 3 + i * 2, 9, 1, "#fff6c8" if lit else "#5a6484"), s.r(22, 4 + i * 2, 9, 1, "#ffe08a" if lit else "#454e6c")
    if off:
        s.r(0, 0, W, H, "#0c0e2450")


SCENES["lamp"] = lamproom


@scene
def sea(s, f):
    storm = "storm" in f
    s.sky(*(("#141626", "#20253c", "#2c3450") if storm else ("#8fa8c0", "#a8bccc", "#c0d0d8")))
    if "lit" in f:
        s.r(0, 4, W, 6, "#ffe9a038"), s.r(0, 6, W, 2, "#ffe9a050")
    sea_rows(s, 12, "#22365c" if storm else "#4a7a94", "#7898c8" if storm else "#a4d0d8", int(storm))
    if "reef" in f:
        for x, h in ((29, 5), (36, 8), (41, 4)):
            s.r(x, 17 - h, 5, h + 3, "#2c2636"), s.r(x + 1, 16 - h, 3, 1, "#4a4254"), s.r(x - 1, 18 + s.t // 3 % 2, 7, 1, "#dceef4")
    if "fog" in f:
        s.fog()
    if storm:
        s.rain("#a8c8f090")
        if s.t % 19 in (5, 6):
            s.r(0, 0, W, H, "#e8f0ff40")


@scene
def isle(s, f):
    day = "day" in f
    s.sky(*(("#f0a88a", "#f4c8a0", "#f8e0bc") if day else ("#8fa8c0", "#a8bccc", "#c0d0d8")))
    sea_rows(s, 15, "#4a7a94", "#a4d0d8")
    s.r(16, 15, 30, 4, "#3e3648"), s.r(19, 13, 27, 3, "#544a5c"), s.r(14, 18, 32, 1, "#dceef4")
    s.r(24, 6, 14, 8, "#a89c98"), s.r(22, 4, 18, 3, "#6a4a50"), s.r(24, 3, 14, 1, "#8a6066")
    s.r(27, 8, 3, 3, "#3a3448" if day else "#ffda76"), s.r(33, 8, 4, 6, "#5a3e3a"), s.r(35, 11, 1, 1, "#ffda76")
    s.r(37, 1, 2, 3, "#6a4a50")
    if not day:
        for i in range(3):
            s.r(37 + (i + s.t // 4) % 3, -1 + i, 3, 1, "#ffffff70")
    for i in range(5):
        s.r(16 + i, 9 + i % 2, 1, 5 - i % 2, "#d8c8a8"), s.r(15, 9, 7, 1, "#6a4a50")


@scene
def hut(s, f):
    s.sky("#5c5058", "#665860", "#70626a")
    for i in range(12):
        s.r(i * 13 % W, i * 5 % 17, 6, 1, "#4c424a")
    s.r(0, 18, W, 4, "#6a4a3c"), s.r(0, 18, W, 1, "#9a6c50")
    if "window" in f:
        s.r(18, 2, 24, 13, "#4a3a3c"), s.r(19, 3, 22, 11, "#141c3c"), s.r(17, 15, 26, 1, "#a87c5c"), s.r(19, 11, 22, 3, "#22365c")
        s.r(23, 5, 1, 6, "#f4ead8"), s.r(23, 4, 1, 1, "#ffe08a"), s.glow(23, 4, 3, "#ffe08a")
    else:
        s.r(16, 3, 9, 7, "#4a3a3c"), s.r(17, 4, 7, 5, "#26345c"), s.r(20, 4, 1, 5, "#4a3a3c")
        s.r(37, 5, 7, 13, "#5a3e3a"), s.r(38, 6, 5, 12, "#7a5444"), s.r(39, 12, 1, 1, "#ffda76")


@scene
def map(s, f):
    s.sky("#4a3a34"), s.paper(3, 1, 40, 20, "#e8d8a8")
    for x in range(8, 42, 6):
        s.r(x, 2, 1, 18, "#b8a07848")
    for y in (6, 11, 16):
        s.r(4, y, 38, 1, "#b8a07848")
    s.r(4, 3, 8, 10, "#9cb87c"), s.r(4, 13, 5, 4, "#9cb87c"), s.r(9, 5, 2, 3, "#c8433f"), s.r(9, 4, 2, 1, "#8a5e3c")
    for i in range(6):
        s.r(13 + i * 3, 7 + i // 2, 2, 1, "#8a6a58")
    n = 5
    for a in range(0, 360, 20):
        if a / 20 <= s.t:
            s.r(35 + math.cos(math.radians(a)) * n, 11 + math.sin(math.radians(a)) * n, 1, 1, "#c8433f")
    if s.t > 12:
        glyph(s, "?", 34, 9, "#c8433f")


@scene
def book(s, f):
    s.sky("#4a3a34"), s.r(2, 2, 42, 19, "#8a4a48"), s.r(3, 2, 19, 17, "#f4e8c8"), s.r(23, 2, 20, 17, "#fff4d8"), s.r(22, 2, 1, 18, "#b89c78")
    for i in range(5):
        s.r(5, 5 + i * 3, 13 - i % 2 * 3, 1, "#8a7488")
    if "torn" in f:
        s.r(33, 2, 10, 17, "#8a4a48")
        for i in range(17):
            s.r(31 + (i * 5) % 4, 2 + i, 2, 1, "#fff4d8")
        for i in range(5):
            s.r(25, 5 + i * 3, 5, 1, "#8a7488")
    else:
        for j in range(3):
            y = 5 + j * 5
            if s.t > j * 4:
                for i, w in enumerate((1, 1, 4)):  # 短，短，长
                    s.r(26 + i * 4, y, w + 1, 2, "#c8943e")
                s.disc(40, y + 1, 1, "#ffb040")


@scene
def oldlampface(s, f):
    s.sky("#1c2244", "#262c50", "#30365a"), s.r(0, 18, W, 4, "#6a4a3c")
    on = s.t % 16 in (0, 1, 4, 5, 8, 9, 10, 11, 12)
    if on:
        s.glow(23, 10, 15, "#ffc860")
    s.r(17, 17, 13, 2, "#8a5e3c"), s.r(18, 5, 11, 12, "#54463e"), s.r(19, 6, 9, 10, "#ffe9a0" if on else "#3e4054"), s.r(20, 3, 7, 2, "#8a5e3c"), s.r(22, 0, 3, 3, "#8a5e3c")
    if on:
        s.r(22, 9, 3, 6, "#fffbe0"), s.r(23, 7, 1, 2, "#fffbe0")
    for i, w in enumerate((2, 2, 7)):
        s.r(33 + i * 3, 3, w, 2, "#ffda76")


@scene
def page(s, f):
    s.sky("#4a3a34")
    if "tin" in f:
        s.r(6, 6, 34, 15, "#5a7080"), s.r(7, 7, 32, 12, "#30404e"), s.r(5, 5, 36, 2, "#8aa4b4")
        y = 9 - min(5, s.t // 3)
    else:
        y = 1
    s.paper(12, y, 23, 17, "#f4e8c8")
    for i in range(17):
        s.r(12 - i % 3 // 2, y + i, 1, 1, "#f4e8c8")
    for i in range(3 if "tin" in f else 4):
        if s.t > i * 3 or "tin" in f:
            strokes(s, 15, y + 2 + i * 4, 4 if i % 2 else 3, "#4a5a86", i + 1)


@actor
def lan(s, x, y, t):
    s.folk(x, y, "#f2c03e", "#4a3030", hat="hood", trim="#c8942a")


@actor
def bag(s, x, y, t):
    s.r(x - 7, y - 5, 4, 4, "#a85a48"), s.r(x - 6, y - 6, 2, 1, "#6a3a34")


@actor
def desk(s, x, y, t):
    s.r(x - 8, y - 5, 17, 2, "#b8834f"), s.r(x - 7, y - 3, 15, 3, "#8a5e3c"), s.r(x - 2, y - 3, 5, 2, "#c8943e"), s.r(x, y - 2, 1, 1, INK)


def smallbook(s, x, y, t):
    s.r(x - 4, y - 2, 9, 2, "#c8433f"), s.r(x - 3, y - 3, 7, 1, "#fff4d8")


CAST["book"] = smallbook


@actor
def torch(s, x, y, t):
    s.r(x, y, 4, 2, "#8aa4b4"), s.r(x + 4, y - 1, 1, 4, "#ffe9a0")
    for i in range(12):
        s.r(x + 5 + i, y - i // 4, 1, 2 + i // 2, "#ffe9a050")


@actor
def row(s, x, y, t):
    y += t // 4 % 2
    lan(s, x, y - 1, t)
    s.r(x - 8, y - 4, 17, 2, "#b8834f"), s.r(x - 6, y - 2, 13, 2, "#8a5e3c"), s.line(x + 2, y - 5, x + 9 - t // 3 % 3 * 2, y + 1, "#e8c890")


@actor
def gull(s, x, y, t):
    up = t // 2 % 2
    s.r(x - 1, y, 4, 2, WHITE), s.r(x + 3, y, 1, 1, "#ffb040"), s.r(x - 4, y - up * 2 + 1, 3, 1, WHITE), s.r(x + 1, y - up * 2 - 1, 3, 1, "#d8dce8")


@actor
def trawler(s, x, y, t):
    y += (0, 1, 2, 1)[t // 2 % 4]
    s.r(x - 9, y - 3, 19, 2, "#d8586a"), s.r(x - 7, y - 1, 15, 3, "#8c3c50"), s.r(x + 1, y - 8, 6, 5, "#f4ead8"), s.r(x + 3, y - 7, 2, 2, "#ffda76")
    s.r(x - 4, y - 13, 1, 10, "#54463e"), s.line(x - 4, y - 13, x + 3, y - 8, "#a89c98"), s.r(x - 10, y + 2, 20, 1, "#dceef4")


@actor
def stove(s, x, y, t):
    s.r(x - 5, y - 8, 11, 8, "#2f2a38"), s.r(x - 3, y - 5, 7, 4, "#5a2c28"), s.r(x + 2, y - 20, 2, 12, "#2f2a38")
    for i in range(3):
        s.r(x - 2 + i * 2, y - 3 - (t + i) % 3, 1, 2 + (t + i) % 3, ("#ffb040", "#ff7a48", "#ffe08a")[i])
    s.glow(x, y - 3, 8, "#ff9a48")


@actor
def kettle(s, x, y, t):
    s.r(x - 3, y - 2, 5, 3, "#8aa4b4"), s.r(x + 2, y - 2, 1, 1, "#8aa4b4"), s.r(x - 2, y - 3, 3, 1, "#c8d8e0")
    for i in range(3):
        s.r(x - 1 + (t // 3 + i) % 3, y - 5 - i * 2, 2, 1, "#ffffff90")


@actor
def oldlamp(s, x, y, t):
    s.r(x - 3, y - 5, 7, 8, "#54463e"), s.r(x - 2, y - 4, 5, 6, "#ffc860" if t // 5 % 3 else "#e0a040"), s.r(x - 1, y - 6, 3, 1, "#8a5e3c"), s.r(x - 4, y + 3, 9, 1, "#8a5e3c")
    s.glow(x, y - 1, 7, "#ffc860")


@actor
def bell(s, x, y, t):
    dx = (-2, 0, 2, 0)[t % 4]
    s.r(x - 1, y - 9, 2, 3, "#54463e")
    for i, w in enumerate((4, 6, 8, 8, 10, 12)):
        s.r(x - w // 2 + dx * i // 5, y - 6 + i, w, 1, "#e0b04a" if i % 2 else "#ffd870")
    s.r(x - 1 + dx, y, 3, 2, "#8a5e3c")
    if t % 2:
        s.r(x - 11, y - 5, 1, 4, "#ffda76"), s.r(x + 10, y - 5, 1, 4, "#ffda76")


@actor
def granny(s, x, y, t):
    s.r(x + 2, y - 9, 2, 9, "#6a4a3c"), s.r(x - 5, y - 3, 9, 2, "#6a4a3c")
    s.folk(x, y - 1, "#8a6ab0", "#f8f4f0", face=-1, hat="bun", trim="#6a4a90")
    s.r(x - 8, y - 2, 5, 2, "#fff4dc"), s.r(x - 8, y, 5, 1, "#6a4a3c")


@actor
def zhou(s, x, y, t):
    s.folk(x, y, "#5a7a6a", "#d8d4d0", trim="#42604f")
    s.r(x - 1, y - 8, 4, 1, INK)


# ---------- 雪线上的列车 ----------

def hills(s, night=True):
    s.sky(*(("#121a3a", "#1c2850", "#2a3a68") if night else ("#8cc4e8", "#b4dcf0", "#fce4c0")))
    for x, w, h in ((0, 22, 9), (16, 26, 13), (34, 22, 10)):
        for i in range(h):
            half = w * i // h // 2
            s.r(x + w // 2 - half, 17 - h + i, 2 * half + 1, 1, "#e8f0fc" if i < 3 else "#3c5080" if night else "#7c9cc4")


def coach(s, x, y, c, lit=True, n=3):
    s.r(x, y - 9, 13, 8, c), s.r(x, y - 10, 13, 1, "#e8f0fc"), s.r(x, y - 3, 13, 1, "#ffda76")
    for i in range(n):
        s.r(x + 1 + i * 4, y - 7, 3, 3, "#ffe08a" if lit else "#2a3050")
    for wx in (2, 9):
        s.r(x + wx, y - 1, 3, 2, "#1a1626"), s.r(x + wx + (s.t // 2 % 2 if s.roll else 0), y - 1, 1, 1, "#8a8aa0")


def loco(s, x, y):
    s.r(x, y - 7, 11, 6, "#2f4a52"), s.r(x, y - 12, 5, 6, "#3e626c"), s.r(x + 1, y - 10, 3, 3, "#ffe08a"), s.r(x + 8, y - 11, 2, 4, "#1a1626"), s.r(x + 11, y - 4, 1, 3, "#c8433f")
    s.r(x + 10, y - 6, 2, 2, "#fff6c8")
    for wx in (1, 5, 9):
        s.r(x + wx, y - 1, 3, 2, "#1a1626")
    if s.roll:
        for i in range(4):
            s.r(x + 7 - i * 4 - s.t % 4, y - 13 - i, 4, 2, "#e8f0fc80")
        s.r(x + 12, y - 6, 12, 3, "#ffe9a040")


@scene
def ride(s, f):
    s.roll = "stop" not in f
    hills(s), s.r(0, 17, W, 5, "#dce8f8"), s.r(0, 18, W, 1, "#54506a")
    d = s.t // 3 % 2 if s.roll else 0
    coach(s, -6, 18 - d, "#a8423e"), coach(s, 8, 18, "#a8423e"), loco(s, 22, 18 - d)
    if not s.roll:
        s.r(36, 10, 10, 9, "#f4f8ff"), s.r(38, 7, 8, 4, "#dce8f8")
    s.snow(20, 3 if s.roll else 1)


@scene
def tail(s, f):
    hills(s), s.r(0, 17, W, 5, "#dce8f8"), s.r(0, 18, W, 1, "#54506a")
    if "close" in f:
        s.r(9, 4, 30, 13, "#c89a3e"), s.r(9, 3, 30, 1, "#e8f0fc"), s.r(9, 14, 30, 1, "#8a5e2c")
        for x in (12, 20, 28):
            s.r(x, 7, 6, 5, "#ffe9a0"), s.r(x + 2, 7, 1, 5, "#c89a3e"), s.glow(x + 3, 9, 5, "#ffe08a")
        for x in (13, 30):
            s.r(x, 17, 4, 2, "#1a1626")
        s.r(33, 0, 2, 4, "#54463e")
    else:
        s.roll = True
        coach(s, 0, 18, "#a8423e", False), coach(s, 14, 18, "#a8423e", False)
        coach(s, 30, 18, "#c89a3e"), s.glow(36, 12, 8, "#ffe08a")
    if "smoke" in f:
        for i in range(5):
            s.r(33 + (s.t // 2 + i) % 4 + i, 3 - i - s.t // 3 % 2, 3, 2, "#ffffffb0")
    s.snow(18, 1 if "close" in f else 3)


@scene
def aisle(s, f):
    cold, dim = "cold" in f, "dim" in f
    s.sky("#6a4048", "#784a50"), s.r(0, 18, W, 4, "#4a3438"), s.r(0, 18, W, 1, "#8a5e54")
    dy = (0, 1, 1, 0)[s.t // 2 % 4] if "tilt" in f else 0
    for x in (3, 18, 33):
        s.r(x, 3 + dy, 10, 7, "#c89a5e"), s.r(x + 1, 4 + dy, 8, 5, "#1c2850")
        for i in range(3):
            s.r(x + 1 + (i * 5 - s.t * 2) % 8, 4 + dy + (i * 3 + s.t) % 5, 1, 1, "#e8f0fc")
    for x in (1, 15, 30, 44):
        s.r(x, 11, 2, 7, "#a83e4c"), s.r(x - 1, 14, 5, 4, "#c8505c")
    for x in (15, 31):
        s.r(x, 0, 1, 2, INK), s.r(x - 1, 2, 3, 1, "#ffe08a" if not dim and not cold else "#66607a")
        if not cold and not dim:
            s.glow(x, 3, 6, "#ffe08a")
    if cold or dim:
        s.r(0, 0, W, H, "#4a78c850" if cold else "#0c0e2468")
    if "tilt" in f:
        s.r(41, 2, 5, 16, "#54463e"), s.r(42 + dy, 3, 4, 15, "#1c2850")
        for i in range(6):
            s.r(36 + (i * 5 - s.t * 2) % 10, 4 + i * 2, 3, 1, "#e8f0fc")


@scene
def door(s, f):
    s.sky("#2c2638", "#342c40"), s.r(0, 19, W, 3, "#1e1a28")
    if "open" in f:
        s.r(18, 1, 16, 18, "#54463e"), s.r(19, 2, 14, 17, "#ffc870"), s.r(12, 2, 6, 17, "#a87434"), s.glow(26, 11, 14, "#ffe08a")
        for i in range(4):
            s.r(22 + i * 3, 4 + (i * 3 - s.t // 2) % 7, 2, 1, "#ffffff80")
    else:
        s.r(17, 1, 18, 18, "#54463e"), s.r(18, 2, 16, 17, "#c89a3e"), s.r(20, 4, 12, 5, "#a87434"), s.r(20, 11, 12, 6, "#a87434"), s.r(31, 10, 2, 2, "#ffe9a0")
        s.r(17, 2, 1, 17, "#ffe9a0"), s.r(17, 19, 18, 1, "#ffe9a0"), s.r(16, 20, 20, 1, "#ffe08a50")


@scene
def track(s, f):
    s.roll = False
    hills(s), s.r(0, 17, W, 5, "#dce8f8"), loco(s, 1, 19)
    if "clear" in f:
        s.r(14, 18, 32, 1, "#54506a")
        for x in range(15, 46, 4):
            s.r(x, 19, 2, 1, "#8a6a58")
        s.r(36, 14, 4, 4, "#f4f8ff"), s.r(37, 13, 2, 1, "#8a5e3c")
        s.r(12, 12, 24, 4, "#ffe9a038")
    else:
        for i in range(11):
            half = min(12, 2 + i * 12 // 10)
            s.r(38 - half, 8 + i, half * 2, 1, "#ffffff" if i < 4 else "#e4eefc")
        s.r(34, 12, 3, 1, "#b4c8e4"), s.r(40, 15, 4, 1, "#b4c8e4")
    s.snow(14)


@scene
def lead(s, f):
    hills(s), s.r(0, 17, W, 5, "#dce8f8"), s.r(0, 18, W, 1, "#54506a")
    s.roll = True
    coach(s, -8, 18, "#a8423e"), loco(s, 6, 18), s.snow(22, 3)


@scene
def band(s, f):
    s.sky("#8a5a3c", "#9a6844"), s.r(0, 18, W, 4, "#5a3a30"), s.r(0, 18, W, 1, "#c89a5e")
    for x in (3, 17, 31):
        s.r(x, 3, 9, 6, "#ffda90"), s.r(x + 1, 4, 7, 4, "#1c2850"), s.r(x + 3, 5 + s.t // 4 % 2, 1, 1, "#e8f0fc")
    for x in (14, 28):
        s.r(x, 0, 1, 3, INK), s.glow(x, 4, 8, "#ffe08a"), s.r(x - 1, 3, 3, 2, "#fff6c8")
    for i in range(12):
        s.r(1 + i * 4, 1 + i % 2, 2, 2, ("#e85c5c", "#83e7ba", "#ffda76")[i % 3])


@scene
def station(s, f):
    day, lit = "day" in f, "lit" in f
    hills(s, not day), s.r(0, 17, W, 5, "#b8a8a8" if day else "#54506a"), s.r(0, 17, W, 1, "#f4f8ff")
    s.r(24 if "queue" in f else 20, 5, 26, 12, "#8a5e54" if day or lit else "#4a3c50"), s.r(18 if "queue" not in f else 22, 3, 28, 3, "#e8f0fc")
    x = 36 if "queue" in f else 32
    s.r(x, 9, 6, 8, "#54343a")
    for wx in (23, 40):
        if "queue" in f:
            wx += 4
        s.r(wx, 8, 6, 5, "#ffe08a" if day or lit else "#2a3050"), s.r(wx + 3, 8, 1, 5, "#54343a")
    if lit:
        s.glow(26, 10, 8, "#ffe08a"), s.glow(43, 10, 8, "#ffe08a")
    s.r(6, 8, 1, 9, "#54463e"), s.r(1, 3, 11, 5, "#f4ead8"), strokes(s, 3, 4, 2, "#3d4f86")
    if "locked" in f:
        s.r(32, 12, 6, 1, "#a89c98"), s.r(34, 12, 3, 3, "#ffda76")
    if "queue" in f:
        for i, (c, h) in enumerate((("#58b8ed", "#4a3240"), ("#e85c5c", "#d8d4d0"), ("#b995e9", "#3a2c3c"), ("#ffb040", "#8a5e3c"))):
            s.folk(26 - i * 7, 21 - (i + s.t // 4) % 2, c, h)
        s.r(30, 13, 2, 1, "#fff0cc")
    if not day:
        s.snow(12)


@scene
def stationpic(s, f):
    s.sky("#9a6844"), s.paper(6, 1, 34, 20, "#f4e8c8")
    s.r(8, 3, 30, 12, "#a8c4dc"), s.r(8, 12, 30, 3, "#f4f8ff"), s.r(16, 7, 14, 6, "#a8705c"), s.r(14, 5, 18, 2, "#e8f0fc"), s.r(21, 9, 4, 4, "#54343a"), s.r(17, 9, 3, 2, "#ffe08a"), s.r(26, 9, 3, 2, "#ffe08a")
    s.folk(34, 14, "#4a5a7a", "#d8d4d0", face=-1, hat="cap", trim="#c8433f")
    strokes(s, 11, 17, 6, "#8a5e54", 2)


@scene
def ticket(s, f):
    s.sky("#6a4048", "#784a50"), s.paper(5, 3, 36, 16, "#ffe3b3")
    for y in range(4, 18, 3):
        s.r(5, y, 1, 1, "#6a4048"), s.r(40, y, 1, 1, "#784a50")
    s.r(5, 3, 36, 3, "#c8433f"), strokes(s, 9, 9, 4, "#8a5e54"), s.r(9, 15, 14, 1, "#c8a080"), s.r(27, 7, 1, 11, "#c8a080")
    if s.t % 10 > 1:
        glyph(s, "8", 31, 8, "#c8433f", 2)
    s.r(41, 12, 5, 8, SKIN), s.r(39, 11, 4, 2, SKIN)


@scene
def stick(s, f):
    s.sky("#4a3438"), s.r(0, 0, W, 22, "#5a4044")
    for y in range(0, H, 6):
        s.r(0, y, W, 1, "#3e2c30")
    s.r(0, 0, W, 4, "#ffe08a30")
    for i in range(26):
        s.r(9 + i, 15 - i // 4, 1, 2, "#e0b070"), s.r(9 + i, 17 - i // 4, 1, 1, "#8a5e3c")
    s.disc(36, 8, 2, "#f0c888")
    s.r(12, 12, 3, 5, "#e8404c"), s.line(13, 16, 10, 20, "#e8404c"), s.line(14, 16, 17, 20 - s.t // 6 % 2, "#e8404c")


@scene
def clock(s, f):
    s.sky("#8a5a3c", "#9a6844"), s.disc(23, 11, 10, "#54343a"), s.disc(23, 11, 8, "#fff4dc")
    for i in range(12):
        a = i * math.pi / 6
        s.r(23 + math.cos(a) * 7, 11 + math.sin(a) * 7, 1, 1, "#8a5e54")
    s.line(23, 11, 23, 5, INK), s.line(23, 11, 19, 9, "#c8433f"), s.r(23, 11, 1, 1, "#c8433f")
    dx = (-3, -1, 1, 3, 1, -1)[s.t // 2 % 6]
    s.r(23 + dx, 20, 2, 2, "#ffda76")


@scene
def arrive(s, f):
    hills(s), s.r(0, 17, W, 5, "#dce8f8"), s.r(0, 18, W, 1, "#54506a")
    s.roll = True
    s.r(33, 9, 13, 8, "#2c2840"), s.r(31, 7, 15, 2, "#c8d4e8"), s.r(37, 11, 3, 3, "#1c2036"), s.r(28, 11, 1, 6, "#2c2840"), s.r(26, 11, 5, 2, "#c8c0b4")
    loco(s, -8 + min(16, s.t), 18), coach(s, -22 + min(16, s.t), 18, "#a8423e"), s.snow(18, 2)


@scene
def village(s, f):
    s.sky("#121a3a", "#1c2850", "#3a4a78"), s.stars(8, 6)
    for i in range(16):
        s.r(0, 6 + i, W - i * 0, 1, "#8ca4d0" if i < 2 else "#5a70a0")
    n = 0
    for x, y in ((3, 9), (13, 7), (24, 9), (35, 7), (8, 15), (19, 14), (30, 15), (40, 14)):
        s.r(x - 1, y - 1, 8, 1, "#f4f8ff"), s.r(x, y - 2, 6, 1, "#f4f8ff"), s.r(x, y, 6, 5, "#3e2f44")
        on = s.t > 2 + n * 2
        s.r(x + 1, y + 1, 2, 2, "#ffe08a" if on else "#1c1a30"), s.r(x + 4, y + 1, 1, 4, "#5a4458")
        if on:
            s.glow(x + 2, y + 2, 4, "#ffe08a")
        n += 1
    s.snow(10)


@scene
def sign(s, f):
    hills(s, False), s.r(0, 18, W, 4, "#f4f8ff")
    for x in (10, 35):
        s.r(x, 12, 2, 8, "#6a4a3c")
    s.r(5, 3, 37, 11, "#6a4a3c"), s.r(6, 4, 35, 9, "#fff4dc"), s.r(5, 2, 37, 1, "#f4f8ff")
    strokes(s, 13, 5, 5, "#3d4f86", 1), strokes(s, 11, 9, min(6, s.t // 2), "#c8433f", 2)
    s.disc(41, 3, 3, "#ffe08a")


@actor
def qiao(s, x, y, t):
    s.folk(x, y, "#3d4f86", "#3a2c3c", hat="cap", trim="#2a3664"), s.r(x, y - 5, 1, 1, "#ffda76")


@actor
def kid(s, x, y, t):
    s.r(x - 2, y - 2, 2, 2, INK), s.r(x + 1, y - 2, 2, 2, INK), s.r(x - 2, y - 5, 5, 3, "#58a880"), s.r(x - 2, y - 8, 5, 3, SKIN), s.r(x - 2, y - 9, 5, 2, "#8a5e3c")
    s.r(x - 1, y - 7, 1, 1, INK), s.r(x + 1, y - 7, 1, 1, INK), s.r(x - 3, y - 5, 7, 1, "#e8404c"), s.r(x + 3, y - 5, 1, 4, "#e8404c")


def elder(coat, hair, tool):
    def fn(s, x, y, t):
        s.folk(x, y, coat, hair)
        if s.play:
            tool(s, x, y, t)
        else:
            s.r(x + 3, y - 5, 4, 3, "#c8d0dc")  # 不演奏时手里是脸盆饭盒
    return fn


def horn(s, x, y, t):
    s.r(x + 3, y - 7, 5, 1, "#ffd060"), s.r(x + 8, y - 9 - t // 3 % 2, 2, 5, "#ffd060")


def drum(s, x, y, t):
    s.r(x - 4, y - 5, 9, 5, "#e85c5c"), s.r(x - 4, y - 5, 9, 1, WHITE), s.r(x - 4, y - 1, 9, 1, "#ffd060")
    s.line(x + 3, y - 9 + t % 2 * 2, x + 1, y - 6, "#e0b070")


def squeeze(s, x, y, t):
    w = 3 + t // 2 % 3
    s.r(x - 3, y - 6, 2, 5, "#4a5ab0"), s.r(x + w - 1, y - 6, 2, 5, "#4a5ab0")
    for i in range(w):
        s.r(x - 1 + i, y - 6, 1, 5, WHITE if i % 2 else "#e85c5c")


CAST.update(oldA=elder("#7a5a8a", "#d8d4d0", horn), oldB=elder("#8a6a3e", "#f0ece4", drum), oldC=elder("#4a7a6a", "#b8b4b8", squeeze))


@actor
def woman(s, x, y, t):
    s.folk(x, y, "#c85a7a", "#5a3a35", hat="bun", trim="#a04060")
    s.r(x + 3, y - 5, 4, 2, "#ffda76")


@actor
def toss(s, x, y, t):
    for i in range(5):
        k = (t + i * 2) % 8
        s.r(x + 6 - k * 2 + i, y - 8 - (4 - abs(4 - k)), 2, 1, WHITE)


@actor
def notes(s, x, y, t):
    for i, c in enumerate(("#ffda76", "#83e7ba", "#ff9ab0")):
        k = (t + i * 5) % 14
        a, b = x + i * 6 + k // 3, y + 4 - k // 2
        s.r(a, b, 2, 2, c), s.r(a + 1, b - 3, 1, 3, c), s.r(a + 1, b - 3, 2, 1, c)


@actor
def bang(s, x, y, t):
    if t < 14:
        for a in range(0, 360, 45):
            n = 3 + t // 3
            s.r(x + math.cos(math.radians(a)) * n, y + math.sin(math.radians(a)) * n, 2, 1, "#ffda76")


@actor
def pot(s, x, y, t):
    s.r(x - 4, y - 7, 9, 5, "#8aa4b4"), s.r(x - 5, y - 7, 11, 1, "#c8d8e0"), s.r(x - 3, y - 2, 7, 2, "#ff7a48")
    for i in range(3):
        s.r(x - 2 + i * 2 + t // 3 % 2, y - 10 - (t // 2 + i) % 3, 1, 2, "#ffffff90")


@actor
def master(s, x, y, t):
    s.folk(x, y, "#5a6484", "#d8d4d0", face=-1, hat="cap", trim="#c8433f"), s.r(x - 2, y - 7, 5, 1, "#f0ece4")


@actor
def broom(s, x, y, t):
    s.line(x, y - 8, x - 3, y - 1, "#e0b070"), s.r(x - 6 + t // 2 % 2, y - 1, 5, 2, "#c89a3e"), s.r(x - 9, y - 1, 2, 1, WHITE)


# ---------- 海底邮局 ----------

def water(s, *colors):
    s.sky(*colors)
    for i in range(5):
        s.r((i * 11 + s.t // 5) % W, 0, 2, 9 - i, "#ffffff10")


@scene
def seabed(s, f):
    water(s, "#1f6f94", "#1c5c86", "#1a4a74", "#1a3c62")
    s.r(0, 18, W, 4, "#c8a878"), s.r(0, 18, W, 1, "#e8cc98")
    s.r(28, 7, 15, 12, "#d8708a"), s.r(26, 9, 19, 9, "#d8708a")
    for x in range(27, 45, 4):
        s.r(x, 8, 1, 10, "#b84e70")
    s.r(33, 12, 5, 7, "#5a2c4a"), s.r(32, 9, 7, 2, "#fff0cc"), s.r(35, 9, 1, 2, "#e85c5c")
    for x in (4, 9, 22):
        for i in range(5):
            s.r(x + (i + s.t // 4) % 2, 17 - i * 2, 1, 2, "#3c9a78")
    s.bubbles()


@scene
def office(s, f):
    s.sky("#2c4a6a", "#34587a", "#3c6488")
    for y in (2, 6):
        for x in range(2, 44, 6):
            s.r(x, y, 5, 3, "#1c3450"), s.r(x + 1, y + (x + y) % 3, 3, 1, ("#fff0cc", "#ffc8a0", "#c8f0dc")[(x + y) % 3])
    s.r(0, 18, W, 4, "#b89a6e")
    s.bubbles(None, 4)
    if "ink" in f:
        n = min(9, s.t)
        for i in range(n):
            s.disc(17 + i * 11 % 27, 5 + i * 7 % 13, 2 + i % 2, "#1a1430c8")
        s.r(16, 19, 26, 2, "#1a1430")
    if "dark" in f:
        s.r(0, 0, W, H, "#060a2090")


@scene
def reef(s, f):
    night = "night" in f
    water(s, *(("#0e2448", "#122a54", "#16305c") if night else ("#2a8fae", "#24789c", "#206488")))
    s.r(0, 18, W, 4, "#8a7a78" if night else "#d8b888")
    for x, h, c in ((2, 8, "#e85c74"), (7, 5, "#f0a050"), (24, 4, "#b070d0"), (36, 7, "#e85c74"), (42, 10, "#f0a050"), (30, 3, "#58c0a0")):
        c = c if not night else c + "90"
        s.r(x, 19 - h, 2, h, c), s.r(x - 2, 19 - h, 2, 3, c), s.r(x + 2, 18 - h, 2, 4, c)
    s.bubbles(None, 5)


@scene
def edge(s, f):
    water(s, "#0e2448", "#0c1e40", "#0a1834")
    for i in range(6):
        s.r(0, 16 + i, 22 + (i * 3) % 4 - i // 2, 1, "#4a4658" if i else "#7a7088")
    s.r(24, 12, 22, 10, "#02040e80"), s.r(28, 16, 18, 6, "#02040ea0")
    s.bubbles(30, 5)


@scene
def trench(s, f):
    s.sky("#0a1834", "#071028", "#040a1c", "#02050f")
    for i in range(H):
        s.r(0, i, 4 + (i * 5) % 3, 1, "#24243c"), s.r(W - 5 - (i * 7) % 3, i, 8, 1, "#24243c")
    if "lit" in f:
        s.glow(24, 11, 16, "#5ac8d8")
    s.bubbles(None, 4)


@scene
def deepsea(s, f):
    s.sky("#0c2a4c", "#0a2040", "#081834"), s.bubbles(None, 9)
    for i in range(5):
        s.r((i * 12 + s.t) % (W + 9) - 9, 3 + i * 4, 9, 1, "#5ac8d830")


@scene
def wreck(s, f):
    s.sky("#0a1c38", "#081630", "#061026"), s.r(0, 19, W, 3, "#3a3850")
    for i in range(9):
        s.r(5 + i, 10 + i, 34 - i * 2, 1, "#6a4a3c" if i % 3 else "#4a322c")
    s.r(4, 9, 36, 1, "#8a6450"), s.line(18, 9, 14, 0, "#6a4a3c"), s.line(19, 9, 15, 0, "#6a4a3c"), s.line(30, 9, 33, 2, "#6a4a3c")
    for x in (14, 22, 30):
        s.r(x, 12, 2, 2, "#02050f")
    s.r(24, 13, 5, 6, "#02050f"), s.line(14, 1, 24, 8, "#8a7a68"), s.bubbles(26, 6)


@scene
def cabin(s, f):
    s.sky("#2c2430", "#342a36", "#3c303a")
    for y in (1, 7, 13):
        for i in range(7):
            x = 1 + i * 7 - y % 3
            s.r(x, y, 5, 4, "#d8c498"), s.r(x + 1, y + 1, 3, 1, "#a89068"), s.r(x + 3, y + 2, 1, 1, "#c8433f")
    s.r(0, 19, W, 3, "#241c28"), s.r(0, 0, W, H, "#1c5c8648")
    if "swirl" in f:
        for i in range(7):
            s.r((i * 9 + s.t * 3) % (W + 9) - 9, 3 + i * 5 % 17, 9, 1, "#ffb09070")
    s.bubbles(None, 6)


@scene
def letter(s, f):
    s.sky("#2c4a6a", "#34587a"), s.paper(6, 3, 34, 17, "#f0f8f0")
    s.line(6, 3, 22, 12, "#a8c8c0"), s.line(39, 3, 23, 12, "#a8c8c0"), s.r(34, 5, 4, 4, "#c8dcd4")
    strokes(s, 12, 14, 6, "#3a5a86", 2), s.bubbles(3, 4)
    if s.t % 14 > 9:
        s.glow(23, 11, 14, "#a0f0e0")


@scene
def corner(s, f):
    s.sky("#081630", "#061026"), s.bubbles(None, 5)
    for i in range(15):
        s.r(14, 3 + i, 24 - i - (i * 5) % 3, 1, "#f0f8f0")
    s.r(14, 3, 24, 1, "#c8dcd4"), s.r(5, 13, 10, 6, SKIN), s.r(0, 14, 7, 7, "#38a8b0"), s.r(13, 12, 5, 2, SKIN)
    if "stamp" in f:
        n = 5
        for a in range(0, 360, 20):
            x = 27 + math.cos(math.radians(a)) * n
            if x < 32:
                s.r(x, 9 + math.sin(math.radians(a)) * n, 1, 1, "#c8433f")
        glyph(s, "3", 25, 7, "#c8433f")
    else:
        strokes(s, 18, 6, 3, "#3a5a86", 2)


@scene
def octoface(s, f):
    s.sky("#0c2a4c", "#0a2040"), s.bubbles(4, 5)
    for i, w in enumerate((10, 16, 20, 22, 24, 24, 24, 24, 24, 22, 20, 20, 22, 24)):
        s.r(23 - w // 2, 1 + i, w, 1, "#d86a8a" if i > 1 else "#f08aa4")
    b = s.t % 15 == 0
    for x in (15, 27):
        s.r(x, 6, 5, 1 if b else 5, WHITE), s.r(x + 1, 7, 3, 0 if b else 3, INK), s.r(x + 1, 7, 1, 0 if b else 1, WHITE)
        s.r(x - 2, 11, 5, 2, "#ff4a68")
    s.r(21, 12, 4, 1, INK), s.r(16, 3, 3, 1, "#8a3a54"), s.r(28, 3, 3, 1, "#8a3a54")
    for i in range(6):
        s.r(9 + i * 5, 15 + (i + s.t // 4) % 2, 4, 7, "#d86a8a"), s.r(10 + i * 5, 18, 2, 1, "#ffb8c8")
    s.paper(33, 13, 11, 7, "#f0f8f0")


@scene
def bedtime(s, f):
    s.sky("#101c44", "#162450", "#1c2c5c"), s.stars(8, 8), s.r(0, 18, W, 4, "#4a4668")
    s.r(7, 13, 20, 6, "#8a5e3c"), s.r(8, 12, 18, 4, "#ffd9a0"), s.r(8, 15, 18, 3, "#58a8c0")
    s.disc(13, 11, 3, "#d86a8a"), s.r(11, 11, 2, 1, INK), s.r(15, 11, 2, 1, INK), s.r(13, 13, 2, 1, INK)
    for i in range(3):
        s.r(18 + i * 3, 13 + (i + s.t // 5) % 2, 2, 3, "#d86a8a")
    k = s.t // 5 % 3
    s.r(18 + k, 7 - k, 2, 1, WHITE), s.r(21 + k, 4 - k, 3, 1, WHITE)


@scene
def deep(s, f):
    glow = "glow" in f
    s.sky("#04081a", "#050c22", "#081430"), s.r(0, 20, W, 2, "#24243c")
    if glow:
        n = min(20, s.t)
        for i in range(n):
            x, y = i * 13 % W, 21 - i * 7 % 20
            s.glow(x, y, 3, ("#5af0d8", "#ffe08a", "#a0b0ff")[i % 3]), s.r(x, y, 1, 1, WHITE)
        s.r(0, 0, W, H, "#5ac8d820")
    s.bubbles(None, 5)


@scene
def whaleeye(s, f):
    s.sky("#04081a", "#081430")
    s.disc(38, 12, 18, "#3a5c80"), s.disc(39, 13, 15, "#4a7098")
    for i in range(6):
        s.r(24 + i * 4, 17 + i % 2, 3, 1, "#8ab0cc")
    lid = min(5, s.t // 5)
    s.disc(30, 10, 3, "#22344e")
    if lid:
        s.r(28, 12 - lid, 5, lid, WHITE), s.r(30, 12 - lid, 2, lid, INK)
    else:
        s.r(27, 11, 7, 1, INK)


@actor
def bottles(s, x, y, t):
    for i in range(7):
        bx = 2 + i * 7 - i % 2 * 2
        by = min(17 - i % 2, (t + i * 4) % 30 - 3 if i < 3 else 17)
        s.r(bx, by - 3, 3, 4, "#8fe0c0"), s.r(bx + 1, by - 5, 1, 2, "#8fe0c0"), s.r(bx + 1, by - 2, 1, 2, "#fff0cc"), s.r(bx + 1, by - 6, 1, 1, "#b8834f")


@actor
def octo(s, x, y, t):
    b = t % 13 == 0
    s.r(x - 5, y - 13, 11, 8, "#d86a8a"), s.r(x - 4, y - 14, 9, 1, "#f08aa4"), s.r(x - 4, y - 5, 9, 2, "#d86a8a")
    for e in (-3, 2):
        s.r(x + e, y - 11, 3, 1 if b else 3, WHITE), s.r(x + e + 1, y - 10, 1, 0 if b else 2, INK)
    s.r(x - 1, y - 7, 3, 1, "#8a3a54"), s.r(x - 3, y - 16, 7, 2, "#3a5a86"), s.r(x - 4, y - 14, 9, 1, "#2a4468"), s.r(x, y - 15, 1, 1, "#ffda76")
    for i in range(6):
        s.r(x - 7 + i * 3, y - 4 + (i + t // 3) % 2, 2, 4, "#d86a8a"), s.r(x - 7 + i * 3 + (i > 2) * 1 - (i < 3), y - 1, 2, 1, "#f08aa4")


@actor
def stamps(s, x, y, t):
    for i in range(8):
        side, n = (-1 if i % 2 else 1), i // 2
        px, py = x + side * (9 + n * 3), y - 12 + n * 3
        down = (t + i * 3) % 6 < 3
        s.line(x + side * 5, y - 7 + n, px, py + down, "#d86a8a"), s.r(px - 1, py + down, 3, 2, "#c8433f"), s.r(px - 1, py + 3, 3, 1, "#fff0cc")


@actor
def bei(s, x, y, t):
    y += (0, 0, 1, 1)[t // 3 % 4]
    s.r(x - 2, y - 2, 2, 2, "#ffb040"), s.r(x + 1, y - 2, 2, 2, "#ffb040"), s.r(x - 2, y - 6, 5, 4, "#38a8b0"), s.r(x - 3, y - 5, 1, 3, "#38a8b0"), s.r(x + 3, y - 5, 1, 3, "#38a8b0")
    s.r(x - 3, y - 12, 7, 6, "#d8f4ff"), s.r(x - 2, y - 11, 5, 4, SKIN), s.r(x - 2, y - 11, 5, 1, "#6a3a34"), s.r(x - 1, y - 9, 1, 1, INK), s.r(x + 1, y - 9, 1, 1, INK)
    s.r(x + 3, y - 4, 3, 3, "#c8433f"), s.r(x + 3, y - 4, 3, 1, "#fff0cc")


@actor
def turtle(s, x, y, t):
    y += (0, 0, 1, 1)[t // 3 % 4]
    bei(s, x - 1, y - 3, 0)
    s.r(x - 8, y - 3, 15, 4, "#5a8a4a"), s.r(x - 6, y - 5, 11, 2, "#7aae5e"), s.r(x - 4, y - 4, 2, 2, "#3e6a3a"), s.r(x + 1, y - 4, 2, 2, "#3e6a3a")
    s.r(x + 7, y - 4, 4, 4, "#a8cc88"), s.r(x + 9, y - 3, 1, 1, INK)
    a = t // 3 % 2
    s.r(x - 6, y + 1 + a, 4, 2, "#a8cc88"), s.r(x + 2, y + 2 - a, 4, 2, "#a8cc88")


def fishy(c, d):
    def fn(s, x, y, t):
        x += (0, 1, 1, 0)[t // 3 % 4]
        s.r(x - 2, y - 1, 5, 4, c), s.r(x + 3, y - 2, 2, 2, c), s.r(x + 3, y + 2, 2, 2, c), s.r(x, y - 1, 1, 4, d), s.r(x - 1, y, 1, 1, INK)
    return fn


CAST.update(fish=fishy("#ff9a48", WHITE), fish2=fishy("#6ad0f0", "#ffe08a"))


@actor
def jelly(s, x, y, t):
    y += (0, 1, 2, 1)[t // 3 % 4]
    s.glow(x, y, 6, "#c8a0ff"), s.r(x - 3, y - 2, 7, 3, "#d8b8ff"), s.r(x - 2, y - 3, 5, 1, "#f0e0ff")
    for i in range(3):
        s.r(x - 2 + i * 2, y + 1, 1, 3 + (i + t // 3) % 2, "#d8b8ffb0")


@actor
def glow(s, x, y, t):
    s.glow(x, y, 4 + t // 4 % 3, "#a0f0e0"), s.r(x, y, 1, 1, WHITE)


@actor
def glowletter(s, x, y, t):
    s.glow(x, y, 6 + t // 4 % 3, "#a0f0e0"), s.r(x - 4, y - 3, 9, 6, "#f0f8f0"), s.line(x - 4, y - 3, x, y, "#88b8b0"), s.line(x + 4, y - 3, x, y, "#88b8b0")


CAST["bubbles"] = lambda s, x, y, t: s.bubbles(x, 7)


@actor
def teeth(s, x, y, t):
    w = min(24, 8 + t)
    for i in range(0, w, 3):
        s.r(x - w // 2 + i, y - 5, 2, 2, WHITE), s.r(x - w // 2 + i, y - 3, 1, 1, WHITE), s.r(x - w // 2 + i + 1, y + 3, 1, 1, WHITE), s.r(x - w // 2 + i + 1, y + 4, 2, 2, WHITE)
    s.r(x - 8, y - 10, 2, 2, "#ffe08a"), s.r(x + 6, y - 10, 2, 2, "#ffe08a")


@actor
def angler(s, x, y, t):
    s.r(x - 7, y - 5, 14, 10, "#6a5a8a"), s.r(x - 8, y - 3, 16, 6, "#6a5a8a"), s.r(x + 8, y - 4, 3, 8, "#54467a"), s.r(x - 3, y - 7, 5, 2, "#54467a")
    s.r(x - 5, y - 3, 4, 4, WHITE), s.r(x - 5, y - 1, 2, 2, INK), s.r(x - 8, y + 2, 6, 1, WHITE)
    s.line(x - 1, y - 7, x - 7, y - 10, "#8a7ab0"), s.glow(x - 9, y - 8, 6, "#ffe08a"), s.r(x - 10, y - 9, 3, 3, "#fff6c8")
    if y > 12:  # 正在看书
        s.r(x - 13, y + 1, 5, 5, "#c8433f"), s.r(x - 12, y + 1, 3, 4, "#fff0cc")


@actor
def down(s, x, y, t):
    k = t // 3 % 3
    s.r(x, 8 + k, 1, 7, "#ffda76"), s.r(x - 2, 13 + k, 5, 1, "#ffda76"), s.r(x - 1, 14 + k, 3, 1, "#ffda76")


@actor
def arrow(s, x, y, t):
    at = [(-14, 0), (-9, 0), (-4, 0), (1, 0), (6, 0), (11, 0), (7, -4), (3, -7), (7, 4), (3, 7)]
    for i, (dx, dy) in enumerate(at):
        late = 6 if i == 7 and t < 12 else 0
        s.r(x + dx - late, y + dy, 3, 2, "#ffc860"), s.r(x + dx - late - 1, y + dy - (i + t // 2) % 2, 1, 2, "#ffc860"), s.r(x + dx - late + 2, y + dy, 1, 1, INK)


@actor
def reach(s, x, y, t):
    k = min(9, t // 2)
    for i in range(6):
        s.line(14, 12, 14 + k * 2, y - 8 + i * 3, "#d86a8a"), s.r(14 + k * 2, y - 8 + i * 3, 2, 1, "#f08aa4")


@actor
def whale(s, x, y, t):
    awake = s.awake
    y += (0, 0, 1, 1)[t // 5 % 4]
    s.disc(x + 4, y, 8, "#4a7098"), s.disc(x - 2, y + 1, 7, "#4a7098"), s.r(x - 14, y - 1, 12, 7, "#4a7098"), s.r(x - 19, y - 4, 6, 4, "#3a5c80"), s.r(x - 20, y - 7, 3, 4, "#3a5c80"), s.r(x - 15, y - 6, 3, 3, "#3a5c80")
    s.r(x - 6, y + 5, 17, 3, "#b8d0dc"), s.r(x - 3, y + 3, 5, 3, "#3a5c80")
    for i in range(4):
        s.r(x - 4 + i * 4, y + 6, 1, 2, "#8ab0cc")
    if awake:
        s.r(x + 7, y - 1, 2, 2, WHITE), s.r(x + 8, y, 1, 1, INK), s.r(x + 9, y + 3, 4, 1 + t // 3 % 2, "#22344e")
    else:
        s.r(x + 6, y, 3, 1, INK)


@actor
def mailbox(s, x, y, t):
    s.r(x, y - 5, 2, 6, "#6a4a3c"), s.r(x - 3, y - 11, 8, 6, "#e85c5c"), s.r(x - 2, y - 9, 6, 1, INK), s.r(x + 5, y - 12, 1, 4, "#ffda76"), s.r(x - 2, y - 7, 6, 1, "#fff0cc")
    s.glow(x + 1, y - 8, 7, "#a0f0e0")


# ---------- 面包店与怪盗 ----------

def bun(s, x, y, c="#e8a04e"):
    """一只牛角包。"""
    s.r(x + 1, y, 4, 1, c), s.r(x, y + 1, 6, 1, c), s.r(x, y + 2, 2, 1, "#b8702e"), s.r(x + 4, y + 2, 2, 1, "#b8702e"), s.r(x + 2, y, 1, 2, "#b8702e")


@scene
def shop(s, f):
    s.sky("#e0b088", "#d8a47c", "#d09870"), s.r(0, 18, W, 4, "#8a5a44"), s.r(0, 18, W, 1, "#b87e5c")
    s.r(1, 6, 12, 12, "#9a5040"), s.r(3, 10, 8, 6, "#4a2428"), s.r(2, 4, 10, 2, "#7a3e34")
    for i in range(4):
        s.r(4 + i * 2, 15 - (s.t + i) % 3, 1, 1 + (s.t + i) % 3, ("#ffb040", "#ff7a48")[i % 2])
    s.r(15, 2, 11, 10, "#8a5a44"), s.r(16, 3, 9, 8, "#1c2850"), s.r(20, 3, 1, 8, "#8a5a44"), s.r(23, 4, 1, 1, "#ffe9bd")
    if "shadow" in f:
        for dx, y, w, h in ((-1, 7, 5, 4), (0, 4, 3, 3), (-1, 6, 5, 1)):  # 只在窗格里露脸
            a = 16 + s.t // 2 % 13 + dx
            if a + w > 16 and a < 25:
                s.r(max(16, a), y, min(25, a + w) - max(16, a), h, "#05050f")
        s.r(20, 3, 1, 8, "#8a5a44")
    if "bells" in f:
        for i in range(4):
            s.r(16 + i * 3, 3, 1, 2, "#c8433f"), s.r(15 + i * 3, 5 + (s.t // 3 + i) % 2 * ("open" not in f), 2, 2, "#ffda76")
    s.r(28, 5, 17, 1, "#8a5a44"), s.r(28, 10, 17, 1, "#8a5a44")
    if "empty" not in f:
        for i in range(2):
            bun(s, 29 + i * 6, 7)
        s.r(41, 6, 4, 4, "#c8743e"), s.r(29, 2, 4, 3, "#e8a04e"), s.r(35, 2, 6, 3, "#c8743e")
    if "gone" in f:
        s.r(28, 0, 17, 11, "#8a5a44"), s.r(30, 1, 13, 8, "#a87858"), s.r(33, 2, 7, 6, "#5a3a30")
        for a in ((33, 1), (39, 1), (33, 8), (39, 8)):
            s.r(*a, 1, 1, "#ffda76")
    s.r(22, 14, 22, 2, "#c88a5e"), s.r(23, 16, 20, 4, "#a86c4a")


@scene
def street(s, f):
    day, snow = "day" in f, "snow" in f
    s.sky(*(("#f8c890", "#fcd8a8", "#fce8c8") if day else ("#1c2244", "#262c50", "#30365a")))
    s.r(0, 2, 24, 15, "#b87058" if day else "#5a3e4a"), s.r(0, 5, 24, 3, "#e85c5c")
    for x in range(0, 24, 4):
        s.r(x, 5, 2, 3, WHITE)
    s.r(2, 9, 11, 6, "#ffe08a"), bun(s, 4, 11), s.r(16, 8, 6, 9, "#6a4438"), s.r(20, 12, 1, 1, "#ffda76")
    if not day:
        s.glow(8, 12, 8, "#ffe08a")
    s.r(24, 6, 22, 11, "#8a6a78" if day else "#3a3450"), s.r(38, 4, 1, 13, "#2c2636"), s.r(37, 3, 3, 3, "#ffe08a")
    s.r(0, 17, W, 5, "#c8b8b0" if day else "#e4ecf8" if snow else "#4a4660"), s.r(0, 17, W, 1, "#ffffff60")
    if snow:
        s.snow(9)


@scene
def rivalstreet(s, f):
    night = "night" in f
    s.sky(*(("#1c2244", "#262c50", "#30365a") if night else ("#8cc4e8", "#b4dcf0", "#d8ecf4")))
    s.r(15, 1, 31, 16, "#c8a04a" if not night else "#6a5a4a"), s.r(15, 4, 31, 4, "#ffda76" if not night else "#a8904a"), strokes(s, 21, 4, 5, "#8a5a2c")
    s.r(18, 9, 13, 6, "#ffe9a0" if not night else "#2a3050"), s.r(34, 9, 7, 8, "#6a4438"), s.r(35, 12, 1, 1, "#ffda76")
    bun(s, 19, 11), bun(s, 25, 11), s.r(0, 17, W, 5, "#b8a8a8" if not night else "#4a4660")
    if not night:
        for i in range(8):
            s.r(15 + i * 4, 1 + i % 2, 2, 2, ("#e85c5c", "#58b8ed", "#83e7ba")[i % 3])


@scene
def roof(s, f):
    s.sky("#1a1f48", "#262a5a", "#383468"), s.stars(10, 8)
    s.disc(35, 6, 5, "#fff0c0"), s.r(33, 5, 2, 2, "#e8d49a"), s.r(37, 8, 1, 1, "#e8d49a")
    s.r(0, 15, W, 7, "#7a3e4a")
    for y in (15, 18, 21):
        for x in range(y % 2 * 3, W, 6):
            s.r(x, y, 5, 2, "#9a5058")
    s.r(4, 9, 5, 6, "#5a3a44"), s.r(3, 8, 7, 1, "#8a5a5e")
    for i in range(3):
        s.r(5 + (i + s.t // 4) % 3, 6 - i * 2, 3, 1, "#ffffff50")


@scene
def rival(s, f):
    s.sky("#6a5a4a", "#746250"), s.r(0, 18, W, 4, "#4a3a34"), s.r(30, 4, 14, 14, "#8a7a6a"), s.r(32, 9, 9, 6, "#2f2a30"), s.r(33, 13, 7, 2, "#ff7a48")
    s.r(0, 0, W, 2, "#54463e"), s.r(22, 2, 1, 2, INK), s.r(21, 4, 3, 1, "#ffe08a"), s.glow(22, 5, 8 - s.t // 7 % 2, "#ffe08a")


@scene
def tray(s, f):
    s.sky("#e0b088", "#d8a47c"), s.r(2, 4, 42, 15, "#8aa4b4"), s.r(3, 5, 40, 13, "#c8d8e0"), s.r(3, 17, 40, 1, "#a0b4c0")
    for j in range(2):
        for i in range(4):
            x, y = 6 + i * 9, 6 + j * 6
            if (i, j) == (2, 1):
                for a in range(6):  # 少了的那一只，只剩几粒碎屑
                    s.r(x + a * 3 % 7, y + 1 + a % 3, 1, 1, "#b8702e")
                if s.t % 8 < 5:
                    glyph(s, "?", x + 2, y - 1, "#c8433f")
            else:
                s.r(x + 1, y, 6, 2, "#e8a04e"), s.r(x, y + 1, 8, 2, "#e8a04e"), s.r(x, y + 3, 2, 1, "#b8702e"), s.r(x + 6, y + 3, 2, 1, "#b8702e")
                s.r(x + 2, y, 1, 3, "#b8702e"), s.r(x + 5, y, 1, 3, "#b8702e")


def tophat(s, x, y, c="#3c3260"):
    s.r(x, y, 5, 4, c), s.r(x, y + 3, 5, 1, "#e85c74"), s.r(x - 2, y + 4, 9, 1, c)


@scene
def card(s, f):
    s.sky("#d8a47c"), s.disc(23, 11, 13, "#f8f4ec"), s.disc(23, 11, 10, "#e8e0d4"), s.paper(11, 4, 25, 14, "#fffaf0")
    strokes(s, 14, 7, min(5, 1 + s.t // 2), "#3c3260", 2), strokes(s, 14, 12, max(0, min(3, s.t // 2 - 4)), "#3c3260", 1), tophat(s, 28, 11)


@scene
def bows(s, f):
    s.sky("#1c2850", "#243060"), s.r(0, 2, W, 1, "#c8433f")
    for i in range(3):
        x = 6 + i * 8
        s.r(x - 3, 2, 2, 5, "#e8404c"), s.r(x - 1, 3, 2, 3, "#e8404c"), s.r(x + 4, 2, 2, 5, "#e8404c"), s.r(x + 2, 3, 2, 3, "#e8404c"), s.r(x + 1, 3, 1, 3, "#7a1c28"), s.r(x - 1, 7, 5, 4, "#ffda76"), s.r(x - 2, 11, 7, 1, "#c8943e"), s.r(x + 1, 12, 1, 1, "#c8943e")
    s.paper(28, 8, 17, 12, "#fffaf0"), strokes(s, 31, 10, 2, "#3c3260", 2), tophat(s, 36, 14)


@scene
def buttons(s, f):
    s.sky("#d8a47c"), s.r(0, 0, W, H, "#e8c8a0")
    s.disc(23, 24, 15, SKIN), s.r(8, 16, 30, 6, SKIN), s.r(6, 11, 4, 8, SKIN)
    for i, c in enumerate(("#e85c5c", "#58b8ed", "#83c060")):
        if s.t > i * 4:
            x, y = 14 + i * 9, 12 - i % 2 * 2
            s.disc(x, y, 3, c), s.disc(x, y, 2, c)
            for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                s.r(x + a, y + b, 1, 1, WHITE)


@scene
def thieftalk(s, f):
    s.sky("#1a1f48", "#383468"), s.disc(38, 5, 5, "#fff0c0")
    s.r(12, 10, 21, 1, "#2c2444"), s.r(15, 0, 15, 10, "#3c3260"), s.r(15, 7, 15, 3, "#e85c74"), s.r(15, 11, 15, 9, SKIN), s.r(15, 11, 2, 6, "#d8d4d0"), s.r(28, 11, 2, 6, "#d8d4d0")
    s.r(16, 12, 13, 4, INK)
    for x in (18, 24):
        s.r(x, 13, 3, 1 if s.t % 14 == 0 else 2, WHITE), s.r(x + 1, 13, 1, 2, INK)
    s.r(20, 18, 5, 1 + s.t // 2 % 2, "#a04848"), s.r(19, 17, 3, 1, "#d8d4d0"), s.r(23, 17, 3, 1, "#d8d4d0"), s.r(10, 20, 25, 2, "#2c2444")


@scene
def scopeview(s, f):
    s.sky("#050510"), s.disc(23, 10, 11, "#8a7a68"), s.disc(23, 10, 9, "#746250")
    boss(s, 21, 19, s.t)
    s.r(25, 11, 7, 5, "#7a4a9a"), s.r(26, 12, 5, 3, "#fff0cc"), s.r(28, 11, 1, 5, "#7a4a9a"), s.r(29, 12, 2 - s.t // 4 % 2, 1, "#a89068")
    s.r(23, 0, 1, 3, "#050510"), s.r(13, 10, 3, 1, "#050510"), s.r(31, 10, 3, 1, "#050510")


@scene
def recipe(s, f):
    s.sky("#746250"), s.r(5, 2, 36, 18, "#7a4a9a"), s.r(6, 3, 17, 16, "#fff0cc"), s.r(24, 3, 16, 16, "#e8d8a8"), s.r(23, 3, 1, 17, "#54306e")
    bun(s, 11, 5)
    for i in range(3):
        s.r(8, 10 + i * 3, 12 - i * 2, 1, "#a89068")
    for i in range(16):
        s.r(24, 3 + i, 1 + (i * 5) % 4, 1, "#fff0cc")
    if s.t % 10 < 7:
        glyph(s, "?", 31, 6, "#c8433f", 2)


@scene
def hatpage(s, f):
    s.sky("#746250", "#6a5a4a")
    s.r(12, 8, 22, 12, "#3c3260"), s.r(12, 9, 22, 3, "#e85c74"), s.r(7, 6, 32, 2, "#2c2444"), s.r(12, 5, 22, 1, INK)
    y = 6 - min(6, s.t // 3)
    s.r(17, y, 12, 6 - y, "#fff0cc"), s.r(17, y, 12, 1, "#e8d8a8"), s.r(17, 5, 12, 1, "#e8d8a8")
    for i in range(3):
        if y + 2 + i * 2 < 5:
            s.r(19, y + 2 + i * 2, 8 - i * 2, 1, "#7a4a9a")
    s.r(4, 14, 8, 5, SKIN), s.r(34, 14, 8, 5, SKIN), s.r(0, 16, 6, 6, "#3c3260"), s.r(40, 16, 6, 6, "#3c3260")


@scene
def lastpage(s, f):
    s.sky("#e0b088"), s.paper(7, 1, 32, 20, "#fff0cc")
    for i in range(20):
        s.r(7 - (i * 5) % 3 // 2, 1 + i, 1, 1, "#fff0cc")
    n = min(9, s.t // 2)
    strokes(s, 13, 4, min(4, n), "#7a4a9a", 2), strokes(s, 11, 9, max(0, min(6, n - 3)), "#7a4a9a", 1)
    for i, c in enumerate(("#e85c5c", "#ffb040", "#58b8ed", "#83c060")):
        s.disc(14 + i * 6, 16, 1, SKIN), s.r(13 + i * 6, 18, 3, 2, c), s.r(13 + i * 6, 14, 3, 1, "#6a4438")


@scene
def sill(s, f):
    s.sky("#1c2244", "#30365a"), s.stars(9, 10), s.disc(37, 5, 3, "#fff0c0")
    for x in (0, 22, 44):
        s.r(x, 0, 2, 16, "#8a5a44")
    s.r(0, 15, W, 3, "#c88a5e"), s.r(0, 18, W, 4, "#a86c4a"), s.glow(14, 11, 10, "#ffe08a")
    s.r(7, 14, 15, 2, "#f8f4ec"), s.r(10, 9, 9, 3, "#e8a04e"), s.r(8, 11, 13, 2, "#e8a04e"), s.r(8, 13, 3, 1, "#b8702e"), s.r(18, 13, 3, 1, "#b8702e")
    for x in (11, 14, 17):
        s.r(x, 9, 1, 4, "#b8702e")
    s.paper(26, 6, 16, 9, "#fffaf0"), strokes(s, 28, 8, 2, "#c8433f", 2), tophat(s, 36, 8)
    for i in range(3):
        s.r(11 + i * 3 + s.t // 4 % 2, 5 - (s.t // 3 + i) % 3, 1, 2, "#ffffff80")


@actor
def yuan(s, x, y, t):
    s.folk(x, y, "#f4a0b0", "#8a5030", hat="chef", trim=WHITE), s.r(x - 1, y - 5, 3, 2, WHITE)


@actor
def thief(s, x, y, t):
    s.r(x - 4, y - 7, 9, 6, "#2c2444"), s.folk(x, y, "#4a3e78", "#d8d4d0", hat="top"), s.r(x - 1, y - 8, 4, 1, INK)
    if (t + x) % 17:
        s.r(x, y - 8, 1, 1, WHITE), s.r(x + 2, y - 8, 1, 1, WHITE)


@actor
def old(s, x, y, t):
    s.folk(x, y, "#4a3e78", "#d8d4d0"), s.r(x - 2, y - 7, 5, 1, "#e8e4e0"), tophat(s, x + 5, y - 6)


@actor
def ding(s, x, y, t):
    a = s.moving and t % 2
    s.r(x - 2 + a, y - 2, 2, 2, INK), s.r(x + 1 - a, y - 2, 2, 2, INK), s.r(x - 2, y - 5, 5, 3, "#5a9ac8"), s.r(x - 2, y - 8, 5, 3, SKIN), s.r(x - 2, y - 9, 5, 2, "#2f2430")
    s.r(x - 1, y - 7, 1, 1, INK), s.r(x + 1, y - 7, 1, 1, INK)


@actor
def dinghat(s, x, y, t):
    ding(s, x, y, t), s.r(x - 2, y - 10, 5, 2, WHITE), s.r(x - 3, y - 11, 7, 1, WHITE)


@actor
def boss(s, x, y, t):
    s.folk(x, y, "#c89a3e", "#3a2c3c", trim="#f4ead8"), s.r(x - 1, y - 7, 2, 1, "#3a2c3c"), s.r(x + 1, y - 7, 2, 1, "#3a2c3c"), s.r(x - 2, y - 6, 5, 1, "#c8433f")


@actor
def tears(s, x, y, t):
    for i in range(4):
        s.r(x - 3 + i % 2 * 6, y - 8 + (t + i * 3) % 7, 1, 2, "#8fdcff")


@actor
def table(s, x, y, t):
    s.r(x - 11, y - 6, 23, 2, WHITE), s.r(x - 11, y - 4, 23, 2, "#e8404c")
    for i in range(6):
        s.r(x - 10 + i * 4, y - 4, 2, 2, WHITE)
    s.r(x - 10, y - 2, 1, 3, "#6a4438"), s.r(x + 10, y - 2, 1, 3, "#6a4438")
    for i in range(3):
        bun(s, x - 10 + i * 7, y - 9)


@actor
def plate(s, x, y, t):
    s.r(x - 3, y, 8, 1, WHITE), s.r(x - 1, y - 1, 1, 1, "#5a5ab0"), s.r(x + 2, y - 1, 1, 1, "#e8a04e"), s.r(x - 4, y - 7, 9, 5, "#fffaf0"), s.r(x - 2, y - 5, 5, 1, "#3c3260")


@actor
def dough(s, x, y, t):
    s.r(x - 4, y - 3 + t // 5 % 2, 9, 3 - t // 5 % 2, "#fff0d8"), s.r(x - 5, y - 1, 11, 1, "#e8d4b8")


@actor
def flat(s, x, y, t):
    s.r(2, 13, 22, 2, "#a87858"), s.r(3, 15, 2, 5, "#6a4a3c"), s.r(21, 15, 2, 5, "#6a4a3c")
    for i in range(4):
        s.r(3 + i * 5, 12, 5, 1, "#8a5a2c"), s.r(4 + i * 5, 11, 2, 1, "#c8743e")


@actor
def prints(s, x, y, t):
    n = min(9, t // 2)
    for i in range(n):
        if s.loop:  # 小脚印在店门口绕圈
            a = i * .7
            s.r(22 + math.cos(a) * 17, 19 + math.sin(a) * 2, 2, 1, "#54608a")
        else:
            s.r(18 + i * 3, 18 + i % 2, 2, 1, "#54608a"), s.r(18 + i * 3, 20 + i % 2, 1, 1, "#54608a")


@actor
def ask(s, x, y, t):
    if t % 8 < 6:
        glyph(s, "?", x - 1, y - 5, "#ffda76")


@actor
def scope(s, x, y, t):
    s.line(x, y, x + 6, y - 2, "#e0b04a"), s.line(x, y + 1, x + 6, y - 1, "#c8943e")
    for i in range(8):
        s.r(x + 8 + i, y - 2 + i // 4, 1, 1, "#ffe08a70")


@actor
def rivalwin(s, x, y, t):
    s.r(x - 6, 11, 13, 11, "#c8a04a"), s.r(x - 4, 13, 9, 6, "#ffe9a0"), s.r(x - 1, 14, 3, 5, INK)


def buntray(s, x, y, t):
    s.r(x - 5, y, 12, 1, "#8aa4b4"), bun(s, x - 5, y - 3), bun(s, x + 1, y - 3)


CAST["tray"] = buntray


@actor
def counter(s, x, y, t):
    """重画一遍柜台，挡住躲在后面的人。"""
    s.r(22, 14, 22, 2, "#c88a5e"), s.r(23, 16, 20, 4, "#a86c4a")


def breadbag(s, x, y, t):
    s.r(x - 3, y - 7, 7, 7, "#d8b078"), s.r(x - 3, y - 8, 2, 1, "#d8b078"), s.r(x + 1, y - 8, 2, 1, "#d8b078"), s.r(x - 1, y - 10, 2, 3, "#e8a04e"), s.r(x + 1, y - 9, 2, 2, "#c8743e")
    for i in range(3):
        s.r(x - 1 + i * 2, y - 13 - (t // 3 + i) % 3, 1, 2, "#ffffff90")


# ---------- 放映 ----------

def number(s, k):
    """「12>30」走到哪了。"""
    a, _, b = s.partition(">")
    return int(a) if not b else round(int(a) + (int(b) - int(a)) * k)


def shot(text, t):
    place, *cast = text.split()
    name, *flags = place.split("/")
    s = Stage(t)
    s.lit, s.cold, s.awake, s.loop = "frost" not in flags, "frost" in flags, "awake" in flags, "loop" in flags
    s.roll, s.play = False, name in ("band", "station")
    SCENES[name](s, flags)
    k = min(1, t / ROLL)
    for one in cast:
        who, _, at = one.partition(":")
        x, _, y = at.partition(",")
        s.moving = ">" in at and k < 1
        fn = CAST[who]
        if who == "bag" and name == "street":
            fn = breadbag
        fn(s, number(x, k), number(y, k) if y else 20, t)
    if not cast:  # 特写没有人，让一道淡光慢慢扫过去
        for y in range(H):
            s.r(t * 2 - 12 - y // 2, y, 5, 1, "#ffffff12")
    return s.p


MOTIF = {"mars": "space/mars ship:13,8", "light": "cliff/beam blink:39,15", "train": "ride", "post": "deep/awake/glow whale:26,12", "bread": "roof thief:20,14"}
TINT = {"mars": "#cf5e3e", "light": "#3c5ca0", "train": "#a8423e", "post": "#208a9c", "bread": "#c8743e"}


def title(key, ep, t):
    """片头：小海报、第几集，六个点表示演到哪。"""
    s = Stage(t)
    s.sky("#17122a", "#201838", "#2a2046"), s.stars(8, 22)
    s.r(5, 2, 12, 18, "#e0b04a"), s.r(6, 3, 10, 16, INK)
    paste(s.p, mini(key), 7, 3 + (t < 3))
    glyph(s, str(ep), 25, 3, "#ffe9a0", 2)
    for i in range(EPISODES):
        s.r(21 + i * 4, 17, 2, 2, "#ffda76" if i + 1 == ep and t // 3 % 2 or i + 1 < ep else "#5a4c70")
    return s.p


def finale(p, t, last):
    """片尾：画面收成一个圆，大结局再浮出一个「完」字。"""
    n = max(0, 34 - max(0, t - 6) * 3)
    s = Stage(t)
    s.p, s.r = p, p.rect
    for y in range(H):
        w = int(math.sqrt(max(0, n * n - (y - 11) ** 2) * 1.6))
        if w < 23:
            s.r(0, y, 23 - w, 1, "#0a0814"), s.r(23 + w, y, 23 - w, 1, "#0a0814")
    if n < 12:
        if last:
            for y, row in enumerate(WAN):
                for x, bit in enumerate(row):
                    if bit == "1":
                        s.r(15 + x * 2, 2 + y * 2, 2, 2, "#ffe9a0")
        else:
            for i in range(min(3, (t - 12) // 2)):
                s.r(17 + i * 5, 10, 3, 3, "#ffe9a0")
    return p


def paste(p, q, x, y):
    for j in range(q.h):
        o, a = ((y + j) * p.w + x) * 4, j * q.w * 4
        p.buf[o:o + q.w * 4] = q.buf[a:a + q.w * 4]


def picture(key, ep, n, t):
    """第 n 个画面：0 是片头，1 到 4 是正片，5 是片尾。"""
    e = PLAYS[key].eps[ep - 1]
    if not n:
        return title(key, ep, t)
    if n <= 4:
        return shot(e.shots[n - 1][1], t)
    return finale(shot(e.hook[1], t), t, ep == EPISODES)


def tv(key, ep, n, t):
    """连电视带银幕，50×34，和从前的太空电影一样大。"""
    p = Pixels(50, 34)
    r = p.rect
    r(4, 31, 42, 2, "#23192966"), r(20, 27, 10, 5, "#281d32"), r(13, 30, 24, 2, "#49354b")
    r(1, 0, 48, 29, "#72506a"), r(0, 1, 50, 27, "#221b33"), r(2, 2, 46, 24, "#0d1125"), r(43, 27, 3, 1, "#81f2c2")
    paste(p, picture(key, ep, n, t), 2, 3)
    return p


# ---------- 海报 ----------

def mini(key):
    """墙上那张，8×15。"""
    p = Pixels(8, 15)
    r = p.rect
    if key == "mars":
        r(0, 0, 8, 15, "#10142e"), r(1, 2, 1, 1, "#ffe9bd"), r(6, 1, 1, 1, "#8c9bff"), r(3, 8, 5, 5, "#cf5e3e"), r(2, 9, 6, 3, "#cf5e3e"), r(4, 9, 3, 1, "#f0a070"), r(2, 4, 4, 2, "#f4ead8"), r(1, 4, 1, 1, "#ffd16d"), r(6, 4, 1, 1, "#67cdd9")
    elif key == "light":
        r(0, 0, 8, 15, "#1c2850"), r(4, 3, 4, 2, "#ffe9a0a0"), r(0, 11, 8, 4, "#3c5ca0"), r(2, 4, 2, 8, "#f4ead8"), r(2, 6, 2, 1, "#e85c5c"), r(2, 9, 2, 1, "#e85c5c"), r(2, 3, 2, 1, "#ffe08a"), r(2, 2, 2, 1, "#c04858"), r(6, 8, 1, 1, "#ffda76")
    elif key == "train":
        r(0, 0, 8, 15, "#2a3a68"), r(3, 1, 2, 2, "#f4f8ff"), r(2, 3, 5, 3, "#8ca4d0"), r(0, 11, 8, 4, "#e4eefc"), r(0, 7, 4, 4, "#a8423e"), r(5, 7, 3, 4, "#c89a3e"), r(1, 8, 2, 1, "#ffe08a"), r(6, 8, 1, 1, "#ffe9a0"), r(1, 2, 1, 1, "#ffffff"), r(6, 5, 1, 1, "#ffffff")
    elif key == "post":
        r(0, 0, 8, 15, "#1c6c90"), r(0, 12, 8, 3, "#d8b888"), r(2, 3, 5, 4, "#d86a8a"), r(3, 5, 1, 1, "#ffffff"), r(5, 5, 1, 1, "#ffffff"), r(1, 7, 1, 2, "#d86a8a"), r(3, 7, 1, 3, "#d86a8a"), r(5, 7, 1, 3, "#d86a8a"), r(7, 7, 1, 2, "#d86a8a"), r(2, 10, 4, 2, "#f0f8f0")
    else:
        r(0, 0, 8, 15, "#2c2a5c"), r(5, 1, 2, 2, "#fff0c0"), r(3, 3, 3, 3, "#17142a"), r(2, 6, 5, 1, "#17142a"), r(3, 5, 3, 1, "#e85c74"), r(0, 11, 8, 4, "#c8743e"), r(2, 8, 4, 1, "#f0b060"), r(1, 9, 6, 1, "#f0b060"), r(1, 10, 1, 1, "#b8702e"), r(6, 10, 1, 1, "#b8702e")
    return p


def wall(key, new):
    """带框的墙上海报。今晚还没放时，框边亮一点金。"""
    p = Pixels(10, 17, "#5a3a40")
    p.rect(0, 0, 10, 1, "#ffd28d" if new else "#8a5e58"), p.rect(0, 16, 10, 1, "#3a262e")
    paste(p, mini(key), 1, 1)
    if new:
        p.rect(8, 14, 1, 1, "#ff7d73")
    return p


def poster(key):
    """窗口里的大海报，46×62：上面一幅剧照，下面是这部剧的主角们。"""
    p = Pixels(46, 62, TINT[key])
    r = p.rect
    r(1, 1, 44, 60, INK)
    s = Stage(9, 42, 58)
    r2 = s.r
    casts = {"mars": ("captain:9", "sapling:21", "bean:21,13", "man:34"), "light": ("lan:11", "oldlamp:22,15", "granny:35"),
             "train": ("qiao:8", "kid:19", "oldB:32"), "post": ("bei:10", "octo:27,20"), "bread": ("yuan:9", "dinghat:21", "thief:33")}
    deep = {"mars": ("#2a1a30", "#5e2f3c", "#a85038"), "light": ("#0e1330", "#1c2a50", "#3c5ca0"), "train": ("#1c2850", "#3a4a78", "#dce8f8"),
            "post": ("#0c2a4c", "#1a5a84", "#c8a878"), "bread": ("#1a1f48", "#4a3560", "#c8743e")}[key]
    for i in range(58):
        r2(0, i, 42, 1, deep[min(2, i * 3 // 58)])
    top = shot(MOTIF[key], 9)
    for j in range(H):  # 剧照放在上半张
        a = (j * W + (2 if key != "post" else 4)) * 4
        o = ((j + 5) * 42) * 4
        s.p.buf[o:o + 42 * 4] = top.buf[a:a + 42 * 4]
    r2(0, 4, 42, 1, "#ffda76"), r2(0, 27, 42, 1, "#ffda76")
    s.lit, s.cold, s.awake, s.loop, s.play, s.roll = True, False, True, False, True, False
    base = Stage(9, 42, 58)
    base.p, base.r = s.p, s.r
    base.__dict__.update({k: v for k, v in s.__dict__.items() if k not in ("p", "r")})
    r2(0, 50, 42, 8, "#00000038")
    for one in casts[key]:
        who, _, at = one.partition(":")
        x, _, y = at.partition(",")
        CAST[who](base, int(x), (int(y) if y else 20) + 30, 9)
    for i in range(5):
        r2(9 + i * 5, 54, 4, 2, "#ffe9a0")
    paste(p, s.p, 2, 2)
    return p
