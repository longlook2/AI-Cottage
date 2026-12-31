"""背景里慢慢动的东西：河面、鸭子、云、远处的灯、窗上的雨雪、灯下的微尘。都是盖在底图上的小图。"""
import math

from src.art import art
from src.residents import motion
from src.art import skyline

LEFT, TOP, WIDE, TALL = 137, 1, 153, 24          # 客厅的大窗
BARS = range(LEFT, 290, 19)                       # 窗框的竖条，每条两格宽
WATER = (112, 161, 202, 12)                       # 露台栏杆下面的河
WAVES = {"day": ("#8fd0d6", "#6ca6b1", "#d9f4f2"), "dusk": ("#ffbe74", "#d98a86", "#ffe0b0"), "night": ("#667faa", "#385078", "#ffbe74")}
HALF = {"clear": 1, "cloud": 3}


def clear(x, w=1):
    """这几格玻璃没被窗框和窗帘挡住。"""
    return x >= 147 and x + w <= 280 and not any(x < b + 2 and b < x + w for b in BARS)


def landmark(x):
    """别的城市窗外立着两座地标，见 art.paint。"""
    return skyline.CITY in skyline.PLAN and (188 <= x < 212 or 245 <= x < 269)


def water(tick, sky):
    p = art.Pixels(*WATER[2:])
    a, b, c = WAVES[sky]
    for i in range(34):
        x, y = 4 + 37 * i % 190, i * 5 % 11
        w = 3 + i % 5 + round(1.4 * math.sin(tick * math.pi / 4 + i))
        x += round(2 * math.sin(tick * math.pi / 4 + i * .7))
        p.rect(x, y, w, 1, (a, b, a, c)[i % 4] + ("ff" if i % 4 != 3 else "aa"))
    return p


