"""Exercise first run without installing clients, reading real logs or contacting providers."""
import json
from pathlib import Path
import tkinter as tk
from unittest.mock import patch

from src.core import app
from src.core import cottage
from src.ui import wharf
from src.usage import records
from src.usage import muse_budget
from src.team.team_ui import Desk
from tests.hut import Room
from src.i18n.translations import CJK, LANGUAGES, pack


class PublicBuild(Room):
    def test_safe_defaults(self):
        bad = dict(monitor="true", weather=1, approval=[1], city=[], monthly_gbp=True)
        self.assertEqual(cottage.preferences(bad), cottage.preferences({}))
        self.assertEqual(cottage.preferences({})["monthly_gbp"], 3)
        self.assertFalse(cottage.PROFILE.is_relative_to(cottage.ROOT))

    def test_welcome_asks_once(self):
        """第一次打开时三项都没勾。从旧版升上来的也要问，问过就不再问。"""
        from src.ui import onboarding
        for old in ({}, {"setup_complete": True, "weather": True, "language": "en", "mini": True}):
            Path(self.home, "settings.json").write_text(json.dumps(old), encoding="utf-8")
            seen = []
            with patch.object(tk.Tk, "wait_window", lambda root, win: (seen.append(win), root.nametowidget(win).event_generate("<Escape>"))):
                self.assertFalse(onboarding.welcome(self.home))  # 没保存就关掉，不算同意
            self.assertEqual(len(seen), 1)
            self.assertNotIn("monitor", records.load_save(Path(self.home, "settings.json")))
        hut = self.open(monitor=False, mini=True)
        with patch.object(cottage, "guess_city", return_value="伦敦"):
            dialog = onboarding.Setup(hut.root, hut.home, {"mini": True})
        self.assertEqual([v.get() for v in (dialog.weather, dialog.monitor, dialog.approval)], [False] * 3)
        dialog.finish()
        saved = records.load_save(Path(self.home, "settings.json"))
        self.assertTrue(saved["mini"])
        self.assertEqual([saved[k] for k in ("weather", "monitor", "approval", "city", "monthly_gbp")], [False, False, False, "伦敦", 3])
        with patch("src.ui.onboarding.tk.Tk", side_effect=AssertionError):
            self.assertTrue(onboarding.welcome(self.home))

    def test_setup_in_every_language(self):
        """城市名换着语言显示，存进去的还是同一个。改了什么都马上生效，不用重开，也不弹窗。"""
        from src.ui import onboarding
        hut = self.open(monitor=False)
        for code in onboarding.LANGUAGES:
            dialog = onboarding.Setup(hut.root, hut.home, dict(hut.settings, language=code), lambda: None)
            dialog.city_box.current(list(__import__("src.core.cottage", fromlist=["CITIES"]).CITIES).index("上海"))
            dialog.city_box.event_generate("<<ComboboxSelected>>")
            dialog.cap_box.current(6)
            dialog.cap_box.event_generate("<<ComboboxSelected>>")
            hut.root.update()
            self.assertEqual((dialog.city, dialog.cap), ("上海", 7))
            self.assertLess(dialog.win.winfo_reqheight(), 700, code)
            if code not in ("zh", "ja"):
                self.assertFalse([v for v in dialog.city_box["values"] if CJK.search(v)], code)
            dialog.monitor.set(True)
            with patch.object(onboarding.messagebox, "showinfo", side_effect=AssertionError):
                dialog.finish()
            self.assertEqual(records.load_save(Path(self.home, "settings.json"))["city"], "上海")

    def test_reason_points_to_the_menu(self):
        why = Desk.reason(type("D", (), {"a": type("A", (), {"monitor": False})()})())
        self.assertIn("更多 → 语言 / Language · Setup", why)
        for code in LANGUAGES:
            if code != "zh":
                self.assertNotEqual(pack(code).translate(why), why, code)

    def test_offline(self):
        with patch.object(app, "Muse") as muse, patch.object(app, "Watch") as watch, \
                patch.object(records.Records, "load") as load, \
                patch.object(records.Records, "claude_limits") as limits:
            hut = self.open(monitor=False)
            hut.update()
            self.assertIn("Language · Setup", Desk.reason(type("D", (), {"a": hut})()))
            self.assertFalse(list(hut.records.refresh()))
            for mock in (muse, watch, load, limits):
                mock.assert_not_called()
            self.assertFalse(Path(self.home, "history.json").exists())

    def test_custom_card_warning(self):
        b = muse_budget.Budget(self.home, 5)
        b.row()["total"] = 3 * muse_budget.UNIT
        self.assertFalse(b.warning())
        b.row()["total"] = 4 * muse_budget.UNIT
        self.assertTrue(b.warning())

    def test_city_and_budget(self):
        self.addCleanup(wharf.set_city, wharf.CITY)
        hut = self.open(city="上海", monthly_gbp=5)
        self.assertIn("Asia%2FShanghai", wharf.URL)
        self.assertEqual(wharf.london(0).hour, 8)
        self.assertEqual(hut.budget.cap, 5 * muse_budget.UNIT)
        with self.assertRaises(ValueError):
            muse_budget.Budget(self.home, 0)
