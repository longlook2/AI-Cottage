"""仅使用模拟窗口、临时存档和测试用长标题。"""
import time
import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest.mock import patch, Mock

from src.ui import dock
from src.ui import doorbell
from src.residents.banter import NAMES
from tests.hut import Room, words


real_overlay = doorbell.overlay


class Interface(Room):
    def test_overlay_balances_com_on_failure(self):
        ole = Mock()
        ole.CoCreateInstance.return_value = 1
        for code in (0, 1, -2147417850):
            ole.CoInitializeEx.return_value = code
            ole.CoUninitialize.reset_mock()
            with patch.object(doorbell.ctypes, "WinDLL", return_value=ole):
                self.assertFalse(real_overlay(1, 1))
            self.assertEqual(ole.CoUninitialize.call_count, int(code in (0, 1)))

    def test_shortening_long_titles(self):
        a = self.open()
        f = Mock()
        f.measure.side_effect = len
        self.assertEqual(a.fit("字" * 4096, f, 12), "字" * 11 + "…")
        self.assertLess(f.measure.call_count, 25)
        self.assertEqual(a.fit("标题", f, 0), "")

    def test_search_and_open(self):
        a = self.open(mini=False)
        a.update()
        with patch.object(a, "open_team") as team:
            a.quick_open()
            q = a.quick
            self.assertIsNone(a.team)
            self.assertGreater(len(q.matches), 9)
            q.move(-1)
            self.assertEqual(q.index, len(q.matches) - 1)
            q.query.set("no-such-command")
            q.choose()
            self.assertIs(a.quick, q)
            q.query.set("礼物")
            self.assertEqual(len(q.matches), 1)
            q.choose()
            self.assertIsNone(a.quick)
            self.assertEqual(a.nook["resident"].win.tab, "gifts")
            team.assert_not_called()

    def look(self, a, text):
        """搜一个词，回来的是找到的名字。"""
        a.quick.query.set(text)
        return [m[0].label for m in a.quick.matches]

    def test_people_actions_and_switches_can_be_found(self):
        """以前搜人名、活动和开关都是空的。"""
        a = self.open(mini=False)
        a.update()
        a.quick_open()
        for text, first in (("claude", "Claude"), ("codex", "Codex"), ("gpt", "Codex"), ("秘书", "Muse"), ("gemini", "Gemini"),
                             ("冲咖啡", "冲咖啡"), ("碰杯", "Claude 和 Codex 碰杯"), ("小窗", "小窗"), ("提示音", "提示音"),
                             ("置顶", "大窗置顶"), ("额度", "额度和用量"), ("随机事件", "来个随机事件")):
            self.assertEqual(self.look(a, text)[:1], [first], text)
        self.assertIn("提示音", self.look(a, "设置"))
        everything = self.look(a, "")
        self.assertEqual(len(everything), len(set(everything)))
        self.assertEqual(everything[:4], list(NAMES.values()))

    def test_picking_a_person(self):
        """平时弹小卡片。在等你的排最前、标红，选了直接去。"""
        a = self.open(mini=False)
        a.update()
        a.quick_open()
        self.look(a, "gemini")
        a.quick.choose()
        self.assertEqual(a.person_card.who, "gemini")
        a.data["gpt"].update(state="waiting", doing=("ask", "等你回答"), since=time.time())
        a.quick_open()
        self.assertIsNone(a.person_card)
        q = a.quick
        self.assertEqual(q.matches[0][0].who, "gpt")
        self.assertIn("在等你   ›", [q.cv.itemcget(i, "text") for i in q.cv.find_withtag("results") if q.cv.type(i) == "text"])
        with patch.object(a, "visit") as visit:
            q.choose()
        visit.assert_called_once_with("gpt")

    def test_switches_stay_open(self):
        a = self.open(mini=False, sound=False)
        a.update()
        a.quick_open()
        q = a.quick
        self.look(a, "提示音")
        with patch.object(a, "ring"):
            q.choose()
        self.assertTrue(a.settings["sound"])
        self.assertIs(a.quick, q)
        q.choose()
        self.assertFalse(a.settings["sound"])

    def test_rows_follow_the_people(self):
        a = self.open(mini=False)
        a.update()
        a.quick_open()
        with patch.object(a.quick, "draw") as draw:
            a.quick.tick()
            draw.assert_not_called()
            a.data["claude"].update(state="busy", doing=("write", "写文件"))
            a.quick.tick()
            draw.assert_called_once()

    def test_activity_and_usage(self):
        a = self.open(mini=True, pin=True)
        a.update()
        a.quick_open()
        self.look(a, "观星")
        with patch.object(a.house, "invite", return_value=True) as invite, patch.object(a, "act_out") as act:
            a.quick.choose()
        self.assertTrue(invite.called or act.called)
        a.quick_open()
        self.look(a, "额度和用量")
        a.quick.choose()
        self.assertFalse(a.settings["mini"])
        self.assertEqual(a.settings["tab"], "today")

    def test_small_window_has_the_button(self):
        """小窗顶栏中间就能点开，拖动窗口不受影响。"""
        a = self.open(mini=True, pin=True)
        a.update()
        x, y, w, h = (a.px(n) for n in dock.FIND)
        for over in (None, "find", 0, 3):
            a.over = over
            a.draw_head()
            self.check_layout(a, "顶栏", a.topbar)
        with patch.object(a, "grip") as grip, patch.object(a, "quick_open") as go, patch.object(a, "fold") as fold:
            old, a.topbar = a.topbar, None
            a.build_head(int(old["width"]))
            click = grip.call_args.args[1]
            click(SimpleNamespace(x=x + w // 2, y=y))
            go.assert_called_once_with()
            click(SimpleNamespace(x=x - 5, y=y))
            fold.assert_not_called()
            click(SimpleNamespace(x=int(old["width"]) - a.px(28 * 2 + 5), y=y))
            fold.assert_called_once_with()
            go.assert_called_once_with()

    def test_quick_rebuild(self):
        a = self.open(mini=True)
        a.quick_open()
        q = a.quick
        a.quick_open()
        self.assertIs(a.quick, q)
        a.toggle_mini()
        self.assertIsNone(a.quick)
        self.assertFalse(q.top.winfo_exists())

    def test_everything_found_is_translated(self):
        """每种语言里，入口、分类和小窗顶栏都不冒中文，也放得下。"""
        from src.i18n.translations import CJK, LANGUAGES
        for code in LANGUAGES:
            self.doCleanups()
            self.setUp()
            a = self.open(mini=True, pin=True, language=code)
            a.update()
            for a.over in (None, "find", 0, 1, 2, 3):
                a.draw_head()
                self.check_layout(a, code + " 顶栏", a.topbar)
            a.over = None
            a.draw_head()
            a.quick_open()
            q = a.quick
            step = (q.width - a.px(30)) // len(q.tabs)
            for b in q.tabs:
                self.assertLessEqual(q.top.tk.call("font", "measure", b["font"], b["text"]), step, (code, b["text"]))
            if code not in ("zh", "ja"):
                said = [m[1] for m in q.matches] + [b["text"] for b in q.tabs] + [a.topbar.itemcget(i, "text") for i in a.topbar.find_all() if a.topbar.type(i) == "text"]
                self.assertFalse([s for s in said if CJK.search(s.replace("语言 /", ""))], code)
                self.assertFalse(CJK.search(a.ui_word("额度和用量在下面这排卡片上")), code)

    def test_quick_and_owner_in_english(self):
        from src.i18n.translations import CJK
        a = self.open(mini=False, language="en", setup_complete=True)
        a.update()
        a.quick_open()
        q = a.quick
        q.query.set("my room")
        self.assertEqual(len(q.matches), 1)
        q.choose()
        w = a.nook["resident"].win
        self.assertEqual(w.tab, "room")
        for state in ("busy", "offline", "waiting", "idle"):
            a.house.people["claude"].state = state
            w.page("home")
            self.assertFalse([s for s in words(w.top) if CJK.search(s)], state)

    def test_owner_pages_keep_existing_chat(self):
        import json
        from pathlib import Path
        import time
        now = int(time.time()) - 100
        row = dict(at=now, end=now+1, quoted=False,
                   said=[["owner", "A test", now], ["claude", "示例答复", now+1]])
        for code in ("en", "zh", "ja", "ko", "es", "fr", "de"):
            self.doCleanups()  # 图片缓存属于创建它的 Tk 窗口
            self.setUp()
            path = Path(self.home, "seat.json")
            with self.subTest(language=code):
                path.write_text(json.dumps({"talks": [row]}), encoding="utf-8")
                a = self.open(mini=False, language=code, setup_complete=True, monitor=False)
                a.update()
                a.quick_open()
                a.quick.query.set("room")
                a.quick.choose()
                w = a.nook["resident"].win
                self.assertEqual(w.tab, "room")
                w.fields["memo"].insert(0, "桌上草稿")
                for tab in ("home", "friends", "room", "cat", "gifts", "invites"):
                    w.page(tab)
                    w.top.update_idletasks()
                    self.check_layout(a, tab, w.cv)
                    self.check_fit(w.top, tab)
                w.close()
                saved = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(saved["desk"], "桌上草稿")
                self.assertEqual(saved["talks"], [row])
                self.assertIsNone(a.team)
