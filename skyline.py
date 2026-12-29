"""每个城市的天际线。只有形状和颜色，river.py 画大窗的窗景，art.py 画客厅窗外那一小条。

地标函数的参数都一样：R 画方块，x 是中心，b 是地面，h 是高，w 是宽，c 是当时天色下的一组颜色。"""
from collections import namedtuple

Tones = namedtuple("Tones", "ink side glass glint lights night")
CITY = "伦敦"  # 换城市时由 wharf.set_city 改


def bar(R, x, y, w, h, color):
    """以 x 为中心的一段。"""
    if h > 0 and w > 0:
        R(x - w // 2, y, w, h, color)


def ball(R, x, y, r, color, shine=None):
    for i in range(-r, r + 1):
        half = round((r * r + r * .8 - i * i) ** .5) if r * r + r * .8 > i * i else 0
        R(x - half, y + i, half * 2 + 1, 1, color)
    if shine and r > 1:
        R(x - r // 2, y - r // 2, max(1, r // 2), 1, shine)


def spots(R, x, y, w, h, c):
    """窗户里的灯。"""
    for j in range(y + 1, y + h - 1, 3):
        for i in range(x + 1, x + w - 1, 3):
            v = (i * 7 + j * 5 + i * j) % 11
            if v < (6 if c.night else 3):
                R(i, j, 1, 1, c.lights if v < (5 if c.night else 1) else c.glint)


def taper(R, x, b, h, w, c, top=.5, waist=0):
    """上窄下宽的玻璃楼。waist 大于零时腰细两头宽。"""
    for i in range(h):
        f = i / h
        half = max(1, round(w / 2 * (1 - waist * 4 * f * (1 - f) if waist else 1 - (1 - top) * f)))
        R(x - half, b - i - 1, half * 2, 1, c.side)
        R(x - half + half // 2, b - i - 1, half + half // 2, 1, c.glass)
        R(x - half, b - i - 1, 1, 1, c.glint)
        if i % 3 == 1:
            for k in range(x - half + 2, x + half - 1, 3):
                if (k * 7 + i * 3) % 5 < (3 if c.night else 1):
                    R(k, b - i - 1, 1, 1, c.lights)


def lattice(R, x, b, h, w, c, paint, trim):
    """铁塔：两条往里收的腿，几层平台，尖上一根杆。"""
    for i in range(h):
        f = 1 - i / h
        half = round(w / 2 * f ** 2.2)
        color = trim if trim and i * 6 // h % 2 else paint
        thick = 2 if half > 2 else 1
        R(x - half, b - i - 1, thick, 1, color)
        R(x + half - thick + 1, b - i - 1, thick, 1, color)
        if half <= 2:
            R(x - half, b - i - 1, half * 2 + 1, 1, color)
        elif i % 4 == 2:
            R(x - half, b - i - 1, half * 2 + 1, 1, paint + "a0")
    for f in (.3, .56):
        half = round(w / 2 * (1 - f) ** 2.2) + 1
        R(x - half, b - round(h * f), half * 2 + 1, 2, paint)
        if c.night:
            for k in range(x - half, x + half + 1, 2):
                R(k, b - round(h * f), 1, 1, c.lights)


def eiffel(R, x, b, h, w, c):
    lattice(R, x, b, h, w, c, "#c9904f" if c.night else "#7d6353", "")


def tokyo(R, x, b, h, w, c):
    lattice(R, x, b, h, w, c, "#f2613f", "#fbe9da")


def mast(R, x, b, h, w, c, body="", pod="", at=.68, r=3, tip="#ff7166"):
    """细塔身上一个观景球：电视塔都是这样。"""
    body = body or c.side
    for i in range(round(h * at)):
        half = 2 if i < h * .22 else 1
        R(x - half, b - i - 1, half * 2, 1, body)
        R(x - half, b - i - 1, 1, 1, c.glint)
    ball(R, x, b - round(h * at), r, pod or c.glass, c.glint)
    R(x - r, b - round(h * at), r * 2 + 1, 1, c.lights)
    bar(R, x, b - h, 1, h - round(h * at) - r, c.glint)
    R(x, b - h, 1, 2, tip)


def berlin(R, x, b, h, w, c):
    mast(R, x, b, h, w, c, "#b9bccb", "#d5dbe6", .64, 3)
    for i in range(0, round(h * .22), 2):
        R(x, b - h + i, 1, 1, "#ff6b5e")


def toronto(R, x, b, h, w, c):
    mast(R, x, b, h, w, c, "#aab0c2", "#8e94ab", .66, 2)
    R(x - 4, b - round(h * .66), 9, 1, "#e9edf5")


def sydney(R, x, b, h, w, c):
    mast(R, x, b, h, w, c, "#a98a58", "#e6b659", .78, 3)


def pearl(R, x, b, h, w, c):
    pink, dark = "#e0698c", "#a4456c"
    for i in range(round(h * .26)):
        k = round(i * .45)
        R(x - 6 + k, b - i - 1, 1, 1, dark), R(x + 6 - k, b - i - 1, 1, 1, dark)
    bar(R, x, b - round(h * .72), 3, round(h * .72), "#b8a6bf")
    ball(R, x, b - round(h * .3), max(2, round(h * .13)), pink, "#ffc2d2")
    ball(R, x, b - round(h * .64), max(1, round(h * .085)), pink, "#ffc2d2")
    ball(R, x, b - round(h * .8), 1, pink)
    bar(R, x, b - h, 1, round(h * .2), c.glint)
    if c.night:
        for k in (-3, 0, 3):
            R(x + k, b - round(h * .3) + 1, 1, 1, c.lights)


def opener(R, x, b, h, w, c):
    """环球金融中心：顶上开一个口。"""
    taper(R, x, b, h, w, c, .7)
    bar(R, x, b - h + 2, 3, 4, c.ink)


def steps(R, x, b, h, w, c):
    """一层层往里收，尖上一根针。"""
    for i in range(4):
        k = max(2, w - i * 2)
        top = round(h * (.42 + i * .13))
        bar(R, x, b - top, k, top, c.side if i % 2 else c.glass)
        bar(R, x, b - top, k, 1, c.glint)
    spots(R, x - w // 2, b - round(h * .42), w, round(h * .42), c)
    bar(R, x, b - h, 1, round(h * .2), c.glint)


def slab(R, x, b, h, w, c):
    bar(R, x, b - h, w, h, c.side)
    bar(R, x + 1, b - h, w - 2, h, c.glass)
    bar(R, x, b - h, w, 1, c.glint)
    spots(R, x - w // 2, b - h, w, h, c)


def zun(R, x, b, h, w, c):
    taper(R, x, b, h, w, c, 1, .32)


def loop(R, x, b, h, w, c):
    """两条腿在顶上折着连起来。"""
    for k, tall in ((0, h), (w - 5, round(h * .82))):
        for i in range(tall):
            R(x - w // 2 + k + (i // 7 if not k else -(i // 7)), b - i - 1, 5, 1, c.side if i % 3 else c.glint)
    R(x - w // 2 + 1, b - h, w - 3, 6, c.glass), R(x - w // 2 + 1, b - h, w - 3, 1, c.glint)
    R(x - w // 2, b - 4, w, 4, c.side)
    spots(R, x - w // 2 + 2, b - h, w - 4, 6, c)


def gate(R, x, b, h, w, c):
    """红墙黄瓦的城楼。"""
    R(x - w // 2, b - round(h * .45), w, round(h * .45), "#a23a3a")
    for k in (-w // 4, 0, w // 4):
        R(x + k - 1, b - round(h * .25), 3, round(h * .25), "#3d2030")
    for lift, wide in ((.45, w + 2), (.75, w - 6)):
        y = b - round(h * lift)
        R(x - wide // 2, y - 2, wide, 2, "#d9a441"), R(x - wide // 2 + 2, y - 3, wide - 4, 1, "#f0c869")
        R(x - wide // 2 - 1, y - 3, 1, 1, "#d9a441"), R(x + wide // 2, y - 3, 1, 1, "#d9a441")
    R(x - w // 2 + 4, b - round(h * .75), w - 8, round(h * .3) - 3, "#a23a3a")
    for k in range(x - w // 2 + 6, x + w // 2 - 5, 3):
        R(k, b - round(h * .75) + 1, 1, 2, c.lights)


def canton(R, x, b, h, w, c):
    """小蛮腰。"""
    colors = ("#ff8f7d", "#ffd36e", "#8fe0b8", "#7cc4ff", "#c79bff") if c.night else (c.glint, c.glass)
    for i in range(round(h * .82)):
        f = i / (h * .82)
        half = max(1, round(w / 2 * (.36 + 2.2 * (f - .62) ** 2)))
        R(x - half, b - i - 1, half * 2 + 1, 1, colors[i // 4 % len(colors)] + ("" if i % 2 else "99"))
    bar(R, x, b - h, 1, round(h * .2), c.glint)


def ifc(R, x, b, h, w, c):
    taper(R, x, b, h, w, c, .72)
    for k in (-3, -1, 1, 3):
        R(x + k, b - h - 2, 1, 3, c.glint)


def prism(R, x, b, h, w, c):
    """中银大厦：三角形的玻璃，顶上两根杆。"""
    for i in range(h):
        k = w if i < h * .5 else max(2, round(w * (1 - (i / h - .5) * 1.5)))
        R(x - w // 2, b - i - 1, k, 1, c.glass)
        R(x - w // 2 + abs(i % (w * 2) - w) * k // w, b - i - 1, 1, 1, "#eef6ff")
    R(x - w // 2, b - h - 4, 1, 4, c.glint), R(x - w // 2 + 2, b - h - 4, 1, 4, c.glint)


def bamboo(R, x, b, h, w, c):
    """台北 101：八节，每节上宽下窄。"""
    base = round(h * .2)
    for i in range(base):
        half = round(w / 2 + 1 - i * .25)
        R(x - half, b - i - 1, half * 2, 1, c.side)
    each = max(2, round(h * .62 / 8))
    for n in range(8):
        y = b - base - n * each
        for i in range(each):
            half = w // 2 - 2 + (2 if i >= each // 2 else 0)
            R(x - half, y - i - 1, half * 2, 1, "#5f9c95" if i % 2 else "#79b8ab")
        R(x - w // 2 + 1, y - each, w - 2, 1, c.lights if c.night else "#cfeee0")
    top = b - base - each * 8
    bar(R, x, top - 2, 4, 2, "#5f9c95"), bar(R, x, b - h, 1, top - b + h, c.glint)


def sands(R, x, b, h, w, c):
    """金沙：三座楼顶着一条船。"""
    for k in (-1, 0, 1):
        slab(R, x + k * (w // 3), b, h - 3, max(4, w // 5), c)
    R(x - w // 2 - 2, b - h, w + 6, 2, "#e8dcc8"), R(x - w // 2, b - h + 2, w + 1, 1, c.side)
    for k in range(x - w // 2, x + w // 2 + 2, 3):
        R(k, b - h - 1, 1, 1, "#6fae83")


def wheel(R, x, b, h, w, c):
    from math import cos, sin
    r = h // 2 - 1
    for i in range(r * 7):
        a = i / (r * 7) * 6.2832
        R(x + r * cos(a), b - r - 2 + r * sin(a), 1, 1, c.glint)
    for i in range(8):
        for k in range(2, r, 2):
            R(x + k * cos(i * .785), b - r - 2 + k * sin(i * .785), 1, 1, c.glint + "70")
        R(x + r * cos(i * .785), b - r - 2 + r * sin(i * .785), 2, 2, c.lights)
    R(x - 2, b - 3, 1, 3, c.side), R(x + 2, b - 3, 1, 3, c.side)


def lotus(R, x, b, h, w, c):
    for k in range(-3, 4):
        tall = round(h * (1 - abs(k) * .16))
        for i in range(tall):
            R(x + k * w / 8 * (.35 + i / h * .75), b - i - 1, 2, 1, "#f3efe9" if (k + 3) % 2 else "#cfc7cf")


def tree(R, x, b, h, w, c):
    """晴空塔。"""
    for i in range(round(h * .8)):
        half = max(1, round(3.4 * (1 - i / h)))
        R(x - half, b - i - 1, half * 2, 1, "#b9cbe0" if i % 3 else "#8fa6c4")
    for f, k in ((.6, 7), (.76, 5)):
        bar(R, x, b - round(h * f), k, 2, "#dfe9f5"), bar(R, x, b - round(h * f) + 1, k, 1, c.lights)
    bar(R, x, b - h, 1, round(h * .22), "#dfe9f5")


def hill(R, x, b, h, w, c, color=""):
    for i in range(h):
        half = round(w / 2 * (1 - (i / h) ** 1.7) ** .8)
        R(x - half, b - i - 1, half * 2, 1, color or ("#2b3f4d" if c.night else "#5f8a78"))


def fuji(R, x, b, h, w, c):
    for i in range(h):
        half = round(w / 2 * (1 - i / h) ** 1.5) + 3
        snow = i > h * .66 - (i * 5 % 3)
        R(x - half, b - i - 1, half * 2, 1, ("#aab4d6" if c.night else "#f4f3fa") if snow else ("#39406a" if c.night else "#7f93bd"))


def beetham(R, x, b, h, w, c):
    """上半截比下半截宽一点。"""
    slab(R, x, b, round(h * .5), w - 2, c), slab(R, x + 1, b - round(h * .5), h - round(h * .5), w, c)
    R(x + w // 2 - 1, b - h - 3, 1, 3, c.glint)


def clock(R, x, b, h, w, c):
    """尖顶钟楼。"""
    stone, dark = "#b98f6c", "#7c5a50"
    bar(R, x, b - round(h * .3), w + 10, round(h * .3), dark), bar(R, x, b - round(h * .3), w + 10, 1, stone)
    bar(R, x, b - round(h * .7), w, round(h * .7), stone), bar(R, x + w // 2 - 1, b - round(h * .7), 2, round(h * .7), dark)
    for i in range(h - round(h * .7)):
        k = max(1, round(w * (1 - i / (h * .3))))
        bar(R, x, b - round(h * .7) - i - 1, k, 1, "#59677c")
    R(x - 1, b - round(h * .62), 3, 3, "#fff0b8")
    for k in range(-w // 2 - 3, w // 2 + 5, 3):
        R(x + k, b - round(h * .18), 1, 2, c.lights)


def empire(R, x, b, h, w, c):
    for f, k in ((.3, w + 4), (.68, w), (.78, w - 4), (.84, w - 6)):
        bar(R, x, b - round(h * f), max(2, k), round(h * f), "#8f8a9c" if not c.night else "#4b4a69")
        bar(R, x, b - round(h * f), max(2, k), 1, c.glint)
    spots(R, x - w // 2, b - round(h * .68), w, round(h * .68), c)
    bar(R, x, b - h, 1, round(h * .17), c.glint), R(x, b - h, 1, 1, "#ff7166")


def chrysler(R, x, b, h, w, c):
    slab(R, x, b, round(h * .62), w, c)
    for i in range(round(h * .22)):
        k = max(1, round(w * (1 - i / (h * .22)) ** .7))
        bar(R, x, b - round(h * .62) - i - 1, k, 1, "#e6ecf5" if i % 2 else c.lights)
    bar(R, x, b - h, 1, round(h * .18), "#e6ecf5")


def freedom(R, x, b, h, w, c):
    tall = round(h * .8)
    taper(R, x, b, tall, w, c, .55)
    for i in range(tall):
        R(x - w // 2 + round(i / tall * w * .7), b - i - 1, 1, 1, c.glint)
    bar(R, x, b - h, 1, h - tall, c.glint), R(x, b - h, 1, 1, "#ff7166")


def suspension(R, x, b, h, w, c, paint="", stone=False):
    """悬索桥：两座塔、一条桥面、垂下来的缆。"""
    paint = paint or "#d2553d"
    deck, legs = b - max(4, h // 4), (x - w // 4, x + w // 4)
    R(x - w // 2, deck, w, 2, paint)
    for i in range(w):
        px = x - w // 2 + i
        near = min(abs(px - k) for k in legs)
        span = w // 4
        y = deck - 1 - round((h - max(4, h // 4) - 2) * (1 - min(1, near / span)) ** 2)
        R(px, y, 1, 1, paint)
        if i % 4 == 0:
            R(px, y, 1, deck - y, paint + "60")
    for k in legs:
        if stone:
            R(k - 3, b - h, 7, h, paint), R(k - 1, b - h + 4, 1, h // 3, c.ink), R(k + 1, b - h + 4, 1, h // 3, c.ink)
        else:
            R(k - 2, b - h, 2, h, paint), R(k + 1, b - h, 2, h, paint)
            for j in range(b - h, b, 5):
                R(k - 2, j, 5, 1, paint)
        R(k, b - h - 1, 1, 1, c.lights)


def brooklyn(R, x, b, h, w, c):
    suspension(R, x, b, h, w, c, "#a27a62", True)


def pyramid(R, x, b, h, w, c):
    for i in range(h):
        half = max(0, round(w / 2 * (1 - i / h)))
        R(x - half, b - i - 1, half * 2 + 1, 1, "#e8e2dc" if not c.night else "#8f90b4")
        if i % 3 == 0 and half > 1:
            for k in range(x - half + 1, x + half, 2):
                R(k, b - i - 1, 1, 1, c.lights if c.night else c.side)


def dome(R, x, b, h, w, c, color=""):
    for i in range(h):
        half = round(w / 2 * (1 - (i / h) ** 2) ** .5)
        R(x - half, b - i - 1, half * 2, 1, color or "#e9e3ea")
        if i % 3 == 1:
            R(x - half, b - i - 1, half * 2, 1, c.side + "50")


def basilica(R, x, b, h, w, c):
    """山坡上的白教堂。"""
    hill(R, x, b, round(h * .45), w * 2, c)
    y = b - round(h * .4)
    white, shade = ("#f4ece2", "#cbbfc3") if not c.night else ("#b9b2cc", "#8a84a6")
    bar(R, x, y - round(h * .25), w, round(h * .25), white)
    for k, s in ((0, 1), (-w // 2 + 1, .5), (w // 2 - 1, .5)):
        dome(R, x + k, y - round(h * .25), round(h * .34 * s), max(3, round(w * .45 * s)), c, white)
        R(x + k, y - round(h * .25) - round(h * .34 * s) - 1, 1, 1, shade)
    R(x - 1, y - 3, 2, 3, c.lights)


def columns(R, x, b, h, w, c):
    """勃兰登堡门。"""
    stone, shade = ("#d8bd94", "#a78a70") if not c.night else ("#c79d62", "#6e5560")
    for k in range(0, w - 2, 4):
        R(x - w // 2 + k, b - round(h * .62), 2, round(h * .62), stone)
        R(x - w // 2 + k + 1, b - round(h * .62), 1, round(h * .62), shade)
    R(x - w // 2 - 1, b - round(h * .8), w + 1, round(h * .2), stone), R(x - w // 2 - 1, b - round(h * .64), w + 1, 1, shade)
    R(x - 3, b - h, 6, round(h * .2), "#6fa391"), R(x, b - h - 2, 1, 2, "#6fa391")


def leaning(R, x, b, h, w, c):
    """欧洲之门：两座楼对着歪。"""
    for side in (-1, 1):
        for i in range(h):
            R(x + side * (w // 2 - round(i * w * .22 / h)) - 3, b - i - 1, 6, 1, c.glass if i % 3 else c.side)
            R(x + side * (w // 2 - round(i * w * .22 / h)) - 3 + (i // 2 % 6), b - i - 1, 1, 1, "#e06a55")


def palace(R, x, b, h, w, c):
    stone, shade = ("#efe2cc", "#b7a392") if not c.night else ("#a79ab5", "#6d6585")
    bar(R, x, b - round(h * .55), w, round(h * .55), stone)
    for k in (-w // 2 + 2, w // 2 - 2, 0):
        tall = round(h * (.95 if k else .75))
        bar(R, x + k, b - tall, 4, tall, stone), bar(R, x + k, b - tall - 2, 2, 2, "#66758e")
    for k in range(x - w // 2 + 2, x + w // 2 - 1, 3):
        R(k, b - round(h * .4), 1, 3, c.lights if c.night else shade)


def namsan(R, x, b, h, w, c):
    hill(R, x, b, round(h * .52), w, c)
    y = b - round(h * .5)
    bar(R, x, y - round(h * .24), 2, round(h * .24), "#d9dbe6")
    bar(R, x, y - round(h * .3), 6, 4, "#c4c8d8"), bar(R, x, y - round(h * .26), 6, 1, "#7fd6ff" if c.night else c.lights)
    bar(R, x, b - h, 1, round(h * .22), "#ff8b78")


def opera(R, x, b, h, w, c):
    white, shade = ("#fbf6ee", "#d3c8c6") if not c.night else ("#c9c6e2", "#8d8ab2")
    R(x - w // 2, b - 3, w, 3, "#b08a77")
    for k, s in ((-.34, .62), (-.12, .86), (.1, 1), (.34, .55)):
        tall = round((h - 3) * s)
        for i in range(tall):
            wide = max(1, round(tall * .85 * (1 - (i / tall) ** 1.8)))
            left = round(x + w * k + i * .28)
            R(left - 2, b - 4 - i, wide, 1, white), R(left - 2, b - 4 - i, 1, 1, shade)


def arch(R, x, b, h, w, c):
    """悉尼海港大桥。"""
    steel, deck = "#5c6579" if not c.night else "#8b93b8", b - round(h * .36)
    for i in range(w):
        f = (i - w / 2) / (w / 2)
        y = b - round(h * (1 - f * f)) if abs(f) < .98 else b
        for t in (0, 3):
            R(x - w // 2 + i, min(b, y + t), 1, 1, steel)
        if i % 3 == 0:
            R(x - w // 2 + i, y, 1, max(0, deck - y), steel + "90")
    R(x - w // 2 - 6, deck, w + 12, 2, steel)
    for k in (-w // 2, w // 2):
        R(x + k - 2, b - round(h * .55), 5, round(h * .55), "#c7ac8a"), R(x + k - 2, b - round(h * .55), 5, 1, "#ecd6b4")
    if c.night:
        for i in range(0, w, 5):
            R(x - w // 2 + i, deck, 1, 1, c.lights)


WIDE = (eiffel, tokyo, clock, basilica, columns, leaning, palace, gate, loop, sands, wheel, namsan, opera, arch, suspension, brooklyn, dome)  # 画小了也要宽一点

# 每个城市：[(地标或楼的样子, 离中间多远, 高, 宽)]，单位和河岸到天顶的四十分之一差不多；后面是车的两种红绿蓝。
# 写成字的是普通楼："" 平顶，"diamond" 斜格，"steps" 收顶，"pyramid" 尖顶。靠前写的画在后面。
PLAN = {
    "曼彻斯特": ([("", -100, 14, 14), ("steps", -72, 18, 13), (clock, -44, 29, 7), ("", -22, 15, 16), (slab, 24, 27, 9), (slab, 36, 34, 9), (slab, 48, 30, 8),
              (slab, 58, 25, 8), (beetham, 0, 33, 9), ("", 80, 16, 18), ("diamond", 104, 15, 12)], ("#c9a21f", "#ffd84a"), [clock, beetham]),
    "巴黎": ([("", -104, 10, 22), ("", -78, 11, 20), (basilica, -52, 26, 22), ("", -26, 10, 20), ("", 24, 11, 22), (slab, 48, 25, 9), ("", 68, 11, 20), (dome, 86, 15, 13),
            ("", 106, 10, 22), (eiffel, 0, 38, 26)], ("#2f8f72", "#63cfa6"), [eiffel, basilica]),
    "柏林": ([("", -104, 12, 20), ("steps", -76, 17, 14), (columns, -46, 17, 26), ("", -18, 12, 16), (slab, 24, 19, 12), (dome, 46, 16, 18), ("", 70, 14, 20), ("diamond", 98, 18, 11),
            (berlin, 2, 38, 8)], ("#c99a1e", "#ffd24a"), [berlin, columns]),
    "马德里": ([("", -104, 11, 20), (palace, -72, 19, 32), ("", -38, 13, 18), (leaning, 0, 24, 26), (slab, 34, 34, 7), (opener, 45, 36, 8), (slab, 56, 35, 7), (taper, 67, 33, 8),
             ("", 90, 13, 22)], ("#3f63b8", "#7ea2ee"), [leaning, palace]),
    "北京": ([(hill, -84, 16, 90), (hill, 86, 14, 90), (gate, -48, 22, 32), ("", -84, 12, 18), ("steps", -14, 22, 12), (slab, 34, 26, 10), (loop, 58, 23, 24), ("", 84, 15, 18),
            (zun, 14, 38, 11)], ("#2f5f9e", "#6ea6e8"), [gate, zun]),
    "上海": ([("", -102, 13, 20), ("steps", -76, 17, 14), ("", -54, 14, 16), (steps, 14, 31, 12), (opener, 32, 35, 10), (taper, 48, 39, 11), ("diamond", 70, 21, 12), ("", 94, 15, 20),
            (pearl, -22, 36, 14)], ("#b0393f", "#f0736b"), [pearl, taper]),
    "广州": ([("", -104, 14, 18), (slab, -78, 22, 11), ("steps", -58, 20, 14), (opener, -36, 34, 10), (steps, -18, 34, 11), ("", 30, 15, 18), ("diamond", 52, 19, 12), ("", 78, 14, 22),
            (canton, 8, 39, 15)], ("#b8902a", "#ffd766"), [canton, opener]),
    "香港": ([(hill, -58, 24, 96), (hill, 24, 27, 110), (hill, 92, 20, 80), ("", -96, 17, 12), (slab, -78, 23, 8), (slab, -62, 20, 9), (prism, -24, 31, 11), (slab, -42, 26, 9),
            (slab, -8, 24, 10), (slab, 26, 22, 10), (ifc, 10, 36, 11), (slab, 42, 25, 8), ("diamond", 58, 20, 11), (slab, 76, 26, 8), ("", 98, 18, 14)],
           ("#a83448", "#f26455"), [prism, ifc]),
    "台北": ([(hill, -76, 17, 100), (hill, 70, 19, 110), ("", -98, 13, 18), ("steps", -66, 18, 14), (slab, -40, 21, 10), ("", -20, 14, 16), (slab, 28, 20, 12), ("", 52, 14, 20),
            ("diamond", 82, 17, 11), (bamboo, 4, 38, 12)], ("#2f6fae", "#74b7ee"), [bamboo, steps]),
    "新加坡": ([("", -104, 18, 12), (slab, -86, 27, 9), (slab, -72, 31, 9), (slab, -58, 26, 10), ("steps", -40, 24, 12), (wheel, 62, 25, 24), ("", 92, 13, 24), (lotus, -16, 12, 18),
             (sands, 20, 28, 34)], ("#2f8f5b", "#6fdc9a"), [sands, wheel]),
    "东京": ([(fuji, -62, 27, 104), ("", -100, 12, 18), ("", -50, 13, 16), (slab, -30, 22, 9), (slab, 24, 24, 10), ("steps", 40, 21, 14), (tree, 62, 38, 8), ("", 82, 14, 18),
            ("diamond", 102, 17, 11), (tokyo, 0, 34, 20)], ("#3d8f3a", "#8fd45a"), [tokyo, tree]),
    "首尔": ([(hill, -88, 15, 90), ("", -100, 13, 16), (slab, -72, 21, 10), ("", -26, 14, 14), (slab, 14, 19, 10), (slab, 28, 23, 9), (taper, 52, 39, 11), ("", 74, 16, 20),
            ("diamond", 98, 18, 11), (namsan, -30, 32, 62)], ("#2f8f4f", "#74d98a"), [namsan, taper]),
    "悉尼": ([("", -106, 14, 18), (arch, -58, 24, 62), (slab, 32, 23, 10), (slab, 46, 28, 9), (sydney, 60, 34, 8), (slab, 74, 25, 9), ("steps", 90, 20, 12), ("", 106, 15, 14),
            (opera, 4, 24, 40)], ("#c9971f", "#ffd34d"), [opera, arch]),
    "纽约": ([("", -108, 17, 12), (brooklyn, -72, 21, 66), (slab, -30, 23, 9), (chrysler, 24, 32, 9), (slab, 38, 26, 9), ("steps", -12, 24, 12), (slab, 52, 28, 8), (freedom, 68, 39, 11),
            (slab, 82, 25, 9), ("", 100, 19, 16), (empire, 6, 37, 11)], ("#6c7488", "#c9d2e0"), [empire, chrysler]),
    "多伦多": ([("", -104, 14, 18), (slab, -80, 21, 10), (slab, -62, 27, 9), (slab, -48, 30, 9), ("steps", -30, 26, 12), (dome, 22, 10, 24), (slab, 48, 23, 9), ("diamond", 64, 20, 11),
             ("", 90, 15, 20), (toronto, 2, 39, 8)], ("#a83448", "#f26455"), [toronto, slab]),
    "旧金山": ([(hill, -70, 14, 120), (hill, 84, 12, 80), (suspension, -58, 27, 84), ("", 4, 15, 14), (slab, 18, 22, 10), (slab, 50, 24, 9), (taper, 64, 34, 10), ("steps", 82, 18, 13),
             ("", 102, 13, 16), (pyramid, 34, 34, 12)], ("#8f4a35", "#e8a06a"), [suspension, pyramid]),
    "我的城市": ([("", -100, 14, 18), ("steps", -74, 19, 14), (slab, -50, 23, 10), ("", -28, 15, 16), (steps, 0, 31, 13), (slab, 24, 25, 10), ("diamond", 46, 20, 12), (dome, 68, 13, 18),
              ("", 96, 15, 20)], ("#3f63b8", "#7ea2ee"), [steps, dome]),
}
