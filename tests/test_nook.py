"""小屋里的东西：登记、点击、计时、消息和本地模型排队。不启动模型，不碰真实存档。"""
import re
import time
import tkinter as tk
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.art import art
from src.core import hearth
from src.core import nook
from src.ui import nook_ui
from tests.hut import Room, words


class Fake(nook.Part):
    key, label, spots = "fake", "试一试", (("fake", 150, 85, 10, 10, "试一试"),)

    def __init__(self, app):
        super().__init__(app)
        self.log = []

    def tick(self, now):
        self.log.append("tick")

    def done(self, entry, cut):
        self.log.append((entry["kind"], cut))

    def items(self, now):
        return [("fake", "a", lambda: art.Pixels(4, 4, "#ff0000"), 150, 85, "lounge")]

    def news(self, now):
        return "试", "#ffffff", lambda: self.log.append("news"), "有一句话", True

    def open(self, spot=""):
        self.log.append(("open", spot))


class Base(Room):
    def put(self, hut, part):
        hut.nook = {"fake": part}
        hut.house.spots = part.spots
        return part

    def at(self, view, x, y):
        return SimpleNamespace(x=x * view.zoom, y=y * view.zoom)


class Registry(Base):
    def test_every_part_is_listed_and_clickable(self):
        hut = self.open(mini=True)
        self.assertEqual(list(hut.nook), [m for m, _ in nook.PARTS])
        view = hut.views[0]
        for p in hut.house.people.values():
            p.x, p.y = 60, 170  # 让开，免得挡在前面
        for part in hut.nook.values():
            self.assertTrue(part.label)
            for name, x, y, w, h, text in part.spots:
                with self.subTest(name):
                    self.assertEqual(view.hit(self.at(view, x + w / 2, y + h / 2)), name)
                    self.assertIs(hut.nook_spot(name), part)
                    self.assertTrue(text)

    def test_menus_hold_every_part(self):
        hut = self.open(mini=False)
        hut.update()
        menu = hut.more_menu()
        labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1) if menu.type(i) != "separator"]
        self.assertIn("小屋里的东西", labels)
        sub = menu.nametowidget(menu.entrycget(labels.index("小屋里的东西") + sum(
            menu.type(i) == "separator" for i in range(menu.index("小屋里的东西"))), "menu"))
        self.assertEqual([sub.entrycget(i, "label") for i in range(sub.index("end") + 1)], [p.label for p in hut.nook.values() if p.key != "guide"])
        self.assertIn(hut.nook["guide"].label, labels)  # 导览放在外面，一眼看得到

    def test_click_opens_the_part_and_hover_names_it(self):
        hut = self.open(mini=True)
        hut.update()
        part, view = self.put(hut, Fake(hut)), hut.views[0]
        hut.poke(self.at(view, 155, 90))
        self.assertIn(("open", "fake"), part.log)
        view.name_spot("fake")
        self.assertIn("试一试", [view.cv.itemcget(i, "text") for i in view.cv.find_withtag("spot") if view.cv.type(i) == "text"])
        view.name_spot(None)
        self.assertFalse(view.cv.find_withtag("spot"))


