"""主人日常走动、见面和照料摆件。只有坐进客厅才占用座位。"""
import random
import time

from src.art import owner_art
from src.art.art import DOOR_Y, ROOMS, W, H
from src.residents.banter import NAMES
from src.core.nook import Part
from src.ui.wharf import london
from src.activities.seat import Owner
from src.residents.owner_life import Day, DATES
from src.residents.owner_friends import CAT_ACTIONS, PRESENTS

STOPS = (("deck", 276, 149), ("lounge", 266, 102), ("study", 45, 103),
         ("lounge", 177, 102), ("office", 351, 103), ("deck", 207, 148))
REPLIES = {
    "claude": ("嗨，今天想聊点什么？", "好，击个掌！"),
    "gpt": ("嗨，我在。", "啪！配合得好。"),
    "muse": ("主人来啦！", "接住啦！再来一下？"),
    "gemini": ("嗨，要去看河吗？", "耶！这一下真响。"),
}
HELLO = {
    "claude": ("嗨，过来和你打个招呼。", "要不要找个时间一起读会儿书？"),
    "gpt": ("嗨，来看看你。", "有空再一起拼几块？"),
    "muse": ("主人好！我来转转。", "想歇会儿的话，叫我一起喝咖啡呀！"),
    "gemini": ("嗨，来挥个手。", "哪天一起去露台看河吧。"),
}
CARE = {"wand": "猫咪伸出爪子，扑住了玩具！", "treat": "猫咪吃完了今天的小零食", "pet": "猫咪蹭了蹭你的手", "feed": "撒了一小撮鱼食", "water": "给盆栽浇好了水", "watch": "在露台吹吹风，看看泰晤士河"}


def floor(x, y):
    """只走到室内地板、走廊和露台，避开墙和客厅矮桌。"""
    x, y = round(x), round(y)
    if not (0 <= x < W and 0 <= y < H):
        return
    if DOOR_Y <= y < 131:
        return None, min(W - 12, max(12, x)), y
    for name, r in ROOMS.items():
        if bool(r.get("lower")) == (y >= 131) and r["x"] <= x <= r["x"] + r["w"]:
            x = max(r["x"] + 10, min(x, r["x"] + r["w"] - 10))
            if y >= 131:
                return name, x, min(161, max(137, y))
            low = 101 if name == "lounge" and 180 <= x <= 247 else 80
            return name, x, min(106, max(low, y))


