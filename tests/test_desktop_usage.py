"""读 Claude 桌面版的用量记录来自动核对额度。只用临时文件，不读真的。"""
import json
import os
import time
from unittest.mock import patch

from src.usage import desktop_usage
from src.usage import records
from tests.hut import Room, words
from src.i18n.translations import LANGUAGES
from tests.test_quota import FIVE, WEEK, Hut, iso

SLOT = records.SLOT


class Samples(Hut):
    def setUp(self):
        super().setUp()
        self.file, self.now = self.root / "plan.json", float(int(time.time()))

    def save(self, *rows, org="a", version=2, raw=None):
        """rows: (多久以前, 5 小时已用, 每周已用)。"""
        samples = [{"t": int((self.now - ago) * 1000), "org": org, "u": {"fh": five, "sd": week}} for ago, five, week in rows]
        self.file.write_text(json.dumps({"version": version, "samples": samples if raw is None else raw}), encoding="utf-8")
        self.tick = getattr(self, "tick", 0) + 10 ** 9  # 写得太快时，文件时间会一样
        os.utime(self.file, ns=(self.tick, self.tick))

    def watch(self):
        r = self.open()
        r.desktop = desktop_usage.Monitor(lambda: [self.file])
        return r

    def windows(self, r):
        return {w["span"]: w for w in r.claude_limits()["windows"]}

    def used(self, r, ago, cost):
        """本机在多久以前用过一些。"""
        at = self.now - ago
        slot = r.slots["claude"].setdefault(int(at // SLOT), [0, 0, 0, 1, 0])
        slot[4] += round(cost)
        r.recent.append((at, round(cost)))

    def test_reads_only_what_it_understands(self):
        self.assertEqual(desktop_usage.load(self.file), [])
        self.save((60, 20, 41), (900, 15, 40))
        self.assertEqual([r[1:] for r in desktop_usage.load(self.file)], [(15, 40), (20, 41)])  # 乱序也排好
        good = {"t": 1, "org": "a", "u": {"fh": 1, "sd": 2}}
        for bad in ({"t": 1.5}, {"t": True}, {"org": 3}, {"u": {"fh": 1}}, {"u": {"fh": True, "sd": 2}}, {"u": {"fh": 101, "sd": 2}}, {"u": None}):
            self.save(raw=[good, {**good, **bad}])
            self.assertEqual(desktop_usage.load(self.file), [], bad)
        self.save((60, 20, 41), version=3)
        self.assertEqual(desktop_usage.load(self.file), [])
        self.file.write_text("{", encoding="utf-8")
        self.assertEqual(desktop_usage.load(self.file), [])

    def test_after_switching_accounts_only_the_current_one_counts(self):
        rows = [{"t": n, "org": org, "u": {"fh": n, "sd": n}} for n, org in ((1, "a"), (2, "b"), (3, "a"), (4, "a"))]
        self.save(raw=rows)
        self.assertEqual([r[1] for r in desktop_usage.load(self.file)], [3, 4])

    def test_notices_new_samples_and_ignores_the_future(self):
        monitor = desktop_usage.Monitor(lambda: [self.file])
        self.assertEqual(monitor.read(self.now), [])
        self.save((60, 20, 41), (-900, 50, 50))
        self.assertEqual(monitor.read(self.now + 5), [])  # 15 秒看一次
        self.assertEqual([r[1:] for r in monitor.read(self.now + 16)], [(20, 41)])
        self.file.unlink()
        self.assertEqual(monitor.read(self.now + 40), [])

    def test_fills_in_without_typing(self):
        r = self.watch()
        self.assertIsNone(r.claude_limits())
        self.used(r, 7200, 100)
        self.save((3600, 30, 20))
        self.used(r, 600, 10 / records.RATE[FIVE])
        r.desktop.due = 0
        got = self.windows(r)
        self.assertEqual((got[FIVE]["used"], got[WEEK]["used"]), (40, 21))  # 之后的本机用量补上
        start = int((self.now - 7200) // SLOT) * SLOT
        self.assertEqual(got[FIVE]["reset"], start + FIVE)  # 第一次用的那格起算五小时
        self.assertNotIn("unsure", got[FIVE])
        self.assertTrue(got[FIVE]["about"])  # 推出来的，写成「约」
        self.assertTrue(got[WEEK]["unsure"] and got[WEEK]["reset"] is None and got[WEEK]["guess"])

    def test_typed_reset_time_keeps_rolling(self):
        r = self.watch()
        r.check_limits([("每周", 50, iso(self.now - 86400))])
        d = records.load_json(r.limits_file)
        d["takenAt"] = iso(self.now - 5 * 86400)
        records.save_json(r.limits_file, d)
        self.save((60, 0, 4))
        got = self.windows(r)[WEEK]
        self.assertEqual((got["used"], round(got["reset"] - self.now)), (4, 6 * 86400))
        self.assertNotIn("unsure", got)
        r.check_limits([("每周", 9, iso(self.now + 6 * 86400))])  # 刚填的比记录新，以填的为准
        self.assertEqual(self.windows(r)[WEEK]["used"], 9)

    def test_windows_that_must_have_reset(self):
        r = self.watch()
        self.save((FIVE + 60, 80, 70))  # 网页上用的，本机推不出什么时候重置
        got = self.windows(r)
        self.assertEqual((got[FIVE]["used"], got[FIVE]["reset"], got[WEEK]["used"]), (0, None, 70))
        self.save((600, 80, 70))
        r.desktop.due = 0
        got = self.windows(r)[FIVE]
        self.assertEqual((got["used"], got.get("unsure"), got["reset"]), (80, True, None))
        self.save((WEEK + 60, 80, 70))
        r.desktop.due = 0
        self.assertNotIn(WEEK, self.windows(r))

    def test_learns_the_pace_of_other_plans(self):
        """套餐小的，同样的用量涨得快。照记录里实际涨的算，不用默认比例。"""
        r, small = self.watch(), 5 * records.RATE[FIVE]
        for ago in (3300, 2400, 1500):
            self.used(r, ago, 10 / small)
        self.save((3600, 10, 10), (2700, 20, 10), (1800, 30, 10), (900, 40, 10))
        self.used(r, 300, 10 / small)
        self.assertAlmostEqual(self.windows(r)[FIVE]["used"], 50, delta=1)

    def test_only_real_profiles_are_read(self):
        self.assertIsNone(self.open().desktop)
        with patch.object(records, "PROFILE", self.home):
            self.assertIsNone(records.Records(home=self.home, enabled=False).desktop)  # 没勾用量读取，不看
            self.assertIsNotNone(records.Records(home=self.home).desktop)

    def test_finds_each_kind_of_install(self):
        made = []
        for folder in ("L/Claude-Data/claude_x1", "L/Claude-Data/anthropicpbc.claude_x2", "R/Claude", "L/Claude-Data/other"):
            path = self.root / folder / desktop_usage.NAME
            path.parent.mkdir(parents=True)
            path.write_text("{}", encoding="utf-8")
            made.append(path)
        with patch.dict(os.environ, LOCALAPPDATA=str(self.root / "L"), APPDATA=str(self.root / "R")):
            self.assertEqual(set(desktop_usage.sources()), set(made[:3]))


class Card(Room):
    def test_weekly_reset_is_asked_once(self):
        hut = self.open(monitor=True)
        hut.update()
        now = time.time()
        hut.data["claude"]["limits"] = {"at": now - 600, "windows": [
            {"span": FIVE, "used": 30, "reset": None, "guess": True, "unsure": True}, {"span": WEEK, "used": 41, "reset": None, "guess": True, "unsure": True}]}
        hut.facts = None
        hut.show()
        said = list(words(hut.ui))
        for text in ("约 59%", "约 70%", "重置时间未知", "填一次重置时间 →"):
            self.assertIn(text, said)
        self.assertNotIn("去填写 →", said)
        self.assertEqual([hut.ui.itemcget(i, "text") for i in hut.ui.find_withtag("quota")], ["填一次重置时间 →"])
        from src.core import app
        from src.i18n import translations
        late = {"span": FIVE, "used": 5, "reset": now + FIVE - 60, "about": True}
        self.assertRegex(app.quota_line(late, now)[0], r"^约 .+ 重置")
        self.assertNotIn("约", app.quota_line({**late, "about": False}, now)[0])
        for code in ("en", "de", "es", "fr", "ja", "ko"):
            said = translations.pack(code).translate(app.quota_line(late, now)[0])
            self.assertNotIn("重置", said)
            self.assertRegex(said, "[~約약]")
        with patch.object(hut, "box", wraps=hut.box) as box:  # 不知道何时重置时，条也照剩余画，不能画满
            hut.meter("claude", hut.data["claude"]["limits"]["windows"][1], 0, 0, 200, 8, now)
        self.assertEqual([c.args[2] for c in box.call_args_list], [200, 118])
        hut.open_quota()
        self.assertEqual(hut.quota.win.value("week"), "41")  # 只差重置时间
        for code in ("en", "de", "fr", "ja"):
            hut.settings["language"] = code
            hut.facts = None
            hut.show()
            self.assertNotIn("重置时间未知", list(words(hut.ui)))

    def test_small_window_has_room(self):
        hut = self.open(monitor=True)
        hut.update()
        now = time.time()
        for code in LANGUAGES:
            hut.settings.update(language=code, mini=True)
            for week in ({"reset": None, "unsure": True}, {"reset": now + 9e4}):
                hut.data["claude"]["limits"] = {"at": now - 600, "windows": [
                    {"span": FIVE, "used": 0, "reset": now + 9000, "guess": True, "about": True}, {"span": WEEK, "used": 0, "guess": True, **week}]}
                hut.facts = None
                hut.show()
                texts = [(hut.ui.itemcget(i, "text"), hut.ui.bbox(i)) for i in hut.ui.find_all() if hut.ui.type(i) == "text" and hut.ui.itemcget(i, "text")]
                rates = [t for t in texts if t[0] == "≈100%"]
                self.assertEqual(len(rates), 2, code)
                for _, (x0, y0, x1, y1) in rates:
                    for said, (u0, v0, u1, v1) in texts:
                        if u0 > x0 and min(y1, v1) - max(y0, v0) > 6:
                            self.assertGreaterEqual(u0, x1 - 1, f"{code}：「{said}」压住百分比")


if __name__ == "__main__":
    import unittest
    unittest.main()
