"""主人收到的手写卡、玩具和合照。"""
from functools import lru_cache

from src.art import art
from src.art import owner_art
from src.art.art import Pixels, PAPER
from src.art.crafts_art import paste

GOLD = "#ffd381"


@lru_cache(5)
def toy(who):
    p = Pixels(14, 14)
    r = p.rect
    if who == "claude":  # 纸鹤
        for j in range(6):
            r(1+j, 2+j, 2+j, 2, "#ffcfb9")
            r(10-j, 4+j, 2, 2, "#e2785b")
        r(10, 2, 2, 6, PAPER)
        r(12, 3, 2, 1, GOLD)
        r(6, 9, 3, 2, PAPER)
    elif who == "gpt":  # 小齿轮
        for x, y in ((1, 5), (9, 5), (5, 1), (5, 9), (3, 3), (3, 7), (7, 3), (7, 7)):
            r(x, y, 4, 4, "#63d6af")
        r(4, 4, 6, 6, "#2a8483")
        r(6, 6, 2, 2, GOLD)
    elif who == "muse":
        for i in range(4):
            r(1+i, 2+i, 2, 8-2*i, "#e494cb")
            r(11-i, 2+i, 2, 8-2*i, "#c38ae6")
            r(5-i, 7+i, 2, 2, "#a477d1")
            r(7+i, 7+i, 2, 2, "#e999c8")
        r(5, 5, 4, 3, GOLD)
    elif who == "gemini":
        r(5, 2, 5, 10, "#6fb9fa")
        r(3, 4, 9, 6, "#5997ed")
        for i in range(5):
            r(2*i, 9-i, 5, 1, GOLD)
        r(5, 4, 2, 2, PAPER)
    else:
        for i in range(5):
            r(2+i, 3+i, 2, 6-i, "#fd997f")
            r(10-i, 3+i, 2, 6-i, "#90dad6")
        r(5, 8, 4, 3, GOLD)
    return p


@lru_cache(32)
def keepsake(look, who, level):
    p = Pixels(30, 24)
    r = p.rect
    color = art.LOOK[who]["shirt"]
    if level == 15:
        r(4, 20, 22, 2, "#805450")
        r(6, 18, 18, 2, GOLD)
        paste(p, toy(who), 8, 4)
    elif level == 3:
        r(3, 6, 25, 16, "#653e46")
        r(3, 5, 24, 16, "#fff0cd")
        r(4, 6, 22, 2, color)
        for i in range(3):
            r(6, 10+3*i, 14-2*i, 1, "#ac7465")
        r(20, 14, 4, 4, color)
        r(19, 15, 6, 2, color)
        r(21, 15, 2, 1, PAPER)
    else:
        # 两人并排，取头像，背景用各自的代表色。
        r(0, 1, 30, 22, "#7c4e42")
        r(1, 2, 28, 20, GOLD)
        r(2, 3, 26, 18, "#443451")
        r(2, 15, 26, 6, color)
        for i, src in enumerate((owner_art.person(look, "stand"), art.person(who, "stand", "down", 0))):
            for y in range(16):
                for x in range(13):
                    j = ((int(y*1.5)+2)*src.w + 2 + int(x*1.5))*4
                    if src.buf[j+3]:
                        k = ((5+y)*30+2+13*i+x)*4
                        p.buf[k:k+4] = src.buf[j:j+4]
        r(14, 3, 2, 3, PAPER)
        r(13, 4, 4, 1, PAPER)
    return p
