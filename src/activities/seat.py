"""第五把椅子：主人坐进客厅，和空着的小人待一会儿。说过的话留在 seat.json。"""
import random
import time

from src.residents import motion
from src.art import owner_art
from src.residents.owner_friends import Friends, Kitty
from src.residents.owner_life import ROUTINES, times
from src.residents import reply
from src.residents.banter import NAMES
from src.residents.house import Walker
from src.core.nook import Part
from src.ui.wharf import london

LIMIT, KEEP, LINES = 60, 40, 400  # 一句最多几个字，留几段，一段最多几句
QUIET = 600  # 这么久没说话就散了
CHAIR, DOOR = ("lounge", 158, 92), (None, -14, 121)

GREET = {
    "claude": {"早": ("早呀，主人。位子给你留着呢。", "早，坐下醒醒神。"), "白天": ("来啦，快坐。", "主人来啦，坐这儿光线好。"),
               "晚上": ("晚上好，坐下歇歇吧。", "来啦，先坐下，别的不急。"), "深夜": ("这么晚了，坐一会儿就去睡吧。", "夜里安静，我陪你坐坐。")},
    "gpt": {"早": ("早。坐。", "早，椅子是空的。"), "白天": ("来了？坐吧。", "正好歇会儿，坐。"),
            "晚上": ("晚上好。坐。", "坐，靠垫我拍过了。"), "深夜": ("还没睡？那坐会儿。", "夜深了，坐一下就回去。")},
    "muse": {"早": ("早安，主人！快坐快坐。", "早！我正想找人说话呢。"), "白天": ("主人来啦！这边这边！", "快坐，这把椅子只给你坐！"),
             "晚上": ("晚上好！今晚做点什么？", "来得正好，沙发刚坐热！"), "深夜": ("嘘，猫睡了。我们小声说。", "夜猫子集合啦，快坐！")},
    "gemini": {"早": ("早，这个位置能看见河。", "早呀，坐过来看河。"), "白天": ("来，这个位置看河正好。", "嗨，今天也来坐坐？"),
               "晚上": ("晚上好，正想找人聊聊。", "坐吧，这会儿看河最舒服。"), "深夜": ("这么晚，河上都没船了。", "睡不着的话，一起看看窗外。")},
}
BYE = {"claude": "主人先歇着，我们去忙自己的啦。", "gpt": "你歇着，我们先撤了。", "muse": "那我们先去玩啦，想聊再叫我们！", "gemini": "我们先走开一会儿，窗边留给你。"}
THINGS = (("show", "看一集连载"), ("puzzle", "拼图"), ("coffee", "喝咖啡"))


def hours(now):
    h = london(now).hour
    return "早" if 5 <= h < 11 else "白天" if 11 <= h < 18 else "晚上" if 18 <= h < 23 else "深夜"


def valid(t):
    try:
        said = [[w, s[:120], at] for w, s, at in t["said"] if w in ("owner", *NAMES) and isinstance(s, str) and s and reply.stamp(at)]
        extra = {"solo": t["solo"]} if t.get("solo") in NAMES else {}
        return dict(**extra, at=t["at"], end=t["end"] if reply.stamp(t.get("end")) else t["at"], quoted=t.get("quoted") is True, said=said[-LINES:]) if said and reply.stamp(t["at"]) else None
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


class Owner(Walker):
    """主人的小人。不算四个小人里的，平时走动，坐下才算客厅有人。"""
    who = "owner"

    def __init__(self, look, house):
        super().__init__(None, -10, 121, 121)
        self.inside = False
        self.gesture, self.until = "", 0
        self.look, self.house, self.talk, self.leaving = look, house, 0, False

    def pose(self, now):
        if self.path:
            return "walk", self.face, int(self.step) % 8
        if self.house.resident is self:
            if now < self.until:
                return self.gesture, self.face, int(now * 7) % 8
            if self.house.quiet:
                return "read", "down", motion.flip(now, 6)
            return "stand", "down", 0
        scene = self.house.scene
        if self.leaving:
            return "stand", "down", 0
        if now < self.talk:
            return "speak", "right", int(now * 8) % 8
        if self.house.quiet:
            return "study", "down", motion.flip(now, 6)
        if scene and scene.kind == "coffee" and scene.phase == "say":
            return "mug", "down", int(now * 1.2) % 6
        return "sit", "down", 0

    def image(self, pose, face, tick, life=motion.CALM):
        return owner_art.person(self.look, pose, face, tick, life)


