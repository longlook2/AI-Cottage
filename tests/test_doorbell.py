"""点等你的人打开对应程序、任务栏角标和点小人弹出的小卡片。窗口、进程和任务栏都是假的。"""
import time
import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest import mock

from src.ui import doorbell
from src.ui import pocket
from src.ui.doorbell import pick
from src.ui.person_card import Card
from tests.hut import Room, words

LAUNCH = doorbell.launch  # 测试时会换成假的，先留住真的
PROCS = {4: (0, "explorer.exe"), 10: (4, "claude.exe"), 11: (10, "claude.exe"), 20: (4, "windowsterminal.exe"), 21: (20, "pwsh.exe"),
         22: (21, "claude.exe"), 30: (4, "chatgpt.exe"), 31: (30, "codex.exe"), 40: (4, "pwsh.exe"), 41: (40, "claude.exe"),
         50: (51, "claude.exe"), 51: (50, "node.exe")}


class Window(unittest.TestCase):
    def test_which_window_to_bring_forward(self):
        wins = [(900, 4), (100, 10), (200, 20), (300, 30), (301, 30)]
        self.assertEqual(pick("claude", PROCS, wins), 100)
        self.assertEqual(pick("claude", PROCS, wins, 11), 100)  # 桌面版会话往上一级就是桌面版
        self.assertEqual(pick("claude", PROCS, wins, 22), 200)  # 命令行会话在终端里
        self.assertEqual(pick("claude", PROCS, wins, 41), 100)  # 往上到资源管理器就停，不把它的窗口叫出来
        self.assertEqual(pick("claude", PROCS, wins, 50), 100)  # 进程编号绕成圈也不会卡住
        self.assertEqual(pick("claude", PROCS, wins, 999), 100)
        self.assertEqual(pick("gpt", PROCS, wins, handles=(301,)), 301)  # 授权框在哪个窗口就去哪个
        self.assertEqual(pick("gpt", PROCS, wins, handles=(77,)), 300)  # 授权窗口已经关了
        self.assertIsNone(pick("muse", PROCS, wins))

    def test_badge_picture(self):
        for size in (16, 20, 24, 32):
            pics = [bytes(doorbell.badge(n, size).buf) for n in (1, 2, 3, 4)]
            self.assertEqual(len(set(pics)), 4)
            self.assertEqual(pics[0][3], 0)  # 角上透明
            self.assertTrue(doorbell.icon(1))

    def test_real_lookup_is_harmless(self):
        """真的列一遍窗口和进程，只看形状，不叫任何窗口。"""
        self.assertTrue(all(h and pid for h, pid in doorbell.windows()))
        self.assertGreater(len(doorbell.processes()), 5)


