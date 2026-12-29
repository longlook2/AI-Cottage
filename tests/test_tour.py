"""进屋后 Muse 带着走一圈：五步，点了指着的东西就算做完。带路时小人先不自己开场，以后能重看。"""
import json
import time
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import app
import dock
import tour
from tests.hut import Room, words
from translations import CJK, LANGUAGES, language, pack


def flat(text):
    return "".join(text.split())


class Tour(Room):
    def buttons(self, hut):
        def look(w):
            for c in w.winfo_children():
                if isinstance(c, tk.Button):
                    yield c
                yield from look(c)
        return {b["text"]: b for b in look(hut.tour.card)}

    def press(self, hut, text):
        self.buttons(hut)[text].invoke()

    def said(self, hut):
        return "".join("".join(words(hut.tour.card)).split())  # 折了行，比的时候不看空白

    def test_no_tour_unless_asked(self):
        for wrong in ({}, {"tour": False}, {"tour": "yes"}):
            with patch.object(app.App, "build"):
                Path(self.home, "settings.json").write_text(json.dumps({"monitor": False, **wrong}), encoding="utf-8")
                hut = app.App(self.home)
            self.assertIsNone(hut.tour)
            hut.root.destroy()

    def test_five_steps_once(self):
        hut = self.open(tour=True, monitor=False)
        self.assertNotIn("tour", json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8")))
        for n, name in enumerate(tour.STEPS):
            self.assertEqual(hut.tour.step, name)
            self.assertIn(flat(tour.ASK["cards off" if name == "cards" else name]), self.said(hut))
            self.assertIn(f"{n + 1}/5", self.said(hut))
            self.press(hut, "下一步" if n < 4 else "知道了")
        self.assertIsNone(hut.tour)
        self.assertFalse([w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel)])

    def test_skip_and_escape(self):
        hut = self.open(tour=True, monitor=False)
        self.press(hut, "跳过引导")
        self.assertIsNone(hut.tour)
        self.assertFalse([w for w in hut.ui.winfo_children() if isinstance(w, tk.Frame)])  # 圈也收走
        hut.root.event_generate("<Configure>")  # 收了以后窗口再动也没事
        hut.root.update()

    def test_doing_it_completes_the_step(self):
        """点了指着的东西就算做完，换一句怎么用。点别的不算。"""
        hut = self.open(tour=True, monitor=False)
        hut.nook_open(hut.nook["seat"], "seat")
        self.assertFalse(hut.tour.done)  # 还在第一步
        hut.nook["seat"].win.close()
        for name, act in (("cards", hut.open_setup), ("seat", lambda: hut.nook_open(hut.nook["seat"], "seat")), ("life", hut.open_studio)):
            self.assertEqual((hut.tour.step, hut.tour.done), (name, False))
            self.assertTrue(hut.tour.rings)
            act()
            self.assertTrue(hut.tour.done, name)
            self.assertFalse(hut.tour.rings, name)
            self.assertIn(flat(tour.DONE["cards off" if name == "cards" else name]), self.said(hut))
            hut.tour.next()
        hut.tour.next()
        self.press(hut, "打开导览")
        self.assertTrue(hut.nook["guide"].win and hut.tour.done)
        self.press(hut, "知道了")
        self.assertIsNone(hut.tour)

    def test_cards_when_reading_is_on(self):
        hut = self.open(tour=True, monitor=True)
        self.assertIn(flat(tour.ASK["cards"]), self.said(hut))
        x, y, w, h = hut.tour.target()
        hut.tour.touch(SimpleNamespace(x=x - 5, y=y + 5))
        self.assertFalse(hut.tour.done)
        hut.tour.touch(SimpleNamespace(x=x + w // 2, y=y + h // 2))
        self.assertTrue(hut.tour.done)
        self.assertIn(flat(tour.DONE["cards"]), self.said(hut))

    def test_rings_what_you_can_click(self):
        """圈住的地方点下去，真的能坐下、能去设置。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        hut.show()
        x, y, w, h = hut.tour.target()
        a, b, c, d = hut.ui.bbox(hut.ui.find_withtag("setup")[0])
        edge = hut.px(4)  # 圈比指着的地方大一点
        self.assertTrue(x - edge <= a and y - edge <= b and c <= x + w + edge and d <= y + h + edge, ((x, y, w, h), (a, b, c, d)))
        hut.tour.next()
        x, y, w, h = hut.tour.target()
        view = hut.views[0]
        left = int(hut.ui["width"]) // 2 - app.W * hut.zoom // 2
        hut.house.people.clear()
        self.assertEqual(view.hit(SimpleNamespace(x=x + w // 2 - left, y=y + h // 2 - hut.px(74) - hut.band)), "seat")
        self.assertIn("点小沙发，坐进客厅聊天", app.TIPS["claude"])

    def test_stays_on_screen_in_every_language(self):
        """卡片不出屏幕，不压住指着的地方。每种语言都写全。"""
        for usage in (False, True):
            self.doCleanups()
            self.setUp()
            hut = self.open(tour=True, monitor=usage)
            for code in LANGUAGES:
                if language(hut) != code:
                    hut.speak(code)
                for name in tour.STEPS:
                    for done in (False, True):
                        t = hut.tour
                        t.left, t.done = list(tour.STEPS[tour.STEPS.index(name):]), done
                        t.draw()
                        w, h, where = t.card.winfo_reqwidth(), t.card.winfo_reqheight(), (code, name, done)
                        x, y = t.near(w, h)
                        self.assertTrue(x >= 0 and y >= 0 and x + w <= int(hut.ui["width"]) and y + h <= int(hut.ui["height"]), where)
                        if not done:
                            self.assertEqual(tour.over((x, y, w, h), t.box), 0, where)
                        at = [int(n) for n in t.card.geometry().replace("x", "+").split("+")[2:]]
                        self.assertEqual(at, dock.clamp(*at, w, h, dock.screen(at[0] + w // 2, at[1] + h // 2)[1]), where)
                        if code not in ("zh", "ja"):
                            self.assertIsNone(CJK.search(self.said(hut).replace("语言/", "")), where)
        for code in LANGUAGES:
            if code != "zh":
                for text in (*tour.ASK.values(), *tour.DONE.values(), "下一步", "知道了", "跳过引导", "回大窗", "打开导览", "重看引导"):
                    self.assertNotEqual(pack(code).translate(text), text, code)

    def test_going_small_and_back(self):
        """收成小窗也接着带路，说清楚怎么回来。回来后走下一步。"""
        hut = self.open(tour=True, monitor=False)
        for _ in range(3):
            hut.tour.next()
        self.assertEqual(hut.tour.step, "mini")
        hut.toggle_mini()
        self.assertIn(flat(tour.DONE["mini"]), self.said(hut))
        self.assertIn("4/5", self.said(hut))
        self.press(hut, "回大窗")
        self.assertFalse(hut.settings["mini"])
        self.assertEqual((hut.tour.step, hut.tour.done), ("guide", False))
        self.assertIn(flat(tour.ASK["guide"]), self.said(hut))

    def test_going_small_early(self):
        """第二步就点了小窗：回来接着第二步，小窗那步不再讲。"""
        hut = self.open(tour=True, monitor=False)
        hut.tour.next()
        hut.toggle_mini()
        self.assertIn(flat(tour.DONE["mini"]), self.said(hut))
        hut.toggle_mini()
        self.assertEqual(hut.tour.left, ["seat", "life", "guide"])
        for _ in range(3):
            hut.tour.next()
        self.assertIsNone(hut.tour)

    def test_nothing_interrupts(self):
        """带路时小人不聚会，不出奇遇，导览的横幅也不出声。十分钟没人理就照常过日子。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        now = time.time()
        self.assertTrue(hut.touring(now))
        for seen in (True, False):
            with patch.object(hut.social, "tick") as tick, patch.object(hut.moments, "tick", return_value=None) as event:
                hut.social_tick(now)
                hut.tick_moments(now)
            self.assertEqual(bool(tick.call_args.args[5]), seen)
            self.assertEqual(bool(event.call_args.kwargs["blocked"]), seen)
            self.assertIsNone(hut.nook["guide"].news(now)) if seen else None
            now += tour.PATIENCE + 1
        self.assertIsNotNone(hut.tour)
        hut.tour.stop()
        self.assertFalse(hut.touring(time.time()))

    def test_replay_from_the_menu(self):
        """错过了也能重看：「更多 → 重看引导」先看介绍，再走一圈。"""
        import intro
        hut = self.open(monitor=False)
        self.assertIsNone(hut.tour)
        with patch.object(app.Menu, "tk_popup"), patch.object(app.Menu, "add_command", autospec=True, side_effect=app.Menu.add_command) as add:
            hut.more_menu()
        rows = {c.kwargs.get("label"): c.kwargs.get("command") for c in add.call_args_list}
        self.assertNotIn("填 Claude 额度", rows)
        self.assertIn("小屋导览", rows)
        with patch.object(intro.Pages, "animate"):
            rows["重看引导"]()
        page = next(w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel))
        self.assertIn("欢迎来到 AI 小屋", list(words(page)))
        page.destroy()
        hut.guide_me()
        self.assertEqual(hut.tour.step, "cards")
        first = hut.tour
        hut.guide_me()  # 走到一半又点重看，从头来，不叠两张卡片
        self.assertIsNot(hut.tour, first)
        self.assertEqual(len([w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel)]), 1)


if __name__ == "__main__":
    unittest.main()
