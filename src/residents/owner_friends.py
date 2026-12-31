"""主人和伙伴之间的好感度、纪念品，以及猫咪的亲近度。"""
from datetime import date

from src.residents.banter import NAMES
from src.ui.wharf import london

POINTS = {"wave": 1, "five": 2, "chat": 3, "play": 2, "gift": 2}
STAGES = ((40, "知己"), (15, "朋友"), (3, "熟悉"), (0, "初识"))
LEVELS = (3, 15, 40)
CAT_ACTIONS = ("pet", "wand", "treat")
PRESENTS = {
    "claude": ("压花书签", "纸鹤", "书签正好夹在读到的那页，谢谢你。", "你来坐坐，我就把书往旁边挪一点。"),
    "gpt": ("迷你拼图", "齿轮球", "收到。拼好给你看。", "给你留了一块拼图，最后一块一起放。"),
    "muse": ("花果茶", "彩带结", "好香！我去找两个杯子。", "给你留了一杯茶，慢慢喝呀。"),
    "gemini": ("星空贴纸", "小行星", "这颗星星我要贴在窗边！", "下次看星星，窗边的位置分你一半。"),
}


def progress(row, actions):
    row = row if isinstance(row, dict) else {}
    score, done = row.get("score"), row.get("done")
    try:
        day = date.fromisoformat(row.get("day")).isoformat()
    except (ValueError, TypeError):
        day = ""
    return dict(score=min(100, max(0, score)) if type(score) is int else 0, day=day,
                done=[k for k in actions if isinstance(done, list) and k in done])


def available(row, kind, now):
    day = london(now).date().isoformat()
    return day > row["day"] or day == row["day"] and kind not in row["done"]


def credit(row, kind, points, now):
    if not available(row, kind, now):
        return False
    day = london(now).date().isoformat()
    if day != row["day"]:
        row.update(day=day, done=[])
    row["done"].append(kind)
    row["score"] = min(100, row["score"] + points)
    return True


class Kitty:
    def __init__(self, saved):
        self.row = progress(saved, CAT_ACTIONS)

    @property
    def score(self):
        return self.row["score"]

    def can_treat(self, now):
        return available(self.row, "treat", now)

    def add(self, kind, now):
        return credit(self.row, kind, 1, now)


class Friends:
    def __init__(self, saved, display=None, toy=None):
        saved = saved if isinstance(saved, dict) else {}
        self.rows = {}
        self.display = self.toy = None
        for w in NAMES:
            data = saved.get(w)
            data = data if isinstance(data, dict) else {}
            row = self.rows[w] = progress(data, POINTS)
            last, opened = data.get("last"), data.get("opened")
            row["last"] = last if type(last) is int and 0 < last < 10**10 else 0
            row["opened"] = [n for n in LEVELS if n <= row["score"] and isinstance(opened, list) and n in opened]
            for n in row["opened"]:
                if display == [w, n]:
                    self.display = w, n
                if n == 15 and toy == w:
                    self.toy = w

    def score(self, who):
        return self.rows[who]["score"]

    def stage(self, who):
        return next(name for level, name in STAGES if self.score(who) >= level)

    def add(self, who, kind, now):
        if self.score(who) == 100 and kind != "gift":
            return False
        return credit(self.rows[who], kind, POINTS[kind], now)

    def can_give(self, who, now):
        return available(self.rows[who], "gift", now)

    def pending(self):
        return sum(n <= row["score"] and n not in row["opened"] for row in self.rows.values() for n in LEVELS)

    def collect(self, who, level):
        if level not in LEVELS or level > self.score(who):
            return False
        opened = self.rows[who]["opened"]
        if level not in opened:
            opened.append(level)
        self.display = who, level
        if level == 15:
            self.toy = who
        return True
