"""主人的临河房间，沿用小屋的像素画、布置配色和伦敦天气。"""
from functools import lru_cache

from src.life import decor
from src.art import owner_art
from src.art.art import Pixels
from src.art.crafts_art import paste

WOOD, EDGE, TRIM = "#392636", "#683d43", "#c68054"
GOLD, CREAM, SHADE = "#ffd480", "#fff0ce", "#25172866"


def river(p, sky, weather):
    r = p.rect
    colors = {"day": ("#699ecb", "#94d7e5", "#ffe1b2"), "dusk": ("#56588f", "#d88194", "#ffbc82"),
              "night": ("#161f47", "#353c76", "#a76284")}[sky]
    if weather in ("rain", "storm", "fog"):
        colors = ("#263653", "#647390", "#b2adba") if sky != "day" else ("#6887a3", "#9ab5c4", "#d1d7cf")
    for y in range(9, 49):
        k = (y - 9) / 20
        i, f = int(k), k % 1
        a, b = (bytes.fromhex(c[1:]) for c in colors[i:i+2])
        r(62, y, 124, 1, "#" + "".join(f"{round(x*(1-f)+z*f):02x}" for x, z in zip(a, b)))
    if sky == "night":
        for i in range(24):
            r(65 + 31*i % 117, 11 + 17*i % 19, 1, 1, "#fdf6e7aa")
    if weather in ("clear", "unknown"):
        r(153, 15, 6, 10, CREAM)
        r(151, 17, 10, 6, CREAM)
        if sky == "night":
            r(155, 15, 6, 7, colors[0])
    # 远处楼群，尖顶的加拿大广场一号和水面倒影
    for i in range(21):
        y = 34 - (13*i % 8)
        r(62 + 6*i, y, 5, 48-y, "#47527c91")
    for i, height in enumerate((17, 13, 21, 18, 26, 13, 22, 16, 12, 18, 23, 14)):
        x, y = 64 + i*10, 48-height
        r(x, y, 9, height, "#303756")
        r(x, y, 2, height, "#566486")
        if i == 4:
            for j in range(5):
                r(x+j, y-j-1, 9-2*j, 1, "#929db1")
            r(x+4, y-6, 1, 1, "#ff8276")
        for row in range(y+2, 47, 3):
            for col in range(x+2, x+8, 3):
                r(col, row, 2, 1, (GOLD if sky != "day" else "#e1f2fb") if (row+col*7)%5 < 2 else "#647ba3")
    r(62, 47, 124, 11, "#273a63" if sky == "night" else "#467e99")
    for i in range(55):
        r(63 + i*13 % 117, 48 + i*7 % 10, 1+i%4, 1, ("#83c2de", "#ffcf82", "#dc8290")[i%3] + "90")
    if weather in ("rain", "storm", "snow"):
        for i in range(45):
            r(63 + i*17 % 120, 11 + i*31 % 44, 1, 1 if weather == "snow" else 3, "#dfefffaa")
    if weather == "fog":
        r(62, 9, 124, 49, "#dee4e45c")


