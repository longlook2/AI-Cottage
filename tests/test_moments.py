"""小屋奇遇：每一种都画得出、有机会出现、动作有效，收藏存取不变，图鉴每页排得下。"""
import json
import random
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.art import moment_art
from src.life.album import EACH
from src.residents.house import LEISURE, sky
from src.life.moments import TALES, Moments
from tests.live import Live
from src.ui.wharf import london

OLD = ("wool", "plane", "cup", "train", "duck", "bloom", "ticket", "parcel", "fox", "rain", "star", "whale")
WEATHER = ("clear", "cloud", "rain", "storm", "snow", "fog", "unknown")


def at(month, hour, day=14):
    return int(datetime(2026, month, day, hour, tzinfo=timezone.utc).timestamp())


class Stories(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-test-")
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        self.book = Moments(self.home, 0, random.Random(3))

    def odds(self, month, hour, weather, cue="day"):
        now = at(month, hour)
        return self.book.odds(now, sky(london(now)), weather, cue)

    def test_words(self):
        self.assertGreaterEqual(len(TALES) - len(OLD), 10)
        self.assertEqual(tuple(TALES)[:12], OLD)  # 老朋友还在第一页老地方
        for key, t in TALES.items():
            with self.subTest(key):
                self.assertLessEqual(len(t.name), 7)
                self.assertLessEqual(len(t.hint), 40)
                for s in (t.intro, t.left[1], t.right[1]):
                    self.assertLessEqual(len(s), 32)
                    self.assertRegex(s, "[。！？]$")
                for button, _, action in (t.left, t.right):
                    self.assertLessEqual(len(button), 8)
                    self.assertIn(action, LEISURE)

    def test_pictures(self):
        for key in TALES:
            looks = []
            for branch in (None, 0, 1):
                with self.subTest(key=key, branch=branch):
                    frames = [bytes(moment_art.sprite(key, branch, f).buf) for f in range(4)]
                    self.assertGreaterEqual(sum(frames[0][i] > 90 for i in range(3, len(frames[0]), 4)), 40, "几乎是空的")
                    looks.append(frames[0])
                    self.assertGreater(len(set(frames)), 1, "不会动")
                    for still in (False, True):
                        for age in (0, 3, 20, 63):
                            x, y, f = moment_art.placement(SimpleNamespace(key=key, branch=branch, age=age, elapsed=min(age, 18)), still)
                            self.assertTrue(0 <= x <= 394 and 0 <= y <= 150 and f in range(4), (x, y, f))
            self.assertEqual(len(set(looks)), 3, key + " 两种结局要不一样")

    def test_everyone_gets_a_chance(self):
        met = set()
        for month in range(1, 13):
            for hour in range(24):
                for weather in WEATHER:
                    for cue in ("day", "cold", "warm", "study"):
                        odds = self.odds(month, hour, weather, cue)
                        self.assertTrue(all(w > 0 for w in odds.values()) and len(odds) >= 5)
                        met |= set(odds)
        self.assertEqual(met, set(TALES))

    def test_seasons_and_weather(self):
        for month, hour, weather, yes, no in ((12, 12, "clear", "robin heron", "hedgehog lantern eclipse runners"),
                                              (12, 23, "clear", "lantern violin blackout eclipse", "hedgehog robin rainbow"),
                                              (6, 23, "cloud", "hedgehog violin", "robin runners"),
                                              (7, 14, "rain", "rainbow rain", "runners violin snow"),
                                              (1, 13, "snow", "snow", "rainbow runners"),
                                              (3, 7, "clear", "runners", "eclipse")):
            odds = self.odds(month, hour, weather)
            for k in yes.split():
                self.assertIn(k, odds, (month, hour, weather))
            for k in no.split():
                self.assertNotIn(k, odds, (month, hour, weather))
        self.assertGreater(self.odds(11, 9, "fog")["horn"], self.odds(11, 7, "clear")["horn"])
        self.assertIn("snow", self.odds(1, 12, "cloud", "cold"))

    def test_umbrella_without_rain(self):
        """只有雨天才来的话，遇到干燥的月份就一直收不齐。"""
        dry, wet = self.odds(5, 12, "clear")["rain"], self.odds(5, 12, "rain")["rain"]
        self.assertTrue(0 < dry <= 2 and wet > 10 * dry)

    def test_old_collection_stays(self):
        """主人已经收齐的十一种，一样不少，存回去也不变。"""
        seen = {k: 3 if i % 2 else 1 for i, k in enumerate(OLD) if k != "rain"}
        log = [["fox", 1, 1798000000], ["cup", 0, 1797990000]]
        file = Path(self.home, "moments.json")
        file.write_text(json.dumps(dict(mode="安静", freq="偶尔", log=log, seen=seen)), encoding="utf-8")
        book = Moments(self.home, 0)
        self.assertEqual((book.seen, book.log, book.freq, book.mode), (seen, log, "偶尔", "安静"))
        book.save()
        data = json.loads(file.read_text(encoding="utf-8"))
        self.assertEqual(data, dict(mode="安静", freq="偶尔", log=log, seen=seen))
        for key in tuple(TALES)[12:]:
            for branch in (0, 1):
                book.key, book.branch, book.hidden = key, None, False
                self.assertIn(book.resolve(branch, 1798000100), LEISURE)
        again = Moments(self.home, 0)
        self.assertEqual(again.seen, {**seen, **{k: 3 for k in tuple(TALES)[12:]}})

    def test_broken_file(self):
        for bad in ("", "[]", '{"seen": [1], "log": 3, "freq": 8}', '{"seen": {"fox": 9, "x": 1, "cup": "3"}, "log": [["x", 0, 5], ["fox", 7, 5], 3]}'):
            Path(self.home, "moments.json").write_text(bad, encoding="utf-8")
            with self.subTest(bad):
                book = Moments(self.home, 0)
                self.assertEqual((book.seen, book.log), ({}, []))


class AlbumPages(Live):
    def open_book(self, hut):
        hut.open_album()
        hut.album.withdraw()

    def page(self):
        return self.hut.album.winfo_children()[0]

    def press(self, name):
        next(b for b in self.page().winfo_children() if b["text"] == name).invoke()

    def test_pages_fit(self):
        hut = self.live()
        hut.moments.key = None
        self.open_book(hut)
        for full in (False, True):
            if full:
                hut.moments.seen = dict.fromkeys(TALES, 3)
                hut.moments.log = [[k, 1, int(self.clock)] for k in list(TALES)[12:18]]
                hut.draw_album()
            for n in range(-(-len(TALES) // EACH)):
                self.check_layout(hut, f"图鉴第 {n + 1} 页", self.page())
                if n:
                    self.press("上一页")
                    self.press("下一页")
                self.press("下一页")
            self.press("上一页")
        for key in TALES:
            hut.selected = key
            hut.draw_album()
            self.check_layout(hut, key, self.page())
        hut.selected = None
        for start in (0, 6):
            hut.moments.log = [[k, j, int(self.clock)] for k in list(TALES)[12 + start:18 + start] for j in (0,)]
            hut.album_page = "最近记录"
            hut.draw_album()
            self.check_layout(hut, "最近记录", self.page())

    def test_unmet_is_a_shadow_with_a_hint(self):
        from tests.hut import words
        hut = self.live()
        hut.moments.key = None
        self.open_book(hut)
        self.press("下一页")
        text = " ".join(words(hut.album))
        self.assertNotIn("知更鸟", text)
        hut.selected = "robin"
        hut.draw_album()
        text = " ".join(words(hut.album))
        self.assertIn(TALES["robin"].hint, text)
        self.assertNotIn(TALES["robin"].name, text)
        self.assertEqual(text.count("结局未解锁"), 2)

    def test_every_story_plays_in_the_room(self):
        """每一种都真的上演一遍：大窗横幅、房间里、图鉴里，两种结局各一次。"""
        hut = self.live(mini=False, pin=False)
        e = hut.moments
        for key in tuple(TALES):
            for branch in (0, 1):
                with self.subTest(key=key, branch=branch):
                    e.key = None
                    with mock.patch.object(e, "odds", return_value={key: 1}):
                        hut.manual_moment()
                    self.assertEqual((e.key, e.interactive), (key, True))
                    self.run_for(1)
                    self.assertTrue(hut.canvas.find_withtag("info"))
                    hut.choose(branch)
                    self.assertEqual(e.branch, branch)
                    self.run_for(1)
                    self.assertEqual(e.log[0][:2], [key, branch])
        self.assertEqual(e.seen, dict.fromkeys(TALES, 3))
        self.assertEqual(self.saved("moments.json")["seen"], dict.fromkeys(TALES, 3))
        self.assertFalse(Path(self.home, "error.log").exists())

    def test_opens_at_the_running_story(self):
        hut = self.live()
        hut.moments.key = "eclipse"
        hut.moments.hidden = False
        self.open_book(hut)
        self.assertEqual(hut.leaf, 1)
        self.check_layout(hut, "正在上演", self.page())


if __name__ == "__main__":
    unittest.main()
