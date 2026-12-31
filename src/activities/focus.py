"""陪读：定一段时间，小人各自回书房看书，到点一起喝杯咖啡。记在 focus.json。"""
import time
from datetime import timedelta

from src.art import owner_art
from src.residents import reply
from src.core.nook import Part
from src.ui.wharf import london, moment

LENGTHS, REST = (15, 25, 45), 5
KEEP = 1500  # 每天三四段也够一年
TINT = "#ffd37a"


def valid(r):
    try:
        ok = reply.stamp(r["start"]) and reply.stamp(r["secs"]) and r["secs"] <= 7200 and isinstance(r["subject"], str)
        return dict(start=r["start"], secs=int(r["secs"]), plan=int(r["plan"]), subject=r["subject"][:40], done=r["done"] is True) if ok else None
    except (KeyError, TypeError, ValueError, OverflowError):
        return None


def midnight(day):
    return moment(day.isoformat())


class Focus(Part):
    key, label = "focus", "陪读"
    spots = (("focus", 227, 72, 11, 14, "陪读"),)

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "focus.json")
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        rows = data.get("log")
        self.log = [r for r in map(valid, rows if isinstance(rows, list) else ()) if r][-KEEP:]
        self.length = data["length"] if data.get("length") in LENGTHS else LENGTHS[1]
        self.now = self.last = None  # 正在看的这段 {start, end, plan, subject}；刚看完的那段
        self.flash, self.version = None, 0
        one = data.get("now")
        if isinstance(one, dict) and reply.stamp(one.get("start")) and one.get("plan") in LENGTHS and isinstance(one.get("subject"), str):
            self.now = dict(start=one["start"], end=one["start"] + one["plan"] * 60, plan=one["plan"], subject=one["subject"][:40])
            if self.now["end"] <= time.time():  # 关着的时候到点了，老实记成看完，不补响
                self.finish(quiet=True)
        self.a.house.quiet = bool(self.now)

    # ----- 开始和结束 -----

    def left(self, now):
        return max(0, self.now["end"] - now) if self.now else 0

    def start(self, minutes, subject="", now=None):
        a, now = self.a, now or time.time()
        if self.now or minutes not in LENGTHS:
            return
        self.length, self.last, self.flash = minutes, None, None
        self.now = dict(start=now, end=now + minutes * 60, plan=minutes, subject=reply.tidy(subject, 40) or "看书")
        a.house.quiet = True
        scene = a.house.scene
        if scene and len(scene.lines) - scene.index > 2:  # 快说完的让他们说完，不然先散
            a.end_chat()
            a.tell("大家先散了，各自回去看书")
        a.house.coffee_queue = None
        self.save()
        self.redraw()

    def stop(self, now=None):
        """提前结束，看了多久记多久。不到一分钟的不记。"""
        now = now or time.time()
        if not self.now:
            return
        one, secs = self.now, min(now, self.now["end"]) - self.now["start"]
        self.now, self.a.house.quiet = None, False
        if secs >= 60:
            self.record(one, secs, False)
        self.save()
        self.redraw()

    def record(self, one, secs, done):
        self.last = dict(start=one["start"], secs=int(secs), plan=one["plan"], subject=one["subject"], done=done)
        self.log = [*self.log, self.last][-KEEP:]
        self.version += 1

    def finish(self, quiet=False):
        """到点。quiet 是早就过了点才发现，只记下来。"""
        one, self.now = self.now, None
        self.a.house.quiet = False
        self.record(one, one["plan"] * 60, True)
        self.save()
        if quiet:
            self.last, self.flash = None, (f"上次那段陪读到点了，记下 {one['plan']} 分钟", time.time() + 60)
        else:
            self.celebrate(one)
        self.redraw()

    def celebrate(self, one):
        a, h, now = self.a, self.a.house, time.time()
        self.flash = f"{one['plan']} 分钟到了，歇 {REST} 分钟吧", now + 60
        a.notify()
        cast = [w for w in h.people if h.people[w].state == "idle"][:3]
        hidden = a.root.state() == "iconic"
        if len(cast) < 2 or h.scene or a.chat_blocked():
            return
        if not a.social.begin(h, now, "coffee", tuple(cast), a.settings["cameos"], background=hidden, intent="陪读结束"):
            a.chat_idx = 0
            if not hidden:
                a.sync_chat(now, None)

    def save(self):
        return self.store.save({"v": 1, "now": self.now, "length": self.length, "log": self.log})

    # ----- 统计 -----

    def minutes(self, start, end):
        """这段时间里一共陪读了多少分钟。跨过边界的只算落在里面的部分。"""
        secs = sum(max(0, min(end, r["start"] + r["secs"]) - max(start, r["start"])) for r in self.log)
        return int(secs // 60)

    def week(self, now):
        """最近 7 天，每天 (日期, 分钟)。"""
        today = london(now).date()
        days = [today - timedelta(days=i) for i in range(6, -1, -1)]
        return [(d, self.minutes(midnight(d), midnight(d + timedelta(days=1)))) for d in days]

    def totals(self, now):
        """(今天, 本周)，一周从周一算。"""
        today = london(now).date()
        return tuple(self.minutes(midnight(d), now + 1) for d in (today, today - timedelta(days=today.weekday())))

    def subjects(self):
        """日程里最近的课和学习任务，最多四个，不重名。"""
        g, out = self.a.agenda, []
        rows = [r for r in g.events if r["kind"] == "课程"] + g.tasks
        for r in sorted(rows, key=lambda r: r["at"]):
            name = reply.tidy(r["title"], 40)
            if name and name not in out:
                out.append(name)
        return out[:4]

    # ----- 每秒 -----

    def tick(self, now):
        if self.store.due(now):
            self.save()
        one = self.now
        if one:
            if one["end"] - now > one["plan"] * 60 + 5:  # 系统时间被往回拨过，按还没开始算，别一直等
                one["start"], one["end"] = now, now + one["plan"] * 60
                self.save()
            if now >= one["end"]:
                return self.finish(quiet=now - one["end"] > 90)  # 电脑睡过去了，醒来不补响
        self.a.house.quiet = bool(self.now)
        if self.win and (self.now or self.flash) and self.a.root.state() != "iconic":
            self.redraw()

    def items(self, now):
        if not self.now:
            return (("focus", "rest", lambda: owner_art.glass(0, rest=True), 228, 73, "lounge"),)
        level = min(4, int(self.left(now) / (self.now["plan"] * 60) * 4) + 1)
        grain = 0 if self.a.house.still else int(now) % 2
        return (("focus", (level, grain), lambda: owner_art.glass(level, grain), 228, 73, "lounge"),)

    def news(self, now):
        if self.now:
            left = -(-int(self.left(now)) // 60)
            what = "" if self.a.settings.get("private") else self.now["subject"] + " · "
            return "陪读", TINT, self.open, what + ("最后一分钟" if left <= 1 else f"还剩 {left} 分钟"), left <= 1
        if self.flash and now < self.flash[1]:
            return "陪读", TINT, self.open, self.flash[0], bool(self.last)
        self.flash = None

    def open(self, spot=""):
        from src.activities.focus_ui import Timer
        self.show(lambda: Timer(self))

    def close(self):
        if self.store.failed:
            self.save()
