"""主人小人、扶手椅、便条和沙漏的画法。尺寸和 art.person 一样：24×38，脚底中心在 (12, 33)。"""
from src.art import art
from src.life import decor
from src.residents import motion
from src.art.art import INK, PAPER, SKIN, Pixels

STYLES = ("短发", "长发", "丸子头", "卷发")
HAIRS = {"黑": "#2c2838", "深棕": "#52342f", "栗": "#8a5637", "亚麻": "#d0a566", "灰": "#a3a2b4", "酒红": "#8a3550"}
TOPS = {"鹅黄": "#eec25c", "藏青": "#46608f", "酒红": "#a8455a", "奶白": "#ece2d4", "松绿": "#5c8a63", "粉": "#e79aae"}
EXTRAS = ("无", "眼镜", "围巾", "帽子")
PARTS = {"style": STYLES, "hair": tuple(HAIRS), "top": tuple(TOPS), "extra": EXTRAS}
NAMES = {"style": "发型", "hair": "发色", "top": "上衣", "extra": "配饰"}


def look(value):
    """设置里存的外观，缺的、不认识的用默认。返回能当缓存键的一组。"""
    value = value if isinstance(value, dict) else {}
    return tuple(value[k] if isinstance(value.get(k), str) and value[k] in options else options[0] for k, options in PARTS.items())


