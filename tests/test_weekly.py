"""小屋周报：到点才写，数字和原话都查得到。时间都是固定的。"""
import json
import re
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.activities import weekly
from tests.live import Live
from src.ui.wharf import london, moment

WEEK = date(2026, 12, 21)
SUNDAY = moment("2026-12-27T18:00")
MORE = ("窗台那盆薄荷又长高了一点点。", "先把蓝色的边都挑到一起吧。", "这一片一直对不上，换个方向试试。", "河上刚过去一条很慢的船。", "灯串从左边开始挂比较顺手。", "今天的咖啡我少放了半勺糖。")


def row(at, kind="chat", cast=("claude", "gpt"), said=None, event="chat", n=0):
    at = int(moment(at))
    said = said or [[k, MORE[(n + i) % len(MORE)]] for i, k in enumerate(cast)]
    return dict(kind=kind, title="试一场", cast=list(cast), who=cast[0], at=at, cut=event == "cut", origin="auto", model="", id=f"{at}-{n}", event=event, said=said)


class Weeks(Live):
    def setUp(self):
        super().setUp()
        self.clock = moment("2026-12-27T12:00")

    def logs(self, *rows):
        Path(self.home, "life_logs").mkdir(exist_ok=True)
        by = {}
        for r in rows:
            by.setdefault(london(r["at"]).date().isoformat(), []).append(r)
        for day, rs in by.items():
            self.keep(f"life_logs/{day}.json", rs)

    def usual(self):
        self.logs(row("2026-12-20T23:59", n=9), row("2026-12-21T00:00"), row("2026-12-25T10:00", "movie", ("muse", "gemini"), n=1), row("2026-12-26T10:00", "puzzle", ("muse", "gpt"), n=2),
                  row("2026-12-26T11:00", "movie", ("muse", "gpt", "gemini"), n=3), row("2026-12-26T12:00", "movie", ("muse", "gpt"), event="cut", n=4), row("2026-12-26T13:00", "coffee", event="missed", n=5),
                  row("2026-12-27T20:00", "coffee", ("muse", "gpt"), n=4), row("2026-12-28T00:00", n=5))

    def start(self, **kw):
        hut = self.live(**kw)
        self.part = hut.nook["weekly"]
        return hut

    def at(self, clock):
        self.clock = moment(clock)
        self.part.next = 0
        self.part.tick(self.clock)
        return self.part.reports