def duck(tick, face):
    p = art.Pixels(13, 9)
    R, soft = p.rect, motion.SOFT[tick]
    R(0, 7, 13, 1, "#d9f4f255"), R(2 + soft // 2, 8, 8, 1, "#d9f4f244")
    R(3, 4, 7, 3, "#f3e9e4"), R(9, 3, 2, 2, "#f3e9e4"), R(4, 4, 4, 2, "#d9cbbd")
    R(1, 1, 4, 4, "#3f8a66"), R(1, 5, 3, 1, "#f3e9e4"), R(2, 2, 1, 1, art.INK), R(0, 3, 1, 1, "#ffb14f")
    return motion.mirror(p) if face == "right" else p


def cloud(kind, sky, near=4):
    p = art.Pixels(26, 6)
    c = {"day": "#ffffff", "dusk": "#ffd0b8", "night": "#8a93c0"}[sky]
    thick = f"{(200 if kind == 'cloud' else 144) * near // 4:02x}"  # 快到窗边时淡进淡出
    for x, y, w in ((8, 0, 7), (5, 1, 13), (2, 2, 20), (0, 3, 25)):
        p.rect(x, y, w, 1, c + thick)
    return p


def bars():
    """云从窗框后面飘过去，所以窗框要再盖一遍。"""
    p = art.Pixels(WIDE, 9)
    for x in BARS:
        p.rect(x - LEFT, 0, 2, 9, "#402f40")
    return p


def twinkle(tick):
    """远处楼里的灯，隔一会儿有几盏亮起或熄灭。"""
    p = art.Pixels(WIDE, TALL)
    for i, x in enumerate(range(140, 284, 7)):
        height = 4 + (x * 29) % 12
        for n, j in enumerate(range(25 - height, 23, 3)):
            for dx in (1, 4):
                spot = (i * 5 + n * 3 + dx) % 11
                if clear(x + dx) and not landmark(x + dx) and (spot + tick) % 11 in (0, 4):
                    p.rect(x + dx - LEFT, j - TOP, 1, 1, "#3a506e" if spot % 2 else "#fff3bb")
    for i in range(9):
        x, y = 150 + i * 47 % 128, 2 + i * 5 % 6
        if clear(x) and not landmark(x) and (i + tick) % 4:
            p.rect(x - LEFT, y - TOP, 1, 1, "#fff6d8" if (i + tick) % 4 == 2 else "#aab4e0")
    return p


def fall(kind, tick):
    """窗外的雨和雪。"""
    p = art.Pixels(WIDE, TALL)
    for i in range(30 if kind == "rain" else 24):
        if kind == "rain":
            x, y = 146 + i * 53 % 134, (i * 11 + tick * 3) % 24
            if clear(x):
                p.rect(x - LEFT, y, 1, min(4, 23 - y), "#cfe8ff88")
        else:
            x, y = 147 + (i * 41 + round(1.5 * math.sin(tick * math.pi / 4 + i))) % 132, (i * 7 + tick * 3) % 24
            if clear(x) and y < 22:
                p.rect(x - LEFT, y, 1, 1, "#ffffffdd")
    return p


def bulbs(tick):
    """假期挂在窗上的灯串，轮流亮。位置和底图里的一样。"""
    p = art.Pixels(WIDE, 14)
    for i in range(2, 67, 4):
        x, y = 146 + i * 2, 2 + round(4 * (1 - ((i % 17 - 8) / 8.5) ** 2))
        c = ("#ffe08a", "#ff8f7d", "#8fe0b8", "#8fcbff")[i // 4 % 4]
        if (i // 4 + tick) % 3 == 0:
            p.rect(x - 2 - LEFT, y - TOP, 5, 5, c + "44"), p.rect(x - 1 - LEFT, y + 1 - TOP, 3, 3, c + "88"), p.rect(x - LEFT, y + 1 - TOP, 1, 2, "#ffffff")
    return p


def mote():
    return art.Pixels(1, 1, "#ffeab0b0")


def scenery(now, sig, weather, still=False):
    """这一刻背景上要盖的小图：(名字, 缓存键, 画法, x, y)。关掉系统动画就停在一格上。"""
    lit, _, _, sky, term, _ = sig
    # 这些东西散在画面各处，动一下整张画布都要重画。慢的合在一起，一秒只动两次。
    wind, now = (0, 0) if still else (now, int(now * 2) / 2)
    out = []
    t = int(now * 2) % 8
    out.append(("river", ("river", sky, t), lambda: water(t, sky), *WATER[:2]))
    if sky != "night" and weather not in ("storm", "snow"):
        # 一来一回，两头转身，头尾慢一点
        lap = now / 95 % 1
        x = 126 + 84 * (1 - math.cos(lap * 2 * math.pi))
        face, d = "right" if lap < .5 else "left", int(now * 2) % 8
        out.append(("duck", ("duck", d, face), lambda: duck(d, face), x, 160 + motion.SOFT[d] / 4))
    wet = {"rain": "rain", "storm": "rain", "snow": "snow"}.get(weather)
    if sky == "night":
        n = int(now / 1.4) % 44
        out.append(("twinkle", ("twinkle", n, skyline.CITY), lambda: twinkle(n), LEFT, TOP))
    elif term != "假期":  # 假期那里挂着灯串
        for i in range(HALF.get(weather, 2)):
            x = 146 + (now * (1.1 + i * .3) + i * 47) % 106
            near = min(4, int((x - 146) / 3), int((252 - x) / 3))
            out.append((f"cloud{i}", ("cloud", weather == "cloud", sky, near), lambda near=near: cloud(weather, sky, near), x, 2 + i % 2 * 2))
        out.append(("bars", ("bars",), bars, LEFT, TOP))
    if term == "假期":
        b = int(now * 1.2) % 3
        out.append(("bulbs", ("bulbs", b), lambda: bulbs(b), LEFT, TOP))
    if wet:
        f = int(wind * (6 if wet == "rain" else 2)) % 8
        out.append(("fall", ("fall", wet, f), lambda: fall(wet, f), LEFT, TOP))
    if "lounge" in lit and not still:
        for i in range(6):  # 两盏吊灯下面的微尘
            base, at = (133, 291)[i % 2], (now / (13 + i) + i * .37) % 1
            out.append((f"mote{i}", ("mote",), mote, base - 7 + i * 3 + 3 * math.sin(now / 3 + i), 44 - 26 * at))
    return out
