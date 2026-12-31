"""用量统计、Claude 额度估算，以及节日日期。"""
import json
import os
import tempfile
import time
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from src.life import days
from src.usage import records

WEEK, FIVE = 604800, 18000
BASE = records.RATE[WEEK]
M = 1e6


def iso(at):
    return datetime.fromtimestamp(at, timezone.utc).isoformat()


class Hut(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-test-")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.home = self.root / "home"
        self.home.mkdir()

    def open(self):
        return records.Records(str(self.root / "claude"), str(self.root / "codex"), str(self.home))


class Usage(Hut):
    def write(self, *lines):
        folder = self.root / "claude" / "projects" / "p"
        folder.mkdir(parents=True, exist_ok=True)
        with open(folder / "a.jsonl", "a", encoding="utf-8") as f:
            f.writelines(json.dumps(x) + "\n" for x in lines)

    @staticmethod
    def reply(key, out, model="claude-opus-5-6"):
        return {"type": "assistant", "timestamp": iso(time.time() - 5), "message": {
            "id": key, "model": model, "content": [], "usage": {"input_tokens": 100, "output_tokens": out, "cache_read_input_tokens": 1000}}}

    def test_counts_each_reply_once(self):
        self.write(self.reply("a", 10), self.reply("a", 20), self.reply("b", 5))  # 同一条回复写了两行，以后一行为准
        r = self.open()
        list(r.refresh())
        new, out, cache, replies, cost = map(sum, zip(*r.slots["claude"].values()))
        self.assertEqual((new, out, cache, replies), (200, 25, 2000, 2))
        self.assertEqual(cost, 4 * (200 + 25 * 5 + 2000 * .05))
        r.dirty = True
        r.save()
        again = self.open()  # 重开后不重复计
        again.listed = 0
        list(again.refresh())
        self.assertEqual(again.slots["claude"], r.slots["claude"])


class Quota(Hut):
    def test_weekly_rate(self):
        s = records.Records.settle
        self.assertAlmostEqual(s([], BASE) / BASE, 1)
        half = s([(3, 3 / (BASE / 2))] * 4, BASE)
        self.assertTrue(.5 * BASE < half < .8 * BASE)  # 用量越多越靠近实测
        self.assertLess(s([(3, 3 / (BASE / 2))] * 30, BASE), half)

    def test_one_odd_stretch_is_ignored_two_are_believed(self):
        s = records.Records.settle
        normal, reset = (5, 23.6 * M), (0, 172 * M)
        self.assertAlmostEqual(s([normal, reset], BASE), s([normal], BASE))
        self.assertLess(s([normal, reset, reset], BASE), .3 * BASE)

    def test_estimate_after_a_check_and_after_reset(self):
        r, now = self.open(), time.time()
        r.check_limits([("5 小时", 30, iso(now + 3600)), ("每周", 20, iso(now + 86400))])
        self.assertEqual([w["used"] for w in r.claude_limits()["windows"]], [30, 20])
        r.recent.append((time.time(), round(10 / records.RATE[FIVE])))
        time.sleep(.02)
        self.assertEqual(r.claude_limits()["windows"][0]["used"], 40)
        d = records.load_json(r.limits_file)  # 核对之后两个窗口都重置过，之后没再用
        d["takenAt"] = iso(now - 7200)
        for w in d["windows"]:
            w["resetsAt"] = iso(now - 60)
        records.save_json(r.limits_file, d)
        r.recent.clear()
        self.assertEqual([w["used"] for w in r.claude_limits()["windows"]], [0, 0])

    def test_no_check_yet(self):
        self.assertIsNone(self.open().claude_limits())

    def test_log_stays_small(self):
        for _ in range(200):
            records.log(str(self.home), "x" * 1000)
        self.assertLess(os.path.getsize(self.home / "error.log"), 70000)


class Days(unittest.TestCase):
    def test_festivals(self):
        f = days.festivals(2027)
        self.assertEqual((f["复活节"], f["煎饼日"], f["春节"], f["除夕"], f["元宵节"], f["中秋节"]),
                         (date(2027, 3, 28), date(2027, 2, 9), date(2027, 2, 6), date(2027, 2, 5), date(2027, 2, 20), date(2027, 9, 15)))
        self.assertTrue(all(name in days.FESTS for name in f))

    def test_today(self):
        names = lambda *a: [d[1] for d in days.about(datetime(*a, tzinfo=timezone.utc).timestamp())]
        self.assertEqual(names(2026, 12, 26, 12)[0], "节礼日")
        self.assertIn("周末", names(2026, 12, 26, 12))
        self.assertEqual(names(2027, 12, 22, 12), ["平安夜前"])  # 只惦记最近的一个
        self.assertEqual(names(2027, 3, 17, 12), [])

    def test_lunar_table_still_covers_next_year(self):
        soon = (date.today() + timedelta(365)).year
        self.assertIn(soon, days.LUNAR, "农历节日表快用完了，请在 days.py 的 LUNAR 里补上")


if __name__ == "__main__":
    unittest.main()
