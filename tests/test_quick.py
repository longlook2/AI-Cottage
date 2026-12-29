"""仅使用模拟窗口、临时存档和测试用长标题。"""
import unittest
from unittest.mock import patch, Mock

import doorbell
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

    def test_quick_rebuild(self):
        a = self.open(mini=True)
        a.quick_open()
        q = a.quick
        a.quick_open()
        self.assertIs(a.quick, q)
        a.toggle_mini()
        self.assertIsNone(a.quick)
        self.assertFalse(q.top.winfo_exists())

    def test_quick_and_owner_in_english(self):
        from translations import CJK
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
