"""共同作品的画：六幅拼图、窗台的薄荷、合照、墙上的相框。全部用代码画成像素。"""
from functools import lru_cache
import random

from src.art import art
from src.art.art import PAPER, Pixels, rgba

W, H, COLS, ROWS = 60, 40, 12, 10   # 每幅 60×40，切成 12×10 块，每块 5×4
PIECES, BORDER = COLS * ROWS, 2 * (COLS + ROWS) - 4
FELT, WOOD = "#3c3148", "#7d4a3f"


def fade(p, y0, y1, *colors):
    """从上到下慢慢换颜色，两行一格。"""
    stops = [rgba(c) for c in colors]
    for y in range(y0, y1, 2):
        k = (y - y0) / max(1, y1 - y0 - 2) * (len(stops) - 1)
        i = min(int(k), len(stops) - 2)
        p.rect(0, y, p.w, min(2, y1 - y), "#" + "".join(f"{round(a + (b - a) * (k - i)):02x}" for a, b in zip(stops[i][:3], stops[i + 1][:3])))


def blob(p, rows, color):
    """[(y, x, 宽)…] 拼成的一块。"""
    for y, x, w in rows:
        p.rect(x, y, w, 1, color)


# ---------- 六幅拼图 ----------

def wharf(p):
    R = p.rect
    fade(p, 0, 26, "#161a3d", "#1f2450", "#2f2f68", "#4b3f7d", "#7a5490")
    for x, y in ((3, 3), (9, 8), (14, 2), (21, 5), (27, 1), (38, 3), (44, 8), (49, 2), (57, 9), (33, 7), (6, 13)):
        R(x, y, 1, 1, "#cfd6ff" if x % 2 else "#8f98d6")
    R(50, 4, 5, 5, "#ffe9b8"), R(51, 3, 3, 7, "#ffe9b8"), R(51, 5, 1, 1, "#e8c98a"), R(53, 7, 1, 1, "#e8c98a")
    for x, y, w, c in ((0, 17, 7, "#2a2c5a"), (8, 14, 6, "#2f3265"), (43, 15, 7, "#2f3265"), (52, 18, 8, "#2a2c5a")):
        R(x, y, w, 27 - y, c)
    for x, y, w, c, lit in ((4, 13, 8, "#1c2148", "#ffcf7d"), (14, 9, 9, "#232a57", "#9fe0ff"), (35, 11, 9, "#232a57", "#ffcf7d"), (46, 14, 8, "#1c2148", "#ffb27a")):
        R(x, y, w, 27 - y, c), R(x, y, w, 1, "#46508c")
        for j in range(y + 2, 26, 2):
            for i in range(x + 1, x + w - 1, 2):
                if (i * 7 + j * 5) % 11 < 6:
                    R(i, j, 1, 1, lit)
    R(24, 7, 10, 20, "#2d3568"), R(24, 7, 2, 20, "#414b86")  # 中间那栋带尖顶的
    blob(p, ((6, 25, 8), (5, 26, 6), (4, 27, 4), (3, 28, 2)), "#5d6aa8")
    R(28, 1, 1, 2, "#ff7d73"), R(24, 7, 10, 1, "#6d7ab8")
    for j in range(9, 26, 2):
        for i in range(26, 33, 2):
            if (i * 3 + j) % 7:
                R(i, j, 1, 1, "#ffe19a")
    fade(p, 27, 36, "#2a2f63", "#23285a", "#1c214d")
    for x, c in ((6, "#ffcf7d"), (17, "#9fe0ff"), (28, "#ffe19a"), (39, "#ffcf7d"), (50, "#ffb27a")):
        for j in range(28, 35):
            R(x - 2 + j * 5 % 3, j, 3 - j % 2, 1, c + ("99" if j % 2 else "55"))
    R(0, 35, 60, 5, "#6a4d58"), R(0, 35, 60, 1, "#c08468")
    for x in range(2, 60, 8):
        R(x, 32, 1, 4, "#241c30")
    R(0, 32, 60, 1, "#5d4657")
    R(52, 26, 1, 9, "#241c30"), R(50, 25, 5, 2, "#ffd98a"), R(48, 27, 9, 2, "#ffd98a22")
    for i, (hair, shirt) in enumerate(((art.LOOK[k]["hair"], art.LOOK[k]["shirt"]) for k in art.LOOK)):  # 惊喜：四个背影
        x = 21 + i * 4
        R(x, 32, 3, 3, hair), R(x, 35, 3, 3, shirt), R(x, 38, 1, 1, "#2b2536"), R(x + 2, 38, 1, 1, "#2b2536")