class Life(Base):
    def test_tick_draws_items_and_reports_news(self):
        for mini in (True,):
            hut = self.open(mini=mini)
            hut.update()
            part = self.put(hut, Fake(hut))
            now = time.time()
            hut.nook_tick(now)
            self.assertIn("tick", part.log)
            hut.views[0].draw(now)
            self.assertIn("extra-fake", hut.views[0].items)
            hut.draw_banner(now)
            self.assertIn("有一句话", " ".join(words(hut.root)))
            hut.banner_targets[-1][-1]()
            self.assertIn("news", part.log)
            hut.tell("临时消息")  # 刚发生的事先说
            self.assertNotIn("有一句话", " ".join(words(hut.root)))

    def test_news_reaches_the_big_window(self):
        hut = self.open(mini=False)
        hut.update()
        part = self.put(hut, Fake(hut))
        hut.nook_tick(time.time())
        hut.draw_banner(time.time())
        self.assertIn("有一句话", " ".join(words(hut.root)))
        hut.banner_targets[-1][-1]()
        self.assertIn("news", part.log)

    def test_one_broken_part_does_not_stop_the_rest(self):
        hut = self.open(mini=True)
        good, bad = Fake(hut), Fake(hut)
        bad.tick = bad.items = bad.news = bad.close = mock.Mock(side_effect=ValueError("坏了"))
        hut.nook = {"bad": bad, "good": good}
        for _ in range(3):
            hut.nook_tick(time.time())
        self.assertEqual(good.log.count("tick"), 3)
        self.assertEqual(len(hut.house.extras), 1)
        self.assertEqual(hut.nook_seen[3], "有一句话")
        hut.close_nook()
        log = Path(self.home, "error.log").read_text(encoding="utf-8")
        self.assertEqual(log.count("坏了"), 4)  # 四处各记一次，不重复写

    def test_parts_hear_when_a_scene_ends(self):
        hut = self.open(mini=True)
        hut.update()
        part = self.put(hut, Fake(hut))
        now = time.time()
        hut.social.mode = "关闭"
        self.assertEqual(hut.social.begin(hut.house, now, "chat", ("claude", "gpt")), "")
        hut.house.scene.index = 0
        hut.social.end(hut.house, now + 5, "日常", True)
        self.assertEqual(part.log, [("chat", True)])

    def test_quiet_time_holds_parties_and_adventures(self):
        hut = self.open(mini=True)
        hut.update()
        hut.social.delay = 0
        hut.house.quiet = True
        now = time.time()
        for i in range(30):
            hut.social_tick(now + i)
        self.assertIsNone(hut.house.scene)
        self.assertTrue(hut.blocked())


class Model(Base):
    def test_one_model_at_a_time_and_scene_goes_first(self):
        hut = self.open(mini=True)
        hut.social.mode = "智能"
        jobs, said = [], []

        def job(root, cast, script, mode, background=False, reader=None, limit=None):
            jobs.append(SimpleNamespace(done=False, lines=None, note="本地生成中", cancel=mock.Mock(), limit=limit))
            return jobs[-1]
        with mock.patch.object(hearth, "available", return_value=["4B"]), mock.patch.object(hearth, "Job", job), \
                mock.patch.object(hearth, "power_guard", return_value=""):
            hut.house.scene = SimpleNamespace(job=SimpleNamespace(done=False))
            hut.ask(("muse",), ("", "", "", ()), None, 60, lambda r, why: said.append((r, why)))
            self.assertEqual(jobs, [])  # 聚会正在生成，先等
            hut.house.scene = None
            hut.ask(("gpt",), ("", "", "", ()), None, 60, lambda r, why: said.append((r, why)))
            self.assertEqual(len(jobs), 1)
            self.assertTrue(hut.asking)
            hut.nook_model(0)
            self.assertEqual(len(jobs), 1)
            jobs[0].lines, jobs[0].done = [("muse", "好。")], True
            hut.nook_model(0)
            self.assertEqual(said, [([("muse", "好。")], "")])
            hut.nook_model(0)
            jobs[1].note, jobs[1].done = "显卡正忙", True
            hut.nook_model(0)
            self.assertEqual(said[1], (None, "显卡正忙"))
        self.assertFalse(hut.asking)

    def asked(self):
        """问一句，返回 (小屋, 起过的模型, 收到的回音, 再问一句)。"""
        hut = self.open(mini=True)
        hut.social.mode, jobs, said = "智能", [], []

        def job(root, cast, script, mode, background=False, reader=None, limit=None):
            jobs.append(SimpleNamespace(done=False, lines=None, note="本地生成中", cancel=mock.Mock(), background=background))
            return jobs[-1]
        for p in (mock.patch.object(hearth, "available", return_value=["4B"]), mock.patch.object(hearth, "Job", job)):
            p.start()
            self.addCleanup(p.stop)
        return hut, jobs, said, lambda: hut.ask(("muse",), ("", "", "", ()), None, 60, lambda r, why: said.append((r, why)))

    def test_a_reply_gives_way_when_the_plug_is_pulled(self):
        hut, jobs, said, ask = self.asked()
        with mock.patch.object(hearth, "power_guard", return_value="") as guard:
            ask()
            hut.nook_model(100)
            self.assertEqual(said, [])
            guard.return_value = "电池模式"
            hut.nook_model(100.1)  # 一秒只查一次
            self.assertEqual(said, [])
            hut.nook_model(101)
        jobs[0].cancel.assert_called_once()
        self.assertEqual(said, [(None, "电池模式")])
        self.assertFalse(hut.asking)

    def test_minimised_replies_follow_the_background_setting(self):
        hut, jobs, said, ask = self.asked()
        now = time.time()
        with mock.patch.object(hearth, "power_guard", return_value=""), mock.patch.object(hut.root, "state", return_value="iconic"):
            for mode, why in (("轻量", "后台轻量"), ("暂停", "后台已暂停")):
                hut.social.background = mode
                ask()
                self.assertEqual((jobs, said.pop()), ([], (None, why)))
            hut.social.background = "节能"
            ask()
            self.assertTrue(jobs[0].background)
            hut.social.background = "暂停"  # 写到一半换了设置也停
            hut.nook_model(now)
            jobs[0].cancel.assert_called_once()
            self.assertEqual(said.pop(), (None, "后台已暂停"))
            hut.social.background = "节能"
            ask()
            self.assertEqual((len(jobs), said.pop()), (1, (None, "后台节能间隔")))  # 十分钟一次
            hut.social.next_inference = 0
            ask()
            self.assertEqual(len(jobs), 2)

    def test_model_switched_off_says_so(self):
        hut = self.open(mini=True)
        hut.social.mode, said = "关闭", []
        hut.ask(("muse",), ("", "", "", ()), None, 60, lambda r, why: said.append((r, why)))
        self.assertEqual(said, [(None, "本地聊天已关闭")])