class Writing(Weeks):
    def test_waits_for_sunday_evening_then_settles_at_midnight(self):
        self.usual()
        self.start()
        self.assertEqual([r["week"] for r in self.part.reports], ["2026-12-14"])  # 错过的上一周，开机补上
        self.assertEqual(len(self.at("2026-12-27T17:59")), 1)
        self.assertEqual(self.part.next, SUNDAY)
        first = json.loads(json.dumps(self.at("2026-12-27T18:00")[-1]))
        self.assertEqual((first["week"], first["count"], first["final"]), ("2026-12-21", 5, False))
        with mock.patch("src.activities.weekly.compose", side_effect=AssertionError("写过了")):
            self.at("2026-12-27T23:59")
        last = self.at("2026-12-28T00:00")[-1]
        self.assertTrue(last["final"])
        self.assertEqual((last["quotes"], last["made"]), (first["quotes"], first["made"]))
        with mock.patch("src.activities.weekly.compose", side_effect=AssertionError("定稿了")):
            self.at("2026-12-28T09:00")
        self.assertEqual(self.saved("weekly.json")["reports"], self.part.reports)

    def test_numbers_come_from_the_log(self):
        self.usual()
        self.start()
        r = self.at("2026-12-28T01:00")[-1]
        self.assertEqual(r["count"], 5)  # 中断的、没赴约的、别的周的都不算
        self.assertEqual(r["here"], dict(claude=1, gpt=4, muse=4, gemini=2))
        self.assertEqual(r["words"], dict(claude=1, gpt=4, muse=4, gemini=2))
        self.assertIn("周六", r["intro"])
        self.assertRegex(r["intro"], "Codex 和我|我和 Codex")
        self.assertNotRegex(r["intro"], "最勤|出场最多|来得最多")  # 并列第一，不说谁最多
        lines = {(w, s) for d in ("21", "25", "26", "27") for e in self.saved(f"life_logs/2026-12-{d}.json") for w, s in e["said"]}
        self.assertEqual(len(r["quotes"]), 3)
        self.assertTrue(all((q["who"], q["text"]) in lines for q in r["quotes"]))
        self.assertEqual(len({q["who"] for q in r["quotes"]}), 3)

    def test_quotes_skip_gross_lines(self):
        said = [["claude", "厨房飘来一股尿味，我去开窗。"], ["gpt", "我把最后一块拼图放到右下角了。"]]
        self.logs(row("2026-12-22T10:00", said=said))
        self.start()
        self.assertEqual([q["text"] for q in self.at("2026-12-27T19:00")[-1]["quotes"]], ["我把最后一块拼图放到右下角了。"])

    def test_quotes_skip_talk_about_the_owner_and_repeats(self):
        said = [["claude", "主人昨天说要早点睡觉的。"], ["gpt", "（叹气）那就再等等看吧，好吗。"], ["claude", "嗯。"], ["gpt", "我把最后一块拼图放到右下角了。"]]
        self.logs(row("2026-12-22T10:00", said=said), row("2026-12-23T10:00", said=said))
        self.start()
        self.assertEqual([q["text"] for q in self.at("2026-12-27T19:00")[-1]["quotes"]], ["我把最后一块拼图放到右下角了。"])

    def test_nothing_happened_writes_nothing(self):
        self.start()
        self.assertEqual(self.at("2026-12-27T19:00"), [])
        self.assertEqual(self.at("2026-12-28T01:00"), [])
        self.assertFalse(Path(self.home, "weekly.json").exists())
        self.sheet(self.part)
        self.assertIn("还没有记录", self.words_on(self.part))
        self.check_layout(self.hut, "空周报", self.part.win.cv)

    def test_no_empty_lines_about_zero(self):
        self.logs(row("2026-12-22T10:00"))
        self.start()
        r = self.at("2026-12-28T01:00")[-1]
        self.assertNotRegex(weekly.plain(r), r"(?<!\d)0 (?:次|场|回|分钟|张|句|本)")
        self.assertEqual({t for t, *_ in r["notes"]} - {"薄荷"}, set())

    def test_waits_until_records_are_read(self):
        self.usual()
        hut = self.start()
        hut.data = None
        self.at("2026-12-28T01:00")
        self.assertEqual(len(self.part.reports), 1)

    def test_neighbouring_weeks_never_share_a_sentence(self):
        days = [date(2026, 11, 2) + timedelta(7 * i) for i in range(6)]
        said = lambda i: [["claude", MORE[i]], ["gpt", "好。"], ["gpt", MORE[(i + 1) % 6]], ["muse", "行。"]]
        self.logs(*[row(f"{d + timedelta(k)}T{10 + h}:00", kind, ("claude", "gpt", "muse")[:c], said=said(i)[:c + 1], n=h) for i, d in enumerate(days)
                    for k, h, kind, c in ((0, 0, "movie", 2), (1, 0, "movie", 2), (1, 1, "chat", 2), (2, 0, "movie", 3), (2, 1, "movie", 2), (2, 2, "game", 2))])
        self.start()
        rs = self.part.reports
        self.assertEqual(len(rs), 6)
        shape = [[re.sub(r"\d+|周.", "", s) for s in re.split("。", r["intro"]) if s] for r in rs]
        for a, b in zip(shape, shape[1:]):
            self.assertGreaterEqual(len(a), 3)
            self.assertFalse(set(a) & set(b))

    def test_clock_change_weeks(self):
        for week, hours in ((date(2027, 3, 22), 167), (date(2026, 10, 19), 169)):
            start, end, due = weekly.span(week)
            self.assertEqual((end - start) / 3600, hours)
            self.assertEqual(london(due).strftime("%w %H:%M"), "0 18:00")
            self.assertEqual(weekly.monday(end - 1), week)
            self.assertEqual(weekly.monday(end), week + timedelta(7))
        self.logs(row("2027-03-28T00:30"), row("2027-03-28T23:30", n=1), row("2027-03-29T00:10", n=2))
        self.start()
        self.assertEqual(self.at("2027-03-28T17:30"), [])
        self.assertEqual(self.at("2027-03-29T00:30")[-1]["count"], 2)

    def test_sixty_at_most(self):
        self.logs(*[row(f"{date(2025, 9, 22) + timedelta(7 * i)}T10:00") for i in range(66)])
        self.start()
        self.at("2026-12-28T01:00")
        self.assertEqual(len(self.part.reports), weekly.KEEP)
        self.assertEqual(self.part.reports[-1]["week"], "2026-12-21")
        with mock.patch("src.activities.weekly.compose", side_effect=AssertionError("不该每十分钟翻一遍")), mock.patch.object(self.part, "save", side_effect=AssertionError("不该每十分钟重写一遍")):
            self.at("2026-12-28T01:20")