def cat(p):
    R = p.rect
    R(0, 0, 60, 40, "#8d5a4d")
    for x in range(0, 60, 6):
        R(x, 0, 1, 40, "#7f4f45")
    R(9, 2, 42, 27, "#5a372f")
    for y, c in ((3, "#8fc7dc"), (8, "#a9d6df"), (13, "#c6e2dc"), (18, "#e6e6cf")):
        R(10, y, 40, 6, c)
    for x, y, w, c in ((12, 15, 6, "#8aa6b8"), (19, 11, 5, "#7c9bb0"), (25, 17, 7, "#93adbb"), (33, 13, 6, "#7c9bb0"), (41, 16, 7, "#8aa6b8")):
        R(x, y, w, 24 - y, c)
        for j in range(y + 2, 23, 2):
            R(x + 1, j, w - 2, 1, "#c9dbe0")
    R(10, 24, 40, 4, "#5d9aa6"), R(14, 25, 6, 1, "#a9d6df"), R(33, 26, 8, 1, "#a9d6df")
    for x, y in ((14, 6), (42, 8)):
        blob(p, ((y, x + 2, 4), (y + 1, x, 8), (y + 2, x - 1, 9)), "#f4f6ee")
    R(29, 2, 2, 27, "#5a372f"), R(9, 14, 42, 1, "#5a372f")
    for x, back in ((3, 1), (49, -1)):  # 窗帘
        for i in range(8):
            R(x + i, 1, 1, 29 - (i if back > 0 else 7 - i) // 2, ("#d9775f", "#c4604f", "#e58d70")[i % 3])
        R(x, 17, 8, 2, "#f3c777")
    R(2, 1, 56, 1, "#3f2722")
    R(5, 29, 50, 3, "#d79a6a"), R(5, 29, 50, 1, "#f0bd86"), R(5, 32, 50, 2, "#6d4238")
    R(0, 34, 60, 6, "#6d4238")
    for x in range(0, 60, 10):
        R(x, 34, 1, 6, "#5a352e")
    R(17, 26, 25, 4, "#58789f"), R(18, 26, 23, 1, "#7d9cc2"), R(16, 28, 27, 2, "#4a678b")  # 垫子
    fur, mark = "#f1a65b", "#d27d3c"
    blob(p, ((15, 22, 12), (16, 20, 16), (17, 19, 18), (18, 18, 19), (19, 18, 20), (20, 17, 21), (21, 17, 22), (22, 17, 22), (23, 17, 22), (24, 18, 21), (25, 18, 20)), fur)
    for x in (24, 28, 32):
        R(x, 15 + (x == 32), 2, 4, mark)
    R(36, 22, 4, 4, mark), R(31, 25, 9, 2, mark), R(29, 25, 3, 2, fur)
    blob(p, ((14, 15, 9), (15, 14, 11), (16, 14, 11), (17, 14, 11), (18, 14, 11), (19, 15, 9)), "#f7b56c")
    for x in (14, 22):
        R(x, 11, 3, 4, fur), R(x + 1, 12, 1, 2, "#f6c5a4")
    R(18, 14, 1, 2, mark), R(20, 14, 1, 2, mark)
    R(16, 17, 2, 1, "#4a2c2a"), R(21, 17, 2, 1, "#4a2c2a"), R(19, 18, 1, 1, "#c4554d"), R(17, 19, 5, 1, "#fff0d8")
    R(46, 23, 6, 7, "#fff1dc"), R(52, 24, 2, 4, "#fff1dc"), R(46, 23, 6, 1, "#6b4032"), R(47, 27, 4, 1, "#d97662")
    R(48, 19, 1, 3, "#ffffffaa"), R(50, 20, 1, 2, "#ffffffaa")
    R(8, 24, 6, 6, "#c96f4f"), R(8, 24, 6, 1, "#e79a72")
    for x, y in ((7, 20), (10, 17), (12, 21), (9, 22), (13, 19)):
        R(x, y, 3, 4, "#4f9a72"), R(x, y, 1, 4, "#77bd86")
    R(35, 11, 4, 3, "#d9574f"), R(34, 10, 5, 1, "#8a6a5c"), R(38, 9, 2, 2, "#8a6a5c"), R(40, 11, 1, 1, "#f3c777"), R(33, 11, 2, 1, "#5b4a55"), R(36, 13, 2, 1, "#f7e2c8")  # 惊喜：窗外停着一只知更鸟
    R(39, 9, 1, 1, "#2b1d22")


def ferry(p):
    R = p.rect
    fade(p, 0, 21, "#7fc0de", "#9ad0e2", "#bde0df", "#e9e8cd")
    for x, y in ((6, 4), (37, 2), (50, 7)):
        blob(p, ((y, x + 2, 5), (y + 1, x, 10), (y + 2, x - 1, 8)), "#ffffff")
    for x, y, w in ((0, 17, 9), (9, 15, 4), (47, 16, 5), (52, 18, 8)):
        R(x, y, w, 21 - y, "#a9bfc4")
    stone, dark = "#b99f84", "#8f7763"
    for x in (15, 33):  # 塔桥
        R(x, 6, 7, 15, stone), R(x, 6, 2, 15, "#d3bb9d"), R(x + 5, 6, 2, 15, dark)
        blob(p, ((5, x, 7), (4, x + 1, 5), (3, x + 2, 3), (2, x + 3, 1), (1, x + 3, 1)), "#5f7f93")
        for j in (9, 13):
            R(x + 3, j, 1, 2, "#5b4a55")
        R(x + 2, 17, 3, 4, "#6b5a58")
    R(22, 8, 11, 2, "#5f97b8"), R(22, 8, 11, 1, "#8fc4dc")
    R(0, 18, 60, 2, "#5f97b8"), R(0, 18, 60, 1, "#cfe6e6")
    for i in range(12):
        R(14 - i, 8 + i * i // 14, 1, 1, "#5f97b8"), R(40 + i, 8 + i * i // 14, 1, 1, "#5f97b8")
    fade(p, 21, 40, "#6fa9b5", "#5a97a8", "#4a8699", "#3b7288")
    for i in range(34):
        R(i * 23 % 58, 22 + i * 7 % 17, 2 + i % 4, 1, ("#a5d3d3", "#88c0c6", "#3a6d84")[i % 3])
    R(9, 27, 37, 5, "#f6f3ea"), R(9, 27, 37, 1, "#ffffff"), R(7, 27, 3, 2, "#f6f3ea"), R(8, 29, 2, 2, "#f6f3ea"), R(46, 28, 2, 3, "#f6f3ea")
    R(9, 31, 38, 2, "#2f5f93"), R(10, 33, 35, 1, "#244a75")
    R(14, 22, 27, 5, "#2f5f93"), R(14, 22, 27, 1, "#5b8dc0")
    for x in range(16, 40, 4):
        R(x, 24, 3, 2, "#ffe9b0")
    R(17, 18, 11, 4, "#f6f3ea"), R(18, 19, 9, 2, "#7fb8d6"), R(17, 17, 12, 1, "#d9574f")
    R(32, 17, 4, 5, "#d9574f"), R(32, 17, 4, 1, "#3a3344"), R(43, 21, 1, 7, "#5b4a55"), R(44, 21, 4, 3, "#d9574f"), R(44, 22, 4, 1, "#f6f3ea")
    for x, who in ((29, "claude"), (37, "gpt"), (39, "muse")):
        R(x, 19, 2, 1, "#4a342f"), R(x, 20, 2, 2, art.LOOK[who]["shirt"])
    for x in range(4, 50, 3):
        R(x, 33 + x % 2, 3, 1, "#e6f4f0")
    for x, y in ((25, 4), (28, 6), (45, 12)):
        R(x, y, 2, 1, "#ffffff"), R(x + 2, y + 1, 1, 1, "#6b7a88"), R(x + 3, y, 2, 1, "#ffffff")
    blob(p, ((34, 51, 3), (35, 50, 5), (36, 50, 5), (37, 49, 7), (38, 49, 7)), "#5a5566")  # 惊喜：探头的海豹
    R(51, 35, 1, 1, "#17131a"), R(53, 35, 1, 1, "#17131a"), R(52, 36, 1, 1, "#e8d6cf"), R(50, 34, 1, 1, "#7d788a"), R(47, 39, 11, 1, "#a5d3d3")


def garden(p):
    R = p.rect
    fade(p, 0, 24, "#5f5a9c", "#8d6aa6", "#c47d9c", "#f0a07f", "#ffd08a")
    R(43, 12, 7, 7, "#fff0bd"), R(44, 11, 5, 9, "#fff0bd")
    for x, y, w in ((0, 14, 6), (7, 11, 5), (13, 16, 8), (22, 12, 6), (30, 15, 7), (38, 17, 6), (49, 15, 5), (55, 11, 5)):
        R(x, y, w, 26 - y, "#6b5590")
        for j in range(y + 2, 24, 3):
            R(x + 1 + j % 2, j, 1, 1, "#ffd98a"), R(x + w - 2, j + 1, 1, 1, "#ffd98a")
    R(0, 24, 60, 3, "#a5695a"), R(0, 24, 60, 1, "#d1906f")
    for x in range(0, 60, 6):
        R(x, 25, 1, 2, "#8a5149")
    for j in range(27, 40, 3):
        R(0, j, 60, 3, "#b98468"), R(0, j, 60, 1, "#8f5f50")
    for i in range(20):  # 灯串
        x, y = i * 3 + 1, 4 + round(((i % 10) - 4.5) ** 2 * -.22 + 4.5)
        R(x, y, 3, 1, "#3d2a45")
        if i % 2:
            R(x + 1, y + 1, 1, 2, ("#ffe08a", "#ff9c8a", "#9fe6c4")[i // 2 % 3])
    R(0, 3, 1, 22, "#3d2a45"), R(30, 3, 1, 22, "#3d2a45"), R(59, 3, 1, 22, "#3d2a45")
    for x, w in ((2, 17), (40, 18)):  # 花箱
        R(x, 28, w, 6, "#7a4a3c"), R(x, 28, w, 1, "#a96d52"), R(x + 1, 27, w - 2, 1, "#4a3230"), R(x, 31, w, 1, "#69402f")
    for x, h in ((4, 13), (9, 10), (14, 14)):  # 向日葵
        R(x, 28 - h, 1, h, "#3f7d57"), R(x - 2, 23, 2, 2, "#57a06c"), R(x + 1, 21, 2, 2, "#57a06c")
        R(x - 2, 26 - h, 5, 5, "#f7bd45"), R(x - 1, 25 - h, 3, 7, "#f7bd45"), R(x - 1, 27 - h, 3, 3, "#7d4a30")
    for x in (43, 48, 53):  # 番茄
        R(x, 17, 1, 11, "#caa06f")
        for y, d in ((18, -1), (20, 1), (22, -2), (24, 1), (26, -1)):
            R(x + d, y, 3, 2, "#4d9160"), R(x + d, y, 1, 1, "#7dbf79")
        R(x + 2, 21, 2, 2, "#e8574a"), R(x - 1, 25, 2, 2, "#e8574a"), R(x + 2, 21, 1, 1, "#ffb09a")
    R(23, 28, 13, 2, "#e9d6b4"), R(24, 30, 1, 6, "#8f7763"), R(34, 30, 1, 6, "#8f7763")
    R(26, 25, 3, 3, "#fff1dc"), R(31, 24, 2, 4, "#7bcab5"), R(31, 23, 2, 1, "#5a9a88")
    R(21, 31, 1, 2, "#6fa36f")
    R(20, 33, 4, 6, "#4f8fa0"), R(20, 33, 4, 1, "#8fd0d6"), R(24, 34, 3, 1, "#4f8fa0"), R(18, 34, 2, 4, "#3f7686")
    blob(p, ((34, 45, 6), (35, 43, 10), (36, 42, 12), (37, 42, 13), (38, 43, 11)), "#dd7a3f")  # 惊喜：打盹的狐狸
    R(42, 34, 2, 2, "#dd7a3f"), R(45, 33, 2, 2, "#dd7a3f"), R(41, 36, 5, 2, "#f4e6d2"), R(43, 36, 1, 1, "#3a2430"), R(40, 37, 1, 1, "#3a2430")
    R(50, 37, 5, 2, "#f4e6d2"), R(47, 38, 5, 1, "#c4622f")


def train(p):
    R = p.rect
    fade(p, 0, 26, "#8fa3c4", "#a9b8d2", "#c4cddf", "#dfe2ea")
    for x, y, w, c in ((0, 9, 8, "#8291b0"), (9, 5, 7, "#7685a8"), (18, 11, 8, "#8c9ab7"), (44, 7, 8, "#7685a8"), (53, 12, 7, "#8291b0")):
        R(x, y, w, 26 - y, c), R(x, y, w, 1, "#ffffff")
        for j in range(y + 2, 20, 2):
            for i in range(x + 1, x + w - 1, 2):
                R(i, j, 1, 1, "#ffe6a8" if (i + j * 3) % 5 < 2 else "#9eabc6")
    fade(p, 26, 36, "#c4cddf", "#eef2f8")
    R(0, 25, 60, 4, "#6c7288"), R(0, 24, 60, 2, "#ffffff"), R(0, 28, 60, 1, "#4f5468")
    for x in (6, 28, 50):
        R(x, 29, 5, 7, "#858ba0"), R(x, 29, 2, 7, "#a5aabb")
    fade(p, 36, 40, "#ffffff", "#e6ecf5")
    R(0, 34, 60, 3, "#f5f8fc")
    red, blue = "#d8433f", "#2a4f8f"
    for x in (4, 28):  # 两节车
        R(x, 12, 23, 12, red), R(x + 1, 11, 21, 1, "#ffffff"), R(x, 20, 23, 2, blue), R(x, 12, 23, 1, "#f0766b")
        for i in (2, 7, 12, 17):
            R(x + i, 14, 4, 5, "#ffe9b0"), R(x + i, 14, 4, 1, "#fff8dc")
        R(x + 11, 13, 1, 10, "#a92f31")
        for i in (3, 9, 14, 19):
            R(x + i, 23, 3, 2, "#2c2838")
    R(27, 14, 1, 8, "#4a4456"), R(51, 13, 3, 11, red), R(54, 15, 1, 9, red), R(51, 14, 3, 5, "#bfe3ef"), R(53, 21, 2, 1, "#ffe17a"), R(55, 21, 4, 1, "#fff3c255"), R(51, 23, 4, 1, "#2c2838")
    for x, who in zip((7, 17, 31, 41), ("claude", "gpt", "muse", "gemini")):
        look = art.LOOK[who]
        R(x, 15, 2, 2, look["hair"]), R(x, 16, 2, 1, "#f3cdb0"), R(x, 17, 2, 2, look["shirt"])
    for i in range(46):
        R(i * 37 % 60, i * 23 % 34, 1 + (i % 9 == 0), 1, "#ffffff")
    for x, h in ((3, 7), (56, 8)):  # 雪松
        for k in range(3):
            R(x - 1 - k, 37 - h + k * 2, 3 + 2 * k, 2, "#4f7d74"), R(x - 1 - k, 37 - h + k * 2, 3 + 2 * k, 1, "#ffffff")
        R(x, 37, 1, 2, "#6b4a3f")
    R(40, 33, 5, 5, "#ffffff"), R(39, 34, 7, 3, "#ffffff"), R(41, 29, 3, 4, "#ffffff"), R(40, 33, 5, 1, "#e0564f")  # 惊喜：雪人
    R(40, 28, 5, 1, "#2f3550"), R(41, 26, 3, 2, "#2f3550"), R(41, 30, 1, 1, "#2b1d22"), R(43, 30, 1, 1, "#2b1d22"), R(42, 31, 1, 1, "#f08a3c")
    R(38, 33, 1, 1, "#6b4a3f"), R(37, 32, 1, 1, "#6b4a3f"), R(46, 33, 1, 1, "#6b4a3f"), R(47, 32, 1, 1, "#6b4a3f"), R(39, 38, 7, 1, "#c9d3e6")


def hill(p):
    R = p.rect
    fade(p, 0, 24, "#4f6fa8", "#7f8fc0", "#c79fb4", "#f5b48c", "#ffd9a0")
    R(6, 15, 7, 6, "#fff3cf"), R(7, 14, 5, 8, "#fff3cf")
    for x, y in ((20, 4), (2, 8), (46, 3)):
        blob(p, ((y, x + 2, 6), (y + 1, x, 11), (y + 2, x + 3, 6)), "#f7cdbd")
    for x, y, w in ((0, 19, 5), (6, 17, 4), (12, 14, 5), (18, 18, 4)):  # 远处的码头
        R(x, y, w, 25 - y, "#8f86b0")
    R(13, 12, 3, 2, "#8f86b0")
    R(0, 23, 60, 6, "#b7b3cc")
    for i in range(60):  # 山坡
        y = 26 - round(9 * max(0, 1 - ((i - 42) / 27) ** 2))
        R(i, y, 1, 40 - y, "#6fa25f"), R(i, y, 1, 1, "#a5cf78")
        if i % 3 == 0:
            R(i, y + 4 + i * 5 % 9, 2, 1, "#86b56c")
    for j in range(28, 40):
        R(30 - (j - 28) * 2 // 3, j, 4 + (j - 28) // 3, 1, "#e3c99a")
    R(37, 8, 13, 10, "#b5695a"), R(37, 8, 13, 1, "#f1e6d2"), R(37, 12, 13, 1, "#f1e6d2"), R(37, 8, 2, 10, "#cd7f69")  # 天文台
    for x in (40, 44, 47):
        R(x, 9, 2, 3, "#ffe9b0"), R(x, 14, 2, 3, "#ffe9b0")
    blob(p, ((7, 40, 8), (6, 40, 8), (5, 41, 6), (4, 42, 4)), "#7f9fb0"), R(43, 4, 1, 4, "#4f6472")
    R(36, 3, 1, 6, "#4a4456"), R(35, 4, 3, 3, "#e0564f"), R(35, 4, 1, 1, "#ff9c8a")
    R(51, 12, 6, 6, "#e9dcc4"), R(51, 11, 6, 1, "#6d5a66"), R(53, 14, 2, 4, "#8a5a4a")
    for x, y, s in ((3, 22, 5), (12, 25, 4), (56, 20, 5)):  # 树
        R(x, y + s, 1, 5, "#6b4a3f")
        blob(p, ((y - 1, x - 1, 3), (y, x - 2, 5), (y + 1, x - 3, 7), (y + 2, x - 3, 7), (y + 3, x - 3, 7), (y + 4, x - 2, 5)), "#4c8157")
        R(x - 2, y, 2, 2, "#78ad68")
    R(26, 6, 3, 3, "#e8574a"), R(27, 5, 1, 5, "#ffd98a"), R(27, 10, 1, 1, "#e8574a"), R(28, 12, 1, 1, "#ffd98a")  # 风筝
    for i in range(14):
        R(27 - i // 5, 13 + i, 1, 1, "#fff3cf")
    R(22, 28, 2, 2, art.LOOK["muse"]["hair"]), R(22, 30, 2, 3, art.LOOK["muse"]["shirt"]), R(24, 27, 1, 3, "#f3cdb0"), R(22, 33, 1, 2, "#3b3550"), R(23, 33, 1, 2, "#3b3550")
    R(18, 30, 2, 2, art.LOOK["gemini"]["hair"]), R(18, 32, 2, 2, art.LOOK["gemini"]["shirt"]), R(18, 34, 1, 1, "#3b3550"), R(19, 34, 1, 1, "#3b3550")
    fur = "#b77a4a"  # 惊喜：草地上的小鹿
    R(46, 31, 8, 3, fur), R(46, 34, 1, 4, fur), R(48, 34, 1, 4, "#8f5c38"), R(51, 34, 1, 4, "#8f5c38"), R(53, 34, 1, 4, fur)
    R(44, 27, 2, 5, fur), R(42, 27, 3, 2, fur), R(42, 28, 1, 1, "#3a2430"), R(44, 25, 1, 2, "#e9d6b4"), R(46, 25, 1, 2, "#e9d6b4"), R(43, 24, 1, 1, "#e9d6b4"), R(47, 24, 1, 1, "#e9d6b4")
    R(54, 31, 1, 2, "#fff1dc"), R(48, 31, 1, 1, "#f1cf9f"), R(50, 32, 1, 1, "#f1cf9f"), R(52, 31, 1, 1, "#f1cf9f")


# 名字、画法、藏着惊喜的地方（像素 x,y,宽,高，最后才拼到）、拼完才说的话
PICTURES = (
    ("伦敦的夜", wharf, (20, 32, 17, 7), "最后几块拼上才看清，栏杆边站着四个人。"),
    ("窗边的猫", cat, (33, 10, 8, 4), "最后几块是一只知更鸟，猫一直盯着它。"),
    ("泰晤士河上的渡船", ferry, (47, 34, 11, 5), "最后几块里探出一只海豹。"),
    ("屋顶花园", garden, (40, 33, 15, 6), "花箱底下睡着一只狐狸。"),
    ("雪天的轻轨", train, (37, 26, 11, 12), "高架桥底下堆了一个雪人。"),
    ("格林尼治的傍晚", hill, (42, 24, 13, 14), "山坡上有一只小鹿。"),
)


def spot(n):
    """藏惊喜的那几块。"""
    x, y, w, h = PICTURES[n % len(PICTURES)][2]
    return {r * COLS + c for r in range(ROWS) for c in range(COLS) if c * 5 < x + w and c * 5 + 5 > x and r * 4 < y + h and r * 4 + 4 > y}


@lru_cache(None)
def order(n):
    """第 n 幅按什么顺序拼：四角、四边、挨着拼中间，惊喜留到最后。同一幅每次都一样。"""
    rng, late = random.Random(n * 7 + 1), spot(n)
    around = [i for i in range(PIECES) if i // COLS in (0, ROWS - 1) or i % COLS in (0, COLS - 1)]
    corners = [i for i in (0, COLS - 1, PIECES - COLS, PIECES - 1) if i not in late]
    edge = [i for i in around if i not in late and i not in corners]
    rng.shuffle(corners), rng.shuffle(edge)
    out = corners + edge
    for group in (set(range(PIECES)) - set(out) - late, set(late)):
        while group:
            near = [i for i in sorted(group) if any(j in out and (j // COLS == i // COLS or j % COLS == i % COLS) for j in (i - 1, i + 1, i - COLS, i + COLS))]
            pick = rng.choice(near or sorted(group))
            out.append(pick), group.discard(pick)
    return tuple(out)


@lru_cache(None)
def picture(n):
    p = Pixels(W, H)
    PICTURES[n % len(PICTURES)][1](p)
    return p


@lru_cache(None)
def cut():
    """每块 20×16 的小点各归哪一块，边上是亮的还是暗的。六幅共用一副刀模。"""
    w, h, rng = W * 4, H * 4, random.Random(3)
    own = [y // 16 * COLS + x // 20 for y in range(h) for x in range(w)]

    def give(x, y, to):
        own[y * w + x] = to
    for r in range(ROWS):
        for c in range(COLS):
            me = r * COLS + c
            if c < COLS - 1:  # 左右咬合
                out, y = rng.random() < .5, r * 16 + 8 + rng.randint(-2, 1)
                for d in range(5):
                    for j in range(-1 - (d > 1), 2 + (d > 1)):
                        if d < 4 or -2 < j < 2:
                            give(c * 20 + 20 + d if out else c * 20 + 19 - d, y + j, me if out else me + 1)
            if r < ROWS - 1:  # 上下咬合
                out, x = rng.random() < .5, c * 20 + 10 + rng.randint(-2, 1)
                for d in range(4):
                    for i in range(-1 - (d > 1), 2 + (d > 1)):
                        give(x + i, r * 16 + 16 + d if out else r * 16 + 15 - d, me if out else me + COLS)
    edge = bytearray(w * h)
    for y in range(h):
        for x in range(w):
            i = y * w + x
            if x + 1 < w and own[i + 1] != own[i] or y + 1 < h and own[i + w] != own[i]:
                edge[i] = 2
            elif x and own[i - 1] != own[i] or y and own[i - w] != own[i]:
                edge[i] = 1
    return own, edge


@lru_cache(4)
def puzzle(n, got):
    """拼到一半的样子，连木框 248×168。"""
    own, edge = cut()
    src, there, w, h = picture(n), set(order(n)[:got]), W * 4, H * 4
    done, body = got >= PIECES, bytearray()
    board = [bytes(rgba(c)) for c in (FELT, "#463a54", "#322842")]
    shades = {}
    for y in range(h):
        base = y // 4 * W
        for x in range(w):
            i = y * w + x
            e = edge[i]
            if own[i] in there:
                k = base + x // 4, 0 if done and e == 1 else e
                if k not in shades:
                    rgb = src.buf[k[0] * 4:k[0] * 4 + 3]
                    dark = 82 if done else 66
                    shades[k] = bytes([v * dark // 100 for v in rgb] if k[1] == 2 else [v + (255 - v) * 22 // 100 for v in rgb] if k[1] else rgb) + b"\xff"
                body += shades[k]
            else:
                body += board[e]
    p = Pixels(w + 8, h + 8, "#3a2430")
    p.rect(1, 1, w + 6, h + 6, "#c98f58" if done else WOOD), p.rect(1, 1, w + 6, 1, "#ffdc98" if done else "#a96d56"), p.rect(3, 3, w + 2, h + 2, "#3a2430")
    for y in range(h):
        o = ((y + 4) * p.w + 4) * 4
        p.buf[o:o + w * 4] = body[y * w * 4:(y + 1) * w * 4]
    return p


def shrink(src, w, h, holes=()):
    """缩成 w×h，每格取平均色。holes 里的格子留空。"""
    p = Pixels(w, h)
    for y in range(h):
        for x in range(w):
            if (x, y) in holes:
                continue
            xs, ys = range(x * src.w // w, max(x * src.w // w + 1, (x + 1) * src.w // w)), range(y * src.h // h, max(y * src.h // h + 1, (y + 1) * src.h // h))
            cells = [src.buf[(j * src.w + i) * 4:(j * src.w + i) * 4 + 3] for j in ys for i in xs]
            p.rect(x, y, 1, 1, "#" + "".join(f"{sum(c[k] for c in cells) // len(cells):02x}" for k in range(3)))
    return p


def paste(dst, src, x, y):
    """贴一张带透明的小图。"""
    for j in range(max(0, -y), min(src.h, dst.h - y)):
        for i in range(max(0, -x), min(src.w, dst.w - x)):
            o = (j * src.w + i) * 4
            a = src.buf[o + 3]
            if a:
                t = ((y + j) * dst.w + x + i) * 4
                dst.buf[t:t + 4] = src.buf[o:o + 4] if a == 255 else bytes((dst.buf[t + k] * (255 - a) + src.buf[o + k] * a) // 255 for k in range(3)) + b"\xff"


@lru_cache(8)
def table(n, got):
    """茶几上的小拼图，14×8。"""
    p = Pixels(14, 8, "#5b3436")
    p.rect(0, 0, 14, 1, "#8d5a4d"), p.rect(1, 1, 12, 6, "#e9d8c4")
    there = set(order(n)[:got])
    holes = {(c, r) for r in range(6) for c in range(12) if sum(k * COLS + c in there for k in range(r * ROWS // 6, max(r * ROWS // 6 + 1, (r + 1) * ROWS // 6))) * 2 <= max(1, (r + 1) * ROWS // 6 - r * ROWS // 6) - 1}
    paste(p, shrink(picture(n), 12, 6, holes), 1, 1)
    return p


def thumb(n, there=True):
    """画廊里的一格，64×44。还没拼到的是空画框。"""
    p = Pixels(64, 44, "#c98f58" if there else "#4a3c50")
    p.rect(1, 1, 62, 42, "#3a2430" if there else FELT)
    if there:
        paste(p, picture(n), 2, 2)
    return p


# ---------- 薄荷 ----------

LEAF, LIGHT, DEEP = "#4f9a68", "#86cd83", "#35735a"
DRY = ("#8d9560", "#b3b478", "#6d7550")


def mint(stage, thirsty=False):
    """窗台上那盆，11×12。阶段从 0 到 5。"""
    p = Pixels(11, 12)
    R = p.rect
    leaf, light, deep = DRY if thirsty else (LEAF, LIGHT, DEEP)
    R(2, 7, 7, 1, "#f0a878"), R(3, 8, 5, 4, "#c96f4f"), R(3, 8, 1, 4, "#e58d6a"), R(3, 7, 5, 1, "#5b3a34")
    for i, (x, y, w, h, c) in enumerate(((5, 5, 1, 2, deep), (4, 4, 1, 1, leaf), (6, 4, 1, 1, light),                      # 一根小枝
                                         (5, 3, 1, 1, light), (3, 5, 2, 1, leaf), (6, 5, 2, 1, leaf),                      # 冒新芽
                                         (3, 3, 2, 2, leaf), (6, 3, 2, 2, deep), (5, 2, 1, 2, light),                      # 小苗
                                         (2, 4, 2, 2, deep), (7, 4, 2, 2, leaf), (4, 1, 3, 2, leaf), (4, 1, 1, 1, light),   # 长开了
                                         (1, 3, 2, 3, leaf), (8, 3, 2, 3, deep), (2, 2, 3, 2, light), (6, 1, 3, 2, leaf),   # 一大盆
                                         (0, 5, 2, 3, leaf), (9, 5, 2, 3, deep), (3, 0, 2, 2, leaf), (6, 0, 2, 1, light), (1, 3, 1, 1, light), (8, 2, 1, 1, light))):  # 可以采了
        if i < (3, 6, 9, 13, 17, 23)[stage]:
            R(x, y + (thirsty and stage > 1 and i > 5), w, h, c)
    return p


SKY = {"day": ("#7cc3dc", "#a8dbe2", "#dcefe2"), "dusk": ("#5d5796", "#b8709a", "#f7b183"), "night": ("#181c40", "#262b5c", "#3d3a72")}


def scene(p, sky, weather="unknown", floor=0):
    """窗外：天色、楼和天气。画满整张，floor 以下是河。"""
    R = p.rect
    floor = floor or p.h
    fade(p, 0, floor, *SKY[sky])
    if weather in ("rain", "storm", "cloud", "fog", "snow"):
        R(0, 0, p.w, floor, "#77809a" + ("55" if sky != "night" else "33"))
    if sky == "night" and weather in ("clear", "unknown", "cloud"):
        for i in range(p.w // 7):
            R(i * 37 % p.w, 1 + i * 13 % max(2, floor // 2), 1, 1, "#cfd6ff")
    tower, lit = {"day": ("#8fb0c0", "#d5e8ea"), "dusk": ("#6b5590", "#ffd98a"), "night": ("#232a57", "#ffcf7d")}[sky]
    for i, x in enumerate(range(-2, p.w, 11)):
        h = floor * (4 + (i * 5 + 2) % 5) // 12
        R(x, floor - h, 8, h, tower)
        if i % 4 == 2:
            R(x + 2, floor - h - 2, 4, 2, tower), R(x + 3, floor - h - 4, 2, 2, tower)
        for j in range(floor - h + 2, floor - 1, 3):
            for k in (2, 5):
                if (i + j * 3 + k) % 4:
                    R(x + k - 1, j, 1, 1, lit)
    drops = random.Random(5)
    if weather in ("rain", "storm"):
        for i in range(p.w // 2):
            R(drops.randrange(p.w), drops.randrange(floor), 1, 3, "#d5e8ffaa")
    elif weather == "snow":
        for i in range(p.w // 2):
            R(drops.randrange(p.w), drops.randrange(floor), 1 + i % 5 // 4, 1, "#ffffff")
    elif weather == "fog":
        for j in range(floor // 3, floor, 5):
            R(0, j, p.w, 2, "#e8edf044")


def windowsill(stage, thirsty, sky="day", weather="unknown"):
    """薄荷那一页的大图，66×56。"""
    p = Pixels(66, 56)
    scene(p, sky, weather, 44)
    R = p.rect
    R(0, 0, 66, 3, "#7d4a3f"), R(0, 0, 3, 46, "#7d4a3f"), R(63, 0, 3, 46, "#7d4a3f"), R(0, 3, 66, 1, "#a96d56"), R(3, 18, 60, 2, "#7d4a3f")
    R(0, 44, 66, 5, "#e0a26c"), R(0, 44, 66, 1, "#ffd098"), R(0, 49, 66, 7, "#8a4f41"), R(0, 49, 66, 1, "#5f372f")
    R(22, 46, 24, 2, "#00000033")
    leaf, light, deep = DRY if thirsty else (LEAF, LIGHT, DEEP)
    droop = 1 if thirsty else 0

    def twig(x, top, pairs):
        """一根枝，一对一对圆圆的叶子，上小下大。蔫了叶子往下垂。"""
        R(x, top, 1, 34 - top, deep)
        for i in reversed(range(pairs)):
            y, w = top + 2 + i * 4, 3 if not i else 4 if i < 3 else 5
            if y > 32:
                continue
            for side in (-1, 1):
                a = x - w if side < 0 else x + 1
                tone = leaf if (i + (side > 0)) % 2 else deep
                if thirsty:
                    R(a, y + 1, w, 2, tone), R(a if side < 0 else a + w - 2, y + 3, 2, 2, tone), R(a + 1, y + 1, w - 2, 1, light)
                else:
                    R(a, y, w, 2, tone), R(a + (side > 0), y - 1, w - 1, 1, tone), R(a + 1, y + 2, w - 2, 1, tone)
                    R(a + 1, y, w - 2, 1, light if tone == leaf else leaf)
        R(x - 1, top - 1 + droop, 3, 2, light), R(x, top - 2 + droop, 1, 1, light)
    for x, top, pairs in ((33, 25, 1), (33, 23, 2), (28, 23, 2), (39, 24, 2), (24, 20, 3), (43, 19, 3), (33, 14, 5), (28, 15, 4), (38, 13, 5), (21, 17, 3), (46, 16, 4), (31, 10, 5), (36, 9, 5))[
            {0: 0, 1: 1, 2: 1, 3: 2, 4: 4, 5: 6}[stage]:{0: 1, 1: 2, 2: 4, 3: 7, 4: 11, 5: 13}[stage]]:
        twig(x, top + droop, pairs)
    R(23, 32, 21, 4, "#d97d58"), R(23, 32, 21, 1, "#f5ae83"), R(24, 36, 19, 1, "#8f4a38")
    blob(p, [(36 + i, 24 + i // 4, 19 - i // 4 * 2) for i in range(11)], "#c96f4f")
    R(26, 37, 3, 9, "#e08c68"), R(37, 37, 4, 9, "#b05c42"), R(30, 40, 7, 4, "#fff1dc"), R(33, 41, 1, 2, LEAF), R(31, 41, 2, 1, LIGHT), R(34, 41, 2, 1, LEAF)
    if stage < 3:
        R(25, 32, 17, 1, "#5b3a34")
    R(51, 36, 8, 9, "#5b93a8"), R(51, 36, 8, 1, "#9ad0de"), R(59, 38, 3, 1, "#5b93a8"), R(61, 36, 1, 3, "#5b93a8"), R(49, 38, 2, 5, "#457789"), R(53, 33, 4, 3, "#457789")  # 小喷壶
    return p


# ---------- 合照 ----------

POSES = ("cheer", "wave", "stand", "wave", "cheer")


def photo(cast, sky, weather, seed=0, hat=False):
    """按当时的人、天色和天气重画，108×66。"""
    p = Pixels(108, 66, "#76454a")
    view = Pixels(84, 32)
    scene(view, sky, weather)
    p.rect(10, 2, 88, 36, "#4a2f35")
    paste(p, view, 12, 4)
    R = p.rect
    R(53, 4, 2, 32, "#4a2f35"), R(8, 37, 92, 3, "#d89266"), R(8, 37, 92, 1, "#ffc48d")
    for x in (3, 95):
        for i in range(5):
            R(x + i * 2, 1, 2, 38 - (i if x < 50 else 4 - i), ("#b4555c", "#cf6f6c")[i % 2])
    R(0, 45, 108, 21, "#aa7357"), R(0, 45, 108, 1, "#5f3a38")
    for i in range(4):
        R(0, 50 + i * 5, 108, 1, "#93604e")
    R(8, 54, 92, 10, "#3a7774"), R(10, 55, 88, 8, "#4d918a"), R(12, 56, 84, 6, "#3a7774")
    if sky != "day":
        R(0, 0, 108, 66, "#1a163820")
    n = len(cast)
    step = {2: 26, 3: 25, 4: 22}[n]
    left = 54 - step * (n - 1) // 2 - 12 - 6
    for i, who in enumerate(cast):
        paste(p, art.person(who, POSES[(seed + i * 2) % len(POSES)], "down", (seed + i) % 2, hat), left + i * step, 25)
    paste(p, art.cat("sit", "left", seed % 2), min(86, left + n * step + 1), 46)
    return p


# ---------- 墙上和文件柜 ----------

def frame(inner, edge="#c98f58"):
    p = Pixels(9, 10, "#402f40")
    p.rect(1, 1, 7, 8, PAPER), p.rect(0, 0, 9, 1, edge), p.rect(0, 0, 1, 10, edge)
    paste(p, inner, 1, 2)
    return p


def small_puzzle(n):
    return frame(shrink(picture(n), 7, 5))


def small_photo(cast, sky):
    p = Pixels(7, 6, {"day": "#8fcfdf", "dusk": "#c47d9c", "night": "#2c3268"}[sky])
    p.rect(0, 5, 7, 1, "#93604e")
    for i, who in enumerate(cast):
        x, k = {2: (1, 4), 3: (0, 3, 5), 4: (0, 2, 4, 6)}[len(cast)][i], art.LOOK[who]
        w = 2 if len(cast) == 2 else 1
        p.rect(x, 1, w, 1, k["hair"]), p.rect(x, 2, w, 1, art.SKIN), p.rect(x, 3, w, 2, k["shirt"])
    return frame(p, "#8fb7c4")


def sheet():
    """没看过的周报，从抽屉里露出一张纸。"""
    p = Pixels(12, 9)
    R = p.rect
    R(1, 1, 10, 8, "#40243a66"), R(0, 0, 10, 8, "#fff6df"), R(0, 0, 10, 1, "#d7afff")
    for y, w in ((2, 7), (4, 6), (6, 7)):
        R(1, y, w, 1, "#a58d86")
    R(8, 0, 4, 4, "#fff2dd"), R(9, 1, 2, 2, "#ee3f4c")
    return p
