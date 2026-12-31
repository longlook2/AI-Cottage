"""第五把椅子：走进来、坐下、说话、一起玩、起身。模型是假的，时间自己拨。"""
import tkinter as tk
from unittest import mock

from src.art import art
from src.art import owner_art
from src.residents import reply
from src.activities import seat
from src.residents.banter import NAMES
from src.residents.house import LOOK
from tests.hut import words
from tests.live import START, Live


class Sofa(Live):
    def sit(self, *a, **k):
        self.live(*a, **k)
        s = self.hut.nook["seat"]
        s.sit()
        return s

    def settle(self, s):
        self.until(lambda: s.greeted and not self.hut.house.guest.path, 40)

    def test_walks_in_sits_and_is_greeted_without_the_model(self):
        s = self.sit()
        g = self.hut.house.guest
        self.assertEqual(g.pose(self.clock)[0], "walk")
        self.settle(s)
        self.assertEqual((g.room, g.x, g.y), seat.CHAIR)
        self.assertEqual(len(s.company), 3)
        self.assertEqual(self.jobs, [])
        said = s.talk["said"]
        self.assertTrue(1 <= len(said) <= 2 and said[0][1] in sum(seat.GREET[said[0][0]].values(), ()))
        for w in s.company:
            p = self.hut.house.people[w]
            self.assertEqual((p.room, p.x, p.y), ("lounge", LOOK[w]["sofa"], 62))
        self.assertIn(self.hut.house.guest.pose(self.clock)[0], ("sit",))
        self.assertIn("owner", self.hut.views[0].items)
        self.assertEqual(set(self.hut.house.people), set(NAMES))  # 主人不混进四个小人里

    def test_talk_goes_both_ways(self):
        s = self.sit()
        self.settle(s)
        self.says("那就早点歇着，别的明天再说。", "先喝口热水。")
        s.say("Claude，今天好累")
        self.assertEqual(self.hut.views[0].words[0], "owner")
        self.assertEqual(self.hut.house.guest.pose(self.clock)[0], "speak")
        self.assertTrue(s.pending)
        self.assertEqual(self.jobs[-1].cast, ("claude",))  # 点了名字，就由那位答
        self.until(lambda: not s.pending, 20)
        self.assertEqual(s.talk["said"][-1][:2], ["claude", "那就早点歇着，别的明天再说。"])
        self.until(lambda: self.hut.views[0].words and self.hut.views[0].words[0] == "claude", 6)
        self.assertEqual(self.hut.house.people["claude"].pose(self.clock)[0], "speak")
        s.say("谢谢")
        self.assertIn("Claude，今天好累", self.jobs[-1].script[1])  # 带上前面几句
        self.assertIn("那就早点歇着", self.jobs[-1].script[1])
        self.assertEqual([t["said"][-1][1] for t in self.saved("seat.json")["talks"]], ["谢谢"])

    def test_two_answer_a_question_to_everyone(self):
        s = self.sit()
        self.settle(s)
        self.says("我刚浇完花。", "我在看河上的船。")
        s.say("你们都喜欢看河吗")
        self.until(lambda: not s.pending, 20)
        last = s.talk["said"][-2:]
        self.assertEqual([t for _, t, _ in last], ["我刚浇完花。", "我在看河上的船。"])
        self.assertNotEqual(last[0][0], last[1][0])

    def test_what_are_you_doing_matches_the_room(self):
        """问「在干嘛」，说的就是画面里的样子，不请模型。"""
        s = self.sit()
        self.settle(s)
        h, now = self.hut.house, self.clock
        s.before = {"claude": ("water", now), "gpt": ("vinyl", now - 5000)}
        s.company = h.company = ["claude", "gpt"]
        jobs = len(self.jobs)
        s.say("Claude，你在干嘛呢")
        self.assertIn("浇花", s.talk["said"][-1][1])
        s.say("Codex在忙什么呢")
        self.assertRegex(s.talk["said"][-1][1], "陪你|坐着")
        self.assertNotIn("听唱片", s.talk["said"][-1][1])  # 隔太久的不提
        h.people["muse"].state = "busy"
        s.say("Muse在忙吗")
        self.assertRegex(s.talk["said"][-1][1], "^Muse在干活")
        self.assertEqual(len(self.jobs), jobs)
        self.says("想去。")
        s.say("Claude，你想去看海吗")
        self.assertIn("正在陪主人坐着", self.jobs[-1].script[1])
        self.until(lambda: not s.pending, 20)

    def test_old_doings_are_not_said_as_just_now(self):
        """浇完花又干了活、聚了会，坐过来就不能再说「刚才在浇花」。"""
        hut = self.live()
        s, h = hut.nook["seat"], hut.house
        p = h.people["claude"]
        for between in ("work", "party"):
            s.before = {"claude": ("water", self.clock)}
            if between == "work":
                p.state = "busy"
            else:
                hut.social.begin(h, self.clock, "chat", ("claude", "gpt"))
            s.watch(self.clock + 60)
            p.state, h.scene = "idle", None
            p.held = "company"
            self.assertEqual(reply.doing(hut, "claude", self.clock + 300)[3], "", between)
            p.held = ""

    def test_every_real_state_has_words(self):
        from src.residents import house
        hut = self.live()
        s, h = hut.nook["seat"], hut.house
        look = lambda w="gemini": reply.doing(hut, w, self.clock)
        p = h.people["gemini"]
        for act in house.LEISURE:
            p.held, p.routine, p.path, p.done = act if act in ("board", "company", "study") else "", act, [], 0
            for w in NAMES:
                for n in range(3):
                    line = reply.tell(w, look(), [reply.tell(w, look())] * n)
                    self.assertRegex(line, "^[一-鿿，。？！]+$")
                    self.assertNotRegex(line, "主人|在在|在歇着喝")
            self.assertTrue(act == "company" or reply.SAY.get(act, house.LEISURE[act])[-2:].replace("便条", "") in reply.tell("claude", look()) + "看书便条", act)
        p.held, p.routine, p.done = "", "", self.clock + 9
        self.assertEqual(look()[0], "done")
        p.done, s.back["gemini"] = 0, self.clock - 20
        self.assertEqual(look()[0], "back")
        self.assertEqual(hut.social.begin(h, self.clock, "game", ("gemini", "gpt")), "")
        self.assertEqual(look()[:3], ("with", "玩游戏", "Codex"))
        self.assertIn("Codex", reply.tell("gemini", look()))
        h.scene = None
        hut.social.history = [dict(kind="coffee", cast=["gemini", "muse"], finished=self.clock - 30, said=[], title="x", at=1)]
        p.held, p.path = "company", []
        self.assertRegex(reply.tell("gemini", look()), "刚和Muse一起喝咖啡")

    def test_walking_there_is_not_being_there(self):
        """还在路上就说正要去；刚回来的人已经在看河，就说在看河。"""
        hut = self.live()
        s, h = hut.nook["seat"], hut.house
        p, look = h.people["gemini"], lambda: reply.doing(hut, "gemini", self.clock)
        for held in ("board", "study", "company"):
            p.held = p.routine = held
            p.path = [(200, 126)]
            self.assertEqual(look()[0], "going", held)
            for w in NAMES:
                self.assertRegex(reply.tell(w, look()), "^(正|想|去|往)[^，]*(便条|看书|沙发上坐坐)")
            p.path = []
            self.assertEqual(look()[0], held)
        p.held, p.routine, s.back["gemini"] = "", "watch", self.clock - 60
        self.assertEqual(look()[:2], ("doing", "露台上看河"))
        p.path = [(200, 126)]
        self.assertEqual(look()[0], "back")

    def test_nobody_is_hidden_behind_a_friend(self):
        """聚会的人坐在沙发中间，过来陪坐的要坐两头，不能叠在一起。"""
        s = self.sit()
        self.settle(s)
        h = self.hut.house
        for cast, company in ((("muse", "gemini"), ("muse", "gemini", "gpt")), (("claude", "gpt"), ("muse", "gemini", "gpt")), (("claude", "gpt", "gemini"), ("claude", "gpt", "muse")),
                              (("gpt", "muse"), ("claude", "gpt", "muse")), (("muse", "gemini"), ("claude", "gpt", "muse"))):
            with self.subTest(cast=cast, company=company):
                h.scene, s.company, h.company = None, list(company), company
                self.assertEqual(self.hut.social.begin(h, self.clock, "chat", cast), "")
                self.run_for(12)
                self.assertTrue(h.scene)
                here = [m for m in h.people.values() if m.room == "lounge" and not m.path and (m.who in cast or m.who in s.company)]
                self.assertEqual({m.who for m in here}, {*cast, *s.company})
                for a in here:
                    for b in here:
                        self.assertTrue(a is b or abs(a.x - b.x) >= 20, f"{a.who} 和 {b.who} 叠在一起")

    def test_second_one_hears_the_first(self):
        """两个人接话是一个说完再请下一个。等第二位的时候主人又开口，就先听主人的。"""
        s = self.sit()
        self.settle(s)
        self.says("我刚浇完花。", "我在看河上的船。", "去吧，路上慢点。")
        s.say("你们都喜欢看河吗")
        first = s.pending["cast"][0]
        self.until(lambda: s.talk["said"][-1][0] == first, 20)
        self.assertEqual(len(self.jobs), 2)
        self.assertIn(f"（{NAMES[first]}说：我刚浇完花。）", self.jobs[1].script[1])
        s.say(NAMES[first] + "，我出门了")
        self.until(lambda: not s.pending and not s.owed(), 30)
        self.assertEqual([t for _, t, _ in s.talk["said"]][-3:], ["我在看河上的船。", NAMES[first] + "，我出门了", "去吧，路上慢点。"])

    def test_dark_words_are_taken_seriously(self):
        """像是想伤害自己：不问模型、不冒泡，一定有人接，后面几句也一样，以后不拿出来说。"""
        s = self.sit()
        self.settle(s)
        self.run_for(20)
        s.say("大家都在，可我不想活了")
        self.assertEqual((self.jobs, s.pending), ([], None))
        first, *more = [t for w, t, _ in s.talk["said"] if w != "owner"][-2:]
        self.assertTrue(any("116 123" in t for t in (first, *more)))
        self.assertEqual(s.voice.queue, [])
        s.say("没事，开玩笑的")
        self.assertIn(s.talk["said"][-1][1], reply.AFTER)
        self.assertEqual(self.jobs, [])
        s.leave(bye=True)
        self.assertEqual(s.talk["said"][-1][1], "我就在隔壁，想说话随时叫我。")
        self.assertNotIn("不想活", str(s.quotes(self.clock)))
        s.talk = None
        self.assertEqual(s.remember(self.clock), "")

    def test_dark_words_get_an_answer_even_when_all_are_busy(self):
        s = self.sit("busy")
        w = self.sheet(s)
        w.fields["say"].insert(0, "我不想活了")
        w.send()
        self.assertIn("116 123", s.talk["said"][-1][1])
        self.check_layout(self.hut, "求助", w.cv)

    def test_are_you_an_ai(self):
        s = self.sit()
        self.settle(s)
        s.say("你们是不是AI啊")
        a, b = s.talk["said"][-2:]
        self.assertNotEqual(a[0], b[0])
        self.assertIn(a[1], reply.CANNED[a[0]]["who"])
        self.assertIn(b[1], reply.CANNED[b[0]]["who"])
        self.assertEqual((self.jobs, s.note), ([], ""))

    def test_sad_words_are_not_handed_to_other_parts(self):
        s = self.sit()
        self.settle(s)
        self.says("在呢，你说。")
        for t in ("今天去看了展", "可是面试又没过"):
            s.say(t)
            self.until(lambda: not s.pending, 20)
        self.assertEqual([t for _, t in s.quotes(self.clock)], ["今天去看了展"])

    def test_second_line_while_waiting_is_answered_next(self):
        s = self.sit()
        self.settle(s)
        self.slow = 6
        self.says("在呢，你说。", "那就去吃碗面吧。", "去吧去吧。")
        s.say("Muse 在吗")
        self.run_for(2)
        s.say("Muse 我饿了")
        self.assertEqual(len(self.jobs), 1)
        self.until(lambda: not s.pending and not s.owed(), 30)
        self.assertEqual([t for _, t, _ in s.talk["said"]][-4:], ["Muse 在吗", "在呢，你说。", "Muse 我饿了", "那就去吃碗面吧。"])

    def test_model_trouble_falls_back_at_once_and_says_why(self):
        s = self.sit()
        self.settle(s)
        s.say("Codex 今天好累")
        self.until(lambda: not s.pending, 20)
        self.assertIn(s.talk["said"][-1][1], reply.CANNED["gpt"]["tired"])
        self.assertIn("电脑在用电池", s.note)
        self.slow = 10 ** 6  # 模型卡住
        s.say("Codex 晚安")
        self.until(lambda: not s.pending, 120)
        self.assertIn(s.talk["said"][-1][1], reply.CANNED["gpt"]["night"])

    def test_nobody_free_is_fine(self):
        s = self.sit("busy")
        w = self.sheet(s)
        self.run_for(15)
        self.assertEqual((s.around(), s.talk["said"]), ([], []))
        shown = self.words_on(s)
        self.assertIn("看看河景", shown)
        self.assertIn("Claude、Codex、Muse、Gemini 在忙", shown)
        w.fields["say"].insert(0, "今天好累")
        w.send()
        self.assertIn("话先记下了", self.words_on(s))
        self.check_layout(self.hut, "没人来", w.cv)
        self.says("那就早点歇着，别的明天再说。")
        self.turn("claude", "idle")  # 有人空下来，接上刚才那句
        self.until(lambda: s.talk["said"][-1][0] == "claude", 40)

    def test_someone_leaves_when_work_comes(self):
        s = self.sit()
        self.settle(s)
        who = s.company[0]
        self.turn(who, "busy")
        self.run_for(12)
        self.assertNotIn(who, s.company)
        self.assertNotEqual(self.hut.house.people[who].spot, "company")
        self.assertIn(NAMES[who], s.note + s.absent())
        self.assertEqual(len(s.around()), 3)  # 第四位补上
        self.says("在呢，你说。")
        s.say(f"{NAMES[who]} 在吗")
        self.assertNotIn(who, self.jobs[-1].cast)
        self.assertIn("没在这儿", s.note)
        self.until(lambda: not s.pending, 20)
        self.assertIn("没在这儿", s.note)  # 别人替他答了，也要看得出是为什么

    def test_cameos_come_and_go_back_to_bed(self):
        s = self.sit("offline", cameos=False)
        self.run_for(15)
        self.assertEqual(s.around(), [])
        self.hut.settings["cameos"] = True
        self.settle(s)
        self.assertEqual(len(s.around()), 3)
        self.run_for(10)  # 真实状态每两秒刷一次，坐着的不能被赶回床上
        w = s.company[0]
        p = self.hut.house.people[w]
        self.assertEqual((p.spot, p.y, p.pose(self.clock)[0]), ("company", 62, "sit"))
        self.assertIn("陪你坐坐", self.hut.doing(w))
        self.assertEqual(" ".join(words(self.hut.root)).count("陪你坐坐"), len([x for x in s.company if x != "muse"]))  # 卡片上也写对，Muse 的卡片写预算
        s.leave()
        self.run_for(25)
        self.assertTrue(p.asleep())

    def test_parties_hold_while_seated_then_come_back(self):
        s = self.sit()
        self.hut.social.delay = 0
        self.run_for(60)
        self.assertIsNone(self.hut.house.scene)
        self.assertTrue(self.hut.blocked())
        self.assertFalse(self.hut.house.quiet)  # quiet 只说陪读，别的部件会拿它当理由
        s.leave()
        self.run_for(15)
        self.assertIsNone(self.hut.house.guest)
        self.assertFalse(self.hut.house.reserved)
        self.hut.social.delay = 0
        self.until(lambda: self.hut.house.scene, 60)

    def test_ten_quiet_minutes_say_goodbye(self):
        s = self.sit()
        self.settle(s)
        self.says("不客气，你在就很好。")
        s.say("谢谢你们")
        self.run_for(560)
        self.assertTrue(s.seated)
        self.run_for(80)
        self.assertFalse(s.seated)
        self.assertIsNone(self.hut.house.guest)
        self.assertIn(s.talk["said"][-1][1], seat.BYE.values())
        s.say("我又来了")  # 说话就等于坐回来
        self.assertTrue(s.seated)

    def test_play_together(self):
        s = self.sit()
        self.settle(s)
        for kind, real in (("show", "movie"), ("puzzle", "puzzle"), ("coffee", "coffee")):
            with self.subTest(kind):
                self.assertEqual(s.play(kind), "")
                scene = self.hut.house.scene
                self.assertEqual(scene.kind, real)
                self.assertEqual(set(scene.cast), set(s.company))
                self.assertIn("聚会", s.play("puzzle"))
                self.says("好看吗？")
                s.say("真好看")  # 边玩边说也有人接
                self.until(lambda: not self.hut.house.scene, 200)
                self.assertTrue(s.seated)
                self.assertFalse(self.hut.social.history[0]["cut"])
                self.assertTrue(any(w != "owner" for w, _, _ in s.talk["said"][-1:]))
                self.run_for(12)
                self.assertEqual({self.hut.house.people[w].spot for w in s.company}, {"company"})
        for w in NAMES:
            self.turn(w, "busy")
        self.assertIn("两位", s.play("coffee"))

    def test_owner_holds_a_mug_over_coffee(self):
        s = self.sit()
        self.settle(s)
        s.play("coffee")
        self.until(lambda: self.hut.house.scene and self.hut.house.scene.speaking, 60)
        self.assertEqual(self.hut.house.guest.pose(self.clock)[0], "mug")

    def test_leaving_midway_loses_nothing(self):
        s = self.sit()
        w = self.sheet(s)
        self.settle(s)
        self.slow = 8
        self.says("在呢，你说。")
        s.say("Muse 在吗")
        w.close()
        self.assertFalse(s.seated)
        self.run_for(25)
        self.assertIsNone(self.hut.house.guest)
        self.assertEqual([x[1] for x in self.saved("seat.json")["talks"][-1]["said"][-2:]], ["Muse 在吗", "在呢，你说。"])
        again = seat.Seat(self.hut)
        self.assertEqual(again.talks[-1]["said"][-2][1], "Muse 在吗")
        self.assertEqual(again.quotes(self.clock)[0][1], "Muse 在吗")

    def test_quotes_only_the_exact_words(self):
        self.live()
        self.keep("seat.json", {"v": 1, "talks": [{"at": START - 90000, "end": START - 89000, "said": [["owner", "窗外有条船。", START - 89500], ["muse", "看见了！", START - 89400]]}]})
        s = self.hut.nook["seat"] = seat.Seat(self.hut)
        s.sit()
        self.settle(s)
        self.assertEqual(s.talk["said"][1][1], "上回你说「窗外有条船」，我还记得。")
        s.leave()
        self.run_for(400)
        s.sit()
        self.settle(s)
        self.assertNotIn("上回", " ".join(t for _, t, _ in s.talk["said"]))  # 一段只提一次

    def test_bad_files_do_not_stop_the_house(self):
        self.live()
        for bad in ("{坏", "[]", '{"talks": 1}', '{"talks": [null, {"at": "x", "said": []}, {"at": 5, "said": [["eve", "嗨", 5]]}, {"at": 5, "said": 3}]}'):
            self.keep("seat.json", bad)
            self.assertEqual(seat.Seat(self.hut).talks, [], bad)
        for look in (None, 3, [], {"style": 5, "hair": ["x"], "top": "没有", "extra": None}):
            self.assertEqual(owner_art.look(look), ("短发", "黑", "鹅黄", "无"))

    def test_minimise_switch_and_close_while_seated(self):
        s = self.sit()
        w = self.sheet(s)
        self.settle(s)
        self.run_for(40, step=4)  # 最小化
        self.assertTrue(s.seated)
        self.hut.toggle_mini()
        self.run_for(5)
        self.assertIn("owner", self.hut.views[0].items)
        self.hut.settings["pin"] = False
        self.hut.toggle_mini()  # 收成悬浮条，没有整间房
        self.assertTrue(self.hut.folded)
        self.says("在呢，你说。")
        s.say("Muse 在吗")
        self.until(lambda: not s.pending, 20)
        self.assertIsNone(self.hut.views[0].words)
        self.assertTrue(w.alive())
        self.hut.close_nook()
        self.assertEqual(self.saved("seat.json")["talks"][-1]["said"][-1][1], "在呢，你说。")

    def test_animation_switched_off(self):
        self.live()
        self.hut.house.still = True
        s = self.hut.nook["seat"]
        s.sit()
        self.run_for(3)
        self.assertEqual(self.hut.house.guest.x, 158)
        s.leave()
        self.assertIsNone(self.hut.house.guest)

    def test_waiting_for_the_owner_beats_everything(self):
        s = self.sit()
        self.settle(s)
        self.turn("claude", "waiting")
        self.run_for(12)
        self.assertNotIn("claude", s.company)
        self.assertEqual(self.hut.house.people["claude"].spot, "wait")
        self.assertIn("Claude 在等你处理请求", s.absent())
        self.assertIn("在等你处理请求", s.play("coffee"))

    def test_note_borrows_someone_from_the_sofa(self):
        s = self.sit()
        self.settle(s)
        who = s.company[0]
        self.says("在呢，你说。")
        n = self.hut.nook["notes"].post("在吗", who)
        self.until(lambda: n["replies"], 60)
        self.run_for(15)
        self.assertEqual(self.hut.house.people[who].spot, "company")  # 看完又坐回来