def bathroom(theme, frame):
    """浴室关着门，画水汽、浴巾、洗漱架和浴帘。"""
    p = Pixels(246, 110, "#a4c8c6")
    r = p.rect
    _, _, rug, border, arm, back, quilt, shine, fabric = decor.THEMES[theme]
    for x in range(0, 246, 12):
        r(x, 0, 1, 84, "#679a9e")
    for y in range(0, 84, 12):
        r(0, y, 246, 1, "#679a9e")
    r(0, 81, 246, 29, "#41717c")
    for y in range(82, 110, 7):
        for x in range((y % 2)*7-7, 246, 14):
            r(x, y, 13, 6, "#628e97")
    # 镜子、壁灯、洗手台
    r(15, 12, 42, 38, WOOD)
    r(17, 14, 38, 34, "#80a1b6")
    for j in range(30):
        r(19+j, 45-j, 4, 1, "#c7e2ec")
        if j < 21:
            r(29+j, 45-j, 2, 1, "#c7e2ec")
    r(23, 5, 26, 5, TRIM)
    r(25, 7, 22, 3, CREAM)
    r(10, 60, 53, 30, WOOD)
    r(12, 64, 49, 22, TRIM)
    r(36, 64, 1, 22, EDGE)
    for x in (30, 40):
        r(x, 72, 3, 2, GOLD)
    r(7, 58, 59, 5, CREAM)
    r(21, 55, 27, 6, "#eafcfa")
    r(34, 51, 3, 6, "#47627a")
    r(34, 51, 6, 2, "#47627a")
    decor.draw(p, "fern", 15, 57)
    # 有条纹的闭合浴帘和蒸汽
    r(73, 6, 106, 82, "#385463")
    r(75, 8, 102, 78, "#66919d")
    for j in range(4):
        x = 87 + j*23 + frame*2
        for i in range(8):
            r(x + (i//3)%2*2, 9+i, 2, 2, "#e7fcff")
    r(70, 17, 112, 2, WOOD)
    for j in range(14):
        x = 77 + j*7
        r(x+2, 16, 2, 6, GOLD)
        r(x, 21, 7, 58, ("#edf0d9", "#bddcd5")[j%2])
        r(x, 23, 1, 56, "#97c2c6")
        for y in (31, 66, 69):
            r(x, y, 7, 2, fabric)
        r(x+2, 47, 3, 3, "#7db5b2")
    r(74, 80, 104, 6, "#f2e8d6")
    r(88, 89, 76, 16, rug)
    r(93, 91, 66, 2, border)
    r(93, 101, 66, 2, border)
    # 挂巾、瓶罐和木架
    r(190, 18, 43, 3, WOOD)
    for i, c in enumerate((quilt, "#f5dc95")):
        x = 194 + i*19
        r(x, 16, 15, 32, c)
        r(x, 41, 15, 2, CREAM)
        r(x, 45, 15, 1, CREAM)
    for x in (190, 230):
        r(x, 61, 3, 29, WOOD)
    for y in (62, 82):
        r(188, y, 47, 3, TRIM)
        for j, c in enumerate((arm, GOLD, "#6098b1", back)):
            x = 194 + j*10
            r(x+2, y-11, 3, 4, WOOD)
            r(x, y-8, 7, 8, c)
            r(x+1, y-6, 5, 3, CREAM)
    for i in range(8):
        x, y = 77 + (i*37)%101, 25 + (i*19+frame*6)%47
        r(x, y, 5, 5, "#95dbe9")
        r(x+1, y+1, 3, 3, "#e1ffff")
        r(x+1, y, 1, 1, "#ffffff")
    return p


@lru_cache(12)
def room(look, theme, sky, weather, lamp, activity, display=None, frame=0):
    if activity == "bath":
        return bathroom(theme, frame)
    if activity == "sleep":
        lamp = False
    p = Pixels(246, 110, "#493247")
    r = p.rect
    floor, seam, rug, border, arm, back, quilt, shine, fabric = decor.THEMES[theme]
    for x in range(4, 246, 9):
        r(x, 0, 1, 65, "#fca9790c")
    r(0, 0, 246, 4, WOOD)
    r(0, 4, 246, 1, EDGE)
    r(0, 64, 246, 6, WOOD)
    r(0, 65, 246, 1, TRIM)
    r(0, 70, 246, 40, floor)
    for y in range(70, 110, 8):
        r(0, y, 246, 1, seam)
        for x in range((y//8 % 2)*15, 246, 32):
            r(x, y, 1, 8, seam)
    r(58, 6, 132, 57, WOOD)
    river(p, sky, weather)
    for x in (73, 95, 128, 164, 176):
        r(x, 9, 2, 50, WOOD)
        r(x+2, 9, 1, 50, "#d09f8155")
    r(62, 21, 124, 2, WOOD)
    for j in range(5):
        for x in (57+j*3, 188-j*3):
            r(x, 8, 3, 53-j*j*2, (arm, fabric)[j%2])
            r(x, 8, 1, 50-j*j*2, "#fff1bf26")
    r(55, 6, 138, 2, TRIM)
    r(56, 59, 136, 3, TRIM)
    r(56, 59, 136, 1, GOLD)
    # 左墙挂画和床
    r(13, 13, 30, 25, WOOD)
    r(15, 15, 26, 21, CREAM)
    r(17, 17, 22, 17, "#7398b5")
    r(29, 19, 5, 5, GOLD)
    for i in range(9):
        r(17, 25+i, 6+i, 1, "#34606b")
        r(34-i, 26+i, 5+i, 1, "#46988b")
    r(8, 85, 55, 5, SHADE)
    r(5, 48, 7, 39, WOOD)
    r(6, 49, 5, 28, TRIM)
    r(10, 60, 51, 26, EDGE)
    r(10, 60, 49, 19, CREAM)
    r(12, 58, 15, 12, "#edc6ae")
    r(13, 57, 13, 11, "#fff2d2")
    if activity == "sleep":
        from src.art.art import bubble
        head = owner_art.person((*look[:3], "无"), "sleep")
        head.h = 21
        paste(p, head, 9, 47)
        paste(p, bubble("zzz", frame), 30+frame, 41-frame)
        r(11, 68, 15, 11, CREAM)
        r(22, 65, 12, 14, quilt)
        r(14, 67, 16, 12, quilt)
        r(14, 67, 16, 2, shine)
        r(14, 74, 16, 5, back)
    r(25, 59, 36, 21, quilt)
    r(25, 59, 36, 3, shine)
    r(25, 73, 36, 7, back)
    r(26, 59, 5, 21, arm)
    for x in range(35, 61, 7):
        r(x, 64, 2, 7, shine)
        r(x-2, 66, 6, 2, shine)
    r(8, 80, 54, 3, TRIM)
    r(58, 76, 5, 12, WOOD)
    decor.draw(p, "bloom", 69, 84)
    # 右侧藏书柜
    r(197, 12, 43, 68, WOOD)
    for y in (31, 50, 69):
        for i in range(9):
            x, tall = 200 + i*4, 9 + (y+i*5)%7
            r(x, y-tall, 3, tall, ("#649890", "#b45c55", "#b589b6", "#e1a864", "#527393")[(i+y)%5])
            r(x, y-tall+2, 3, 1, "#ffdfad99")
        r(198, y, 41, 3, TRIM)
        r(199, y+3, 39, 1, EDGE)
    decor.draw(p, "fern", 199, 86)
    # 地毯、椅子和书桌
    r(79, 77, 101, 27, SHADE)
    r(77, 75, 101, 27, rug)
    r(80, 77, 95, 23, border)
    r(81, 78, 93, 21, rug)
    for x in range(83, 174, 5):
        r(x, 96, 2, 1, border)
    if activity in ("sleep", "eat", "read", "desk"):
        paste(p, owner_art.chair(theme, False), 113, 47)
        if activity != "sleep":
            pose = {"read": "study", "eat": "eat"}.get(activity, "sit")
            paste(p, owner_art.person(look, pose, "down", frame), 113, 36)
    else:
        paste(p, owner_art.person(look, "watch", "up"), 67, 38)
    for x in (89, 157):
        r(x, 71, 5, 21, WOOD)
        r(x+1, 76, 2, 14, EDGE)
    r(85, 68, 82, 10, WOOD)
    r(84, 66, 84, 7, TRIM)
    r(84, 66, 84, 1, "#ffcf86")
    r(141, 75, 14, 8, EDGE)
    r(146, 78, 4, 1, GOLD)
    r(114, 66, 21, 6, CREAM)
    for i in (67, 69):
        r(116, i, 7, 1, "#ae8e80")
    r(124, 66, 1, 6, "#d5b391")
    r(130, 69, 9, 1, "#823d4b")
    r(142, 61, 7, 7, "#e9a583")
    r(143, 61, 5, 1, EDGE)
    r(149, 62, 2, 4, "#ffd1ae")
    if activity == "eat":
        r(111, 66, 30, 6, "#ce8756")
        r(114, 65, 23, 5, "#f4ecdf")
        r(117, 63, 17, 6, "#7eafce")
        r(116, 62, 19, 2, CREAM)
        r(118, 61, 15, 2, "#e8a159")
        for x, c in ((118, "#85b450"), (121, "#ffda9c"), (124, "#dd6253"), (129, "#85b450")):
            r(x, 60, 3, 2, c)
        r(137, 56-frame, 1, 3, CREAM)
        r(138, 53-frame, 1, 3, CREAM)
    # 黄铜台灯
    r(94, 66, 13, 2, WOOD)
    r(98, 49, 2, 17, TRIM)
    if lamp:
        for i in range(19):
            r(94-i//2, 50+i, 14+i, 1, "#ffdb7260" if i < 4 else "#ffc45133")
    for i in range(5):
        r(96-i, 45+i, 9+2*i, 1, "#eaa24e" if lamp else "#72637b")
    r(92, 50, 17, 1, CREAM if lamp else WOOD)
    if display:
        from src.art.gift_art import keepsake
        r(204, 84, 34, 12, WOOD)
        r(206, 86, 30, 7, EDGE)
        r(201, 81, 40, 4, TRIM)
        r(218, 88, 6, 1, GOLD)
        paste(p, keepsake(look, *display), 206, 58)
    if activity == "sleep":
        r(0, 0, 246, 110, "#19133045")
    if sky == "night" and not lamp:
        r(0, 0, 246, 110, "#0b10344a")
    return p
