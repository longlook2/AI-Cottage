"""小人怎么动：呼吸、眨眼、迈步、侧身和落脚。只算节奏和画肢体，不知道小屋里发生什么。"""
import math

CALM = (0, 0, 0, 0)  # 呼吸、眨眼、看向哪边、下沉几格
SKIN, INK, SHOE, SHADOW = "#f3cdb0", "#2b1d22", "#2a2438", "#00000055"
SOFT = (0, 1, 2, 2, 2, 1, 0, 0)     # 慢起、停一下、慢落
SWING = (0, 1, 2, 3, 4, 4, 3, 1)    # 幅度更大的一套
HOP = (0, 1, 3, 3, 2, 0, 0, 0)      # 跳起来离地几格
KEYS = ((0, 2), (1, 0), (0, 1), (2, 0), (0, 0), (0, 2), (2, 1), (0, 0), (1, 0), (0, 2), (0, 0), (0, 0))  # 打字时两手抬多高
# 坐着站着没别的事时才左右看，手上有活就只眨眼和呼吸。
IDLE = ("sit", "stand")
# 手上动作多的不再叠加呼吸，省下几十张小图。
REST = (*IDLE, "book", "study", "read", "think", "doze", "company")
OPEN = ("sit", "stand", "wave", "speak", "talk", "book", "study", "read", "memo", "company", "water", "feed", "pet", "mug", "cinema", "craft", "pad")


def dice(n, seed):
    """同一时刻、同一个人总是同一个数，不用存状态，也不影响别处的随机数。"""
    return ((n * 7919 + seed * 104729 + n * n * 31) % 997) / 997


