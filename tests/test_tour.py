"""进屋后 Muse 带着走一圈：先点一遍顶栏，再试小窗的固定和收起，最后演习有人在等、坐小沙发。以后能重看。"""
import json
import re
import time
import tkinter as tk
import tkinter.font as tkfont
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from src.core import app
from src.ui import dock
from src.ui import doorbell
from src.ui import tour
from src.ui.nook_ui import END
from tests.hut import Room, words
from src.i18n.translations import CJK, LANGUAGES, language, pack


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

    def reach(self, hut, name):
        """单测直接定位，不能靠连按下一步跳过练习。"""
        t = hut.tour
        if t.step != name:
            if t.done:
                t.shut(t.step)
            t.calm()
            i = tour.STEPS.index(name)
            t.left = list(tour.STEPS[i:])
            t.past = [k for k in tour.STEPS[:i] if k not in ("pin", "fold")]
            t.done, t.cover = False, None
            t.draw()
            t.enter()
        return t

    def locked(self, hut):
        t = hut.tour
        step = t.step
        b = self.buttons(hut)["知道了" if step == "seat" else "下一步"]
        self.assertEqual(str(b["state"]), "disabled", step)
        self.assertNotEqual(b["bg"], tour.MINT)
        b.invoke()
        t.next()
        self.assertEqual(hut.tour.step, step)

    def press(self, hut, text):
        self.buttons(hut)[text].invoke()

    def said(self, hut):
        return "".join("".join(words(hut.tour.card)).split())  # 折了行，比的时候不看空白

    def test_toolbar_map_and_individual_tips(self):
        hut = self.open(mini=False, tour=True, monitor=False)
        hut.update()
        self.assertEqual(len(tour.TOOLS), 8)
        hut.toolbar.schedule("团队")
        self.assertIsNone(hut.toolbar.timer)  # 带路的卡片在讲，悬停说明先不出来
        hut.tour.stop()
        # 真实触发鼠标事件，保持测试窗口不可见。
        hut.root.attributes("-alpha", 0)
        hut.root.geometry("+5000+5000")
        hut.root.tk.call("wm", "deiconify", hut.root._w)
        hut.root.update()
        hints = hut.toolbar
        with patch.object(hut, "open_team") as team:
            for name, desc in tour.TOOLS.items():
                b = hut.top_buttons[name]
                b.event_generate("<Enter>")
                self.assertIsNotNone(hints.timer)
                hints.show(name)
                self.assertIn(desc, list(words(hints.tip)))
                b.event_generate("<Leave>")
                self.assertIsNone(hints.tip)
                self.assertIsNone(hints.timer)
            self.assertTrue(hut.root.bind("<F1>"))
            hut.toolbar_toggle()
            self.assertIn("打开面板不会派单", "".join(words(hints.panel)))
            hut.toolbar_close()
            self.assertIsNone(hints.panel)
            hints.schedule("团队")
            hut.toggle_mini()
            self.assertIsNone(hints.timer)
            self.assertIsNone(hut.toolbar)
            team.assert_not_called()

    def test_punctuation_stays_with_its_sentence(self):
        """卡片里的句号不能单独掉到下一行。"""
        hut = self.open(mini=False, monitor=False)
        for items in (tour.TOOLS.items(), *tour.INSIDE.values()):
            box = tour.table(hut, hut.ui, items)
            for label in box.winfo_children():
                room, face = hut.px(326 if label.grid_info()["column"] else 150), tkfont.Font(root=hut.root, font=label["font"])
                for line in label["text"].split("\n"):
                    self.assertNotIn(line[0], END, label["text"])
                    self.assertLessEqual(face.measure(line.rstrip(END)), room, line)  # 只有行尾标点能略微出格
            box.destroy()

    def test_toolbar_translations(self):
        for code in LANGUAGES:
            if code != "zh":
                for text in (*tour.TOOLS.values(), "顶栏说明"):
                    self.assertNotEqual(pack(code).translate(text), text, (text, code))

    def test_no_tour_unless_asked(self):
        for wrong in ({}, {"tour": False}, {"tour": "yes"}):
            with patch.object(app.App, "build"):
                Path(self.home, "settings.json").write_text(json.dumps({"monitor": False, **wrong}), encoding="utf-8")
                hut = app.App(self.home)
            self.assertIsNone(hut.tour)
            hut.root.destroy()

    def practise(self, hut):
        """照亮框做一下，跟主人动手一样。"""
        t, task = hut.tour, hut.tour.task
        if task == "搜咖啡":
            hut.quick.query.set(re.search(r"[「‘«“„]\s*(.+?)\s*[」’»“”]", tour.tr(hut, tour.TIPS[task]))[1])
        elif task == "冲咖啡":
            hut.quick.choose()
        elif task == "听他们聊":
            now = time.time()
            for _ in range(600):
                now += .5
                hut.house.tick(now, .5)
                hut.social_tick(now)
                if not t.listening:
                    return
            self.fail("聊不完")
        elif task == "示例任务":
            with patch.object(hut.root, "after", lambda ms, fn, *a: fn(*a)):
                t.fill()
        elif task == "换摆件":
            (x, y), (u, v) = map(hut.studio.middle, hut.studio.swap())
            hut.studio.press(SimpleNamespace(x=x, y=y))
            hut.studio.release(SimpleNamespace(x=u, y=v))
        elif t.step == "life":
            x, y, w, h = t.focus.box
            hut.studio.press(SimpleNamespace(x=x + w // 2, y=y + h // 2))
        else:
            t.control().invoke()

    def test_need_the_highlighted_action(self):
        hut = self.open(tour=True, monitor=False)
        self.assertNotIn("tour", json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8")))
        self.assertIn(flat(tour.HELLO), self.said(hut))
        for name in tour.STEPS:
            if name in ("pin", "fold"):
                continue
            self.reach(hut, name)
            self.assertIn(flat(tour.ASK.get(name) or tour.TOOLS[tour.BUTTONS[name]]), self.said(hut))
            self.assertIn(flat(tour.NAMES[name]), self.said(hut))
            self.assertIn(f"{tour.STEPS.index(name) + 1}/{len(tour.STEPS)}", self.said(hut))
            self.locked(hut)
        self.press(hut, "跳过引导")
        self.assertFalse([w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel)])

    def test_retry_if_closed(self):
        hut = self.open(tour=True, monitor=False)
        hut.quick_open()
        hut.quick.tabs[3].invoke()  # 点了别的
        hut.quick.query.set("猫")
        self.assertEqual(hut.tour.task, "搜咖啡")
        self.locked(hut)
        hut.quick.close()
        hut.root.update_idletasks()
        self.assertFalse(hut.tour.done)
        self.locked(hut)
        hut.quick_open()
        self.practise(hut)
        self.assertEqual(hut.tour.task, "冲咖啡")
        self.press(hut, "跳过引导")
        self.assertIsNone(hut.tour)
        self.assertTrue(hut.quick.top.winfo_exists())
        hut.quick.close()

    def test_card_stays_by_the_window_and_clear_of_the_target(self):
        hut = self.open(tour=True, monitor=False)
        t = self.reach(hut, "journal")
        hut.open_journal()
        for screen, left, top in [((0, 0, 1920, 1040), 250, 100), ((0, 0, 1280, 680), 320, 94),
                                  ((0, 0, 1024, 720), 390, 85), ((-1440, 0, 0, 900), -760, 120)]:
            with patch.object(dock, "screen", return_value=(screen, screen)), patch.object(t.child, "winfo_rootx", return_value=left), \
                    patch.object(t.child, "winfo_rooty", return_value=top), patch.object(t.child, "winfo_width", return_value=628), \
                    patch.object(t.child, "winfo_height", return_value=542):
                for mark in [(122, 135, 70, 30), (532, 476, 76, 30)]:
                    t.focus.box = mark
                    x, y = t.alongside(446, 180)
                    self.assertEqual([x, y], dock.clamp(x, y, 446, 180, screen))
                    self.assertFalse(tour.over((x, y, 446, 180), (left + mark[0], top + mark[1], *mark[2:])))
                    if screen[2] == 1920:
                        self.assertEqual(x, left + 628 + hut.px(14))
                        self.assertLessEqual(top, y)
                        self.assertLessEqual(y + 180, top + 542)
        t.back()

    def test_card_tracks_always_on_top(self):
        hut = self.open(tour=True, monitor=False, top=True)
        self.reach(hut, "journal")
        hut.open_journal()
        card = hut.tour.card
        card.deiconify()
        card.update_idletasks()
        self.assertTrue(card.attributes("-topmost"))
        hut.tour.back()

    def test_practice_translations(self):
        for code in LANGUAGES:
            if code != "zh":
                for tip in tour.TIPS.values():
                    self.assertNotEqual(pack(code).translate(tip), tip, (code, tip))

    def test_steps_follow_the_toolbar(self):
        hut = self.open(tour=True, monitor=False)
        row = sorted(hut.top_buttons, key=lambda k: int(hut.top_buttons[k].place_info()["x"]))
        self.assertEqual(row, list(tour.BUTTONS.values()))
        self.assertEqual(row, list(tour.TOOLS))
        self.assertEqual(tour.STEPS[:8], tuple(tour.BUTTONS))

    def test_skip_and_escape(self):
        hut = self.open(tour=True, monitor=False)
        self.press(hut, "跳过引导")
        self.assertIsNone(hut.tour)
        self.assertFalse([w for w in hut.ui.winfo_children() if isinstance(w, tk.Frame)])  # 圈也收走
        hut.root.event_generate("<Configure>")  # 收了以后窗口再动也没事
        hut.root.update()

    def test_click_look_inside_then_it_closes(self):
        """点开一样就讲里面怎么用。按「下一步」窗口自己收起，圈移到下一个按钮。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        alive = lambda w: bool(w and w.winfo_exists())
        shown = {"find": lambda: hut.quick, "chat": lambda: alive(hut.chat_win), "journal": lambda: alive(hut.journal),
                 "team": lambda: hut.team and hut.team.top, "life": lambda: hut.studio, "language": lambda: None, "more": lambda: None}
        hut.open_studio()
        self.assertFalse(hut.tour.done)  # 不是指着的那样，不算
        hut.studio.close()
        for name in tour.INSIDE:
            self.assertEqual((hut.tour.step, hut.tour.done), (name, False))
            self.assertTrue(hut.tour.rings)
            with patch.object(app.Menu, "tk_popup") as popup:
                hut.top_buttons[tour.BUTTONS[name]].invoke()
            self.assertEqual(popup.called, name in ("language", "more"))
            self.assertTrue(hut.tour.done, name)
            t = hut.tour
            for key in tour.PRACTICE.get(name, ()):
                self.assertEqual(t.task, key)
                self.assertIn(flat(key), self.said(hut).replace(t.label, key))
                self.locked(hut)
                self.assertTrue(t.focus.on)
                self.practise(hut)
            self.assertEqual(t.focus.on, name == "team")  # 团队最后还亮着分工那一块
            self.assertEqual(str(self.buttons(hut)["下一步"]["state"]), "normal")
            if name == "find":
                self.assertIsNone(hut.quick)
                self.assertIn("去冲咖啡了", self.said(hut))
                self.assertIn("brew", [p.order for p in hut.house.people.values()])
            if name == "chat":
                self.assertEqual(hut.book_view, "claude")
                self.assertEqual([len(b) for b in hut.social.memory.books.values()], [1] * 4)  # 刚才那段真的记下了
            if name == "journal":
                self.assertEqual((hut.section, hut.importing), ("学习任务", True))
            if name == "team":
                self.assertEqual((hut.team.page, hut.team.running, hut.team.lead, hut.team.saver), (0, False, "claude", False))
                self.assertIn("5 次请求", "".join(words(hut.team.top)))
            if name == "life":
                self.assertEqual((hut.studio.tab, hut.studio.draft[0]), (1, t.theme))
            self.assertFalse(hut.tour.rings, name)
            for key, detail in tour.INSIDE[name]:
                self.assertIn(flat(key), self.said(hut))
                self.assertIn(flat(detail), self.said(hut))
            if name not in ("find", "language", "more"):
                self.assertTrue(shown[name](), name)
            self.press(hut, "下一步")
            self.assertFalse(shown[name](), name)
            if name == "team":
                self.assertEqual((hut.team.lead, hut.team.saver, hut.team.draft), ("auto", True, ""))
            if name == "life":
                self.assertFalse(Path(self.home, "decor.json").exists())
        self.assertEqual(hut.tour.step, "mini")
        self.reach(hut, "seat")
        hut.nook_open(hut.nook["seat"], "seat")
        self.assertIn(flat(tour.DONE["seat"]), self.said(hut))
        self.press(hut, "打开导览")
        self.assertTrue(hut.nook["guide"].win)
        self.press(hut, "知道了")
        self.assertIsNone(hut.tour)
        self.assertTrue(hut.nook["seat"].win)  # 坐下了就接着聊，不赶人

    def test_find_coffee_in_every_language(self):
        """卡片上让打什么，打了就真的找得到。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        for hut.settings["language"] in LANGUAGES:
            hut.quick_open()
            self.practise(hut)
            self.assertEqual(hut.tour.task, "冲咖啡", hut.settings["language"])
            hut.quick.close()

    def test_sample_plans_never_reach_the_disk(self):
        """示例日程只在练习里看得见，跳过引导也马上清掉。自己导入过的就用自己的。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "journal")
        hut.open_journal()
        self.practise(hut)
        self.assertIn("示例 · 天文观测", "".join(words(hut.journal)))
        self.assertFalse(hut.agenda.items)
        self.press(hut, "跳过引导")
        self.assertIsNone(hut.sample)
        self.assertNotIn("示例", "".join(words(hut.journal)))
        self.assertFalse(Path(self.home, "agenda.json").exists())
        hut.agenda.updated = time.time()
        hut.guide_me()
        self.reach(hut, "journal")
        hut.open_journal()
        self.assertIsNone(hut.sample)

    def test_no_chat_when_someone_is_busy(self):
        """凑不齐四个人就不硬聊，直接看记忆，不会卡住。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "chat")
        hut.house.people["gpt"].state = "busy"
        hut.open_chat()
        self.assertEqual(hut.tour.tasks, ("四人一起", "角色记忆"))
        self.practise(hut)
        self.assertIn(flat(tour.NO_CHAT), self.said(hut))
        self.practise(hut)
        self.assertTrue(hut.tour.ready)

    def test_need_not_wait_for_the_chat(self):
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "chat")
        hut.open_chat()
        self.practise(hut)
        self.practise(hut)
        self.assertTrue(hut.house.scene and hut.tour.listening)
        self.locked(hut)
        self.press(hut, "不等了")
        self.assertIsNone(hut.house.scene)
        self.assertEqual(hut.tour.task, "角色记忆")

    def test_a_draft_of_your_own_is_kept(self):
        """任务框里有自己写的字，练习不碰它。跳过引导时只清示例。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        hut.open_team()
        hut.team.draft, hut.team.editor = "我自己写的", None
        hut.team.close()
        self.reach(hut, "team")
        hut.open_team()
        self.assertEqual(hut.tour.tasks, ("Claude", "标准"))
        self.practise(hut)
        self.press(hut, "跳过引导")
        self.assertEqual((hut.team.draft, hut.team.lead), ("我自己写的", "auto"))
        hut.team.change(draft="")
        hut.team.editor.delete("1.0", "end")
        hut.team.close()
        hut.guide_me()
        self.reach(hut, "team")
        hut.open_team()
        self.practise(hut)
        self.assertEqual(hut.team.editor.get("1.0", "end-1c"), tour.SAMPLE)
        self.press(hut, "跳过引导")
        self.assertEqual(hut.team.editor.get("1.0", "end-1c"), "")

    def test_closing_halfway_leaves_nothing(self):
        """练到一半自己关窗，不报错，示例和试选都清掉，重开能接着练。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        wrong = []
        hut.root.report_callback_exception = lambda *e: wrong.append(e)
        hut.open_team()
        hut.team.close()
        for name, opened, shut in (("journal", hut.open_journal, lambda: hut.journal.destroy()),
                                   ("team", hut.open_team, lambda: hut.team.close()),
                                   ("chat", hut.open_chat, lambda: hut.chat_win.destroy())):
            for count in range(1, len(tour.PRACTICE[name]) + 1):
                with self.subTest(name=name, count=count):
                    hut.guide_me()
                    self.reach(hut, name)
                    opened()
                    for _ in range(count):
                        self.practise(hut)
                    shut()
                    hut.update()
                    self.assertEqual(wrong, [])
                    self.assertEqual((hut.sample, hut.team.draft, hut.team.lead, hut.team.saver), (None, "", "auto", True))
                    self.assertIsNone(hut.tour.child)
                    if hut.house.scene:
                        hut.end_chat()
                    opened()
                    done = count == len(tour.PRACTICE[name])  # 全练完了才关的，不用再练
                    self.assertEqual((bool(hut.tour.child), hut.tour.ready), (not done, done))
                    shut()
                    hut.update()
                    self.assertEqual(wrong, [])
                    hut.tour.stop()

    def test_names_inside_are_really_there(self):
        """卡片上写的名字，窗口里真的有。"""
        hut = self.open(monitor=False)
        hut.update()
        for name, window in (("find", lambda: hut.quick.top), ("chat", lambda: hut.chat_win), ("journal", lambda: hut.journal), ("team", lambda: hut.team.top), ("life", lambda: hut.studio.top)):
            dict(find=hut.quick_open, chat=hut.open_chat, journal=hut.open_journal, team=hut.open_team, life=hut.open_studio)[name]()
            if name == "find":
                self.addCleanup(hut.quick.close)
            said = "".join(words(window()))
            for key, _ in tour.INSIDE[name]:
                if key not in ("分类", "开关"):
                    self.assertIn(key, said.replace("Ctrl + K", "Ctrl+K"), name)
        with patch.object(app.Menu, "tk_popup"), patch.object(app.Menu, "add_command", autospec=True, side_effect=app.Menu.add_command) as add, \
             patch.object(app.Menu, "add_cascade", autospec=True, side_effect=app.Menu.add_cascade) as sub:
            hut.more_menu()
        rows = {c.kwargs.get("label") for c in (*add.call_args_list, *sub.call_args_list)}
        self.assertFalse({k for k, _ in tour.INSIDE["more"]} - rows)

    def test_a_busy_team_window_stays(self):
        hut = self.open(tour=True, monitor=False)
        hut.open_team()
        hut.team.running = True
        self.reach(hut, "team")
        hut.open_team()
        self.assertFalse(hut.tour.focus.on)
        self.press(hut, "下一步")
        self.assertEqual(hut.tour.step, "life")
        self.assertTrue(hut.team.top)
        hut.team.running = False
        hut.team.close()

    def test_menus_do_not_cover_the_card(self):
        hut = self.open(tour=True, monitor=False)
        for name in ("language", "more"):
            self.reach(hut, name)
            with patch.object(app.Menu, "tk_popup"):
                hut.top_buttons[tour.BUTTONS[name]].invoke()
            t = hut.tour
            self.assertGreater(t.cover[3], 60)
            w, h = t.card.winfo_reqwidth(), t.card.winfo_reqheight()
            self.assertEqual(tour.over((*t.near(w, h), w, h), t.cover), 0, name)

    def test_rehearsal(self):
        """Codex 假装在等，点他就算学会：不碰别的程序，演完回到真实状态。"""
        for usage in (True, False):
            self.doCleanups()
            self.setUp()
            hut = self.open(tour=True, monitor=usage)
            t = self.reach(hut, "call")
            self.assertFalse(hut.preview)  # 数据还没来，不开演
            hut.update()
            hut.direct()
            self.assertTrue(t.acting)
            self.assertEqual((hut.state("gpt")[0], hut.house.calling, hut.callers()), ("waiting", ("gpt",), ()))
            self.assertEqual(doorbell.overlay.call_args.args[1], 1)  # 角标也演给人看
            self.assertFalse(t.answer("claude"))
            self.assertFalse(t.knock(200, 60))
            with patch.object(hut, "visit") as visit, patch.object(hut, "show_person") as card:
                hut.touch(None, "gpt")
            visit.assert_not_called()
            card.assert_not_called()
            self.assertTrue(t.done)
            self.assertIn(flat(tour.DONE["call" if usage else "call off"]), self.said(hut))
            self.assertEqual((hut.preview, hut.house.calling), ({}, ()))
            self.assertEqual(doorbell.overlay.call_args.args[1], 0)
            hut.direct()
            self.assertFalse(hut.preview)  # 只演一次

    def test_rehearsal_ends_however_you_leave(self):
        for leave in ("下一步", "跳过引导"):
            self.doCleanups()
            self.setUp()
            hut = self.open(tour=True, monitor=False)
            hut.update()
            self.reach(hut, "call")
            self.assertTrue(hut.preview)  # 走到这一步马上开演
            if leave == "下一步":
                hut.tour.answer("gpt")
            self.press(hut, leave)
            self.assertEqual((hut.preview, hut.house.calling), ({}, ()))
            hut.direct()
            self.assertFalse(hut.preview)

    def test_a_real_call_during_the_rehearsal(self):
        """演到一半 Codex 真的在等：点了照样去找他。"""
        hut = self.open(tour=True, monitor=True)
        hut.update()
        self.reach(hut, "call")
        hut.data["gpt"].update(state="waiting", doing=("ask", "等你回答"))
        with patch.object(hut, "visit") as visit:
            hut.touch(None, "gpt")
        visit.assert_called_once_with("gpt")
        self.assertTrue(hut.tour.done)

    def test_clicking_after_the_rehearsal_ran_out(self):
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "call")
        hut.act_out(None, "", "")
        self.assertFalse(hut.tour.acting)
        with patch.object(hut, "show_person") as card:
            hut.touch(None, "gpt")
        card.assert_called_once()
        self.assertTrue(hut.tour.done)

    def test_replay_rehearses_again(self):
        hut = self.open(monitor=False)
        hut.update()
        hut.guide_me()
        self.reach(hut, "call")
        self.assertTrue(hut.tour.acting)
        hut.tour.stop()
        self.assertFalse(hut.preview)

    def test_rings_what_you_can_click(self):
        """圈住的地方点下去，真的算数、真的能坐下、真的是快捷入口。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "call")
        view = hut.views[0]
        left = int(hut.ui["width"]) // 2 - app.W * hut.zoom // 2
        at = lambda x, y, w, h: SimpleNamespace(x=x + w // 2 - left, y=y + h // 2 - hut.px(74) - hut.band, state=0)
        for i in range(80):  # 等他走到门口
            hut.house.tick(time.time() + i * .1, .1)
        m, (x, y, w, h) = hut.house.people["gpt"], tour.CALLER
        self.assertTrue(x + 10 <= m.x <= x + w - 10 and y + 33 <= m.y <= y + h, (m.x, m.y))
        self.assertEqual(view.hit(at(*hut.tour.target())), "gpt")
        hut.poke(at(*hut.tour.target()))
        self.assertTrue(hut.tour.done)
        hut.tour.next()
        hut.house.people.clear()
        self.assertEqual(view.hit(at(*hut.tour.target())), "seat")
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
                hut.toolbar_toggle()
                hut.root.update_idletasks()
                panel = hut.toolbar.panel
                self.assertLessEqual(panel.winfo_reqheight() + hut.px(68), int(hut.ui["height"]), code)
                self.assertLessEqual(panel.winfo_reqwidth() + hut.px(24), int(hut.ui["width"]), code)
                hut.toolbar_close()
                for name in tour.STEPS:
                    if name in ("pin", "fold"):
                        continue
                    for done in (False, True)[:1 if name == "mini" else 2]:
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
                for text in (*tour.ASK.values(), *tour.DONE.values(), *(d for r in tour.INSIDE.values() for _, d in r), *tour.NAMES.values(),
                             tour.HELLO, tour.CLICK, tour.AFTER, tour.AWAY, tour.F1, "下一步", "知道了", "跳过引导", "回大窗", "打开导览", "重看引导"):
                    self.assertNotEqual(pack(code).translate(text), text, code)

    def small(self, hut):
        self.reach(hut, "mini")
        hut.top_buttons["小窗"].invoke()
        self.assertTrue(hut.settings["mini"])
        return hut.tour

    def test_pin_and_fold_in_the_small_window(self):
        """收成一条，展开，固定，再收起来，回到大窗接着演习。"""
        hut = self.open(tour=True, monitor=False, pin=False)
        hut.update()
        t = self.small(hut)
        self.assertEqual((t.step, t.done, hut.folded), ("mini", True, True))
        self.assertIn(flat(tour.DONE["mini"]), self.said(hut))
        hut.unfold()
        self.assertEqual((t.step, t.done, t.hold), ("pin", False, True))
        self.assertIn(flat(tour.ASK["pin"]), self.said(hut))
        with patch.object(hut, "inside", return_value=False):
            hut.look_away()
        self.assertFalse(hut.folded)  # 等着点图钉，不自己收回
        self.check_ring(hut, 3)
        hut.toggle_pin()
        self.assertIn(dock.MINT, {hut.topbar.itemcget(i, "fill") for i in hut.topbar.find_withtag("icon")})  # 图钉亮了
        self.assertTrue(t.done)
        self.assertFalse(t.rings)
        self.assertIn(flat(tour.DONE["pin"]), self.said(hut))
        hut.toggle_pin()  # 又点一次，回到没点的样子
        self.assertFalse(t.done)
        hut.toggle_pin()
        self.press(hut, "下一步")
        self.assertEqual((t.step, t.done), ("fold", False))
        self.check_ring(hut, 2)
        hut.fold()
        self.assertTrue(t.done)
        self.assertIn(flat(tour.DONE["fold"]), self.said(hut))
        self.press(hut, "下一步")
        self.assertFalse(hut.settings["mini"])
        self.assertEqual((t.step, t.done, t.acting), ("call", False, True))
        self.assertTrue(hut.settings["pin"])  # 主人自己固定的，留着

    def check_ring(self, hut, n):
        """圈正好围着那个按钮，中间点下去就是它。"""
        at = [(int(e.place_info()["x"]), int(e.place_info()["y"]), int(e.place_info()["width"]), int(e.place_info()["height"])) for e in hut.tour.rings]
        self.assertTrue(all(str(e.master) == str(hut.topbar) for e in hut.tour.rings))
        left, right = min(x for x, *_ in at), max(x + w for x, _, w, _ in at)
        middle = (left + right) / 2
        self.assertEqual(int((int(hut.topbar["width"]) - middle) // hut.px(28)), n)
        self.assertTrue(left >= 0 and min(y for _, y, _, _ in at) >= 0 and max(y + h for _, y, _, h in at) <= int(hut.topbar["height"]))

    def test_next_opens_the_small_window_itself(self):
        """不点那一条，按「下一步」也会展开给人看。"""
        hut = self.open(tour=True, monitor=False, pin=False)
        t = self.small(hut)
        self.press(hut, "下一步")
        self.assertEqual((t.step, hut.folded), ("pin", False))
        hut.fold()  # 没点图钉先收起来了，就教怎么展开
        self.assertIn(flat(tour.DONE["mini"]), self.said(hut))
        self.locked(hut)
        hut.unfold()
        hut.toggle_pin()
        self.press(hut, "下一步")
        self.assertEqual((t.step, hut.folded, t.done), ("fold", False, False))
        self.locked(hut)
        hut.fold()
        self.press(hut, "下一步")
        self.assertEqual((t.step, hut.settings["mini"], hut.settings["pin"]), ("call", False, True))

    def test_already_pinned(self):
        hut = self.open(tour=True, monitor=False, pin=True)
        t = self.small(hut)
        self.assertEqual((t.step, t.done, hut.folded), ("pin", True, False))

    def test_leaving_the_small_window_early(self):
        hut = self.open(tour=True, monitor=False, pin=False)
        t = self.small(hut)
        hut.toggle_mini()
        self.assertEqual(t.left, ["call", "seat"])

    def test_going_small_early(self):
        """刚开始就点了小窗：先讲小窗，回来接着讲剩下的，小窗不再讲。"""
        hut = self.open(tour=True, monitor=False, pin=False)
        t = hut.tour
        hut.quick_open()
        hut.quick.close()
        hut.toggle_mini()
        self.assertEqual((t.step, t.done), ("mini", True))
        hut.toggle_mini()
        self.assertEqual(t.left, ["find", "chat", "journal", "team", "life", "language", "more", "call", "seat"])
        hut.toggle_mini()
        self.assertTrue(t.paused)
        self.assertIn(flat(tour.AWAY), self.said(hut))
        self.press(hut, "回大窗")
        self.assertEqual((t.step, hut.settings["mini"]), ("find", False))

    def test_replay_from_the_small_window(self):
        hut = self.open(monitor=False, mini=True)
        hut.guide_me()
        self.assertEqual((hut.tour.step, hut.settings["mini"]), ("find", False))

    def test_nothing_interrupts(self):
        """带路时小人不聚会，不出奇遇，导览的横幅也不出声。十分钟没人理就照常过日子。"""
        hut = self.open(tour=True, monitor=False)
        hut.update()
        self.reach(hut, "call")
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
            if seen:
                self.assertLess(hut.preview_end, now)  # 演习也到此为止，主循环会收掉它
                hut.act_out(None, "", "")
        self.assertIsNotNone(hut.tour)
        hut.tour.stop()
        self.assertFalse(hut.touring(time.time()))

    def test_replay_from_the_menu(self):
        """错过了也能重看：「更多 → 重看引导」先看介绍，再走一圈。"""
        from src.ui import intro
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
        self.assertEqual(hut.tour.step, "find")
        first = hut.tour
        hut.guide_me()  # 走到一半又点重看，从头来，不叠两张卡片
        self.assertIsNot(hut.tour, first)
        self.assertEqual({w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel)}, {hut.tour.card, hut.tour.shade.top})
        hut.tour.stop()
        self.assertFalse([w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel)])

    def test_grey_out_all_but_the_target(self):
        """周围压灰，只有要点的地方是个洞。洞跟着步子走，点灰的地方只会闪一闪。"""
        hut = self.open(mini=False, tour=True, monitor=False, pin=False)
        t, shade = hut.tour, hut.tour.shade
        self.assertEqual(str(shade.top.attributes("-transparentcolor")), tour.HOLE)
        for name in tour.BUTTONS:
            if name == "mini":
                break
            self.reach(hut, name)
            self.assertTrue(shade.on, name)
            x, y, w, h = t.target()
            left, top, right, bottom = shade.cv.coords(shade.hole)
            self.assertTrue(left < x and top < y and right > x + w and bottom > y + h, name)
            self.assertLess((right - left) * (bottom - top), 3 * w * h, name)  # 只亮这一个
        step = t.step
        t.nudge(1)
        while t.blink:
            hut.root.after_cancel(t.blink)
            t.nudge(None, 1)
        self.assertEqual(t.step, step)
        self.assertEqual({str(r["bg"]) for r in t.rings}, {tour.GOLD})  # 闪完还是金色
        self.reach(hut, "mini")
        hut.toggle_mini()
        self.assertFalse(shade.on)  # 收成一条，没什么要压灰
        hut.unfold()
        self.assertEqual(t.step, "pin")
        self.assertTrue(shade.on)
        hut.toggle_pin()
        self.assertFalse(shade.on)
        t.next()
        self.assertTrue(shade.on)
        hut.fold()
        t.next()
        self.assertEqual(t.step, "call")
        self.assertTrue(shade.on)
        t.answer("gpt")
        t.next()
        t.did("seat")
        self.assertFalse(shade.on)  # 坐下以后整间都亮
        t.stop()
        self.assertIsNone(shade.top)

    def test_one_step_back(self):
        hut = self.open(mini=False, tour=True, monitor=False)
        hut.update()
        t = hut.tour
        self.assertNotIn("上一步", self.buttons(hut))
        self.reach(hut, "chat")
        hut.open_chat()
        self.assertTrue(t.done)
        self.press(hut, "上一步")
        self.assertFalse(hut.chat_win.winfo_exists())  # 刚打开的窗口一起收起
        self.assertEqual((t.step, t.left), ("find", list(tour.STEPS)))
        self.reach(hut, "seat")  # 一路按过去，没进小窗
        self.press(hut, "上一步")
        self.assertEqual(t.step, "call")
        self.assertTrue(t.acting)  # 退回来，Codex 再演一次
        self.press(hut, "上一步")
        self.assertFalse(t.acting)
        self.assertEqual(t.step, "mini")

    def test_new_windows_keep_off_the_top_buttons(self):
        """新窗口不压着大窗顶上那排按钮，不然得先关掉才能点别的。"""
        hut = self.open(mini=False, monitor=False)
        hut.update()
        b = hut.top_buttons["快捷入口"]
        left = hut.root.winfo_rootx() + int(b.place_info()["x"]) - b.winfo_reqwidth()
        low = hut.root.winfo_rooty() + int(b.place_info()["y"]) + b.winfo_reqheight()
        self.assertGreater(hut.below(left, 0, 400, 300), low)
        self.assertEqual(hut.below(left - 500, 3, 400, 300), 3)  # 左边没有按钮
        self.assertEqual(hut.below(left, 3, 400, hut.root.winfo_screenheight()), 3)  # 太高，挪下去会出屏幕
        hut.toggle_mini()
        self.assertEqual(hut.below(left, 3, 400, 300), 3)

    def test_menu_step_closes_what_it_opened(self):
        """在「更多」里点开的窗口，按「下一步」一起收。原来就开着的不动。"""
        hut = self.open(mini=False, tour=True, monitor=False)
        hut.update()
        t = self.reach(hut, "more")
        hut.nook_open(hut.nook["notes"])
        t.did("more")
        hut.nook_open(hut.nook["keep"])
        with patch.object(tk.Misc, "winfo_viewable", lambda w: True):
            t.next()
        self.assertTrue(hut.nook["notes"].win.alive())
        self.assertIsNone(hut.nook["keep"].win)


if __name__ == "__main__":
    unittest.main()