class Bell(Room):
    def wait_for_me(self, hut, *who, **session):
        for k in who:
            hut.data[k].update(state="waiting", doing=("ask", "等你回答"), since=time.time() - 300)
            hut.data[k]["sessions"] = [dict(name="实验报告", state="waiting", since=time.time() - 300, helpers=[], doing=("ask", "等你回答"), size=0, **session)]
        hut.direct()

    def ready(self, **settings):
        hut = self.open(**settings)
        hut.update()
        for k in ("claude", "gpt", "muse", "gemini"):
            hut.data[k].update(state="idle", since=0)
            hut.house.people[k].state = "idle"
        hut.direct()
        return hut

    def event(self, hut, view, who):
        m = hut.house.people[who]
        return SimpleNamespace(x=m.x * view.zoom, y=(m.y - 5) * view.zoom, x_root=300, y_root=300)

    def test_click_waiting_person_goes_to_program(self):
        hut = self.ready(mini=True)
        for mini in (False, True):
            hut.toggle_mini()
            with self.subTest(mini=mini), mock.patch.object(doorbell, "windows", lambda: [(100, 10)]), \
                    mock.patch.object(doorbell, "processes", lambda: PROCS), mock.patch.object(doorbell, "front") as front:
                self.wait_for_me(hut, "claude", pid=11, desktop=True)
                hut.card_shut = "", 0
                hut.poke(self.event(hut, hut.views[0], "claude"))
                front.assert_called_once_with(100)
                self.assertIsNone(hut.person_card)
                hut.poke(self.event(hut, hut.views[0], "gpt"))  # 没在等的人弹卡片
                self.assertEqual(hut.person_card.who, "gpt")
                front.assert_called_once()

    def test_cards_and_bar_go_to_program(self):
        hut = self.ready(mini=True)
        self.wait_for_me(hut, "claude")
        with mock.patch.object(hut, "visit") as visit:
            x, y, *_ = pocket.CARDS["claude"]
            pocket.pick(hut, SimpleNamespace(x=(x + 60) * hut.scale, y=(y + 20) * hut.scale, x_root=0, y_root=0))
            visit.assert_called_once_with("claude")
            x, y, w, h = pocket.CARDS["muse"]  # 秘书栏那行写着「点这里去 Claude 处理」
            pocket.pick(hut, SimpleNamespace(x=(x + 200) * hut.scale, y=(y + h - 4) * hut.scale, x_root=0, y_root=0))
            self.assertEqual(visit.call_count, 2)
        hut.fold()
        hut.wharf_key = None
        hut.draw_banner(time.time())
        with mock.patch.object(hut, "visit") as visit:
            hut.banner_targets[-1][-1]()
            visit.assert_called_once_with("claude")
        self.wait_for_me(hut, "muse")  # 两个人在等就展开，让主人挑
        hut.wharf_key = None
        hut.draw_banner(time.time())
        with mock.patch.object(hut, "visit") as visit:
            hut.banner_targets[-1][-1]()
            visit.assert_not_called()
        self.assertFalse(hut.folded)

    def test_big_cards_can_be_clicked(self):
        hut = self.ready(mini=False)
        y = hut.cards_top() + 30
        for i, who in enumerate(("claude", "gpt", "muse", "gemini")):
            x = hut.px(24) + i * hut.step
            names = [hut.card_at(SimpleNamespace(x=x + d, y=y)) for d in (4, hut.step - hut.px(5))]
            self.assertIn(names[0], hut.data)
            self.assertIsNone(names[1])  # 两张卡片中间的空
        self.assertIsNone(hut.card_at(SimpleNamespace(x=hut.usage_x + 9, y=y)))
        self.assertIsNone(hut.card_at(SimpleNamespace(x=hut.px(40), y=hut.cards_top() - 5)))

    def test_gemini_opens_antigravity_first(self):
        """窗口开着就切过去，哪个版本在最前就去哪个。都没开就开反重力版，没装再开桌面版。"""
        procs = {10: (1, "antigravity.exe"), 20: (1, "gemini.exe"), 30: (1, "notepad.exe")}
        self.assertEqual(doorbell.pick("gemini", procs, [(3, 30), (2, 20), (1, 10)]), 2)
        self.assertEqual(doorbell.pick("gemini", procs, [(3, 30), (1, 10), (2, 20)]), 1)
        opened = []

        def start(path, missing):
            opened.append(path.split("\\")[-1])
            if opened[-1] in missing:
                raise OSError
        real = LAUNCH
        for missing, want in (((), ["com.google.antigravity"]), (("com.google.antigravity",), ["com.google.antigravity", "com.google.gemini.windows"])):
            opened.clear()
            with mock.patch.object(doorbell.os, "startfile", lambda p: start(p, missing)):
                real("gemini")
            self.assertEqual(opened, want)
        with mock.patch.object(doorbell.os, "startfile", side_effect=OSError), self.assertRaises(OSError):
            real("muse")

    def test_program_closed_or_in_terminal(self):
        hut = self.ready(mini=False)
        doorbell.launch.reset_mock()
        hut.visit("muse")
        doorbell.launch.assert_called_once_with("muse")
        self.assertIn("正在打开 Muse", hut.notice)
        with mock.patch.object(doorbell, "launch", side_effect=OSError):
            hut.visit("gemini")
        self.assertIn("开始菜单", hut.notice)
        # 命令行里的会话找不到终端时，不拿桌面版充数。
        self.wait_for_me(hut, "claude", pid=41, desktop=False)
        with mock.patch.object(doorbell, "windows", lambda: [(100, 10)]), mock.patch.object(doorbell, "processes", lambda: PROCS), \
                mock.patch.object(doorbell, "front") as front:
            hut.visit("claude")
            front.assert_not_called()
            self.assertIn("终端", hut.notice)
            self.wait_for_me(hut, "claude", pid=22, desktop=False)
            with mock.patch.object(doorbell, "windows", lambda: [(100, 10), (200, 20)]):
                hut.visit("claude")
            front.assert_called_once_with(200)

    def test_preview_never_rings(self):
        hut = self.ready(mini=False)
        doorbell.overlay.reset_mock()
        hut.act_out("claude", "waiting", "ask")
        self.assertEqual(hut.callers(), ())
        doorbell.overlay.assert_not_called()
        with mock.patch.object(hut, "visit") as visit:
            hut.touch(SimpleNamespace(x_root=300, y_root=300), "claude")
            visit.assert_not_called()

    def test_badge_appears_and_leaves(self):
        hut = self.ready(mini=False)
        doorbell.overlay.reset_mock()
        hut.mark_taskbar(1000)
        doorbell.overlay.assert_not_called()  # 没人等，不去动任务栏
        self.wait_for_me(hut, "claude")
        self.assertEqual(doorbell.overlay.call_args.args[1:], (1, "Claude 在等你"))
        at, n = hut.badge_due, doorbell.overlay.call_count
        hut.mark_taskbar(at - 1)
        self.assertEqual(doorbell.overlay.call_count, n)  # 没变化不重复挂
        hut.mark_taskbar(at)
        hut.mark_taskbar(at + 5)
        self.assertEqual(doorbell.overlay.call_count, n + 1)
        self.wait_for_me(hut, "gpt")
        self.assertEqual(doorbell.overlay.call_args.args[1], 2)
        for k in ("claude", "gpt"):
            hut.data[k].update(state="idle", sessions=[])
        hut.direct()
        self.assertEqual(doorbell.overlay.call_args.args[1:], (0, ""))
        n = doorbell.overlay.call_count
        hut.mark_taskbar(time.time() + 999)
        self.assertEqual(doorbell.overlay.call_count, n)

    def test_taskbar_failure_is_quiet(self):
        hut = self.ready(mini=False)
        with mock.patch.object(doorbell, "overlay", side_effect=OSError):
            self.wait_for_me(hut, "claude")
        self.assertEqual(hut.house.calling, ("claude",))

    # ----- 小卡片 -----

    def card(self, hut, who):
        hut.card_shut = "", 0
        hut.show_person(SimpleNamespace(x_root=300, y_root=300), who)
        return hut.person_card

    def test_card_fits_and_is_short(self):
        hut = self.ready(mini=True)
        for mini in (False, True):
            hut.toggle_mini()
            hut.settings["private"] = False
            hut.data["claude"].update(state="idle", sessions=[], since=0)
            hut.direct()
            for who in ("claude", "gpt", "muse", "gemini"):
                with self.subTest(mini=mini, who=who):
                    card = self.card(hut, who)
                    self.assertEqual(len(card.buttons), 4)
                    self.assertIn(card.view, hut.views)
                    self.assertIsNot(hut.views[0], card.view)
                    self.check_layout(hut, who, card.cv)
                    card.close()
                    self.assertNotIn(card.view, hut.views)
                    self.assertIsNone(hut.person_card)
            self.wait_for_me(hut, "claude", pid=1, desktop=True)
            card = self.card(hut, "claude")
            self.check_layout(hut, "等你", card.cv)
            self.assertIn("去 Claude 处理", list(words(card.cv)))
            self.assertIn("实验报告", list(words(card.cv)))
            hut.settings["private"] = True
            card.draw()
            self.assertNotIn("实验报告", list(words(card.cv)))

    def test_same_card_stays_closed_after_slow_destroy(self):
        hut = self.ready(mini=False)
        card = self.card(hut, "claude")
        destroy = card.top.destroy

        def slow_destroy():
            destroy()
            # Simulate the debounce window expiring during Tk teardown.
            who, until = hut.card_shut
            hut.card_shut = who, until - 1

        with mock.patch.object(card.top, "destroy", slow_destroy):
            hut.show_person(SimpleNamespace(x_root=300, y_root=300), "claude")
        self.assertFalse(card.alive())
        self.assertIsNone(hut.person_card)

    def test_card_follows_state_and_closes(self):
        hut = self.ready(mini=False)
        card = self.card(hut, "gpt")
        self.assertEqual(card.buttons["play"]["state"], "normal")
        hut.data["gpt"].update(state="busy", doing=("write", "写文件"), since=time.time() - 120)
        hut.direct()
        card.draw()
        self.assertEqual(card.buttons["play"]["state"], "disabled")
        self.assertEqual(card.buttons["solo"]["state"], "disabled")
        self.assertIn("正在写文件", list(words(card.cv)))
        other = self.card(hut, "claude")  # 一次只开一张
        self.assertFalse(card.alive())
        hut.show_person(SimpleNamespace(x_root=300, y_root=300), "claude")  # 再点同一个人就收起
        self.assertFalse(other.alive())
        self.assertIsNone(hut.person_card)
        third = self.card(hut, "muse")
        third.born = time.time()  # 电脑忙时画卡片会慢，从画好算起
        hut.click_away()
        self.assertTrue(third.alive())  # 弹出它的那一下点击不算
        third.born -= 1
        hut.click_away()
        self.assertFalse(third.alive())
        last = self.card(hut, "muse")
        hut.toggle_mini()  # 换大小窗时一起收起
        self.assertFalse(last.alive())

    def test_card_leaves_when_owner_looks_elsewhere(self):
        hut = self.ready(mini=False)
        card = self.card(hut, "muse")
        inside = card.buttons["more"]
        with mock.patch.object(card.top, "focus_get", return_value=inside) as focus, mock.patch.object(doorbell, "in_front", return_value=False) as front:
            self.assertFalse(card.left())  # 还没拿到过焦点，不算离开
            front.return_value = True
            self.assertFalse(card.left())
            front.return_value = None  # 正在切换
            self.assertFalse(card.left())
            front.return_value = False
            self.assertTrue(card.left())  # 去了别的程序
            front.return_value, focus.return_value = True, hut.root
            self.assertTrue(card.left())  # 点了小屋别的窗口
            card.top.after_cancel(card.timer)
            card.tick()
        self.assertFalse(card.alive())

    def test_card_buttons_work(self):
        hut = self.ready(mini=False)
        with mock.patch.object(hut, "visit") as visit:
            self.card(hut, "gemini").buttons["open"].invoke()
            visit.assert_called_once_with("gemini")
        with mock.patch.object(hut.nook["resident"], "act") as act:
            self.card(hut, "claude").buttons["solo"].invoke()
            act.assert_called_once_with("solo", "claude")
        self.assertIsNone(hut.person_card)

    def labels(self, menu):
        for i in range(menu.index("end") + 1):
            if menu.type(i) != "separator":
                yield menu.entrycget(i, "label")
                if menu.type(i) == "cascade":
                    yield from self.labels(menu.nametowidget(menu.entrycget(i, "menu")))

    def test_nothing_is_lost_from_the_menu(self):
        hut, seen = self.ready(mini=False), []
        with mock.patch.object(tk.Menu, "tk_popup", lambda menu, x, y: seen.append(list(self.labels(menu)))):
            self.card(hut, "claude").buttons["more"].invoke()
            self.card(hut, "claude").buttons["play"].invoke()
            hut.activity_menu(SimpleNamespace(x_root=1, y_root=1))
        more, play, blank = seen
        for name in ("主人 · 打招呼", "主人 · 击掌", "主人 · 单聊", "小屋对话与聚会", "团队协作 · 按次开启", "布置小屋与伙伴关系", "小屋生活日志", "来个随机事件",
                     "奇遇图鉴与频率", "小屋里的东西", "码头手账  ·  天气与日程", "Claude 和 Codex 碰杯"):
            self.assertIn(name, more)
        self.assertTrue(set(play) <= set(more) & set(blank))
        self.assertGreater(len(play), 6)

    def test_bar_stays_open_under_card(self):
        hut = self.ready(mini=True, pin=False)
        hut.unfold()
        self.card(hut, "claude")
        with mock.patch.object(hut, "inside", return_value=False):
            hut.look_away()
            self.assertFalse(hut.folded)
            hut.person_card.close()
            hut.look_away()
        self.assertTrue(hut.folded)