def life(now, seed, pose, face="down", landed=0.0):
    """站着坐着也有的小动作。每个人节奏不同，不会一起眨眼。"""
    breath = int(pose in REST and (now / 3.4 + seed * .37) % 1 < .45)
    slot = int(now // 4.3)
    at = now % 4.3 - dice(slot, seed) * 3.6
    blink = int(face != "up" and pose in OPEN and (0 <= at < .17 or dice(slot, seed + 5) < .2 and .32 <= at < .47))
    slot = int(now // 11)
    look, at = dice(slot, seed + 9), now % 11
    glance = (-1 if look < .3 else 1) if pose in IDLE and face == "down" and look < .6 and 4 < at < 5.8 else 0
    since = now - landed
    dip = 2 if 0 <= since < .13 else 1 if 0 <= since < .28 else 0
    return (0 if dip else breath), blink, glance, dip


# 桌面摆件每半秒走一格，0 是原样。四件长短不一，不会一起动。
TRINKETS = {
    "claude": (1, 0, 2, 0, 1, 0, 2) + (0,) * 10,   # 小狐狸摇几下尾巴，歇一会儿
    "gpt": (1,) + (0,) * 8 + (1, 0, 1) + (0,) * 7,  # 机器人眨眼，有时连眨两下
    "muse": (1, 1, 0, 2, 2, 0, 1, 0) + (0,) * 13,   # 彩笔轻轻晃
    "gemini": (1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 0, 0)}  # 土星环一直慢慢转


def trinket(who, now):
    """这一刻摆件停在哪一格。和河水同一拍，不额外多画。"""
    steps = TRINKETS[who]
    return steps[int(now * 2) % len(steps)]


def flip(dt, period):
    """翻书：大半时间不动，翻的时候页角从右划到左。"""
    at = dt % period
    return 1 + int(at / .16) if at < .48 else 0


def limb(p, x0, y0, x1, y1, w, color):
    """从 (x0,y0) 到 (x1,y1) 的一条腿或胳膊。"""
    n = max(1, round(y1) - round(y0))
    for j in range(n + 1):
        p.rect(x0 + (x1 - x0) * j / n, round(y0) + j, w, 1, color)


def bob(step):
    """两脚分开时身子低，并拢时高一格。"""
    return int(step % 4 in (2, 3))


def legs(p, step, color, x=8, gap=5, w=3, top=29, ground=33, high=3):
    """正面或背面走：两腿轮流提起来。"""
    for i in (0, 1):
        turn = step * math.pi / 4 + i * math.pi
        lift = round(high * max(0, math.sin(turn)))
        end = ground - lift + (math.cos(turn) > .9)  # 刚落地的那只脚靠前一点
        p.rect(x + i * gap, top - 1, w, end - top + 1, color)
        p.rect(x + i * gap, end - 1, w, 1, SHOE)


def side_leg(p, turn, color, x=11, hip=27, ground=33, reach=4, w=3):
    """侧面的一条腿。着地时向后滑，提起来时向前摆。"""
    dx, lift = reach * math.cos(turn), round(2.4 * max(0, -math.sin(turn)))
    knee = 1 if lift else 0
    foot = ground - 1 - lift
    middle = (hip + foot) // 2
    limb(p, x, hip, x + dx * .5 + knee, middle, w, color)
    limb(p, x + dx * .5 + knee, middle, x + dx, foot, w, color)
    p.rect(x + dx, foot, w + 1, 1, SHOE)


def mirror(p):
    """左右翻转整张小图。"""
    n = p.w * 4
    for j in range(p.h):
        row = p.buf[j * n:(j + 1) * n]
        p.buf[j * n:(j + 1) * n] = b"".join(row[i:i + 4] for i in range(n - 4, -1, -4))
    return p


def uniform(R, who, light, *, side=False, back=False):
    """头发高光和肩线跟着身体移动。椅背挡住下半身时仍能辨认。"""
    if who == "claude":
        R(3, 1, 5, 1, "#ef9562")
        R(2, 2, 3, 1, "#b95b3a")
        R(5 if side else 3, 13, 7 if side else 10, 1, light)
        R(8 if side else 6, 13, 4, 1, "#fff1d9")
        if not back:
            R(9 if side else 7, 14, 2, 1, "#fff1d9")
    elif who == "gpt":
        R(3, 2, 4, 1, "#38887e")
        R(7, 1, 2, 1, "#62c4ab")
        x = 8 if side else 5
        R(x - 1, 13, 5 if side else 8, 1, "#192e36")
        R(x, 14, 3 if side else 6, 1, light)
        if not back:
            R(x + 1, 15, 1, 3, "#eafff6")
            if not side:
                R(x + 4, 15, 1, 3, "#eafff6")
    elif who == "muse":
        R(3, 2, 6, 1, "#357bdf")
        R(3, 2, 3, 1, light)
        R(5 if side else 3, 13, 3 if side else 2, 2, light)
        if not side:
            R(11, 13, 2, 2, light)
        if back:
            R(5, 13, 6, 1, "#bceaff")
    elif who == "gemini":
        # 四色织带放在领巾之下，背面上移两格，避开椅背。
        y = 15 if back else 17
        if back:
            R(4, y - 1, 8, 1, light)
        for i, colour in enumerate(("#4285f4", "#ea4335", "#fbbc04", "#34a853")):
            R(4 + 2 * i, y, 2, 2, colour)


def profile(p, d, face, step, load=None):
    """侧身走路，24×38，脚底中心在 (12,33)。先按朝右画，朝左再翻过来。

    d：hair、light、shirt、dark、pants 五种颜色，style 发型，extra 配饰。load 是手里拿的东西。
    """
    step %= 8
    turn, top = step * math.pi / 4, 8 - bob(step)
    drag = (0, 0, 1, 1, 0, 0, 1, 1)[step]  # 头发和围巾比身子慢半拍
    hair, light, style, extra = d["hair"], d["light"], d["style"], d.get("extra", "无")

    def R(x, y, w, h, c):
        p.rect(x + 4, y + top, w, h, c)
    p.rect(6 + bob(step), 32, 12 - 2 * bob(step), 2, SHADOW)
    swing = 3.4 * math.cos(turn)
    if not load:  # 远侧的手
        limb(p, 11, top + 14, 11 + swing, top + 19, 2, d["dark"])
        p.rect(11 + swing, top + 19, 2, 2, SKIN)
    side_leg(p, turn + math.pi, d["back"])
    side_leg(p, turn, d["pants"])
    if style == "长发":
        R(-drag, 4, 6, 13, light)
    R(4, 13, 8, 9, d["shirt"]), R(4, 13, 2, 9, d["dark"]), R(4, 21, 8, 1, d["dark"])
    # 头：后脑是头发，脸朝前，鼻子多出一格
    R(4, 2, 10, 11, SKIN), R(14, 8, 1, 2, SKIN)
    R(2, 0, 12, 4, hair), R(1, 1, 6, 9, hair), R(7, 4, 2, 3, hair), R(2, 10, 4, 1, hair), R(11, 4, 3, 1, hair)
    R(4, 1, 5, 1, "#ffffff2e")
    R(7, 7, 2, 2, "#e2b294")
    R(11, 7, 1, 2, INK), R(11, 10, 2, 1, "#e79f8a")
    hat = extra == "帽子" or d.get("hat")
    if style == "muse":
        if not hat:
            R(2, -3 + drag, 5, 4, hair), R(3, -4 + drag, 3, 1, hair), R(5, 0, 3, 1, "#f1c884")
        R(1, 3, 3, 10, hair), R(9, 13, 3, 2, "#f3e9e4"), R(10, 15, 2, 2, "#f4c477"), R(4, 20, 8, 2, d["dark"])
    elif style == "gemini":
        R(3, 1, 5, 2, "#66b6e7"), R(9, 1, 4, 2, "#ef91c4"), R(9, 4, 4, 1, "#315193")
        R(3, 5, 5, 1, "#ffe197"), R(5, 3, 1, 5, "#fff4c7")
        R(5, 13, 8, 1, "#d1f5ff"), R(9, 14, 3, 1, "#f3e9e4"), R(10, 15, 2, 2, "#ffdb86")
    elif style == "丸子头" and not hat:
        R(1, -3 + drag, 6, 5, hair), R(2, -4 + drag, 4, 1, hair)
    elif style == "卷发":
        for x, y in ((0, 1), (3, -1), (7, -1), (10, 0), (0, 5), (1, 8)):
            R(x, y, 3, 3, hair)
    uniform(R, style, light, side=True)
    if extra == "眼镜":
        rim = "#8d4a4e"
        R(10, 5, 4, 1, rim), R(10, 9, 4, 1, rim), R(9, 6, 1, 3, rim), R(7, 6, 2, 1, rim)
    if extra == "围巾":
        R(4, 12, 9, 3, "#d9574f"), R(4, 12, 9, 1, "#ef7d6c")
        R(0, 13 + drag, 5, 3, "#d9574f"), R(-2, 14 - drag, 3, 3, "#d9574f"), R(-2, 14 - drag, 1, 3, "#ef7d6c")
    if hat:
        warm = d.get("hat")  # 圣诞帽和主人的毛线帽
        R(1, 0, 14, 2, "#ffffff" if warm else "#d96f57"), R(2, -3, 11, 3, "#c4474f")
        if warm:
            R(1, -5 + drag, 7, 2, "#c4474f"), R(-1, -5 + drag, 3, 3, "#ffffff")
        else:
            R(3, -4, 8, 1, "#c4474f"), R(6, -6 + drag, 2, 2, "#f3e9e4"), R(1, 1, 14, 1, "#b04b42")
    if load:
        R(8, 14, 6, 3, d["shirt"])
        load(p, 18, top + 11)
        R(13, 16, 2, 3, SKIN)
    else:  # 近侧的手，和近侧的腿方向相反
        limb(p, 11, top + 14, 11 - swing, top + 18, 3, d["dark"])
        p.rect(11, top + 14, 3, 1, d["shirt"])
        p.rect(11 - swing, top + 19, 2, 2, SKIN)
    return mirror(p) if face == "left" else p


def soften(points, r=5):
    """路线拐直角的地方抹成小弯，走起来不像机器人。"""
    out = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        u, v = math.dist(a, b), math.dist(b, c)
        k = min(r, u / 2, v / 2)
        straight = u and v and abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) < .01
        if k < 1 or straight:
            out.append(b)
            continue
        p, q = [(b[0] + (e[0] - b[0]) * k / s, b[1] + (e[1] - b[1]) * k / s) for e, s in ((a, u), (c, v))]
        out += [p, ((p[0] + q[0] + 2 * b[0]) / 4, (p[1] + q[1] + 2 * b[1]) / 4), q]
    return out[1:] + points[-1:]