def shade(color, k=.76):
    return "#" + "".join(f"{int(int(color[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def person(dress, pose, face="down", tick=0, life=motion.CALM):
    """主人坐着、走动和互动的动作。朝左时只翻转手势，保留发型和配饰。"""
    style, hair, top, extra = dress
    hair, shirt, p, beat = HAIRS[hair], TOPS[top], Pixels(24, 38), tick % 8
    soft = motion.SOFT[beat]
    odd, (breath, blink, glance, dip) = int(soft > 0), life
    dark, light = shade(shirt), shade(hair, 1.0) if hair == "#2c2838" else hair
    glow = "#" + "".join(f"{min(255, int(int(hair[i:i + 2], 16) * 1.25) + 14):02x}" for i in (1, 3, 5))
    walking = pose == "walk"
    if walking and face in ("left", "right"):
        d = dict(hair=light, light=light, shirt=shirt, dark=dark, pants="#414a6b", back="#343b58", style=style, extra=extra)
        return motion.profile(p, d, face, tick)
    y0 = 8 + dip - breath - (motion.bob(tick) if walking else 0) + (3 if pose == "pet" else 0)
    seated = pose in ("sit", "speak", "study", "mug")

    def R(x, y, w, h, c):
        p.rect(x + 4, y + y0, w, h, c)
    if not seated:
        p.rect(6, 32, 12, 2, "#00000055")
        if walking:
            motion.legs(p, tick, "#414a6b")
        else:
            for x in (8, 13):
                p.rect(x, 28, 3, 5, "#414a6b"), p.rect(x, 32, 3, 1, motion.SHOE)
    if style == "长发" and face != "up":  # 披在身后的部分先画
        R(0, 3, 16, 14, light), R(1, 17, 3, 2, light), R(12, 17, 3, 2, light)
    # 上衣：领口露一点，下摆深一格
    R(3, 13, 10, 9 + breath, shirt), R(11, 13, 2, 9 + breath, dark), R(3, 20, 10, 2 + breath, dark)
    if face != "up":
        R(6, 13, 4, 1, SKIN), R(7, 14, 2, 1, SKIN)
    if pose in ("walk", "stand", "sit", "watch"):
        a = (0, 1, 1, 1, 0, -1, -1, -1)[beat] if walking else 0
        R(1, 14 - a, 2, 6, shirt), R(13, 14 + a, 2, 6, dark), R(1, 19 - a, 2, 2, SKIN), R(13, 19 + a, 2, 2, SKIN)
    R(2, 2, 12, 11, SKIN)
    hat = extra == "帽子"
    if face == "up":
        R(1, 0, 14, 12, light), R(3, 1, 6, 1, glow)
        if style == "长发":
            R(1, 11, 14, 9, light), R(4, 13, 1, 6, glow)
        elif style == "卷发":
            R(0, 2, 16, 9, light), R(2, 11, 4, 2, light), R(10, 11, 4, 2, light)
        elif style == "丸子头" and not hat:
            R(5, -4, 6, 5, light), R(6, -5, 4, 1, light), R(6, -3, 2, 1, glow), R(5, 0, 6, 1, dark)
    else:
        R(2, 0, 12, 4, light), R(1, 1, 2, 6, light), R(13, 1, 2, 6, light), R(5, 1, 5, 1, glow)
        e = {"left": -2, "right": 2}.get(face, 0)
        if e:
            R(11 if e < 0 else 2, 2, 3, 8, light)
        if style == "短发":
            R(3, 4, 6, 1, light), R(3, 5, 2, 1, light), R(12, 4, 1, 1, light)
        elif style == "长发":
            R(1, 3, 2, 14, light), R(13, 3, 2, 14, light), R(3, 4, 3, 1, light), R(10, 4, 3, 1, light)
        elif style == "丸子头":
            R(3, 4, 2, 2, light), R(11, 4, 2, 2, light)
            if not hat:
                R(5, -4, 6, 5, light), R(6, -5, 4, 1, light), R(6, -3, 2, 1, glow), R(5, 0, 6, 1, dark)
        else:
            for x, y in ((0, 1), (3, -1), (7, -1), (11, 0), (13, 3), (0, 5), (13, 7), (0, 8)):
                R(x, y, 3, 3, light)
            for x in (3, 7, 11):
                R(x, 3, 2, 2, light)
            R(4, 0, 1, 1, glow), R(8, 0, 1, 1, glow), R(1, 6, 1, 1, glow)
        low, e = pose == "study", e + glance
        if blink:
            R(4 + e, 8, 3, 1, INK), R(9 + e, 8, 3, 1, INK)
        else:
            R(5 + e, 7 + low, 1, 2 - low, INK), R(10 + e, 7 + low, 1, 2 - low, INK)
        R(4 + e, 10, 1, 1, "#e79f8a"), R(11 + e, 10, 1, 1, "#e79f8a")
        e -= glance  # 眼珠动，镜框不动
        if extra == "眼镜":
            rim = "#8d4a4e"
            for x in (4, 9):  # 只画上下沿和外侧，画满了会像墨镜
                R(x + e, 5, 3, 1, rim), R(x + e, 9, 3, 1, rim), R(x - 1 if x == 4 else x + 3, 6, 1, 3, rim) if not e else None
            R(7 + e, 6, 2, 1, rim)
        if pose == "speak":
            R(7 + e, 11, 2, 1 + (0, 1, 1, 0, 1, 0, 0, 1)[beat], "#af5945")
    if hat:
        R(1, 0, 14, 2, "#d96f57"), R(2, -3, 12, 3, "#c4584a"), R(4, -4, 8, 1, "#c4584a"), R(7, -6, 2, 2, PAPER), R(1, 1, 14, 1, "#b04b42")
    if extra == "围巾":
        R(3, 12, 10, 3, "#d9574f"), R(3, 12, 10, 1, "#ef7d6c"), R(10, 14, 3, 6, "#d9574f"), R(10, 17, 3, 1, "#ef7d6c"), R(10, 20, 1, 1, "#ef7d6c"), R(12, 20, 1, 1, "#ef7d6c")
    if seated:
        p.rect(7, 29, 4, 6, "#414a6b"), p.rect(13, 29, 4, 6, "#414a6b"), p.rect(7, 34, 4, 1, "#2a2f47"), p.rect(13, 34, 4, 1, "#2a2f47")
    if pose in ("wave", "five", "pet", "water", "feed", "gift", "wand", "treat"):
        def hand(x, y, w, h, color):
            R(16 - x - w if face == "left" else x, y, w, h, color)
        hand(1, 14, 2, 6, shirt)
        hand(1, 19, 2, 2, SKIN)
        if pose in ("wave", "five"):
            reach = 2 if pose == "five" else 0
            sway = soft - 1 if pose == "wave" else 0
            hand(13, 13, 3 + reach, 3, dark)
            hand(14 + reach, 8 + odd, 2, 6, dark)  # 上臂不动，小臂左右摆
            hand(14 + reach + sway // 2, 5 + odd, 2, 4, dark)
            hand(14 + reach + sway, 3 + odd, 3, 3, SKIN)
            if pose == "five":
                hand(17, 1 - odd, 1, 2, "#ffdf80")
                hand(19, 3, 1, 1, PAPER)
        elif pose == "gift":
            hand(11, 14, 6, 4, shirt)
            hand(10, 12-odd, 9, 7, "#da5e62")
            hand(9, 11-odd, 11, 2, "#ff8a76")
            hand(14, 9-odd, 2, 10, "#ffe08a")
            hand(12, 8-odd, 2, 2, PAPER)
            hand(16, 8-odd, 2, 2, PAPER)
            hand(12, 18-odd, 4, 2, SKIN)
        elif pose == "wand":
            hand(13, 14, 4, 4, dark)
            for j in range(5):
                hand(15+j, 15-j+soft, 1, 2, "#ffe091")
            hand(15, 15, 2, 2, SKIN)
            hand(19, 12+soft, 1, 6, PAPER)
        elif pose == "treat":
            hand(13, 14, 3, 6, dark)
            hand(15, 18+odd, 4, 2, SKIN)
            hand(17, 17+odd, 3, 2, "#e78b50")
        elif pose == "pet":
            hand(13, 15, 3, 4, dark)
            hand(15, 18, 3, 3, shirt)
            hand(16 + soft, 20 + odd, 3, 2, SKIN)
        elif pose == "water":
            hand(12, 14, 4, 3, shirt)
            hand(10, 13 + odd, 6, 5, "#47939f")
            hand(11, 11 + odd, 4, 2, "#8ed6dc")
            hand(16, 12 + odd, 3, 2, "#84cbd4")
            for i in range(3):
                hand(19 - i % 2, 15 + (beat + i * 3) % 8, 1, 2, "#96ebff")
        else:
            hand(3, 15, 6, 5, "#ef994b")
            hand(4, 15, 4, 1, PAPER)
            hand(12, 13, 4, 3, shirt)
            hand(16, 12 + odd, 2, 2, SKIN)
            for i in range(3):
                hand(17 + i, 15 + (beat + i * 3) % 7, 1, 1, "#ffeaa2")
    if pose == "sleep":
        for x in (4, 9):
            R(x, 6, 3, 3, SKIN)
            R(x, 8, 3, 1, INK)
    if pose == "eat":
        R(1, 14, 3, 6, shirt)
        R(1, 19, 3, 2, SKIN)
        R(13, 14, 3, 5, dark)
        R(12, 13+odd*3, 3, 3, SKIN)
        R(8, 12+odd*4, 6, 1, "#ced9e5")
        R(7, 11+odd*4, 3, 2, "#f5b86a")
    if pose == "stars":
        R(1, 14, 3, 6, shirt)
        R(1, 19, 3, 2, SKIN)
        R(13, 11, 3, 6, dark)
        R(14, 8, 3, 4, SKIN)
        R(12, 6, 7, 3, "#465473")
        R(18, 5, 2, 5, "#8ad5f3")
    if pose == "watch":
        R(4, 13, 8, 2, "#ffc16e")
        R(4, 15, 3, 4 + soft, "#dc7958")
    if pose == "speak":  # 朝沙发那边抬手
        R(1, 14, 2, 6, shirt), R(1, 19, 2, 2, SKIN)
        R(13, 14 - odd, 3, 4, dark), R(15, 11 - soft, 2, 4, SKIN)
    if pose in ("study", "read"):
        R(0, 15, 3, 5, shirt), R(13, 15, 3, 5, dark)
        R(1, 14, 14, 8, "#7a5a8c"), R(2, 13, 6, 8, "#fff8ee"), R(8, 13, 6, 8, "#fff8ee"), R(8, 13, 1, 8, "#cfc0b2")
        for i in range(3):
            R(3, 15 + i * 2, 4, 1, "#b8a79c"), R(10, 15 + i * 2, 3, 1, "#b8a79c")
        R(0, 17, 2, 3, SKIN), R(14, 17, 2, 3, SKIN)
        if tick:  # 页角从右翻到左
            R((8, 11, 7, 3)[tick % 4], 12 - (tick % 4 == 2), 3, 8 + (tick % 4 == 2), "#ffffff")
    if pose == "mug":
        up = (0, 0, 2, 5, 5, 2)[tick % 6]
        R(1, 14, 3, 5, shirt), R(12, 14, 3, 5, dark)
        R(4, 17 - up, 2, 2, SKIN), R(10, 17 - up, 2, 2, SKIN)
        R(5, 15 - up, 6, 5, PAPER), R(6, 15 - up, 4, 1, "#674031"), R(5, 18 - up, 6, 1, "#7bcab5")
        if up < 3:
            R(6 + odd, 12 - up, 1, 2, "#fff3d6b8")
    return p


def chair(theme, empty=True):
    """扶手椅 24×29，和沙发同一套颜色。空着时放个靠垫。"""
    p = Pixels(24, 29)
    R, wood = p.rect, "#402f40"
    _, _, _, _, arm, back, cushion, shine, _ = decor.THEMES[theme]
    R(2, 27, 20, 2, "#00000044")
    R(2, 0, 20, 25, wood), R(3, 1, 18, 23, arm)
    R(4, 2, 16, 13, back), R(4, 3, 16, 2, cushion), R(4, 14, 16, 1, arm)
    R(4, 15, 16, 8, cushion), R(4, 16, 16, 2, shine)
    for x in (0, 19):
        R(x, 9, 5, 18, wood), R(x + 1, 10, 3, 16, arm), R(x + 1, 10, 3, 1, cushion)
    if empty:
        R(8, 7, 9, 8, "#eeb16a"), R(8, 14, 9, 1, "#c98c4e"), R(12, 9, 1, 4, "#fff0b5"), R(10, 11, 5, 1, "#fff0b5")
    return p


def board(notes, unread):
    """贴在软木板上的便条，叠在底图那三张纸上面。notes 是每张的颜色，新的在后。"""
    p = Pixels(23, 16)
    R, pin = p.rect, "#d5505a"
    for (x, y), c in zip(((15, 8), (9, 9), (2, 8), (15, 1), (8, 1)), notes):
        R(x + 1, y + 1, 6, 6, "#40243a66"), R(x, y, 6, 6, "#fff6df"), R(x, y, 6, 1, c)
        R(x + 1, y + 2, 4, 1, "#a58d86"), R(x + 1, y + 4, 3, 1, "#a58d86"), R(x + 2, y - 1, 2, 2, pin)
    if unread:
        R(18, 0, 5, 5, "#fff2dd"), R(19, 1, 3, 3, "#ee3f4c")
    return p


def glass(level, grain=0, rest=False):
    """沙漏 9×12。level 是上面还剩几格（0 到 4）；rest 时沙子都在下面。"""
    p = Pixels(9, 12)
    R, wood, sand = p.rect, "#6a3f3a", "#ffd37a"
    R(1, 11, 8, 1, "#00000033")
    for y in (0, 10):
        R(0, y, 9, 1, "#e8a468"), R(0, y + 1, 9, 1, wood) if not y else None
    R(1, 2, 7, 2, "#cfeaf2"), R(2, 4, 5, 1, "#cfeaf2"), R(3, 5, 3, 1, "#cfeaf2"), R(2, 6, 5, 1, "#cfeaf2"), R(1, 7, 7, 3, "#cfeaf2")
    level = 0 if rest else level
    for i, (x, y, w) in enumerate(((3, 5, 3), (2, 4, 5), (1, 3, 7), (1, 2, 7))):
        if level > i:
            R(x, y, w, 1, sand)
    for i, (x, y, w) in enumerate(((1, 9, 7), (1, 8, 7), (2, 7, 5), (3, 6, 3))):
        if 4 - level > i:
            R(x, y, w, 1, sand)
    if level and not rest:
        R(4, 6 + grain, 1, 1, sand), R(4, 9, 1, 1, sand)
    R(1, 2, 1, 1, "#ffffff")
    return p
