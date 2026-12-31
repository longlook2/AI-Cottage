"""城市：按电脑时区先选好，时间、天色、节日、窗景和台词都跟着城市走，换了马上生效。"""
import random
import time
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from src.core import app
from src.core import cottage
from src.life import days
from src.core import hearth
from src.residents import house
from src.art import river
from src.art import skyline
from src.residents import topics
from src.ui import wharf
from tests.hut import Room, words
from src.i18n.translations import LANGUAGES, pack, tr


def utc(*when):
    return datetime(*when, tzinfo=timezone.utc).timestamp()


class City(unittest.TestCase):
    def setUp(self):
        self.addCleanup(wharf.set_city, wharf.CITY)

    def test_guess_from_this_pc(self):
        for pc, city in {("China Standard Time", "CN"): "上海", ("China Standard Time", "HK"): "香港", ("Romance Standard Time", "ES"): "马德里",
                         ("Romance Standard Time", "FR"): "巴黎", ("Eastern Standard Time", "CA"): "多伦多", ("Eastern Standard Time", "US"): "纽约",
                         ("GMT Standard Time", "GB"): "伦敦", ("India Standard Time", "IN"): "我的城市", ("", ""): "我的城市"}.items():
            with patch.object(cottage, "this_pc", return_value=pc):
                self.assertEqual(cottage.guess_city(), city, pc)
        with patch.object(cottage, "this_pc", side_effect=OSError):
            self.assertEqual(cottage.guess_city(), cottage.HERE)
        self.assertLessEqual({*cottage.ZONES.values(), *cottage.NEAR.values()}, set(cottage.CITIES))

    def test_local_clock_and_summer_time(self):
        """夏令时换钟前后一秒，各地都对。"""
        for city, before, after, when in (
                ("巴黎", 1, 3, (2027, 3, 28, 1)), ("柏林", 2, 2, (2027, 10, 31, 1)), ("纽约", 1, 3, (2027, 3, 14, 7)), ("多伦多", 1, 1, (2027, 11, 7, 6)),
                ("旧金山", 1, 3, (2027, 3, 14, 10)), ("悉尼", 1, 3, (2027, 10, 2, 16)), ("悉尼", 2, 2, (2027, 4, 3, 16))):
            wharf.set_city(city)
            at = utc(*when)
            self.assertEqual((wharf.london(at - 1).hour, wharf.london(at).hour), (before, after), (city, when))
        for city, hour in (("上海", 20), ("东京", 21), ("曼彻斯特", 12), ("悉尼", 23), ("纽约", 7)):
            wharf.set_city(city)
            self.assertEqual(wharf.london(utc(2027, 1, 10, 12)).hour, hour, city)
        wharf.set_city(cottage.HERE)
        self.assertEqual(wharf.london(utc(2027, 1, 10, 12)), datetime.fromtimestamp(utc(2027, 1, 10, 12)).astimezone())

    def test_my_city_never_asks_for_weather(self):
        wharf.set_city(cottage.HERE)
        w = wharf.Weather("nowhere")
        with patch.object(wharf, "Thread", side_effect=AssertionError):
            w.tick(time.time())
        self.assertEqual(w.label(time.time()), "这里没有天气")

    def test_daylight(self):
        for city, day, sky in (("悉尼", (2027, 12, 21, 8), "day"), ("新加坡", (2027, 6, 21, 13), "night"), ("柏林", (2027, 6, 21, 18), "day")):
            wharf.set_city(city)
            t = wharf.london(utc(*day))
            self.assertEqual(house.sky(t), sky, (city, t))

    def test_holidays_and_lines_fit_the_place(self):
        wharf.set_city("伦敦")
        self.assertIn("篝火节", days.festivals(2027))
        winter = utc(2027, 1, 12, 12)
        around = lambda: topics.around(winter, "clear", "")
        self.assertLessEqual({"伦敦", "英国", "冬"}, around())
        wharf.set_city("曼彻斯特")
        self.assertIn("英国", around())
        self.assertNotIn("伦敦", around())
        for city in set(cottage.CITIES) - {"伦敦", "曼彻斯特"}:
            wharf.set_city(city)
            self.assertFalse({"伦敦", "英国"} & around(), city)
            self.assertFalse({"篝火节", "煎饼日"} & set(days.festivals(2027)), city)
            self.assertIn("中秋节", days.festivals(2027), city)
        wharf.set_city("悉尼")
        self.assertIn("夏", around())
        for table in topics.BONES.values():  # 提到伦敦的，都要标上地方
            for title, (needs, said) in table.items():
                if any(w in title + "".join(said) for w in ("伦敦", "泰晤士")):
                    self.assertTrue({"伦敦", "英国"} & needs, title)

    def test_every_city_has_its_own_view(self):
        seen = set()
        for city in cottage.CITIES:
            wharf.set_city(city)
            for sky in ("day", "dusk", "night"):
                seen.add(bytes(river.harbour(400, 50, sky, "clear").buf))
        self.assertEqual(len(seen), 3 * len(cottage.CITIES))
        self.assertEqual(set(skyline.PLAN), set(cottage.CITIES) - {cottage.DEFAULT})

    def test_names_in_every_language(self):
        for code in LANGUAGES:
            if code not in ("zh", "ja"):
                for city in cottage.CITIES:
                    self.assertNotRegex(pack(code).translate(city + "的日常"), "[一-鿿]", (code, city))


    def test_london_was_called_canary_wharf(self):
        """0.3.5 以前伦敦存的是「金丝雀码头」。升级后还住在原地，不会被当成没选过城市。"""
        self.assertEqual(cottage.preferences({"city": "金丝雀码头"})["city"], "伦敦")
        self.assertNotIn("金丝雀码头", cottage.CITIES)
        self.assertEqual(cottage.CITIES["伦敦"].label, "LONDON")
        for wrong in (None, [], 3, "火星"):
            self.assertIsNone(cottage.city_of({"city": wrong}))
        wharf.set_city("伦敦")
        self.assertIn("场合：伦敦的小屋", hearth.scenario(("claude", "gpt"), "chat", "", "clear", time.time(), hearth.Memory("nowhere"), [])[1])
        for code in LANGUAGES:
            said = [pack(code).translate(s) for s in ("伦敦的日常", "码头手账 · 伦敦", "伦敦   12:30", "仅使用伦敦时间")] if code != "zh" else []
            for s in said:
                self.assertNotRegex(s.lower(), "canary|カナリー|카나리", code)
                if code != "ja":
                    self.assertNotRegex(s, "[一-鿿]", code)


