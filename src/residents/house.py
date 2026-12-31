"""小屋里谁在哪、怎么走动，以及怎样把它画到窗口上。"""
import math
import re
import tkinter as tk
from src.core import cottage
from src.ui import wharf
from src.ui.wharf import london

from src.art import art
from src.life import decor
from src.life import ambient
from src.art import lens
from src.art import moment_art
from src.residents import motion
from src.art import social_art
from src.residents.social import Social
from src.residents.banter import NAMES, COLORS
from src.art.art import DOOR_Y, H, LOOK, ROOMS, W

SCREENS = {k: k for k in ("write", "reply", "read", "web", "run", "help", "think", "tool")}
SCREENS["ask"] = "wait"
TEAM_SCREENS = {
    "plan": "help", "consult": "reply", "draft": "reply", "review": "read",
    "revise": "reply", "report": "reply", "search": "web", "summary": "reply",
    "record": "reply", "repair": "reply", "fact": "read", "judge": "reply",
    "quiz": "reply", "probe": "reply", "foreground": "active",
    **{s: "help" for s in ("pro", "con", "pro2", "con2")},
}


def monitor(m, step, now, still):
    if m.state == "waiting":
        return "wait", 0 if still else int(now * 4) % 12
    if m.state == "busy":
        kind = TEAM_SCREENS.get(step, "help") if step else SCREENS.get(m.act, "active")
        return kind, 0 if still else int(now * 4) % 12
    if m.state != "idle":
        return "off", 0
    if now < m.cheer:
        return "done", 0 if still else int(now * 4) % 12
    # 错开四台屏保，静态模式保留各自的桌面。
    phase = 0 if still else (int(now * 3) + m.lane * 7) % 240
    return ("cat", phase - 228) if phase >= 228 else ("idle", phase // 3 % 12)


NEW_YEAR = {2027: 37, 2028: 26, 2029: 44, 2030: 34}  # 春节是当年的第几天
SUN = ((8, 16), (7, 17), (6, 18), (6, 19), (5, 20), (5, 21), (5, 21), (6, 20), (6, 19), (7, 18), (7, 16), (8, 16))

LEISURE = {"brew": "冲咖啡", "sip": "喝咖啡", "pet": "陪猫玩", "water": "浇花", "feed":"喂鱼",
           "stretch": "伸懒腰", "vinyl": "听唱片", "novel": "翻书", "plan": "看日程",
           "watch": "看河景", "stars":"观星", "memo": "写便签", "sofa": "歇一会儿",
           "board": "看便条", "company": "陪你坐坐", "study": "看书", "wave": "打招呼"}
STATIONS = {
    "brew": ("lounge", 139, 65, 4), "water": ("lounge", 292, 63, 9),
    "pet": ("lounge", 256, 104, 17), "vinyl": ("lounge", 271, 92, 16),
    "stretch": ("deck", 157, 150, 11), "novel": ("study", 47, 88, 21),
    "stars": ("deck", 226, 150, 21), "watch": ("deck", 194, 149, 14), "plan": ("office", 353, 92, 18),
    "memo": ("office", 353, 92, 17), "board": ("office", 345, 92, 12)
}
# 陪读时各回各的书房。
READING = {"claude": ("study", 46, 88), "gpt": ("studio", 103, 88), "muse": ("office", 353, 92), "gemini": ("annex", 409, 88)}
ROUTES = {
    "day": ("brew","pet","stretch","novel","water","vinyl","watch","plan"),
    "cold": ("brew","novel","pet","watch","stretch","brew","vinyl","water"),
    "warm": ("water","watch","pet","stretch","brew","vinyl","novel","plan"),
    "night": ("watch","pet","novel","brew","vinyl","stretch","water","plan"),
    "class": ("novel","memo","watch","water","plan","stretch","pet"),
    "soon": ("plan","stretch","novel","brew","watch","pet","memo"),
    "study": ("novel","plan","brew","stretch","pet","water","watch","vinyl")
}


def festival(day):
    if day.month == 12 or (day.month, day.day) <= (1, 5):
        return "xmas"
    start = NEW_YEAR.get(day.year)
    return "cny" if start and -7 <= day.timetuple().tm_yday - start <= 14 else None


def sky(now):
    rise, down = SUN[now.month - 1] if cottage.CITIES[wharf.CITY].land == "GB" else wharf.sun(now)
    return "day" if rise < now.hour < down else "dusk" if now.hour in (rise, down) else "night"


class Walker:
    """会走路的：先走过道出门，沿走廊走，再从目标房间的门进去。"""
    speed, stride = 46, 22  # stride：左右各迈一步走多远，脚步跟着路程走，不会打滑

    def __init__(self, room, x, y, lane):
        self.room, self.x, self.y, self.lane = room, x, y, lane
        self.path, self.face, self.step = [], "down", 0.0
        self.pace, self.landed = .25, 0.0  # 起步快慢、什么时候站定的

    def go(self, room, x, y, jump=False):
        if jump:
            self.room, self.x, self.y, self.path = room, x, y, []
            return
        p=[]
        here,there=ROOMS.get(self.room),ROOMS.get(room)
        # 去四座沙发时，沿矮桌两侧绕行。
        if here and self.room==room:
            p.extend([(self.x,here['aisle']),(x,here['aisle'])])
        else:
            if here:
                p.extend([(self.x,here['aisle']),(here['door'],here['aisle']),(here['door'],self.lane)])
            else:p.append((self.x,self.lane))
            if there:
                p.extend([(there['door'],self.lane),(there['door'],there['aisle']),(x,there['aisle'])])
        if self.room=="lounge" and self.y==62 and 170<=self.x<=255:
            edge=175 if self.x<213 else 251
            p[:1]=[(edge,65),(edge,104)]
        if room=="lounge" and y==62 and 170<=x<=255:
            edge=175 if x<213 else 251
            p[-1:]=[(edge,104),(edge,65)]
        self.path=motion.soften([(self.x,self.y),*p,(x,y)])

    def move(self, dt):
        left = self.speed * dt
        if dt < .2:  # 起步慢慢加快，快到时收住；最小化后一次走好几秒，不用这些
            self.pace = min(1, self.pace + dt * 4)
            ahead, at = 0, (self.x, self.y)
            for spot in self.path:
                ahead += math.dist(at, spot)
                at = spot
                if ahead > 10:
                    break
            left *= min(self.pace, max(.35, ahead / 10))
        self.step += left * 8 / self.stride
        while left > 0 and self.path:
            x, y = self.path[0]
            dx, dy = x - self.x, y - self.y
            far = math.hypot(dx, dy)
            if far > 0.5:
                self.face = ("right" if dx > 0 else "left") if abs(dx) > abs(dy) else ("down" if dy > 0 else "up")
            if far <= left:
                self.x, self.y = x, y
                self.path.pop(0)
                left -= far
            else:
                self.x += dx / far * left
                self.y += dy / far * left
                left = 0
        if not self.path:
            self.pace = .25
        lower=self.y>=131
        self.room=next((n for n,r in ROOMS.items() if bool(r.get('lower'))==lower and
                        r['x']<=self.x<=r['x']+r['w']),None) if lower or self.y<DOOR_Y else None


class Person(Walker):
    def __init__(self, who):
        k = LOOK[who]
        super().__init__("lounge", k["sofa"], 62, k["lane"])
        self.who, self.state, self.act, self.spot = who, "idle", "", "sofa"
        self.cheer = self.done = self.other = self.settled = 0.0
        self.turn = self.until = 0
        self.order = self.routine = ""
        self.arrived = None
        self.held = ""  # 主人请来做的事：board、company、study
        self.talk = 0   # 坐着说话到什么时候

    def set(self, state, act, now):
        if self.state != state or state != "idle":
            self.routine = self.order = ""
            if self.state == "busy" and state == "idle" and self.who not in ("muse","gemini"):
                self.turn=0
            self.arrived = None
            self.until = 0
        if self.who=="gemini" and self.state=="busy" and state=="idle":self.turn=0
        if state != 'idle':
            self.cheer = 0
        if state == "idle" and self.state == "busy" and self.who not in ("muse","gemini"):
            self.cheer, self.done = now + 4, now + 60  # 做完了，先高兴一下
        elif state != "idle":
            self.done = 0
        self.state, self.act = state, act

    def attend(self, want, place, now, jump):
        """主人请来的。离线客串的也能来，忙起来就自己走了。"""
        if self.held != want or self.spot != want or not self.path and (self.x, self.y) != place[1:]:
            self.held = self.spot = want
            self.arrived = None
            if (self.x, self.y) != place[1:] or self.path:
                self.go(*place, jump)
        self.routine, self.order = want, ""
        if self.arrived is None and not self.path:
            self.arrived = now

    def release(self):
        self.held = self.routine = ""
        self.arrived, self.until = None, 0

    def leisure(self, now, jump, house):
        if self.cheer > now:
            return
        if self.routine and not self.order:
            if self.path:
                return
            if self.arrived is None:
                self.arrived = now
                self.until = now + self.duration
            if now < self.until:
                return
        if self.order:
            want, self.order = self.order, ""
        elif self.routine == "brew":
            want = "sip"
        else:
            route = ROUTES[house.cue]
            if house.term == "假期" and house.cue in ("day","warm","night"):  # 放假了多往露台跑
                route = ("watch",*route[:2],"stretch",*route[2:])
            if self.who=="gemini" and house.cue not in ("soon","class","study"):
                route=("stars","vinyl","brew","watch","pet","novel","water","stretch") if house.cue=="night" else ("watch","water","pet","brew","novel","vinyl","stretch")
            if self.who == "muse" and not self.turn and house.cue not in ("soon", "class") and house.available(self, "memo"):
                want = "memo"
                self.turn += 1
            else:
                if not self.turn and house.cue=="night" and self.who not in ("muse","gemini"):
                    self.turn=3
                for _ in route:
                    want = route[self.turn % len(route)]
                    self.turn += 1
                    if want=="water" and house.care("feed") and (not house.care("water") or not house.care_turn%2):
                        want="feed"
                    if want != self.routine and house.available(self, want):
                        break
        if want in ("water","feed"):
            house.care_turn+=1
            if not house.care(want):want="watch"
        self.spot = self.routine = want
        self.arrived = None
        if want in ("sip","sofa"):
            target = ("lounge",LOOK[self.who]["sofa"],62,18)
            if want == "sip" and self.who in ("claude","gpt"):
                partner = house.people["gpt" if self.who=="claude" else "claude"]
                if partner.routine == "sip":
                    partner.until = max(partner.until, now + 15)
        else:
            target = house.care(want) if want in ("water","feed") else STATIONS[want]
            if want=="novel" and (self.who=="gpt" or house.people["claude"].state=="busy"):
                target=("studio",103,88,21)
        self.duration = target[-1]
        if (self.x,self.y) != target[1:3] or self.path:
            self.go(*target[:3],jump)
        if not self.path:
            self.arrived = now
            self.until = now + self.duration
        if want == "pet":
            house.cat.go("lounge",240,102,jump)
            house.cat.awake = now + 40
            house.cat.next = now + 60

    def decide(self, now, jump, house):
        """该在哪儿。连续翻资料几秒才去书架，免得在书架和工位之间来回跑。"""
        if self.state == "idle":
            return self.leisure(now, jump, house)
        if self.who in ('muse','gemini'):
            k=LOOK[self.who]
            want={"busy":"desk","waiting":"wait","offline":"rest" if self.who=='muse' else "bed"}[self.state]
            if self.spot!=want:
                self.spot=want
                target={'desk':(k['room'],k['desk'],91),'wait':(None,k['wait'],k['lane']),
                        'rest':('east',k['bed']+15,166),'bed':('east',k['bed']+15,166)}[want]
                self.go(*target,jump)
            return
        if self.act != "read":
            self.other = now
        want = {"waiting": "wait", "offline": "bed"}.get(self.state)
        if not want:
            stay = self.spot == "shelf" and now - self.settled < 12
            want = "shelf" if now - self.other > 5 or stay else "desk"
        if want == self.spot:
            return
        self.spot, self.settled, k = want, now, LOOK[self.who]
        if want == "shelf":  # 有人正在同一个书架前翻书，请他让开
            for p in house.people.values():
                x, y = p.path[-1] if p.path else (p.x, p.y)
                if p is not self and p.state == "idle" and not p.held and y == 88 and abs(x - k["desk"] - 15) < 8:
                    house.shift(p)
        self.go(*{"desk": (k["room"], k["desk"], 91), "shelf": (k["room"], k["desk"]+15, 88), "sofa": ("lounge", k["sofa"], 62),
                  "bed": ("bed", k["bed"] + 15, 166), "wait": (None, k["wait"], k["lane"])}[want], jump)

    def asleep(self):
        return self.spot in ("bed","rest") and not self.path

    def pose(self, now):
        """(姿势, 朝向, 第几帧)；睡着时画在床上，不用单独的小人。"""
        beat = int(now * 8) % 8
        if self.path:
            return ("carry" if self.routine == "sip" else "walk"), self.face, int(self.step) % 8
        if self.state == "idle" and now < self.cheer:
            return "cheer", "down", beat
        if self.held == "wave":
            return "wave", "down", beat
        if self.held == "board":
            return "stand", "up", 0
        if self.held == "company":
            return ("speak", "left", beat) if now < self.talk else ("sit", "down", 0)
        if self.routine:
            dt = now - (self.arrived or now)
            if self.routine == "study":  # 错开翻页，不像在做操
                return "book", "down", motion.flip(dt + self.lane, 7)
            if self.routine == "sip":
                return "sip", "down", int((dt+1)*1.4)%8
            if self.routine == "novel":
                return "book", "down", motion.flip(dt, 4)
            if self.routine == "stars":
                return "stars", "right", int(dt*3)%8
            if self.routine == "watch":
                return "watch", "up", int(dt*4)%8
            if self.routine == "brew":
                return "brew", "up", int(dt*6)%8
            pose = {"plan":"memo","sofa":"sit"}.get(self.routine,self.routine)
            return pose, "left" if pose in ("pet","water","feed") else "down", int(dt*(4 if pose=="stretch" else 6.5))%8
        if self.spot == "desk":
            return ("think", "up", 0) if self.act in ("think", "ask") else ("type", "up", int(now * 7 + self.lane) % 12)
        if self.spot == "shelf":
            return "book", "down", motion.flip(now, 4)
        if self.spot == "wait":
            return "wave", "down", beat
        if self.spot == "rest":
            return "doze", "down", 0
        return "sit", "down", 0

    def bubble(self, now):
        if self.state == "waiting":
            return "alert", int(now * 2) % 2
        if self.path:
            return None
        if self.spot == "rest":
            return "zzz", int(now) % 2
        if self.asleep():
            return "zzz", int(now) % 2
        if now < self.done:
            return "done", 0
        if self.routine == 'stars':
            return 'star', int(now*1.4)%2
        if self.routine == 'vinyl':
            return "music", int(now*2)%2
        if self.routine == 'plan':
            return "calendar", int(now)%2
        if self.spot == "desk" and self.act == "think":
            return "dots", int(now * 2) % 3
        return None


class Helper(Walker):
    """两个小人派出去干活的帮手：从大门进来，做完再走。"""
    speed, stride = 40, 15

    def __init__(self, who, seat, jump):
        super().__init__(None, -8, 121, 121)
        self.who, self.seat, self.leaving = who, seat, False
        self.go(LOOK[who]["room"], (16 if who == "claude" else 73) + seat * 15, 105 + seat % 2 * 2, jump)

    def pose(self, now):
        return ("walk", self.face, int(self.step) % 8) if self.path else ("work", "down", int(now * 7 + self.seat * 3) % 8)


class Cat(Walker):
    speed, stride = 24, 15
    spots = (("lounge", 247, 103), ("bed", 56, 156), ("studio", 92, 106), ("deck", 264, 149), ("lounge", 286, 106), ("annex", 404, 106))

    def __init__(self):
        super().__init__(*self.spots[0], 123)
        self.at, self.next, self.awake = 0, 0, 0
        self.play = None

    def wander(self, now, jump):
        if not self.next:
            self.next = now + 90
        elif now > self.next and not self.path:
            self.at = (self.at + 1 + int(now) % (len(self.spots) - 1)) % len(self.spots)
            self.go(*self.spots[self.at], jump)
            self.next, self.awake = now + 180 + int(now * 7) % 240, now + 40

    def pose(self, now):
        if self.path:
            return "walk", "right" if self.face == "right" else "left", int(self.step) % 8
        if self.play and now < self.play[1]:
            kind, _, face, _ = self.play
            return kind, face, int(now * 7) % 8
        twitch = 16 * (now % 7.3 < .16 or .32 < now % 7.3 < .45)
        if now < self.awake:
            return "sit", "left", int(now * 4) % 8 + 8 * (now % 5.1 < .18) + twitch
        return "curl", "left", int(now * 2) % 8 + twitch


class House:
    def __init__(self, still=False):
        self.monitor_steps = {}
        self.still = still  # 系统关掉动画效果时，不走动也不闪
        self.saving = False  # 用电池时少画几帧
        self.tell = str  # 台词换成界面语言，由界面装上
        self.people = {w: Person(w) for w in LOOK}
        self.helpers, self.cat, self.heart = [], Cat(), 0
        self.fresh = True
        self.cue, self.sky, self.weather = "day", None, "unknown"
        self.days = ()  # 节日、周末、开课倒计时，见 days.py
        self.term = "平时"  # 开课周、截止周、假期、平时，见 days.term
        self.coffee_queue = None
        self.calling = ()  # 真的在等主人的人，动作预览不算
        self.together = False
        self.last_round = 0
        self.moment = None
        self.scene = None
        self.layout = decor.DEFAULT
        self.care_turn=0
        self.extras = ()    # 房间里的小物件，见 nook.py
        self.spots = ()     # 小物件能点的地方
        self.outing = None  # 接受的主人邀约，(伙伴, 动作, 位置)
        self.visit_owner = None  # (谁, 位置)，工作、陪读、聚会优先
        self.resident = None  # 在家散步的主人，不占客厅
        self.guest = None   # 坐进客厅的主人
        self.quiet = False  # 陪读中，大家各自看书
        self.company = ()   # 过来陪主人坐的
        self.errand = None  # 正在看便条板的那位

    @property
    def reserved(self):
        """陪读中或主人坐着，都不自动聚会、不出奇遇。主人自己点的不受这个管。"""
        return self.quiet or self.guest is not None

    def wanted(self, m):
        """主人请这位做什么。看便条最先，其次过来坐，再是陪读。真在忙的不请。"""
        if m.state not in ("idle", "offline"):
            return "", None
        if m.who == self.errand:
            return "board", STATIONS["board"][:3]
        if m.who in self.company:
            return "company", ("lounge", self.beside(m.who), 62)
        if self.quiet and m.state == "idle":
            if m.who == "muse" and self.errand not in (None, "muse"):  # 有人来看便条板，往桌边挪一步
                return "study", ("office", 327, 92)
            return "study", READING[m.who]
        if (self.outing and self.outing[0] == m.who and m.state == "idle"
                and not (self.scene or self.reserved or self.errand or m.order)):
            return self.outing[1:]
        if (self.visit_owner and self.visit_owner[0] == m.who and m.state == "idle"
                and not (self.scene or self.reserved or self.errand or m.order)):
            return "wave", self.visit_owner[1]
        return "", None

    def beside(self, who):
        """过来陪坐的坐哪儿。聚会占着沙发中间就坐两头，不然会叠在别人身后看不见。"""
        x, s = LOOK[who]["sofa"], self.scene
        if s and s.seats and s.seats[0][0] == "lounge" and s.seats[0][2] == 62:
            spare = sorted((w for w in self.company if w not in s.cast), key=lambda w: LOOK[w]["sofa"])
            ends = s.seats[0][1] - 22, s.seats[-1][1] + 22
            x = ends[spare.index(who)] if len(spare) == 2 else min(ends, key=lambda v: abs(v - x))
        return x

    @property
    def owner(self):
        return self.guest or (None if self.resident and self.resident.inside else self.resident)

    def actor(self, who):
        """主人不在四个小人里，画和说话时从这里找。"""
        return self.owner if who == "owner" else self.people[who]

    def share_coffee(self,now):
        a,b=self.people['claude'],self.people['gpt']
        if self.scene or a.held or b.held or a.state!='idle' or b.state!='idle' or any(self.people[k].routine=="brew" for k in ("muse","gemini")):
            return False
        if b.routine in ("brew","sip"):
            a,b=b,a
        if a.routine not in ('brew','sip'):
            a.order, a.cheer = 'brew', 0
        b.order, b.cheer = 'sofa', 0
        self.coffee_queue = (a,b)
        self.last_round = now
        return True

    def care(self,activity):
        items=("tank",) if activity=="feed" else ("bloom","fern")
        for i in (2,3):
            if self.layout[i+1] in items:
                return ("lounge",decor.SLOTS[i][0]+9,64,9)
        return None

    def available(self, actor, want):
        if want in ("water","feed"):
            if not self.care(want):return False
            if any(p is not actor and (p.order or p.routine) in ("water","feed") for p in self.people.values()):return False
        if self.scene and (actor.who in self.scene.cast or want in Social.reserved(self.scene)):
            return False
        taken = {p.order or p.routine or p.spot for p in self.people.values() if p is not actor}
        if actor.held:
            return False
        if want in ("memo","plan") and (self.errand or {"memo","plan","board"} & taken):return False
        if want == "memo":
            return actor.who == "muse"
        if want == "brew" and self.coffee_queue:
            return False
        if want == 'novel' and 'shelf' in taken:
            return False
        return want not in taken or want in ("sip","sofa")

    def shift(self, m):
        """请这位让个位置。露台有人就换一处，免得两个人叠在一起。"""
        m.order = next((w for w in ("stretch", "watch", "novel", "water") if self.available(m, w)), "stretch")

    def invite(self, want, who=None):
        choices = [m for m in self.people.values() if m.state=="idle" and (who is None or who==m.who)]
        if not choices or want not in LEISURE or want == 'wave':
            return
        if want in ('memo','plan'):
            choices.sort(key=lambda m:m.who!='muse')
        else:
            choices.sort(key=lambda m:m.routine!=want)
        for m in choices:
            if self.available(m,want):
                if self.coffee_queue and m in self.coffee_queue:
                    self.coffee_queue = None
                m.order, m.cheer = want, 0
                return m.who

    def set(self, who, state, act, helpers, now):
        self.people[who].set(state, act, now)
        # 两边各三把椅子，超过三名时卡片仍显示实际人数。
        team = {h.seat: h for h in self.helpers if h.who == who and not h.leaving}
        for seat, h in team.items():
            if seat >= helpers:
                h.leaving = True
                h.go(None, -10, 121, self.still)
        for seat in range(min(3, helpers)):
            if seat not in team:
                self.helpers.append(Helper(who, seat, self.still))

    def tick(self, now, dt):
        """往前走一步，返回多少毫秒以后再来。没有东西在动就慢慢来，省电也省 CPU。"""
        if self.fresh:
            self.last_round = now
        if self.coffee_queue:
            first,second=self.coffee_queue
            if first.state!='idle' or second.state!='idle' or (
                    first.order!='brew' and first.routine not in ('brew','sip')):  # 对方刚好喝完走开了，再等就永远等下去
                self.coffee_queue = None
            elif first.routine=='sip':
                first.until = now+26
                second.order="brew"
                self.coffee_queue = None
        elif not self.outing and not self.reserved and now-self.last_round>225 and self.cue in ('cold','day') and all(
                p.state=='idle' and not p.path and not p.order and p.routine!='brew'
                for p in (self.people['claude'],self.people['gpt'])):
            self.share_coffee(now)
        for m in self.people.values():
            if self.scene and m.who in self.scene.cast:
                m.held = ""
                continue
            want, place = self.wanted(m)
            if want:
                if self.coffee_queue and m in self.coffee_queue:
                    self.coffee_queue = None
                m.attend(want, place, now, self.still or self.fresh)
                continue
            if m.held:
                m.release()
            m.decide(now, self.still or self.fresh, self)
        self.fresh = False
        self.cat.wander(now, self.still)
        moving = [m for m in (*self.people.values(), *self.helpers, self.cat, self.owner) if m and m.path]
        for m in moving:
            m.move(dt)
            if not m.path:
                m.landed = now
        self.together = all(p.routine=="sip" and not p.path for p in (self.people["claude"],self.people["gpt"]))
        if not self.cat.path and any(m.routine == "pet" and not m.path and abs(m.x-self.cat.x)<23 for m in self.people.values()):
            self.cat.awake = now + 10
            if int(now)%4 < 2:
                self.heart = now + .35
        self.helpers = [h for h in self.helpers if h.path or not h.leaving]
        if self.still:
            return 1000
        if moving:
            return 70 if self.saving else 50
        busy = self.helpers or any(m.state in ("busy", "waiting") or now < m.cheer or now < m.talk for m in self.people.values()) or (
            self.owner and now < self.owner.talk)
        if self.scene or self.moment and self.moment.shown:
            return 120
        return (250 if busy else 500) if self.saving else 160  # 呼吸和眨眼要跟得上

    def backdrop(self, now):
        """底图的样子由这些决定；没变就不用重画。"""
        t = london(now)
        sleep = frozenset(w for w, m in self.people.items() if m.asleep())
        lit = frozenset(m.room for m in (*self.people.values(), *self.helpers, self.owner)
                        if m and m.y < DOOR_Y and getattr(m, "who", "") not in sleep and getattr(m, "spot", "") != "rest")
        seated = frozenset(w for w, m in self.people.items() if m.spot == "desk" and not m.path and now > m.cheer)
        return lit, sleep, seated, self.sky or sky(t), self.term, festival(t)


class Sheet(dict):
    """画好的图。放大后的很占内存，只留够眼前用的。压缩过的原图很小，多留一些，再用到时不用重画。"""

    def __init__(self):
        self.drawn, self.bytes, self.area = {}, 0, 0

    def clear(self):
        super().clear()
        self.area = 0

    def source(self, key, make):
        data = self.drawn.pop(key, None)
        if data is None:
            data = make().png()
            self.bytes += len(data)
            while self.drawn and (self.bytes > 1 << 20 or len(self.drawn) >= 800):
                self.bytes -= len(self.drawn.pop(next(iter(self.drawn))))
        self.drawn[key] = data
        return data

    def picture(self, key, make, zoom):
        """小图画一次就留着；留得不多，用得少的先扔。"""
        cache_key = (zoom, key)
        pic = self.pop(cache_key, None)
        if pic is None:
            pic = tk.PhotoImage(data=self.source(key, make), format="png")
            pic = pic.zoom(zoom) if zoom > 1 else pic
            pic.area = pic.width() * pic.height()
            room = max(6, 2.5 * zoom ** 2) * W * H  # 按总面积留：够放一两张底图和眼前的小人
            self.area += pic.area
            while self and (self.area > room or len(self) >= 420):
                self.area -= self.pop(next(iter(self))).area
        self[cache_key] = pic
        return pic


class View:
    """把小屋画到一块画布上。follow 指定跟着谁走，用在小窗里。"""

    def __init__(self, parent, house, zoom, sheet, font, follow=None, size=None, captions=True):
        self.house, self.zoom, self.sheet, self.font, self.follow = house, zoom, Sheet() if sheet is None else sheet, font, follow
        w, h = size or (W * zoom, H * zoom)
        self.size, self.captions = (w, h), captions
        self.cv = tk.Canvas(parent, width=w, height=h, bg="#120e12", bd=0, highlightthickness=0,
                            xscrollincrement=1, yscrollincrement=1, scrollregion=(0, 0, W * zoom, H * zoom))
        self.items, self.sig, self.order, self.camera, self.words = {}, None, None, None, None
        self.named = self.inside = None
        self.crowded = False
        self.lens = None if follow else lens.Lens(self)


    def image(self, key, make):
        return self.sheet.picture(key, make, self.zoom)

    def put(self, name, key, make, x, y):
        x, y = round(x * self.zoom), round(y * self.zoom)  # 按屏幕像素走，不一格一格跳
        it = self.items.get(name)
        if it is None:
            pic = self.image(key, make)
            self.items[name] = [self.cv.create_image(x, y, image=pic, anchor="nw"), key, x, y, pic]
            return
        if it[1] != key:
            it[1], it[4] = key, self.image(key, make)
            self.cv.itemconfigure(it[0], image=it[4])
        if it[2:4] != [x, y]:
            it[2:4] = x, y
            self.cv.coords(it[0], x, y)

    def draw(self, now):
        house, sig = self.house, self.house.backdrop(now)
        lit, sleep, seated, _, _, fest = sig
        beat = 0 if house.still else int(now * 4)
        shown = ["back"]
        self.put("back", ("back", wharf.CITY, sig, house.layout), lambda: art.paint(*sig, house.layout, keepsakes=False), 0, 0)
        for who, k in LOOK.items():  # 用电池时摆件不动
            step, dark = 0 if house.still or house.saving else motion.trinket(who, now), k["room"] not in lit
            self.put("keep-" + who, ("keep", who, step, dark), lambda: art.keepsake(who, step, dark), art.keepsake_x(who), 53)
            shown.append("keep-" + who)
        for name, key, make, x, y in ambient.scenery(now, sig, house.weather, house.still):
            self.put(name, key, make, x, y)
            shown.append(name)
        for who, m in house.people.items():
            k = LOOK[who]
            step = house.monitor_steps.get(who)
            kind, frame = monitor(m, step, now, house.still)
            width, height = art.DISPLAYS[who]
            self.put("screen-" + who, ("screen", kind, frame, who),
                     lambda: art.monitor(kind, frame, who), k["desk"] - width // 2, 53 - height)
            shown.append("screen-" + who)
        if house.people["muse"].state == "waiting":
            t = beat // 2 % 2
            self.put("phone", ("phone", t), lambda: art.phone(t), 346, 31)
            shown.append("phone")
        if fest == "xmas":
            t = beat // 4 % 3
            self.put("lights", ("lights", t), lambda: art.lights(t), 124, 71)
            shown.append("lights")
        for name, key, make, x, y, room in house.extras:
            dark = room is not None and room not in lit  # 没人的房间关着灯，小物件跟着暗下来
            self.put("extra-" + name, ("extra", name, key, dark), lambda: make().dim(0x3e) if dark else make(), x, y)
            shown.append("extra-" + name)
        actors, tops = [], []
        scene=house.scene
        hat = fest == "xmas" and london(now).day in (24, 25, 26)
        for who, m in house.people.items():
            if not m.asleep():
                pose, face, t = m.pose(now)
                if scene and who in scene.cast:
                    pose,face,t=scene.pose(m)
                if house.together and who in ("claude","gpt"):
                    pose,face,t = "toast", ("right" if who=="claude" else "left"), int(now*1.25)%8
                t = 0 if house.still else t
                life = motion.CALM if house.still or m.path else motion.life(now, m.lane, pose, face, m.landed)
                actors.append((m.y, who, ("person", who, pose, face, t, hat, life),
                               lambda who=who, pose=pose, face=face, t=t, life=life: art.person(who, pose, face, t, hat, life), m.x - 12, m.y - 33))
            b = None if scene and who in scene.cast else m.bubble(now)
            # 小卡片只裁到脸部，徽章只在整屋画面里显示。
            if not self.follow:
                mode = m.state
                lift = 0 if house.still else motion.SOFT[(beat + m.lane) % 8] / 2
                if who in sleep:
                    mode, bx, by = "sleep", LOOK[who]["bed"] + 12, 126
                elif who in seated:
                    bx, by = m.x - 14, m.y - 37 - lift
                else:
                    bx = m.x - (7 if b else 0)
                    by = m.y - (44 if hat or who == "muse" else 40) - lift
                if mode == "waiting" and beat % 4 < 2:
                    mode = "gold"
                # 交错走动时，优先让前面的小人露出脸。
                actors.append((m.y - 36, "badge-" + who, ("badge", who, mode),
                               lambda w=who, s=mode: art.badge(w, s),
                               max(0, min(W-11, bx-5)), max(0, by)))
            if b:
                kind, t = b[0], 0 if house.still else b[1]
                x, y = (LOOK[who]["bed"] + 26, 142) if kind == "zzz" else (m.x, m.y - (32 if hat else 27))
                if not self.follow and kind != "zzz":
                    x += 16 if who in seated else 7
                    if who in seated:
                        y = m.y - 14  # 气泡靠肩，露出右手边的摆件
                rise = 0 if house.still or kind == "zzz" else motion.SOFT[int(now * (7 if kind == "alert" else 3)) % 8] / 2
                tops.append(("bubble-" + who, ("bubble", kind, t), lambda kind=kind, t=t: art.bubble(kind, t), x - 7, y - 13 - rise))
        g = house.owner
        if g:
            pose, face, t = g.pose(now)
            t = 0 if house.still else t
            life = motion.CALM if house.still or g.path else motion.life(now, 77, pose, face, g.landed)
            actors.append((g.y, "owner", ("owner", g.look, pose, face, t, life),
                           lambda pose=pose, face=face, t=t, life=life: g.image(pose, face, t, life), g.x - 12, g.y - 33))
        if house.together:
            t=0 if house.still else beat//2%2
            tops.append(("cheers",("bubble","heart",t),lambda t=t:art.bubble("heart",t),206,27))
        for h in house.helpers:
            pose, face, t = h.pose(now)
            actors.append((h.y, f"helper-{id(h)}", ("helper", h.who, pose, face, t),
                           lambda w=h.who, pose=pose, face=face, t=t: art.helper(pose, face, t, w), h.x - 7, h.y - 20))
        c = house.cat
        pose, face, t = c.pose(now)
        t = 0 if house.still else t
        dark = 0 if c.y > DOOR_Y or c.room in lit else 0x66 if c.room == "bed" and sleep else 0xA0
        actors.append((c.y, "cat", ("cat", pose, face, t, dark), lambda: art.cat(pose, face, t).dim(dark), c.x - 11, c.y - 16))
        if pose == "wand":
            from src.art.gift_art import toy
            chosen = c.play[3]
            tops.append(("cat-toy", ("cat-toy", chosen), lambda: toy(chosen),
                         c.x + (-17 if face == "left" else 3), c.y - 21 - motion.SOFT[t % 8] * 1.5))
        if now < house.heart:
            tops.append(("heart", ("heart", beat // 2 % 2), lambda: art.bubble("heart", beat // 2 % 2), c.x - 9, c.y - 28))
        self.surprise = None
        if scene:
            prop=scene.prop(house.still)
            if prop:
                name,frame,dx,dy=prop
                actors.append((dy+22,"console",("prop",name,frame,tuple(scene.cast)),
                               lambda name=name,frame=frame:social_art.prop(name,frame,scene.cast),dx,dy))
        e = house.moment
        if e and e.shown:
            dx,dy,frame = moment_art.placement(e,house.still)
            self.surprise=(dx,dy)
            actors.append((dy+21,"surprise",("surprise",e.key,e.branch,frame),
                           lambda:moment_art.sprite(e.key,e.branch,frame),dx,dy))
        for _, name, key, make, x, y in sorted(actors, key=lambda a: a[0]):
            self.put(name, key, make, x, y)
            shown.append(name)
        for name, key, make, x, y in tops:
            self.put(name, key, make, x, y)
            shown.append(name)
        for name in [n for n in self.items if n not in shown]:
            self.cv.delete(self.items.pop(name)[0])
        if shown != self.order:  # 谁靠前谁挡住谁
            self.order = shown
            for name in shown:
                self.cv.tag_raise(self.items[name][0])
            self.cv.tag_raise("label")
            self.cv.tag_raise("say")
            self.cv.tag_raise("spot")
        if self.words:
            self.place_words(now)
        if self.captions and not self.follow and (scene or getattr(self,'line_id',None)):
            self.dialogue(scene)
        if self.follow:
            self.aim(house.people[self.follow])
        else:
            self.lens.refresh()

    def dialogue(self,scene):
        line=scene.speaking if scene and not self.words else None
        marker=(id(scene),scene.index,self.house.tell(line[1])) if line else None
        if marker==getattr(self,"line_id",None):
            if marker:self.cv.tag_raise("dialogue")
            return
        self.line_id=marker
        cv=self.cv
        cv.delete("dialogue")
        if not line:return
        who,words=line[0],self.fold(marker[2],W*self.zoom*.62)
        m,z=self.house.people[who],self.zoom
        name=NAMES[who]
        pad=max(6,z*3)
        namew=self.font.measure(name)+pad*2
        w=namew+self.font.measure(words)+pad*2
        h=self.font.metrics("linespace")*(1+words.count("\n"))+pad
        cx=m.x*z
        y=max(1,(m.y-46)*z-h-6)
        x=min(max(3,cx-w/2),W*z-w-3)
        color=COLORS[who]
        cv.create_rectangle(x+2,y+3,x+w+2,y+h+3,fill="#17101f",width=0,tags="dialogue")
        cv.create_rectangle(x,y,x+w,y+h,fill="#fff2dd",width=0,tags="dialogue")
        cv.create_rectangle(x,y,x+namew,y+h,fill=color,width=0,tags="dialogue")
        cv.create_polygon(cx-6,y+h-1,cx+6,y+h-1,cx,y+h+6,fill="#fff2dd",tags="dialogue")
        for pos,s in ((x+pad,name),(x+namew+pad,words)):
            cv.create_text(pos,y+h/2,text=s,font=self.font,anchor='w',fill="#271d2a",tags="dialogue")

    def aim(self, m):
        """镜头跟着这个小人，但不越过屋子的边。"""
        z, (w, h) = self.zoom, self.size
        x = min(max(0, round(m.x * z - w / 2)), W * z - w)
        y = min(max(0, round((m.y - 17) * z - h / 2)), H * z - h)
        if (x, y) != self.camera:
            self.camera = x, y
            self.cv.xview_moveto(x / (W * z))
            self.cv.yview_moveto(y / (H * z))

    def label(self, room, text, scale):
        r, z = ROOMS[room], self.zoom
        x, y, w = r["x"] * z + 8 * scale, 2 * z + 1, self.font.measure(text)
        if room!="lounge":
            x=(r["x"]+r["w"]/2)*z-w/2-6*scale
        # 字按系统缩放变大，房间却放不大时，名牌会盖住半面墙的海报和书架。这时鼠标进了房间才显示。
        self.crowded, tags = z < 2.5 * scale, ("label", "in-" + room)
        state = "hidden" if self.crowded else "normal"
        self.cv.create_rectangle(x, y, x + w + 12 * scale, y + 20 * scale, fill="#262238", width=0, tags=tags, state=state)
        self.cv.create_text(x + 6 * scale, y + 10 * scale, text=text, anchor="w", fill="#ffe4b2", font=self.font, tags=tags, state=state)

    def name_room(self, event=None):
        """鼠标在哪间屋就亮出哪间的名牌。正指着墙上的东西时不亮，免得挡住。"""
        x, y = (event.x / self.zoom, event.y / self.zoom) if event else (-1, -1)
        room = next((k for k, r in ROOMS.items() if r["x"] <= x < r["x"] + r["w"] and 28 < y < DOOR_Y), None) if self.crowded else None
        if room != self.inside:
            self.cv.itemconfigure("label", state="hidden")
            self.inside = room
            if room:
                self.cv.itemconfigure("in-" + room, state="normal")

    def fold(self, text, width):
        """外文一行太长，就从中间附近断成两行。中文台词短，用不着。"""
        if self.font.measure(text) <= width or re.search("[一-鿿]", text) and not re.search("[ぁ-ヿ]", text):
            return text
        cuts = [i for i, c in enumerate(text) if c == " "] or [i + 1 for i, c in enumerate(text[:-2]) if c in "、。！？"] or [len(text) // 2]
        at = min(cuts, key=lambda i: abs(self.font.measure(text[:i]) - self.font.measure(text[i:])))
        return text[:at].rstrip() + "\n" + text[at:].lstrip()

    def say(self, who, text, until):
        """小人说一句话，过几秒自己消失。"""
        self.cv.delete("say")
        self.words = who, until
        z = self.zoom
        text = self.fold(text, min(W * z * .62, int(self.cv["width"]) - 12 * z))
        w, h = self.font.measure(text) + 8 * z, self.font.metrics("linespace") * (1 + text.count("\n")) + 4 * z
        for box in ((z, 0, w - z, h), (0, z, w, h - z)):
            self.cv.create_rectangle(*box, fill="#f3e9e4", width=0, tags="say")
        self.cv.create_text(w / 2, h / 2, text=text, fill="#2b1d22", font=self.font, tags="say")
        self.words = who, until, w, h
        self.place_words(0)

    def hush(self):
        self.cv.delete("say")
        self.words = None

    def place_words(self, now):
        who, until, w, h = self.words
        if now > until or not self.house.actor(who):
            return self.hush()
        m, z = self.house.actor(who), self.zoom
        x = min(max(2, m.x * z - w / 2), W * z - w - 2)
        self.cv.moveto("say", round(x), round(max(2, (m.y - 44) * z - h)))

    def name_spot(self, name, calling=()):
        """新添的东西没有名牌，鼠标停上去才写出来。calling 是真的在等主人的人。"""
        if name == self.named:
            return
        self.named = name
        self.cv.delete("spot")
        spot = next((s for s in self.house.spots if s[0] == name), None)
        if name == "owner" and self.house.resident:
            g = self.house.resident
            spot = (name, g.x - 10, g.y - 30, 20, 30, "小屋主人 · 点击互动")
        if name in calling:
            m = self.house.people[name]
            spot = (name, m.x - 10, m.y - 30, 20, 30, NAMES[name] + " 在等你 · 点击前往")
        if spot:
            _, x, y, w, h, text = spot
            if hasattr(self, "display_word"):
                text = self.display_word(text)
            z, tw, th = self.zoom, self.font.measure(text) + 12, self.font.metrics("linespace") + 4
            left = min(max(2, (x + w / 2) * z - tw / 2), W * z - tw - 2)
            top = (y + h) * z + 4
            if top + th > H * z:
                top = y * z - th - 4
            self.cv.create_rectangle(left, top, left + tw, top + th, fill="#262238", outline="#ffd28d", tags="spot")
            self.cv.create_text(left + tw / 2, top + th / 2, text=text, fill="#ffe4b2", font=self.font, tags="spot")

    def hit(self, event):
        """点到了谁。"""
        x, y = self.cv.canvasx(event.x) / self.zoom, self.cv.canvasy(event.y) / self.zoom
        if self.house.scene:
            if "dialogue" in self.cv.gettags("current"):
                return "dialogue"
            if self.house.scene.kind in ("game","movie","puzzle","card") and 188<=x<=238 and 67<=y<=103:
                return "dialogue"
        if getattr(self,"surprise",None):
            a,b=self.surprise
            if a+1<=x<=a+31 and b+2<=y<=b+24:
                return "surprise"
        g = self.house.owner
        things = {**{w: (m.x, m.y, 9, 30) for w, m in self.house.people.items()}, **({"owner": (g.x, g.y, 9, 30)} if g else {}),
                  "cat": (self.house.cat.x, self.house.cat.y, 12, 16)}
        hit = next((n for n, (a, b, r, tall) in things.items() if abs(x - a) <= r and -tall <= y - b <= 4), None)
        if hit:
            return hit
        for slack in (0, 3 / self.zoom):  # 小东西在小窗里只有几个像素，旁边一点也算点中
            for name, a, b, w, h, _ in self.house.spots:
                if a - slack <= x <= a + w + slack and b - slack <= y <= b + h + slack:
                    return name
        for i,(sx,sy) in enumerate(decor.SLOTS):
            if abs(sx-x)<=8 and sy-19<=y<=sy+2:
                item=self.house.layout[i+1]
                if i in (2,3):
                    if item=="tank":return "feed"
                    if item in ("fern","bloom"):return "water"
                return "studio"
        for name,a,b,w,h in (("brew",123,23,33,34),("novel",26,12,29,17),("studio_book",83,12,29,17),
                ("vinyl",275,72,30,20),("agenda",315,12,19,16),
                ("stretch",136,135,42,19),("sofa",162,29,103,36),("watch",112,152,202,23),
                ("stars",229,122,36,29),("stars",371,12,47,17),("watch",137,1,152,25)):
            if a <= x <= a+w and b <= y <= b+h:
                return name