class Neighbours(Weeks):
    def test_takes_what_the_other_parts_offer(self):
        self.usual()
        hut = self.start()
        inside, after = SUNDAY - 7200, moment("2026-12-28T00:10")
        parts = dict(hut.nook)
        parts["theatre"] = SimpleNamespace(log=[dict(series="码头夜班", ep=3, at=inside, cast=["muse"]), dict(series="码头夜班", ep=9, at=after), dict(series="码头夜班", ep=1, at=inside + 9, replay=True), "坏"])
        parts["focus"] = SimpleNamespace(minutes=lambda a, b: 95 if (a, b) == weekly.span(WEEK)[:2] else 0)
        parts["quiz"] = SimpleNamespace(recent=lambda t: (12, 9, 3) if t < weekly.span(WEEK)[1] else (2, 1, 1))
        parts["shelf"] = SimpleNamespace(recent=lambda t: [(inside, "note", "统计笔记"), (after, "note", "下周的书")])
        with mock.patch.object(hut, "nook", parts):
            r = weekly.compose(hut, WEEK, after + 60)
        notes = {t: (a, b) for t, a, b in r["notes"]}
        self.assertEqual(notes["剧场"][0], "《码头夜班》看到第 3 集")
        self.assertEqual(notes["陪读"][0], "陪你看了 1 小时 35 分钟")
        self.assertEqual(notes["抽问"][0], "练了 10 张卡，记得 8 张")
        self.assertEqual(notes["书架"], ("新到 1 本：《统计笔记》", "新到 1 本"))

    def test_theatre_file_alone_is_enough(self):
        self.usual()
        for data, want in (({"log": [dict(series="夜航", ep=2, at=SUNDAY)]}, "《夜航》看到第 2 集"), ({"log": [dict(play="night", ep=2, at=SUNDAY)]}, "短剧看到第 2 集"),
                           ({"log": [dict(play="night", ep="2", at=SUNDAY), dict(ep=1), 3]}, ""), ("{坏", ""), ([], "")):
            self.keep("theatre.json", data)
            self.assertEqual(weekly.shows(SimpleNamespace(nook={}, home=self.home), *weekly.span(WEEK)[:2]), want)

    def test_moments_are_only_counted_when_the_list_is_whole(self):
        self.usual()
        hut = self.start()
        inside = int(SUNDAY)
        note = lambda: dict((t, a) for t, a, _ in weekly.compose(hut, WEEK, SUNDAY)["notes"])["奇遇"]
        hut.moments.log = [["wool", 0, inside - i] for i in range(3)]
        self.assertRegex(note(), "^3 回，最近是")
        hut.moments.log = [["wool", 0, inside - i] for i in range(30)]
        self.assertRegex(note(), "^最近是")

    def test_usage_by_day(self):
        self.usual()
        hut = self.start()
        slot = lambda t: int(moment(t) // 600)
        hut.records.slots = {"claude": {slot("2026-12-20T23:50"): [9, 9, 9, 1, 9], slot("2026-12-21T00:00"): [1, 2, 3, 1, 0], slot("2026-12-27T23:50"): [10, 0, 0, 1, 0]}, "gpt": {}}
        self.assertEqual(weekly.compose(hut, WEEK, SUNDAY)["usage"], {"claude": [6, 0, 0, 0, 0, 0, 10]})

    def test_next_week_and_privacy(self):
        self.usual()
        item = lambda kind, title, at: dict(kind=kind, title=title, start=at)
        self.keep("agenda.json", dict(updated="2026-12-25T20:34:00+00:00", coverage="2027-06-13", items=[item("课程", "可视化", "2026-12-29T10:00:00"), item("课程", "可视化", "2026-12-30T10:00:00"),
                                                                                                         item("截止", "报告初稿", "2027-01-03"), item("课程", "太远", "2027-01-04T00:00:00")]))
        hut = self.start()
        r = self.at("2026-12-27T18:30")[-1]
        self.assertEqual(weekly.ahead(r, False), ["2 节课，第一节是周二 10:00 的 可视化", "周日 截止：报告初稿"])
        self.sheet(self.part)
        self.assertIn("报告初稿", self.words_on(self.part))
        hut.settings["private"] = True
        self.part.redraw()
        text = self.words_on(self.part) + weekly.plain(r, True)
        self.assertNotIn("报告初稿", text)
        self.assertNotIn("可视化", text)
        self.assertIn("2 节课", text)


class Reading(Weeks):
    def test_paper_shows_until_read(self):
        self.usual()
        hut = self.start()
        self.sheet(self.part)
        self.part.win.close()
        self.assertEqual(self.part.items(self.clock), ())
        self.at("2026-12-27T18:00")
        self.assertEqual([i[0] for i in self.part.items(self.clock)], ["weekly"])
        line = self.part.news(self.clock)
        self.assertIn("这周的小屋周报", line[3])
        self.assertIsNone(self.part.news(self.clock + weekly.SAY))
        self.assertIsNotNone(self.part.news(self.clock + 86400))
        self.assertIsNone(self.part.news(self.clock + 4 * 86400))
        line[2]()
        self.part.win.top.withdraw()
        self.assertEqual((self.part.items(self.clock), self.part.news(self.clock + 86400)), ((), None))
        self.assertEqual(self.saved("weekly.json")["read"], "2026-12-21")
        again = weekly.Weekly(hut)
        self.assertFalse(again.unread)

    def test_settling_the_numbers_does_not_nag_again(self):
        self.usual()
        self.start()
        self.at("2026-12-27T18:00")
        self.part.seen()
        self.at("2026-12-28T00:10")
        self.assertFalse(self.part.unread)

    def test_draft_before_sunday_evening(self):
        self.usual()
        self.start()
        self.sheet(self.part)
        self.assertIn("第 1 / 2 页", self.words_on(self.part))  # 先看写好的上一份
        next(b for b in self.part.win.pool if b["text"] == "下一周 ›").invoke()
        self.assertIn("草稿", self.words_on(self.part))
        self.check_layout(self.hut, "草稿", self.part.win.cv)
        self.assertEqual(len(self.saved("weekly.json")["reports"]), 1)
        self.at("2026-12-27T18:00")
        self.assertNotIn("草稿", self.words_on(self.part))
        self.assertIn("第 2 / 2 页", self.words_on(self.part))

    def test_every_page_fits_in_every_size(self):
        self.usual()
        hut = self.start(mini=False)
        r = self.at("2026-12-28T00:10")[-1]
        r["intro"] = "这一周大家碰头 178 次，周六那天占了 146 次。数下来，窝在沙发上聊天次数最多，有 124 回。Gemini 和 Claude 碰面 128 回，比谁都多。Claude 露面最勤，163 场都在。话最少的是 Gemini，一周说了 1102 句。"
        r["quotes"] = [dict(q, text="字" * 24) for q in r["quotes"]]
        r["notes"] = [[t, "很长的一条" * 9, "短"] for t in ("奇遇", "剧场", "拼图", "薄荷", "合照", "陪读", "抽问", "书架", "便条")]
        r["ahead"] = [[SUNDAY + 90000, "课程", "很长的课名" * 20, True]] + [[SUNDAY + 90000, "截止", "很长的作业" * 20, False]] * 5
        for used in ({}, {"gpt": [1, 0, 0, 5, 0, 0, 0]}, {"claude": [0, 1e8, 3, 4, 5, 6, 7], "gpt": [1] * 7}):
            r["usage"] = used
            for hut.scale in (1, 1.25, 1.5):
                hut.fonts.clear()
                if self.part.win:
                    self.part.win.close()
                win = self.sheet(self.part)
                self.assertLessEqual(win.H, 640)
                self.check_layout(hut, f"周报 {hut.scale} {len(used)}", win.cv)
                low = max(win.cv.bbox(i)[3] for i in win.cv.find_all() if win.cv.type(i) == "text" and "截止" in win.cv.itemcget(i, "text"))
                high = min(win.cv.bbox(i)[1] for i in win.cv.find_all() if win.cv.type(i) == "text" and "Muse" in win.cv.itemcget(i, "text") and r["bye"] in win.cv.itemcget(i, "text"))
                self.assertLessEqual(low, high, "截止压住了署名")

    def test_copy_is_plain_text(self):
        self.usual()
        self.start()
        self.at("2026-12-28T00:10")
        win = self.sheet(self.part)
        with mock.patch.object(win, "copy") as copy:
            next(b for b in win.pool if b["text"] == "复制").invoke()
        text = copy.call_args[0][0]
        self.assertTrue(text.startswith("小屋周报 · 2026 年 12 月 21 日"))
        self.assertTrue(text.endswith("Muse"))
        self.assertIn("已复制", self.words_on(self.part))

    def test_broken_files(self):
        self.usual()
        hut = self.start()
        good = json.loads(json.dumps(self.at("2026-12-28T00:10")[-1]))
        bad = [None, 1, [], {}, dict(good, week="2026-12-22"), dict(good, week=3), dict(good, count="5"), dict(good, here={}), dict(good, here=None), dict(good, quotes=[{}]), dict(good, notes=[["a"]]),
               dict(good, usage={"claude": [1]}), dict(good, usage={"x": [1] * 7}), dict(good, ahead=[[1]]), dict(good, quotes=[dict(who=[], text="", at=1, kind="chat")]), dict(good, phase=None)]
        for data, n in ((dict(reports=bad), 0), (dict(reports=[*bad, good], read=5), 1), (dict(reports=7), 0), ([], 0), ("{坏", 0)):
            self.keep("weekly.json", data)
            self.assertEqual(len(weekly.Weekly(hut).reports), n)

    def test_disk_full(self):
        self.usual()
        self.start()
        with mock.patch("src.residents.reply.save_json", side_effect=OSError("满了")):
            self.at("2026-12-27T18:00")
            self.sheet(self.part)
            self.assertIn("没存上", self.words_on(self.part))
        self.run_for(40)
        self.assertEqual(len(self.saved("weekly.json")["reports"]), 2)
