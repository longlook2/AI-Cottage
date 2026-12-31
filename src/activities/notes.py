"""便条板：主人给小人留便条，小人空了走过去看，再回一两句。"""
import random
import time

from src.core import hearth
from src.life import morning
from src.art import owner_art
from src.residents import reply
from src.residents.banter import COLORS, NAMES
from src.residents.house import STATIONS
from src.core.nook import Part
from src.ui.wharf import london

KEEP, LIMIT = 60, 80
RETRY, GIVE_UP = 240, 3600  # 模型用不了时隔几分钟再试，一小时后用写好的回答
CLOSED = ("本地聊天已关闭", "未找到模型")
CORK = "#ffd28d"


def valid(n):
    """从存档读一张。旧的、缺的字段补上，不像便条的不要。"""
    try:
        if not (reply.stamp(n["at"]) and n["to"] in ("all", *NAMES) and n["by"] in ("owner", *NAMES) and isinstance(n["text"], str) and n["text"].strip()):
            return None
        said = [[w, s[:120], at] for w, s, at in n.get("replies", []) if w in NAMES and isinstance(s, str) and s and reply.stamp(at)]
        seen = {w: at for w, at in n["seen"].items() if w in NAMES and reply.stamp(at)} if isinstance(n.get("seen"), dict) else {}
        return dict(at=n["at"], to=n["to"], by=n["by"], text=n["text"][:LIMIT], kind=str(n.get("kind", "")), replies=said[:4], seen=seen,
                    want=n["want"] if n.get("want") in (0, 1, 2) else len(said), tries=0, next=0, unread=n.get("unread") is True)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