class Board(nook_ui.Sheet):
    title, H = "试一试", 300

    def paint(self):
        self.head("试一试", "说明")
        self.wrap(17, 60, "这是一段会自动折行的话，" * 6, 480)
        self.entry("say", 17, 200, 300, limit=5)
        self.box("body", 17, 240, 480, 50, "第一版" if not self.message else "第二版", readonly=True)
        self.button(340, 202, 80, "发送", lambda: self.say("好"))


class Sheets(Base):
    def test_redraw_keeps_what_was_typed(self):
        hut = self.open(mini=True)
        part = Fake(hut)
        s = part.show(lambda: Board(part))
        s.top.withdraw()
        s.fields["say"].insert(0, "打一半")
        s.pool[0].invoke()
        self.assertEqual(s.value("say"), "打一半")
        self.assertEqual(s.value("body"), "第二版")
        self.assertIs(part.show(lambda: self.fail("只开一个")), s)
        self.check_layout(hut, "底子", s.cv)
        s.fields["say"].insert("end", "太长放不下")  # 超过上限，收到放满为止
        s.top.update()
        self.assertEqual(s.value("say"), "打一半太长")
        s.close()
        self.assertIsNone(part.win)

    def test_lines_keep_words_whole(self):
        hut = self.open(mini=True)
        part = Fake(hut)
        page = part.show(lambda: Board(part))
        page.top.withdraw()
        s = "话最少的是 Claude，一周说了 75 句，DEMO0154 练了 3 次，v10.3 也在。" * 3
        for width in range(90, 470, 9):
            rows = page.lines(s, width)
            self.assertEqual("".join(rows).replace(" ", ""), s.replace(" ", ""))
            for a, b in zip(rows, rows[1:]):
                self.assertFalse(re.search("[A-Za-z0-9.]$", a) and re.match("[A-Za-z0-9.]", b), (width, a, b))
        self.assertEqual("".join(page.lines("x" * 300, 100)), "x" * 300)  # 比一行还长的词只好拆开