class Seat(Part):
    key, label = "seat", "坐进客厅"
    spots = (("seat", 146, 67, 24, 28, "坐进客厅"),)

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "seat.json")
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        self.friends = Friends(data.get("friends"), data.get("display"), data.get("toy"))
        self.kitty = Kitty(data.get("kitty"))
        self.daily = times(data.get("daily"), ROUTINES)
        self.invited = times(data.get("invited"), NAMES)
        self.desk = data["desk"][:80] if isinstance(data.get("desk"), str) else ""
        self.game = None
        rows = data.get("talks")
        self.talks = [t for t in map(valid, rows if isinstance(rows, list) else ()) if t][-KEEP:]
        self.voice, self.rng = reply.Voice(app), random.Random()
        self.solo = None
        self.talk = None        # 正在说的这一段
        self.company = []       # 过来坐的小人，先来的在前
        self.pending = None     # 等模型接话：{token, talk, upto, at}
        self.token = self.seen = self.sat = 0
        self.greeted, self.note, self.shown = False, "", None
        self.before, self.back, self.was = {}, {}, {}  # 过来坐之前在做什么、几时回来的，答「你在干嘛」时用

    # ----- 坐下和起身 -----

    @property
    def seated(self):
        g = self.a.house.guest
        return bool(g and not g.leaving)

    def sit(self, now=None):
        now, h = now or time.time(), self.a.house
        self.watch(now)
        if self.seated:
            return
        if h.resident:
            home = self.a.nook["resident"]
            if h.resident.inside:
                home.win.page("home")
            home.cancel()
            h.guest, h.resident = h.resident, None
        if h.guest is None:
            h.guest = Owner(owner_art.look(self.a.settings.get("owner_look")), h)
        h.guest.leaving = False
        h.guest.go(*CHAIR, h.still)
        self.sat = self.seen = now
        self.greeted, self.note = False, ""
        last = self.talks[-1] if self.talks else None
        if last and not self.solo and not last.get("solo") and now - last["end"] < 300 and len(last["said"]) < LINES:  # 刚起身又坐下，接着上一段
            self.talk = last
        else:
            self.talk = dict(at=now, end=now, quoted=False, said=[])
            if self.solo:
                self.talk["solo"] = self.solo
        self.gather(now)

    def leave(self, bye=False):
        """起身。话都记着，正在演的聚会照常演完。"""
        now, h = time.time(), self.a.house
        if not self.seated:
            return
        crew = self.around()
        if bye and crew:
            self.speak(crew[0], "我就在隔壁，想说话随时叫我。" if any(map(reply.hurt, self.mine()[-6:])) else BYE[crew[0]], now)
        self.game = None
        self.company, h.company = [], ()
        if self.solo:
            self.voice.stop()
            if self.a.views and self.a.views[0].words and self.a.views[0].words[0] in ("owner", self.solo):
                self.a.views[0].hush()
        self.solo = None
        if (home := self.a.nook.get("resident")) and home.at_home:
            h.resident, h.guest = h.guest, None
            home.walk(178, 103)
        else:
            h.guest.leaving = True
            h.guest.go(*DOOR, h.still)
            if h.still:
                h.guest = None
        self.redraw()

    def free(self, who):
        p = self.a.house.people[who]
        return p.state == "idle" or p.state == "offline" and bool(self.a.settings.get("cameos"))

    def around(self):
        """坐在这儿、能接话的。在场的聚会成员也算。"""
        return [w for w in self.company if self.free(w)]

    def gather(self, now):
        """空着的过来坐，最多三位。忙起来的自己走。"""
        h, scene = self.a.house, self.a.house.scene
        if h.quiet:
            self.company, h.company = [], ()
            return
        for w in list(self.company):
            if not self.free(w):
                self.company.remove(w)
                self.note = f"{NAMES[w]} 忙去了。" if h.people[w].state != "offline" else f"{NAMES[w]} 先回去了。"
        ready = [w for w in ([self.solo] if self.solo else NAMES) if w not in self.company and self.free(w) and w != h.errand and not (scene and w in scene.cast and scene.kind in ("visit", "photo"))]
        ready.sort(key=lambda w: (not (scene and w in scene.cast), h.people[w].state != "idle", self.spoke(w)))
        self.company += ready[:max(0, 3 - len(self.company))]
        h.company = tuple(self.company)

    def spoke(self, who):
        """最近一次开口的时间，用来轮流。"""
        return max((at for t in self.talks[-6:] for w, _, at in t["said"] if w == who), default=0)

    def absent(self):
        """窗口里写明谁没来、为什么。"""
        if self.a.house.quiet:
            return "陪读中，大家在看书"
        if self.solo:
            return "一对一 · 记录留在客厅"
        away = {}
        for w, name in NAMES.items():
            state = self.a.house.people[w].state
            if w not in self.company and state != "idle" and not self.free(w):
                away.setdefault({"busy": " 在忙", "waiting": " 在等你处理请求", "offline": " 不在"}[state], []).append(name)
        return "，".join("、".join(names) + why for why, names in away.items())

    # ----- 每秒 -----

    def watch(self, now):
        for w, p in self.a.house.people.items():
            if p.state != "idle" or self.a.house.scene and w in self.a.house.scene.cast:
                self.before.pop(w, None)  # 中间干过活、聚过会，再说「刚才在浇花」就不对了
            elif p.routine and not p.held and not p.path:
                self.before[w] = p.routine, now
            if self.was.get(w) == "offline" and p.state == "idle":
                self.back[w] = now
            self.was[w] = p.state

    def look(self, now):
        return lambda who: reply.doing(self.a, who, now)

    def tick(self, now):
        self.voice.tick(now)
        self.watch(now)
        h = self.a.house
        if self.store.due(now):
            self.save()
        if self.pending and now - self.pending["at"] > 90:
            self.heard(self.pending["token"], None, "生成超时")
        if not h.guest:
            return
        if h.guest.leaving:
            if not h.guest.path:
                h.guest = None
            return
        if not self.a.data:
            return
        self.gather(now)
        if h.scene or h.quiet:
            self.seen = now
        self.greet(now)
        if not self.pending and self.owed() and self.around():
            self.respond(now)
        if now - self.seen > QUIET:
            self.leave(bye=True)
        shown = tuple(self.around()), self.absent(), self.note, h.guest and bool(h.guest.path), bool(h.scene), h.quiet
        if shown != self.shown:
            self.shown = shown
            self.redraw()

    def greet(self, now):
        """人到了就招呼，用写好的话，不等模型。"""
        h = self.a.house
        if self.greeted or h.guest.path or h.scene or h.quiet:
            return
        here = [w for w in self.around() if h.people[w].held == "company" and not h.people[w].path]
        if not here or len(here) < len(self.around()) and now - self.sat < 12:
            return
        self.greeted = True
        if self.talk["said"]:  # 刚才那段接着聊，或者主人已经先开口了
            return
        self.speak(here[0], self.rng.choice(GREET[here[0]][hours(now)]), now)
        old = self.remember(now)
        if len(here) > 1:
            self.speak(here[1], f"上回你说「{old}」，我还记得。" if old else self.rng.choice(GREET[here[1]][hours(now)]), now)
        self.redraw()

    def remember(self, now):
        """上一段里主人的一句原话，只引原句，一段只提一次。难过的事不主动提。"""
        last = next((t for t in reversed(self.talks) if not t.get("solo") and t is not self.talk and any(w == "owner" for w, _, _ in t["said"])), None)
        if not last or last["quoted"] or now - last["end"] > 14 * 86400:
            return ""
        last["quoted"] = True
        self.save()
        lines = [s for w, s, _ in last["said"] if w == "owner" and 4 <= len(s) <= 18 and reply.mood(s) in ("plain", "good")]
        if any(reply.hurt(s) for w, s, _ in last["said"] if w == "owner"):
            return ""
        return lines[-1].rstrip("。！？～.!?") if lines else ""

    def quotes(self, now, days=30):
        """主人在客厅说过的原话 [(时间, 话)]，新的在前。给别的部件用，只能照原样引。难过的话不拿出来提。"""
        return [(at, s) for t in reversed(self.talks) if not t.get("solo") for w, s, at in reversed(t["said"])
                if w == "owner" and now - at < days * 86400 and not reply.hurt(s) and reply.mood(s) not in ("sad", "nervous")]

    def mine(self):
        """这一段里主人说过的话。"""
        return [s for w, s, _ in self.talk["said"] if w == "owner"] if self.talk else []

    # ----- 说话 -----

    def save(self):
        return self.store.save({"v": 1, "talks": self.talks, "desk": self.desk, "friends": self.friends.rows,
                                "display": self.friends.display, "toy": self.friends.toy, "kitty": self.kitty.row,
                                "daily": self.daily, "invited": self.invited})

    def write(self, who, text, now, talk=None):
        talk = talk or self.talk
        talk["said"].append([who, text, now])
        del talk["said"][:-LINES]
        talk["end"] = now
        if not any(t is talk for t in self.talks):
            if who != "owner":  # 只打了招呼、主人没开口的不占地方
                return
            self.talks = [*self.talks, talk][-KEEP:]
        self.save()

    def speak(self, who, text, now, talk=None):
        self.write(who, text, now, talk)
        if (talk is None or talk is self.talk) and self.a.house.guest and not any(map(reply.hurt, self.mine()[-6:])):  # 说到伤害自己，只写在窗口里，不在房间里冒出来
            self.voice.add(who, text, now)

    def say(self, text, now=None):
        """主人说一句。没坐下就先坐下。"""
        now, text = now or time.time(), reply.tidy(text, LIMIT)
        if not text:
            return False
        self.sit(now)
        self.voice.stop()  # 主人开口，前面没冒完的就不冒了
        self.speak("owner", text, now)
        self.seen, self.greeted, self.note = now, True, ""
        self.respond(now)
        self.redraw()
        return True

    def owed(self):
        """主人说完还没人接。"""
        return bool(self.talk and self.talk["said"] and self.talk["said"][-1][0] == "owner")

    def respond(self, now):
        if self.pending or not self.owed():
            return
        crew, text = self.around(), self.talk["said"][-1][1]
        if not crew and reply.hurt(text):  # 这句话不能没人接
            crew = [self.solo or "claude"]
        if not crew:
            return
        named = reply.called(text)
        cast = [w for w in named if w in crew][:2]
        away = [w for w in named if w not in crew]
        miss = ""
        if away and not cast:
            self.note = miss = f"{NAMES[away[0]]} 没在这儿，" + ("先忙着呢。" if self.a.house.people[away[0]].state == "busy" else "先听听别人怎么说。")
        if not cast:
            crew = sorted(crew, key=self.spoke)
            two = len(crew) > 1 and (any(w in text for w in ("大家", "你们", "都")) or self.rng.random() < .4)
            cast = crew[:1 + two]
        if reply.mood(text) in reply.ONE or any(map(reply.hurt, self.mine()[-7:-1])):  # 办不了的、难过的，一个人好好回就够了
            cast = cast[:1]
        self.pending = dict(talk=self.talk, cast=cast, text=text, upto=self.talk["said"][-1], got=[], miss=miss)
        self.ask(now)

    def ask(self, now):
        """请排在最前面的那位接话。两个人接就一个说完再请下一个，后一个能听到前一个说了什么。"""
        one = self.pending
        who, text, said, got = one["cast"][0], one["text"], one["talk"]["said"], one["got"]
        self.token += 1
        token = self.token
        one.update(token=token, at=now)
        rows = said[:next(i for i, r in enumerate(said) if r is one["upto"])]
        before, others = [s for w, s, _ in rows[-6:] if w == "owner"], [s for w, s, _ in rows if w != "owner"][-8:]
        ready = reply.written(who, text, before, [*others, *(s for _, s in got)], not got, self.look(now), reply.language(self.a))
        if ready:
            return self.heard(token, [(who, ready)], "")
        last = max((i for i, r in enumerate(rows) if r[0] == "owner"), default=0)  # 小人的话只带最近一轮，带多了会围着一碗粥转
        talk = [(w, s) for i, (w, s, _) in enumerate(rows) if i >= len(rows) - 6 and (w == "owner" or i > last)]
        ask, read = reply.request(self.a, who, text, now, talk, got, [*others[-3:], *(s for _, s in got)], " ".join([*before, text]), others)
        self.a.ask((who,), ask, read, reply.MAX, lambda lines, why: self.heard(token, lines, why))

    def heard(self, token, lines, why):
        """模型回来了。没写成就用写好的话，并说明原因。起身后才回来的也记下，只是不再冒泡。"""
        one = self.pending
        if not one or token != one["token"]:
            return
        now, talk, who = time.time(), one["talk"], one["cast"].pop(0)
        self.note = one["miss"] or ("" if lines else f"{reply.reason(why)}，这句是写好的回答。")
        text = lines[0][1] if lines else reply.canned(who, one["text"], [s for _, s, _ in talk["said"][-12:]])
        self.friends.add(who, "chat", now)
        self.speak(who, text, now, talk)
        one["got"].append((who, text))
        at = next((i for i, r in enumerate(talk["said"]) if r is one["upto"]), -1)
        fresh = [r for r in talk["said"][at + 1:] if r[0] == "owner"]
        here = self.seated and talk is self.talk
        one["cast"] = [w for w in one["cast"] if w in self.around()] if lines and here and not fresh else []
        if one["cast"]:
            self.ask(now)
        else:
            self.pending = None
            if fresh and here:  # 等的时候主人又说了一句，把它挪到后面再接
                talk["said"][:] = [r for r in talk["said"] if not any(r is f for f in fresh)] + fresh
                self.save()
                self.respond(now)
        self.redraw()

    # ----- 一起做的事 -----

    def play(self, kind):
        """从客厅里开一场。返回没开成的原因，开成了是空的。"""
        a, h, now = self.a, self.a.house, time.time()
        self.sit(now)
        self.seen = now
        if h.quiet:
            return "陪读中，到点了再一起玩。"
        if h.scene:
            return "他们正在聚会，散了再来。"
        if a.chat_blocked():
            return a.chat_why()
        pair = tuple(self.around())
        if len(pair) < 2:
            return "得有两位空着才行，等他们忙完吧。"
        if kind == "show":  # 今晚放哪一集由剧场定，没有剧场就是普通电影
            why = a.social.begin(h, now, "movie", pair, a.settings["cameos"])
        else:
            why = a.social.begin(h, now, kind, pair, a.settings["cameos"], intent="主人想一起" + ("拼图" if kind == "puzzle" else "喝咖啡"))
        if why:
            return why
        self.voice.stop()
        if kind in ("coffee", "puzzle"):
            self.game = h.scene
        a.notice_end, a.chat_idx = 0, 0
        a.sync_chat(now, None)
        return ""

    def done(self, entry, cut):
        # 只认主人亲自发起、且一直坐到活动结束的这一场。
        if self.game is not None and self.game is self.a.house.scene:
            self.game = None
            if not cut and self.seated:
                for who in entry["cast"]:
                    self.friends.add(who, "play", entry["finished"])
                self.save()

    def dress(self, part, value):
        """换装。外观存进设置，坐着时马上换上。"""
        now = dict(zip(owner_art.PARTS, owner_art.look(self.a.settings.get("owner_look"))))
        self.a.settings["owner_look"] = {**now, part: value}
        self.a.save_settings()
        if self.a.house.owner:
            self.a.house.owner.look = owner_art.look(self.a.settings["owner_look"])
        self.redraw()

    # ----- 给主人看 -----

    def items(self, now):
        g, theme = self.a.house.guest, self.a.house.layout[0]
        empty = not (g and not g.path and not g.leaving)
        return (("seat", (theme, empty), lambda: owner_art.chair(theme, empty), 146, 67, "lounge"),)

    def open(self, spot=""):
        from src.activities.seat_ui import Lounge
        self.sit()
        self.show(lambda: Lounge(self))

    def close(self):
        self.token += 1
        self.pending = None
        self.voice.stop()
        if self.store.failed:  # 每说一句都存过，这里只补没存上的
            self.save()
