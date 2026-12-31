"""Claude 的额度要主人照官方页面填一次。填错了要说清楚，填对了卡片马上有。"""
import json
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from src.usage import quota_ui
from src.usage.quota_ui import clock, coming, percent
from tests.hut import Room, words
from src.i18n.translations import CJK, LANGUAGES


class Reading(unittest.TestCase):
    def test_percent_and_clock(self):
        for text, n in (("38", 38), ("38%", 38), (" 12.5 ％", 12.5), ("0", 0), ("100", 100), ("101", None), ("-1", None), ("", None), ("abc", None)):
            self.assertEqual(percent(text), n, text)
        for text, at in (("16:00", (16, 0)), ("16：30", (16, 30)), ("9", (9, 0)), ("4 pm", (16, 0)), ("4:30PM", (16, 30)), ("12 am", (0, 0)), ("12pm", (12, 0)),
                         ("24:00", None), ("13 pm", None), ("7:60", None), ("", None)):
            self.assertEqual(clock(text), at, text)

    def test_next_time_is_always_ahead(self):
        now = datetime(2026, 12, 29, 16, 0)  # 周二
        self.assertEqual(coming(1, (16, 1), now), datetime(2026, 12, 29, 16, 1))
        self.assertEqual(coming(1, (16, 0), now), datetime(2027, 1, 5, 16, 0))
        self.assertEqual(coming(0, (9, 0), now), datetime(2027, 1, 4, 9, 0))


class Window(Room):
    def fill(self, win, **values):
        for name, text in values.items():
            win.clear(name)
            win.fields[name].insert(0, text)

    def test_card_says_what_to_do_and_fills_in(self):
        hut = self.open(monitor=True)
        hut.update()
        hut.show()
        said = list(words(hut.root))
        self.assertIn("照官方用量页填一次就有", said)
        self.assertIn("去填写 →", said)
        self.assertTrue(hut.ui.find_withtag("quota"))
        hut.open_quota()
        win = hut.quota.win
        hut.open_quota()
        self.assertIs(hut.quota.win, win)  # 不开两个
        file = Path(self.home, "limits.json")
        for values, day, wrong in ((dict(week="", at="16:00"), 3, "每周已用"), (dict(week="38", at="16:00"), None, "选周几"), (dict(week="38", at="25:00"), 3, "选周几"),
                                   (dict(week="38", at="16:00", five="20"), 3, "5 小时那行"), (dict(week="38", at="16:00", five="20", hours="5", minutes="1"), 3, "5 小时那行")):
            win.day = day
            self.fill(win, **values)
            win.save()
            self.assertIn(wrong, win.message)
            self.assertFalse(file.exists())
        self.fill(win, week="38%", at="16:00", five="20", hours="3", minutes="20")
        win.save()
        got = {w["label"]: w for w in json.loads(file.read_text(encoding="utf-8"))["windows"]}
        self.assertEqual([got[k]["used"] for k in ("每周", "5 小时")], [38, 20])
        self.assertAlmostEqual(datetime.fromisoformat(got["5 小时"]["resetsAt"]).timestamp(), time.time() + 12000, delta=5)
        reset = datetime.fromisoformat(got["每周"]["resetsAt"])
        self.assertEqual((reset.weekday(), reset.hour, reset.minute), (3, 16, 0))
        self.assertTrue(0 < reset.timestamp() - time.time() <= 604800)
        said = list(words(hut.ui))
        self.assertNotIn("去填写 →", said)
        self.assertIn("62%", said)
        win.close()
        hut.open_quota()  # 下次周几几点已经填好
        self.assertEqual((hut.quota.win.day, hut.quota.win.value("at")), (3, "16:00"))

    def test_failed_save_is_said(self):
        hut = self.open(monitor=True)
        hut.update()
        hut.open_quota()
        win = hut.quota.win
        win.day = 2
        self.fill(win, week="5", at="9")
        with patch.object(hut.records, "check_limits", side_effect=OSError):
            win.save()
        self.assertIn("没存上", win.message)
        self.assertFalse(win.good)

    def test_only_when_reading_is_on(self):
        for on in (False, True):
            self.doCleanups()  # 图片跟着窗口走，上一间先关掉
            self.setUp()
            hut = self.open(monitor=on)
            hut.update()
            hut.show()
            self.assertEqual("去填写 →" in list(words(hut.root)), on)

    def test_fits_in_every_language(self):
        hut = self.open(monitor=True)
        hut.update()
        hut.open_quota()
        win = hut.quota.win
        for code in LANGUAGES:
            hut.settings["language"] = code
            for message in ("", "每周已用填 0 到 100 的数。", "选周几，再写几点重置，比如 16:00。", "5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。", "没存上，请检查存档文件夹。", "记下了，卡片已经更新。"):
                win.message = message
                win.draw()
                win.top.update_idletasks()
                self.check_layout(hut, f"{code} {message}", win.cv)
                self.check_fit(win.cv, code)
                if code not in ("zh", "ja"):
                    self.assertFalse([s for s in words(win.cv) if CJK.search(s)], code)


if __name__ == "__main__":
    unittest.main()