class Resident(Part):
    key, label = "resident", "小屋主人"
    greetings = (("wave", "打招呼"), ("five", "击掌"), ("solo", "单聊"))

    def __init__(self, app):
        super().__init__(app)
        self.day = Day(self)
        self.request = self.shown = self.trail = None
        self.follow_until = 0
        self.visits = app.settings.get("owner_visits", True) is True
        self.next_visit = time.time() + 90
        self.greeted = False
        self.auto = app.settings.get("owner_walk", True) is True
        self.at_home = app.settings.get("owner_home", True) is True
        if self.at_home:
            self.arrive()

    def arrive(self):
        h = self.a.house
        g = h.resident = Owner(owner_art.look(self.a.settings.get("owner_look")), h)
        g.go(*STOPS[0], True)
        self.next = time.time() + 35

    def toggle_home(self):
        h = self.a.house
        if h.guest:
            return self.a.tell("先从客厅起身吧")
        self.at_home = self.a.settings["owner_home"] = not self.at_home
        if self.at_home:
            self.arrive()
        else:
            self.cancel()
            h.resident = None
        self.a.save_settings()
        self.redraw()

    def toggle_visits(self):
        self.visits = self.a.settings["owner_visits"] = not self.visits
        self.end_visit()
        self.a.save_settings()
        self.redraw()

    def end_visit(self):
        h = self.a.house
        if h.visit_owner:
            h.visit_owner = None
            self.next_visit = max(self.next_visit, time.time() + 90)
        self.greeted = False

    def visit(self, now):
        """熟悉以后才来。只占用短暂空闲，工作、聚会和主人操作随时可以打断。"""
        a, h = self.a, self.a.house
        g, seat = h.resident, a.nook.get("seat")
        if self.day.offer or h.outing:
            return
        if not h.visit_owner and (not self.visits or now < self.next_visit):
            return
        if (not seat or not g or g.inside or self.request or g.path or h.reserved or h.scene or h.errand
                or a.parked or a.covered or a.root.state() == "iconic" or a.settings.get("private") or not a.views or a.views[0].follow
                or a.chat_blocked() or a.asking or a.moments.shown or h.coffee_queue or h.cue == "class"):
            self.end_visit()
            return
        friends = seat.friends
        if h.visit_owner:
            who, spot = h.visit_owner
            p = h.people[who]
            if (p.state != "idle" or p.order or p.held not in ("", "wave") or now >= self.visit_end):
                self.end_visit()
            elif not self.greeted and p.held == "wave" and not p.path and (p.room, p.x, p.y) == spot:
                self.greeted = True
                self.visit_end = now + 5
                self.next_visit = now + 1200
                self.next = max(self.next, now + 15)
                g.gesture, g.face, g.until = "wave", "left" if p.x < g.x else "right", now + 4
                friends.rows[who]["last"] = int(now)
                seat.save()
                a.views[0].say(who, HELLO[who][int(friends.score(who) >= 15)], now + 5)
            return

        self.next_visit = now + 30
        if h.still or g.until > now or g.room not in ROOMS or g.y < 80 or a.views[0].words:
            return
        r = ROOMS[g.room]
        seats = [x for x in (g.x - 20, g.x + 20)
                 if r["x"] + 8 <= x <= r["x"] + r["w"] - 8
                 and not (g.room == "lounge" and 180 <= x <= 247 and g.y < 100)
                 and all(abs(p.x - x) >= 16 or abs(p.y - g.y) >= 18 for p in (*h.people.values(), h.cat))]
        if not seats:
            return
        last = lambda w: friends.rows[w]["last"]
        if any(0 <= now - last(w) < 1200 for w in NAMES):
            return
        ready = [w for w, p in h.people.items() if friends.score(w) >= 3 and self.available(w)
                 and not (p.path or p.order or p.routine in ("brew", "sip") or now < p.cheer)
                 and not (0 <= now - last(w) < 3600)]
        if ready:
            who = min(ready, key=lambda w: (last(w), -friends.score(w)))
            h.visit_owner = who, (g.room, seats[0], g.y)
            self.visit_end = now + 20

    def collect(self, who, level):
        seat = self.a.nook["seat"]
        if not seat.friends.collect(who, level):
            return False
        seat.save()
        self.redraw()
        return True

    def cat_busy(self):
        h = self.a.house
        return (h.quiet or h.scene and h.scene.kind == "photo"
                or self.a.moments.shown and self.a.moments.key in ("wool", "parcel"))

    def stop_follow(self):
        cat = self.a.house.cat
        if cat.path is self.trail and cat.path:
            cat.path = []
        self.trail = None
        self.follow_until = 0

    def follow(self):
        h = self.a.house
        if self.follow_until:
            self.stop_follow()
        elif (h.resident and not h.resident.inside and not self.cat_busy()
              and not h.cat.path and self.a.nook["seat"].kitty.score >= 3 and not any(p.routine == "pet" for p in h.people.values())):
            self.cancel()
            self.follow_until = time.time() + 60
            self.trail = h.cat.path  # 只取消自己安排的路线，别打断合照和其他人的邀请
        else:
            return self.a.tell("亲近度满 3 分，等猫咪有空再叫它一起散步吧")
        self.redraw()

    def trail_owner(self, now):
        h = self.a.house
        g, cat = h.resident, h.cat
        if (not g or g.inside or now >= self.follow_until or self.cat_busy() or self.a.parked
                or cat.path is not self.trail or any(p.routine == "pet" for p in h.people.values())):
            self.stop_follow()
            return
        cat.next, cat.awake = max(cat.next, now + 8), now + 8
        if g.path or cat.path or g.room not in ROOMS or self.request:
            return
        if cat.room == g.room and 12 <= abs(cat.x - g.x) <= 22 and abs(cat.y - g.y) <= 8:
            return
        room = ROOMS[g.room]
        side = 19 if g.x < room["x"] + room["w"] / 2 else -19
        cat.go(g.room, g.x + side, g.y, h.still)
        self.trail = cat.path

    def toggle_walk(self):
        self.auto = self.a.settings["owner_walk"] = not self.auto
        self.next = time.time() + 35
        self.a.save_settings()
        self.redraw()

    def cancel(self, walking=False):
        self.day.stop()
        if not walking:
            self.stop_follow()
        self.end_visit()
        self.request = None
        g = self.a.house.resident
        if g:
            g.path, g.until = [], 0
        self.next = time.time() + 55

    def walk(self, x, y):
        h = self.a.house
        if h.resident and not h.resident.inside and (spot := floor(x, y)):
            self.cancel(walking=True)
            h.resident.go(*spot, h.still)

    def available(self, who, solo=False):
        h, seat = self.a.house, self.a.nook["seat"]
        p = h.people[who]
        if h.quiet or h.errand == who or (h.scene and who in h.scene.cast):
            return False
        return seat.free(who) if solo else p.state == "idle" and not p.asleep() and p.held in ("", "wave")

    def act(self, kind, who=None):
        a, h, seat = self.a, self.a.house, self.a.nook["seat"]
        if h.resident and h.resident.inside and kind != "focus":
            self.win.page("home")
        if kind == "focus":
            return a.nook_open(a.nook["focus"])
        if kind in ("seat", "dress", "coffee", "puzzle", "solo"):
            if kind == "solo":
                if seat.seated or seat.pending:
                    return a.tell("先结束客厅里的谈话，等回复到齐再单聊")
                if not self.available(who, True):
                    return a.tell(NAMES[who] + " 现在不方便，等空了再聊吧")
                seat.solo = who
            if seat.solo and kind in ("coffee", "puzzle"):
                return a.tell("先结束单聊，再邀请大家一起玩")
            a.nook_open(seat)
            if kind == "dress":
                seat.win.change(True)
            elif kind in ("coffee", "puzzle"):
                seat.win.play(kind)
            return
        if not h.resident:
            return a.tell("先从客厅起身吧" if h.guest else "从「小屋主人」点回家吧")
        if kind == "gift" and not seat.friends.can_give(who, time.time()):
            return a.tell("今天已经送过了，明天再来吧")
        if kind in CAT_ACTIONS and self.cat_busy():
            return a.tell("现在不方便，等一会儿再陪猫咪玩吧")
        if kind == "treat" and not seat.kitty.can_treat(time.time()):
            return a.tell("今天已经喂过零食了")
        if who and not self.available(who):
            return a.tell(NAMES[who] + " 现在不方便，稍后再来吧")
        if kind in ("water", "feed") and not h.care(kind):
            return a.tell("先在「布置小屋」的客厅放上" + ("鱼缸" if kind == "feed" else "盆栽"))
        self.cancel()
        now = time.time()
        self.request = kind, who, now + 35
        self.advance(now)

    def advance(self, now):
        """同伴和猫也会走动。到身边再回应，途中开始工作或赴约就让路。"""
        h, g = self.a.house, self.a.house.resident
        kind, who, deadline = self.request
        if (now > deadline or (who and not self.available(who))
                or (kind in CAT_ACTIONS and self.cat_busy())):
            self.cancel()
            return self.a.tell("对方有事，稍后再来吧")
        if g.path:
            return
        if who or kind in CAT_ACTIONS:
            other = h.people[who] if who else h.cat
            if other.path:
                return
            r = ROOMS.get(other.room)
            left = other.x >= (r["x"] + r["w"] / 2 if r else W / 2)
            target = other.room, other.x + (-19 if left else 19), other.y
            face = "right" if left else "left"
        elif kind == "watch":
            target, face = ("deck", 207, 149), "up"
        else:
            spot = h.care(kind)
            if not spot:
                self.cancel()
                return self.a.tell("摆件换了位置，请重新选择")
            target, face = spot[:3], "left"
        if (g.room, g.x, g.y) != target:
            g.go(*target, h.still)
            if g.path:
                return
        self.request = None
        self.next = now + 55
        g.gesture, g.face, g.until = kind, face, now + (12 if kind == "watch" else 4)
        if who:
            seat = self.a.nook["seat"]
            if seat.friends.add(who, kind, now):
                seat.save()
            other.cheer = now + 3
            a = self.a
            if (not a.settings.get("private") and not a.parked and a.views and not a.views[0].follow
                    and not (h.scene and h.scene.speaking)):
                line = PRESENTS[who][2] if kind == "gift" else REPLIES[who][kind == "five"]
                a.views[0].say(who, line, now + 4)
        else:
            if kind in CAT_ACTIONS:
                seat = self.a.nook["seat"]
                if seat.kitty.add(kind, now):
                    seat.save()
                h.heart, h.cat.awake = now + 3, now + 20
                h.cat.next = max(h.cat.next, now + 12)
                h.cat.play = kind, now + 4, "left" if face == "right" else "right", seat.friends.toy
            self.a.tell(CARE[kind])

    def tick(self, now):
        h = self.a.house
        if self.follow_until:
            self.trail_owner(now)
        self.day.tick(now)
        self.visit(now)
        if h.resident and not h.resident.inside and not h.visit_owner and not h.outing:
            if self.request:
                self.advance(now)
            elif not self.day.offer and self.auto and not h.still and not h.quiet and not self.a.parked and now >= self.next and not h.resident.path:
                g = h.resident
                stops = [s for s in STOPS if s[0] != g.room and all(abs(m.x - s[1]) >= 18 or abs(m.y - s[2]) >= 22
                         for m in (*h.people.values(), h.cat))]
                if stops:
                    g.go(*random.choice(stops))
                self.next = now + random.randint(40, 85)
        if self.win and not self.a.parked:
            seat = self.a.nook["seat"]
            if self.win.tab == "room":
                shown = (self.win.tab, int(now // 60), h.sky, h.quiet, h.weather, self.day.action,
                         int(now) if self.day.action else None, seat.store.failed)
            elif self.win.tab == "invites":
                shown = (self.win.tab, self.day.offer, h.outing, self.day.joined, self.day.enabled, self.day.note,
                         int(now) if self.day.offer or h.outing else None)
            else:
                shown = (self.win.tab, self.day.offer, h.outing, self.status(), tuple(self.availability(w) for w in NAMES), h.layout,
                         h.quiet, bool(h.scene), bool(seat.pending), owner_art.look(self.a.settings.get("owner_look")),
                         tuple(seat.friends.score(w) for w in NAMES), seat.store.failed, seat.friends.pending(),
                         seat.kitty.score, bool(self.follow_until), bool(self.cat_busy()), bool(h.cat.path),
                         any(p.routine == 'pet' for p in h.people.values()), london(now).date(),
                         tuple(seat.friends.can_give(w, now) for w in NAMES), seat.kitty.can_treat(now))
            if shown != self.shown:
                self.shown = shown
                self.redraw()

    def status(self):
        h = self.a.house
        if h.outing:
            return DATES[h.outing[0]].title if self.day.joined else "正在赴约"
        if h.guest:
            return "客厅 · 已入座" if not h.guest.path else "客厅 · 走动中"
        if not h.resident:
            return "外出中"
        g = h.resident
        if self.request:
            kind, who, _ = self.request
            return "去找 " + NAMES[who] if who else "正在走过去"
        if g.path:
            return "正在走动"
        if g.until > time.time():
            return {"gift": "送礼物", "wand": "逗猫", "treat": "喂零食", "wave": "打招呼", "five": "击掌！", "pet": "摸猫", "water": "浇花", "feed": "喂鱼", "watch": "看河景"}[g.gesture]
        if h.quiet:
            return "安静陪读"
        return {"deck": "临水露台", "lounge": "客厅", "study": "书房", "studio": "工作室",
                "office": "秘书室", "annex": "Gemini 书房", "bed": "西卧室", "east": "东卧室"}.get(g.room, "走廊")

    def availability(self, w):
        return self.available(w), self.available(w, True), self.a.house.people[w].state

    def news(self, now):
        return self.day.news()

    def save_desk(self):
        return not self.win or not self.win.alive() or self.win.save_memo()

    def close(self):
        self.save_desk()

    def open(self, spot=""):
        from src.residents.resident_ui import Panel
        self.show(lambda: Panel(self))
