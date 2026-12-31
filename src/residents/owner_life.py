"""主人的日常和一对一邀请。邀请不占座，接受前不会安排任何人移动。"""
import time
from typing import NamedTuple

from src.residents.banter import COLORS, NAMES
from src.ui.wharf import london

ROUTINES = {"sleep": ("睡觉", 60, "睡醒啦"), "eat": ("吃饭", 25, "吃饱啦"), "bath": ("洗澡", 20, "洗好啦")}
COOLDOWN, EXPIRE, TOGETHER = 1800, 120, 20


class Date(NamedTuple):
    title: str
    line: str
    pose: str
    routine: str
    room: str
    x: int
    y: int


DATES = {
    "claude": Date("一起读书", "手边有一本书，要不要一起翻几页？", "study", "novel", "lounge", 202, 62),
    "gpt": Date("露台看船", "去露台看船？走两步，歇一会儿。", "watch", "watch", "deck", 180, 149),
    "muse": Date("喝杯咖啡", "想休息一会儿吗？我来准备咖啡！", "mug", "sip", "lounge", 202, 62),
    "gemini": Date("一起观星", "要不要一起去露台看看星星？", "stars", "stars", "deck", 226, 150),
}


def times(data, keys):
    if not isinstance(data, dict):
        return {}
    return {k: data[k] for k in keys if type(data.get(k)) is int and 0 < data[k] < 10**10}


class Day:
    def __init__(self, home):
        self.home = home
        self.a = home.a
        self.action = self.offer = self.joined = None
        self.until = 0
        self.note = ""
        self.enabled = self.a.settings.get("owner_invites", True) is True
        self.next_offer = time.time() + 180

    def start(self, kind):
        h = self.a.house
        if not h.resident or not h.resident.inside or h.quiet:
            return
        self.action = kind
        self.until = time.time() + ROUTINES[kind][1]

    def today(self, now):
        day = london(now).date()
        return {k for k, t in self.a.nook["seat"].daily.items() if t <= now and london(t).date() == day}

    def routine_tick(self, now):
        h = self.a.house
        kind = self.action
        if not h.resident or not h.resident.inside or h.quiet or self.until - now > ROUTINES[kind][1] + 1:
            self.action = None
        elif now >= self.until:
            seat = self.a.nook["seat"]
            seat.daily[kind] = int(now)
            seat.save()
            self.action = None
            self.home.win.message = ROUTINES[kind][2]

    def toggle(self):
        self.enabled = self.a.settings["owner_invites"] = not self.enabled
        if not self.enabled:
            self.decline()
        self.a.save_settings()
        self.home.redraw()

    def blocked(self, now):
        a, h = self.a, self.a.house
        return (not h.resident or h.resident.inside or h.reserved or h.scene or h.errand or h.visit_owner
                or h.coffee_queue or h.together or self.home.request or self.home.follow_until
                or a.parked or a.covered or a.root.state() == "iconic" or not a.views or a.views[0].follow
                or a.settings.get("private") or a.settings.get("chat_freq") == "关闭" or not a.social.autonomy
                or a.chat_blocked() or a.asking or a.moments.shown or h.cue in ("class", "soon")
                or any(plan["due"] <= now + 60 for plan in a.social.plans.waiting()))

    def available(self, who):
        p = self.a.house.people[who]
        return self.home.available(who) and not p.order and p.routine not in ("brew", "sip")

    def invite(self, now):
        h, seat = self.a.house, self.a.nook["seat"]
        self.next_offer = now + 30
        # 剧场预告连续展示四小时，邀约结束后再继续。导览和短时通知要完整显示。
        busy = self.a.nook_seen and self.a.nook_seen[0] != "剧场"
        if (self.blocked(now) or busy or now < self.a.notice_end or self.a.ai_alert
                or h.resident.path or now < h.resident.until or self.a.views[0].words):
            return
        last = {w: t for w, t in seat.invited.items() if t <= now}
        if last and now - max(last.values()) < COOLDOWN:
            return
        ready = [w for w in DATES if self.available(w) and (w != "gemini" or h.sky == "night")  # 天黑了才约观星
                 and not h.people[w].path and h.people[w].cheer <= now]
        if not ready:
            return
        who = min(ready, key=lambda w: (last.get(w, 0), -seat.friends.score(w)))
        self.offer, self.until, self.next_offer = who, now + EXPIRE, now + COOLDOWN
        self.note = ""
        seat.invited[who] = int(now)
        seat.save()
        self.a.views[0].say(who, DATES[who].line, now + 6)

    def decline(self):
        if self.offer:
            self.offer = None
            self.note = "已婉拒，这次不参加。"
            self.home.redraw()

    def valid(self, now):
        return (self.enabled and self.offer and 0 < self.until - now <= EXPIRE
                and not self.blocked(now) and self.available(self.offer))

    def accept(self):
        now, h = time.time(), self.a.house
        if not self.valid(now):
            self.offer, self.note = None, "这次邀请已结束。"
            self.home.redraw()
            return False
        who, self.offer = self.offer, None
        self.home.cancel()
        d = DATES[who]
        h.outing = who, d.routine, (d.room, d.x, d.y)
        h.resident.go(d.room, d.x + 22, d.y, h.still)
        self.joined, self.until = None, now + 40
        self.home.redraw()
        return True

    def stop(self, note="这次活动已结束。"):
        h = self.a.house
        if not self.offer and not h.outing:
            return
        if h.outing:
            if h.resident:
                h.resident.path, h.resident.until = [], 0
                if h.resident.y == 62:
                    h.resident.go("lounge", 178, 103, h.still)
            h.outing, self.joined = None, None
            self.home.next = time.time() + 45
        self.offer, self.note = None, note

    def outing_tick(self, now):
        h = self.a.house
        who, kind, place = h.outing
        g, p = h.resident, h.people[who]
        if self.blocked(now) or p.state != "idle" or p.order or self.until - now > 41:
            return self.stop("有别的事要忙，先散啦。")
        if not self.joined:
            if now >= self.until:
                return self.stop("这次没碰上，下次再约。")
            if p.held != kind or p.path or g.path or (p.room, p.x, p.y) != place:
                return
            self.joined, self.until = now, now + TOGETHER
            g.gesture = DATES[who].pose
            g.face = {"watch": "up", "stars": "right"}.get(g.gesture, "down")
            g.until = self.until
        elif now >= self.until:
            seat = self.a.nook["seat"]
            if seat.friends.add(who, "play", now):
                seat.save()
            self.stop("和 " + NAMES[who] + " 的活动完成了。")

    def tick(self, now):
        if self.action:
            self.routine_tick(now)
        if self.a.house.outing:
            self.outing_tick(now)
        elif self.offer:
            if not self.valid(now):
                self.stop("这次邀请已结束。")
        elif self.enabled and now >= self.next_offer:
            self.invite(now)

    def show(self):
        self.home.open()
        self.home.win.page("invites")

    def news(self):
        if self.offer:
            w = self.offer
            return "邀约", COLORS[w], self.show, NAMES[w] + " 邀请你" + DATES[w].title + "，点此回应", False