class Notes(Part):
    key, label = "notes", "便条板 · 给小人留言"
    spots = (("notes", 337, 12, 23, 16, "便条板"),)

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "notes.json")
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        rows = data.get("notes")
        self.notes = [n for n in map(valid, rows if isinstance(rows, list) else ()) if n][-KEEP:]
        pins = data.get("pins")
        self.pins = [p for p in pins if isinstance(p, list) and len(p) == 3 and all(isinstance(x, str) for x in p)][-200:] if isinstance(pins, list) else []
        old = data.get("morning")  # 早报贴过哪几天、上一张用了哪几句
        old = old if isinstance(old, dict) else {}
        rows = lambda k: [x for x in old[k] if isinstance(x, str)] if isinstance(old.get(k), list) else []
        self.papers, self.used = rows("days")[-14:], rows("used")
        self.away, self.ready = False, 0
        self.voice, self.rng = reply.Voice(app), random.Random()
        self.errand = None  # {note, who, stage, at, start}
        self.token, self.flash, self.looked, self.shown, self.last = 0, None, 0, [], 0

    # ----- 贴、撕、存 -----

    def post(self, text, to="all", now=None):
        """主人贴一张。空的不贴。"""
        now, text = now or time.time(), reply.tidy(text, LIMIT)
        if not text:
            return None
        n = dict(at=self.fresh(now), to=to, by="owner", text=text, kind="", replies=[], seen={}, want=2 if to == "all" and reply.mood(text) not in reply.ONE else 1, tries=0, next=0, unread=False)
        if reply.hurt(text):  # 这种话不等谁空下来，也不在房间里冒出来
            who = [to] if to != "all" else sorted(NAMES, key=lambda w: self.a.house.people[w].state != "idle")[:2]
            for i, w in enumerate(who):
                n["replies"].append([w, reply.written(w, text, first=not i), now])
        self.add(n)
        return n

    def pin(self, who, text, kind=""):
        """小人自己留一条。整间小屋一天最多一条，说过的事不再说。text 只能写小屋里真发生的事。成功返回 True。"""
        now, text = time.time(), reply.tidy(text, LIMIT)
        day = london(now).date().isoformat()
        if who not in NAMES or not text or any(d == day or k == kind and s == text for d, k, s in self.pins):
            return False
        self.pins = [*self.pins, [day, str(kind), text]][-200:]
        self.add(dict(at=self.fresh(now), to="all", by=who, text=text, kind=str(kind), replies=[], seen={}, want=0, tries=0, next=0, unread=True))
        self.flash = who, f"{NAMES[who]} 留了张便条", text, now + 90
        return True

    def fresh(self, now):
        """时间就是编号，同一刻的往后错一点。"""
        return max(round(now, 3), round(self.notes[-1]["at"] + .001, 3) if self.notes else 0)

    def add(self, n):
        self.notes = [*self.notes, n][-KEEP:]
        self.save()
        self.redraw()

    def tear(self, n):
        if self.errand and self.errand["note"] is n:
            self.release()
        self.notes = [m for m in self.notes if m is not n]
        self.save()
        self.redraw()

    def save(self):
        return self.store.save({"v": 1, "notes": self.notes, "pins": self.pins, "morning": {"days": self.papers, "used": self.used}})

    # ----- 小人来看 -----

    def free(self, who):
        """空着、也没在聚会。开了客串，离线的也能来。"""
        p, scene = self.a.house.people[who], self.a.house.scene
        return (p.state == "idle" or p.state == "offline" and self.a.settings.get("cameos")) and not (scene and who in scene.cast)

    def choose(self, n):
        """这张便条现在能请谁去看。"""
        done = [w for w, _, _ in n["replies"]]
        if n["to"] != "all":
            return n["to"] if self.free(n["to"]) else None
        ready = [w for w in n["seen"] if w not in done and self.free(w)] or [w for w in NAMES if w not in done and self.free(w)]
        if not ready:
            return None
        last = {w: at for m in self.notes for w, _, at in m["replies"]}
        self.rng.shuffle(ready)
        people = self.a.house.people
        return min(ready, key=lambda w: (people[w].state != "idle", w in self.a.house.company, last.get(w, 0)))

    @staticmethod
    def waiting(n):
        return len(n["replies"]) < n["want"]

    def tick(self, now):
        self.voice.tick(now)
        if now < self.last - 1:  # 时钟被往回调了，记着的时刻跟着挪回来，不然要等它追上
            for e in ([self.errand] if self.errand else []):
                e.update(at=min(e["at"], now), start=min(e["start"], now))
            for n in self.notes:
                n["next"] = min(n["next"], now)
            self.looked = min(self.looked, now)
        self.last = now
        if self.store.due(now):
            self.save()
        if not self.a.data:
            return
        away = self.a.root.state() == "iconic"
        if self.away and not away:  # 主人回来了，等着回话的马上再问，不等那四分钟
            for n in self.notes:
                n["next"] = 0
        self.away = away
        if self.errand:
            self.walk(now)
        else:
            self.pick(now)
        if now >= self.looked:
            self.looked = now + 60
            self.evening(now)
            self.ready += 1
            if self.ready == 1:  # 头一次先等几秒，让周报和抽问卡读完
                self.looked = now + 3
            else:
                self.a.nook_try("早报", lambda: self.morning(now))
        if self.win:  # 谁忙起来、谁空了，窗口里的说法跟着变
            seen = [self.status(n, now) for n in self.notes if self.waiting(n)]
            if seen != self.shown:
                self.shown = seen
                self.redraw()

    def pick(self, now):
        for n in self.notes:
            if not self.waiting(n) or now < n["next"]:
                continue
            who = self.choose(n)
            if not who:
                if n["replies"] and now - n["replies"][-1][2] > 900:  # 第二位一直不来，有一位回过就算了
                    n["want"] = len(n["replies"])
                    self.save()
                continue
            if n["seen"].get(who):  # 看过了，只差回话，不用再走一趟
                self.errand = dict(note=n, who=who, stage="ask", at=now, start=now)
                if now - n["seen"][who] >= GIVE_UP:
                    self.answer(reply.canned(who, n["text"], self.recent()), now)
                else:
                    self.think(now)
                return
            scene = self.a.house.scene
            if scene and scene.kind == "visit" and scene.visiting == "office":  # 有人在秘书室串门，板前站不下
                if now - n["at"] < 45:
                    continue
            else:
                self.a.house.errand = who
                for p in self.a.house.people.values():
                    if p.who != who and p.state == "idle" and (p.order or p.routine) in ("memo", "plan"):
                        self.a.house.shift(p)
            self.errand = dict(note=n, who=who, stage="walk", at=now, start=now)
            self.redraw()
            return

    def walk(self, now):
        e, h = self.errand, self.a.house
        p = h.people[e["who"]]
        if e["stage"] == "ask":
            if now - e["at"] > 90:  # 模型那头一直没有回音
                self.heard(self.token, None, "生成超时")
            return
        if not self.free(e["who"]):  # 半路忙起来了，便条先留着
            self.release()
            self.redraw()
            return
        self.a.social.delay = max(self.a.social.delay, 5)  # 这一会儿别把人拉去聚会
        if e["stage"] == "walk":
            there = p.held == "board" and not p.path and (p.room, p.x, p.y) == STATIONS["board"][:3]
            if there or h.errand is None or now - e["start"] > 30:
                e.update(stage="look", at=now)
                self.redraw()
        elif now - e["at"] >= 2:
            self.think(now)

    def think(self, now):
        e = self.errand
        n, who = e["note"], e["who"]
        e.update(stage="ask", at=now)
        self.token += 1
        token, brought = self.token, [(w, s) for w, s, _ in n["replies"]]
        first = n["seen"].setdefault(who, now) == now
        ready = reply.written(who, n["text"], used=self.recent(), look=lambda w: reply.doing(self.a, w, now), code=reply.language(self.a))
        if ready:
            return self.answer(ready, now)
        ask, read = reply.request(self.a, who, n["text"], now, bring=brought, said=[s for _, s in brought], recent=self.recent()[-8:])
        self.a.ask((who,), ask, read, reply.MAX, lambda lines, why: self.heard(token, lines, why))
        if first and self.errand:
            self.save()
            self.redraw()

    def heard(self, token, lines, why):
        """模型回来了。用不了就先说看到了，过一会儿再试。"""
        if token != self.token or not self.errand:
            return
        now, n, who = time.time(), self.errand["note"], self.errand["who"]
        if lines:
            return self.answer(lines[0][1], now)
        n["tries"] += 1
        if why in CLOSED or n["tries"] >= 3 and why in hearth.FAULTS or now - n["seen"][who] >= GIVE_UP:
            return self.answer(reply.canned(who, n["text"], self.recent()), now)
        if n["tries"] == 1:
            self.flash = who, f"{NAMES[who]} 看到便条了，等电脑空一点再回", "", now + 30
        n["next"] = min(now + (20 if why in hearth.FAULTS else RETRY), n["seen"][who] + GIVE_UP)
        n["why"] = reply.reason(why)
        self.release()
        self.save()
        self.redraw()

    def recent(self):
        return [s for n in self.notes[-12:] for _, s, _ in n["replies"]]

    def answer(self, text, now):
        n, who = self.errand["note"], self.errand["who"]
        n["replies"].append([who, text, now])
        n.update(tries=0, next=0, unread=True)
        n["seen"].pop(who, None)
        self.release()
        self.save()
        self.flash = who, f"{NAMES[who]} 回了便条", text, now + 90
        self.voice.add(who, text, now)
        self.redraw()

    def release(self):
        self.token += 1
        self.errand = self.a.house.errand = None

    def evening(self, now):
        """晚上还没人留条，就挑今天真聚过的一场，由在场的人写下来。"""
        t = london(now)
        day = t.date().isoformat()
        if t.hour < 21 or any(d == day for d, _, _ in self.pins):
            return
        for e in self.a.social.history:
            if e.get("cut") or london(e["at"]).date() != t.date():
                continue
            who = e["cast"][-1]
            own = next((s for w, s in e["said"] if w == who and 4 <= len(s) <= 24), "")
            text = "今天" + hearth.happened(e, who) + "。" + (f"我说「{own}」" if own else "")
            if len(text) <= LIMIT:
                return self.pin(who, text, "today")

    def morning(self, now):
        """每天早上由 Muse 贴一张早报，换掉旧的。撕了当天不再贴。"""
        t = london(now)
        day = t.date().isoformat()
        stale = [n for n in self.notes if n["kind"] == "morning" and london(n["at"]).date().isoformat() < day]
        if stale and t.hour >= morning.HOURS[0]:  # 写着「今天」的旧报，留到第二天就不对了
            self.notes = [n for n in self.notes if n not in stale]
            self.save()
            self.redraw()
        if t.hour not in morning.HOURS or day in self.papers or self.flash and now <= self.flash[3]:
            return
        text, said = morning.compose(self.a, now, self.used, LIMIT, self.rng)
        if not text:
            return
        self.papers, self.used = [*self.papers, day][-14:], said
        self.notes = [n for n in self.notes if n["kind"] != "morning"]
        self.add(dict(at=self.fresh(now), to="all", by="muse", text=text, kind="morning", replies=[], seen={}, want=0, tries=0, next=0, unread=True))
        self.flash = "muse", morning.TITLE, text, now + 90

    # ----- 给主人看 -----

    def status(self, n, now):
        """这张便条到哪一步了。回完了就是空的。"""
        if not self.waiting(n):
            return ""
        e, name = self.errand, NAMES.get(n["to"], "")
        if e and e["note"] is n:
            return NAMES[e["who"]] + {"walk": " 正走过去看", "look": " 在看便条", "ask": " 在想怎么回…"}[e["stage"]]
        done = [w for w, _, _ in n["replies"]]
        for w in n["seen"]:
            if w not in done and n["next"] > now:
                return f"{NAMES[w]} 看到了，等电脑空一点再回" + (f"（{n['why']}）" if n.get("why") else "")
        if self.choose(n) or not self.a.data:
            return "等一下就有人来看" if not name else f"{name} 等一下就来看"
        if not name:
            return "" if done else "大家都在忙，便条先留着"
        p, scene = self.a.house.people[n["to"]], self.a.house.scene
        if scene and n["to"] in scene.cast:
            return f"{name} 在聚会，散了就来看"
        return f"{name} " + {"busy": "在忙，便条先给他留着", "waiting": "在等你处理请求，便条先留着"}.get(p.state, "不在，回来再看")

    def items(self, now):
        if not self.notes:
            return ()
        colors = tuple(COLORS.get(n["by"] if n["by"] != "owner" else n["to"], CORK) for n in self.notes[-5:])
        unread = any(n["unread"] for n in self.notes)
        return (("notes", (colors, unread), lambda: owner_art.board(colors, unread), 337, 12, "office"),)

    def news(self, now):
        if not self.flash or now > self.flash[3]:
            self.flash = None
            return None
        who, title, text, _ = self.flash
        if title == morning.TITLE and london(now).hour in morning.HOURS and (self.a.root.state() == "iconic" or self.a.house.scene):  # 缩着、横幅被聚会占着，等看得见再计时。过了中午就算了
            self.flash = who, title, text, now + 90
        words = title + ("：" + text if text and not self.a.settings.get("private") else "")
        return "便条", COLORS[who], self.open, words, not self.a.house.quiet

    def read(self):
        """主人看过了，红点收起来。"""
        self.flash = None
        if any(n["unread"] for n in self.notes):
            for n in self.notes:
                n["unread"] = False
            self.save()

    def open(self, spot=""):
        from src.activities.notes_ui import Board
        self.show(lambda: Board(self))

    def close(self):
        self.release()
        if self.store.failed:
            self.save()