class Window(Live):
    def test_click_chair_owner_and_menu(self):
        self.live()
        hut, s = self.hut, self.hut.nook["seat"]
        for p in (*hut.house.people.values(), hut.house.cat):
            p.x, p.y, p.path = 60, 170, []
        hut.poke(self.fake_event(158, 80, hut.views[0]))
        s.win.top.withdraw()
        self.assertTrue(s.seated)
        first = s.win
        self.run_for(12)
        hut.poke(self.fake_event(158, 80, hut.views[0]))  # 点坐着的主人小人，窗口还是那一个
        s.win.top.withdraw()
        self.assertIs(s.win, first)
        s.win.close()
        self.assertFalse(s.seated)

    def entries(self, **shape):
        """从「小屋里的东西」菜单逐个点开、过两秒、关掉。"""
        self.live(**shape)
        hut, menu = self.hut, tk.Menu(self.hut.root)
        hut.nook_menu(menu, {})
        sub = menu.nametowidget(menu.entrycget(menu.index("end"), "menu"))
        names = [sub.entrycget(i, "label") for i in range(sub.index("end") + 1)]
        for key in ("notes", "seat", "focus"):
            part = hut.nook[key]
            sub.invoke(names.index(part.label))
            self.assertTrue(part.win.alive(), key)
            part.win.top.withdraw()
            self.run_for(2)
            part.win.close()
            self.assertFalse(part.win and part.win.alive(), key)

    def test_menu_opens_everything_big(self):
        self.entries(mini=False)

    def test_menu_opens_everything_mini(self):
        self.entries()

    def test_menu_opens_everything_bar(self):
        self.entries(pin=False)

    def test_old_talks_do_not_slow_the_window(self):
        """聊了二十回以后，每说一句只排眼前这两页，往前仍能翻到最早那句。"""
        hut = self.live(model=False)
        s = hut.nook["seat"]
        s.talks = [dict(at=self.clock - 90000 + i * 1000, end=self.clock - 89000 + i * 1000, quoted=True,
                        said=[[("owner", "muse")[j % 2], f"第 {i} 回第 {j} 句，今天的河水很亮", self.clock - 90000 + i * 1000 + j] for j in range(40)]) for i in range(20)]
        win = self.sheet(s)
        with mock.patch.object(win, "lines", wraps=win.lines) as laid:
            win.draw()
            self.assertLess(laid.call_count, 60)
        win.turn(999)
        self.assertIn("第 1 回第 0 句", self.words_on(s))  # 窗口里留最近二十回
        self.assertEqual(next(b for b in win.pool if b["text"] == "‹ 更早")["state"], "disabled")

    def test_long_talk_turns_pages_and_fits(self):
        self.live()
        s = self.hut.nook["seat"]
        w = self.sheet(s)
        self.run_for(20)
        for i in range(30):
            s.write("owner" if i % 2 else ("claude", "gpt", "muse", "gemini")[i % 4], "说" * (60 if i % 5 == 0 else 8), self.clock + i)
        w.draw()
        self.check_layout(self.hut, "对话最后一页", w.cv)
        newest = self.words_on(s)
        w.turn(1)
        self.check_layout(self.hut, "往前翻", w.cv)
        self.assertNotEqual(newest, self.words_on(s))
        w.turn(99)
        self.check_layout(self.hut, "最早一页", w.cv)

    def test_dressing_up_shows_at_once_and_is_kept(self):
        self.live()
        s = self.hut.nook["seat"]
        w = self.sheet(s)
        self.run_for(12)
        w.change(True)
        self.check_layout(self.hut, "换装", w.cv)
        for part, options in owner_art.PARTS.items():
            for v in options:
                s.dress(part, v)
                self.assertIn(v, self.hut.house.guest.look)
                self.hut.views[0].draw(self.clock)
        self.assertEqual(self.saved("settings.json")["owner_look"], {"style": "卷发", "hair": "酒红", "top": "粉", "extra": "帽子"})
        w.change(False)
        self.assertIn("一起做", self.words_on(s))

    def test_got_up_page_offers_the_chair_again(self):
        self.live()
        s = self.hut.nook["seat"]
        w = self.sheet(s)
        self.run_for(12)
        w.fields["say"].insert(0, "写到一半")
        s.leave(bye=True)
        self.run_for(12)
        self.assertIn("再坐一会儿", self.words_on(s))
        self.check_layout(self.hut, "起身以后", w.cv)
        self.assertEqual(w.value("say"), "写到一半")
        w.back()
        self.assertTrue(s.seated)


class Pictures(Live):
    def test_every_look_and_pose_differs(self):
        base = owner_art.look({})
        poses = [("walk", "right", 0), ("walk", "right", 1), ("walk", "left", 0), ("walk", "up", 0), ("walk", "down", 0), ("stand", "down", 0), ("sit", "down", 0),
                 ("speak", "right", 0), ("speak", "right", 1), ("study", "down", 0), ("study", "down", 1), ("mug", "down", 0), ("mug", "down", 3)]
        shots = [owner_art.person(base, *p) for p in poses]
        self.assertEqual({(p.w, p.h) for p in shots}, {(24, 38)})
        self.assertEqual(len({bytes(p.buf) for p in shots}), len(poses))
        seen = set()
        for i, options in enumerate(owner_art.PARTS.values()):
            seen |= {bytes(owner_art.person((*base[:i], v, *base[i + 1:]), "sit").buf) for v in options}
        self.assertEqual(len(seen), 1 + sum(len(o) - 1 for o in owner_art.PARTS.values()))
        ours = {bytes(art.person(w, "sit").buf) for w in NAMES}
        self.assertFalse(ours & seen)
