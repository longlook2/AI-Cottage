"""Muse 的早报：每天一张，只说查得到的，不写标题；还有从最小化回来马上再问。"""
import random
from datetime import date, timedelta
from unittest import mock

from src.life import cards
from src.life import morning
from src.activities import notes
from src.activities.plays import PLAYS
from tests.live import Live
from src.ui.wharf import london, moment

HIDDEN_TITLE = "不能露出来的标题"


class Paper(Live):
    def agenda(self, *rows, updated="2027-01-04T20:00:00+00:00", coverage="2027-06-13"):
        """rows：(类型, 开始[, 结束])。"""
        self.keep("agenda.json", dict(updated=updated, coverage=coverage, items=[
            dict(kind=k, title=HIDDEN_TITLE, start=s, **({"end": e[0]} if e else {})) for k, s, *e in rows]))

    def wake(self, when, **k):
        self.clock = moment(when)
        self.live(**k)
        return self.look()

    def look(self, seconds=6):
        self.hut.agenda.check_at = 0
        self.hut.context(self.clock)
        self.run_for(seconds)
        return self.papers()

    def go(self, when):
        self.clock = moment(when)
        self.hut.context(self.clock)
        self.run_for(66, 4)
        return self.papers()

    def papers(self):
        return [n["text"] for n in self.hut.nook["notes"].notes if n["kind"] == "morning"]

    def test_lessons_and_deadline_without_titles(self):
        self.agenda(("课程", "2027-01-12T10:00:00"), ("课程", "2027-01-12T13:00:00"), ("学习", "2027-01-12"), ("截止", "2027-01-14T23:59:00"), ("课程", "2027-01-13T09:00:00"))
        text, = self.wake("2027-01-12T08:00:00")
        self.assertIn("2 节课和 1 件别的事，第一节 10:00", text)
        self.assertRegex(text, "截止.*2 天|2 天.*截止")
        self.assertNotIn(HIDDEN_TITLE, text)
        self.assertLessEqual(len(text), notes.LIMIT)
        n = self.hut.nook["notes"].notes[-1]
        self.assertEqual((n["by"], n["kind"], n["unread"]), ("muse", "morning", True))
        self.assertIn(morning.TITLE, self.hut.nook_seen[3])
        self.assertEqual(self.jobs, [])
        w = self.sheet(self.hut.nook["notes"])
        self.assertIn("Muse 的早报", self.words_on(self.hut.nook["notes"]))
        self.check_layout(self.hut, "早报", w.cv)

    def test_nothing_to_say(self):
        self.agenda(("课程", "2027-01-20T10:00:00"), ("截止", "2027-01-16T10:00:00"))  # 四天后
        self.assertEqual(self.wake("2027-01-12T08:00:00"), [])
        self.assertIsNone(self.hut.nook["notes"].flash)

    def test_old_or_short_agenda_is_not_used(self):
        rows = ("课程", "2027-01-12T10:00:00"), ("截止", "2027-01-13T10:00:00")
        self.agenda(*rows, updated="2026-12-01T10:00:00")
        self.assertEqual(self.wake("2027-01-12T08:00:00"), [])
        self.agenda(*rows, coverage="2027-01-11")
        self.assertEqual(self.look(66), [])
        self.agenda(*rows)
        self.assertEqual(len(self.look(66)), 1)  # 上午更新了日程，还来得及

    def test_hours(self):
        self.agenda(("课程", "2027-01-12T16:00:00"))
        self.assertEqual(self.wake("2027-01-12T04:50:00"), [])
        self.assertEqual(len(self.go("2027-01-12T05:00:30")), 1)

    def test_not_in_the_afternoon(self):
        self.agenda(("课程", "2027-01-12T16:00:00"))
        self.assertEqual(self.wake("2027-01-12T13:01:00"), [])

    def test_part_of_the_day_is_gone(self):
        self.agenda(("课程", "2027-01-12T09:00:00"), ("课程", "2027-01-12T13:00:00"), ("课程", "2027-01-12T16:00:00"))
        text, = self.wake("2027-01-12T11:00:00")
        self.assertIn("还", text)
        self.assertIn("2 节课，下一节 13:00", text)

    def test_torn_one_stays_gone_and_restart_does_not_repeat(self):
        self.agenda(("课程", "2027-01-12T10:00:00"))
        self.wake("2027-01-12T08:00:00")
        part = self.hut.nook["notes"]
        part.tear(part.notes[-1])
        self.assertEqual(self.look(130), [])
        again = notes.Notes(self.hut)
        self.assertEqual((again.papers, len(again.used)), (["2027-01-12"], 1))
        for _ in range(130):
            again.tick(self.clock)
            self.clock += 1
        self.assertEqual(again.notes, [])

    def test_clock_put_back(self):
        self.agenda(("课程", "2027-01-11T12:00:00"), ("课程", "2027-01-12T12:00:00"))
        self.wake("2027-01-11T08:00:00")
        first = self.go("2027-01-12T09:00:00")
        for when in ("2027-01-12T08:00:00", "2027-01-11T09:00:00", "2027-01-12T10:00:00"):
            self.assertEqual(self.go(when), first, when)

    def test_three_days_awake_with_evening_notes(self):
        """小屋一直开着：每天一张，换掉前一天的，句子不和昨天一样，晚上小人留的条都在。"""
        days = [date(2027, 1, 11) + timedelta(n) for n in range(3)]
        self.agenda(*(("课程", f"{d}T{10 + i}:30:00") for i, d in enumerate(days)))
        self.clock = moment("2027-01-10T23:00:00")
        self.live()
        part, seen = self.hut.nook["notes"], []
        for hour in range(1, 73):
            self.go(london(self.clock).replace(tzinfo=None, minute=0, second=0).__add__(timedelta(hours=1)).isoformat())
            t = london(self.clock)
            if t.hour == 21:
                self.assertTrue(part.pin("claude", f"{t.day} 日大家喝了咖啡。", "x"))
            for n in part.notes:
                if n["kind"] == "morning" and n["at"] not in [m["at"] for m in seen]:
                    seen.append(dict(n))
            self.assertLessEqual(len(self.papers()), 1)
        self.assertEqual([london(n["at"]).date() for n in seen], days)
        self.assertTrue(all(london(n["at"]).hour == 5 for n in seen))
        for i, n in enumerate(seen):
            self.assertIn(f"1 节课，{10 + i}:30", n["text"])
        self.assertEqual(sum(n["kind"] == "x" for n in part.notes), 3)
        shape = [n["text"].replace(f"{10 + i}:30", "") for i, n in enumerate(seen)]
        self.assertNotEqual(shape[0], shape[1])
        self.assertNotEqual(shape[1], shape[2])

    def test_yesterdays_paper_is_taken_down(self):
        self.agenda(("课程", "2027-01-11T12:00:00"))
        self.assertEqual(len(self.wake("2027-01-11T08:00:00")), 1)
        self.assertEqual(self.go("2027-01-12T15:00:00"), [])

    def test_summer_time_changes(self):
        """三月、十月换时那两天，也只贴一张，昨晚就是昨晚。"""
        for day, before in (("2027-03-28", "2027-03-27"), ("2027-10-31", "2027-10-30")):
            with self.subTest(day):
                self.agenda(("课程", f"{day}T12:00:00"), updated=before, coverage="2027-12-31")
                if hasattr(self, "hut"):
                    self.go(f"{before}T23:00:00")
                    self.hut.agenda.check_at = 0
                else:
                    self.wake(f"{before}T23:00:00")
                show = self.hut.nook["theatre"]
                show.log = [dict(play=show.play, ep=2, at=int(self.clock), night=before, cast=["claude", "gpt"], quote=["gpt", "好"], replay=False, id=day)]
                texts = {t for h in range(5) for m in (10, 40) for t in self.go(f"{day}T{h + 4:02}:{m}:00")}
                self.assertEqual(len(texts), 1)
                self.assertIn("第 2 集", texts.pop())
                self.assertEqual(self.hut.nook["notes"].papers.count(day), 1)

    def test_what_happened_last_night(self):
        self.clock = moment("2027-01-11T08:00:00")  # 周一
        self.live()
        a, rng = self.hut, random.Random(1)
        say = lambda: morning.compose(a, self.clock, [], 999, rng)[0]
        show, crafts, quiz, weekly = (a.nook[k] for k in ("theatre", "crafts", "quiz", "weekly"))
        row = dict(play=show.play, ep=3, at=int(self.clock - 40000), night="2027-01-10", cast=["claude", "gpt"], quote=["gpt", "好"], replay=False, id="1")
        self.assertEqual(say(), "")
        for change, want in ((dict(), "第 3 集"), (dict(ep=6), "演完"), (dict(replay=True), ""), (dict(night="2027-01-09"), "")):
            show.log = [{**row, **change}]
            self.assertIn(want, say()) if want else self.assertEqual(say(), "")
        show.log = []
        crafts.parties = [dict(id=str(i), at=int(moment("2027-01-10T20:00:00")), cast=["claude"], n=0, add=12) for i in range(10)]
        self.assertIn(f"《{crafts.name(0)}》", say())
        crafts.parties = []
        with mock.patch.object(crafts, "stage", lambda now: 5 if now >= self.clock else 4):
            self.assertRegex(say(), "薄荷.*摘")
        with mock.patch.object(crafts, "stage", lambda now: 5):  # 昨天就能摘了，不天天催
            self.assertEqual(say(), "")
        quiz.load().cards = {str(i): quiz.deck.blank("b", HIDDEN_TITLE, dict(q=str(i), a="答"), due="2027-01-11") for i in range(4)}
        quiz.deck.version += 1
        self.assertRegex(say(), "4 张")
        self.assertNotIn(HIDDEN_TITLE, say())
        quiz.deck.cards = {}
        quiz.deck.version += 1
        weekly.reports, weekly.read = [dict(week="2027-01-04", made=self.clock)], ""
        self.assertIn("周报", say())
        weekly.read = "2027-01-04"
        self.assertEqual(say(), "")
        weekly.reports = []

    def test_every_sentence_is_short_and_calm(self):
        facts = dict(what="12 节课和 12 件别的事", first="第一节 10:00", d=3, t=" 23:59", n=120, show="《面包店与怪盗》第 3 集", name="《泰晤士河上的渡船》")
        for key, rows in morning.WORDS.items():
            self.assertGreaterEqual(len(rows), 2, key)
            for s in rows:
                self.assertLessEqual(len(s.format(**facts)), 40)
                self.assertLessEqual(s.count("！"), 1)
                self.assertNotIn("主人", s)

    def test_opened_while_minimized_still_tells(self):
        self.agenda(("课程", "2027-01-12T12:00:00"))
        self.clock = moment("2027-01-12T07:00:00")
        self.live()
        with mock.patch.object(self.hut.root, "state", return_value="iconic"):
            self.hut.context(self.clock)
            self.run_for(1200, 4)
        self.assertEqual(len(self.papers()), 1)
        self.run_for(5)
        self.assertIn(morning.TITLE, self.hut.nook_seen[3])
        self.run_for(100)
        self.assertNotIn(morning.TITLE, str(self.hut.nook_seen))

    def test_morning_news_is_not_told_in_the_evening(self):
        """早上缩着贴的，晚上才打开小屋，横幅不再说「今天有 2 节课」。报还在板上。"""
        self.agenda(("课程", "2027-01-12T15:00:00"))
        self.clock = moment("2027-01-12T12:50:00")
        self.live()
        with mock.patch.object(self.hut.root, "state", return_value="iconic"):
            self.hut.context(self.clock)
            self.run_for(1200, 4)
        self.run_for(5)
        self.assertNotIn(morning.TITLE, str(self.hut.nook_seen))
        self.assertEqual(len(self.papers()), 1)

    def test_waits_for_a_party_to_end(self):
        """聚会占着横幅时不计时，散了再说。"""
        self.agenda(("课程", "2027-01-12T12:00:00"))
        self.wake("2027-01-12T07:00:00")
        part = self.hut.nook["notes"]
        with mock.patch.object(self.hut.house, "scene", mock.Mock()):
            part.news(self.clock + 80)
        self.assertGreater(part.flash[3], self.clock + 160)

    def test_an_episode_really_shown_last_night(self):
        self.clock = moment("2027-01-12T19:00:00")
        self.live(model=False)
        show = self.hut.nook["theatre"]
        self.assertFalse(show.start())
        self.until(lambda: show.log, 400)
        text, = self.go("2027-01-13T07:00:00")
        self.assertIn(f"《{PLAYS[show.log[0]['play']].name}》第 1 集", text)

    def test_bad_record(self):
        self.live()
        for bad in (3, {"days": 5, "used": [1]}, {"days": [None]}):
            self.keep("notes.json", dict(v=1, notes=[], pins=[], morning=bad))
            n = notes.Notes(self.hut)
            self.assertEqual((n.papers, n.used), ([], []))


class Back(Live):
    def test_waiting_note_is_asked_again_when_the_window_returns(self):
        self.live()
        part = self.hut.nook["notes"]
        note = part.post("今天好累", "claude")
        self.until(lambda: note["next"] > self.clock + 200, 60)  # 电池模式，说好四分钟后再问
        with mock.patch.object(self.hut.root, "state", return_value="iconic"):
            self.run_for(20, 4)
            self.assertGreater(note["next"], self.clock)
        self.says("那就早点歇着，别的明天再说。")
        self.assertLess(self.until(lambda: note["replies"], 40), 10)