class Moving(Room):
    def setUp(self):
        super().setUp()
        self.addCleanup(wharf.set_city, wharf.CITY)

    def test_city_changes_at_once(self):
        from src.ui import onboarding
        hut = self.open(monitor=False)
        hut.update()
        view = hut.views[0]
        view.draw(time.time())
        before = view.items['back'][1]
        with patch.object(onboarding.messagebox, "showinfo", side_effect=AssertionError):  # 不用重开，也就不用说
            hut.open_setup()
            dialog = next(w for w in hut.root.winfo_children() if "Setup" in getattr(w, "title", str)())
            self.assertIn("保存", list(words(dialog)))
            self.assertNotIn("直接进入", list(words(dialog)))
            box = next(b for b in self.boxes(dialog) if "东京" in b["values"])
            box.set("东京")
            box.event_generate("<<ComboboxSelected>>")
            hut.root.update()
            next(b for b in self.buttons(dialog) if b["text"] == "保存").invoke()
        self.assertEqual((wharf.CITY, skyline.CITY), ("东京", "东京"))
        view = hut.views[0]
        view.draw(time.time())
        self.assertNotEqual(view.items['back'][1], before)  # 客厅窗外也换了
        self.assertIn("东京", hut.wx.file)
        self.assertIn("TOKYO", " ".join(words(hut.root)))

    def test_new_cottage_wakes_up_soon(self):
        from src.residents.social import Social
        self.assertLess(Social(self.home, 0).delay, 6)

    def test_new_user_gets_a_guess_and_old_one_keeps_theirs(self):
        from src.ui import onboarding
        hut = self.open(monitor=False)
        with patch.object(cottage, "guess_city", return_value="柏林"):
            for old, city in (({}, "柏林"), ({"city": "伦敦"}, "伦敦"), ({"city": "金丝雀码头"}, "伦敦")):
                dialog = onboarding.Setup(hut.root, hut.home, old)
                self.assertEqual(dialog.city, city)
                dialog.win.destroy()

    def test_language_button(self):
        hut = self.open(monitor=False)
        self.assertEqual(hut.language_button["text"], "切换语言")
        with patch.object(app.Menu, "tk_popup", autospec=True) as popup:  # 真的点得开，七种都在，点了就换
            popup.side_effect = lambda menu, *at: (self.assertEqual(menu.index("end"), 6), menu.invoke(1))
            hut.language_button.invoke()
        popup.assert_called_once()
        self.assertEqual(hut.settings["language"], "en")
        hut.speak("ja")
        self.assertEqual(hut.language_button["text"], "言語")
        self.assertEqual(hut.settings["language"], "ja")
        self.assertIn(tr(hut, "小屋对话"), list(words(hut.root)))
        self.assertNotIn("小屋对话", list(words(hut.root)))

    def test_first_screen_says_what_to_play(self):
        """没开用量读取时，不说没找到 Codex，写能玩什么，并能点去设置。"""
        hut = self.open(monitor=False)
        hut.update()
        hut.show()
        said = list(words(hut.root))
        self.assertIn("可以先试试", said)
        self.assertIn("用量读取未开启", said)
        for wrong in ("这台电脑上没有找到 Codex", "还没有额度数据", "未打开"):
            self.assertNotIn(wrong, said)
        self.assertEqual(len(hut.ui.find_withtag("setup")), 2)
        self.assertTrue(hut.ui.tag_bind("setup", "<Button-1>"))

    def buttons(self, w, kind="Button"):
        for c in w.winfo_children():
            if c.winfo_class() == kind:
                yield c
            yield from self.buttons(c, kind)

    def boxes(self, w):
        return self.buttons(w, "TCombobox")


if __name__ == "__main__":
    unittest.main()
