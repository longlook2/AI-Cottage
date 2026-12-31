"""陪读：开始、到点、提前结束、关了再开，以及这段时间小屋是不是真的安静。"""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from src.activities import focus
from src.residents import reply
from src.residents.house import READING
from tests.live import START, Live


class Study(Live):
    def timer(self, *a, **k):
        self.live(*a, **k)
        return self.hut.nook["focus"]

    def test_everyone_reads_in_their_own_room(self):
        f = self.timer({"gemini": "offline", "gpt": "busy"})
        f.start(25, "线性代数")
        self.run_for(20)
        h = self.hut.house
        for w in ("claude", "muse"):
            p = h.people[w]
            self.assertEqual((p.room, p.x, p.y), READING[w])
            self.assertEqual(p.pose(self.clock)[0], "book")
            self.assertEqual(self.hut.doing(w), "在看书")
        self.assertEqual(h.people["gpt"].spot, "desk")  # 真在忙的照样忙
        self.assertTrue(h.people["gemini"].asleep())
        self.assertEqual(self.hut.nook_seen[3:], ("线性代数 · 还剩 25 分钟", False))

    def test_all_four_reach_their_places(self):
        f = self.timer()
        f.start(15)
        self.run_for(20)
        self.hut.invite("brew")
        self.assertEqual(self.hut.notice, "陪读中，到点了再一起玩")
        self.hut.pair()
        self.assertEqual(self.hut.notice, "陪读中，到点了再碰杯")
        self.run_for(5)
        for w, at in READING.items():
            p = self.hut.house.people[w]
            self.assertEqual((p.room, p.x, p.y), at)

    def test_quiet_until_the_end_then_one_ring_and_coffee(self):
        f = self.timer()
        self.hut.social.delay = 0
        f.start(15, "线性代数")
        loud, levels = [], set()
        for i in range(894):
            self.run_for(1)
            self.assertIsNone(self.hut.house.scene)
            self.assertFalse(self.hut.moments.shown)
            loud.append(self.hut.nook_seen[4])
            levels.add(f.items(self.clock)[0][1][0])
        self.hut.notify.assert_not_called()
        self.assertEqual(levels, {4, 3, 2, 1})
        self.assertFalse(any(loud[:830]))
        self.assertTrue(all(loud[-50:]))  # 最后一分钟才亮
        self.run_for(10)
        self.hut.notify.assert_called_once()
        scene = self.hut.house.scene
        self.assertEqual((scene.kind, scene.intent), ("coffee", "陪读结束"))
        self.assertFalse(self.hut.house.quiet)
        self.assertEqual(f.minutes(0, self.clock + 1), 15)
        self.until(lambda: not self.hut.house.scene, 120)
        self.hut.notify.assert_called_once()

    def test_a_party_in_progress_breaks_up_first(self):
        f = self.timer()
        h = self.hut
        h.social.begin(h.house, self.clock, "game", ("claude", "gpt"))
        self.until(lambda: h.house.scene.speaking, 30)
        f.start(25)
        self.assertIsNone(h.house.scene)
        self.assertTrue(h.social.history[0]["cut"])
        self.assertIn("各自回去看书", h.notice)
        f.stop()
        self.run_for(2)
        h.social.begin(h.house, self.clock, "chat", ("claude", "gpt"))
        self.until(lambda: h.house.scene.index >= len(h.house.scene.lines) - 2, 60)
        f.start(25)
        self.assertTrue(h.house.scene)  # 只差两句，让他们说完
        self.until(lambda: not h.house.scene, 20)
        self.assertFalse(h.social.history[0]["cut"])

    def test_nobody_to_drink_with(self):
        f = self.timer("busy")
        f.start(15)
        self.run_for(905)
        self.assertIsNone(self.hut.house.scene)
        self.hut.notify.assert_called_once()
        self.assertIn("15 分钟到了", self.hut.nook_seen[3])

    def test_early_stop_counts_what_was_done(self):
        f = self.timer()
        f.start(45, "论文")
        self.run_for(30)
        f.stop()
        self.assertEqual((f.log, self.hut.house.quiet), ([], False))
        f.start(45, "论文")
        self.run_for(12 * 60)
        f.stop()
        self.assertEqual(f.totals(self.clock)[0], 12)
        self.assertFalse(f.log[0]["done"])
        self.hut.notify.assert_not_called()

    def test_reopen_goes_on_or_records_quietly(self):
        f = self.timer()
        f.start(25, "论文")
        self.run_for(60)
        f.close()
        self.clock += 300
        self.hut.house.quiet = False
        again = focus.Focus(self.hut)
        self.assertTrue(self.hut.house.quiet)
        self.assertEqual(round(again.left(self.clock) / 60), 19)
        self.clock += 3600
        late = focus.Focus(self.hut)
        self.assertIsNone(late.now)
        self.assertFalse(self.hut.house.quiet)
        self.assertEqual((late.log[-1]["secs"], late.log[-1]["done"]), (1500, True))
        self.hut.notify.assert_not_called()
        self.assertEqual(late.news(self.clock)[3:], ("上次那段陪读到点了，记下 25 分钟", False))
        self.assertEqual(len(focus.Focus(self.hut).log), 1)  # 再开也只记一次

    def test_computer_slept_past_the_end(self):
        f = self.timer()
        f.start(25)
        self.clock += 7200
        self.run_for(1)
        self.assertIsNone(f.now)
        self.hut.notify.assert_not_called()
        self.assertEqual(f.minutes(0, self.clock), 25)

    def test_clock_set_back_does_not_trap_the_house(self):
        f = self.timer()
        f.start(15)
        self.clock -= 86400
        self.run_for(1)
        self.assertLessEqual(f.left(self.clock), 15 * 60)

    def test_ends_while_minimised(self):
        f = self.timer()
        f.start(15)
        with mock.patch.object(self.hut.root, "state", return_value="iconic"):
            self.run_for(912, step=4)
        self.hut.notify.assert_called_once()
        self.assertEqual(len(f.log), 1)

    def test_owner_reads_in_the_chair(self):
        f = self.timer()
        s = self.hut.nook["seat"]
        s.sit()
        self.run_for(20)
        f.start(25)
        self.run_for(20)
        self.assertEqual(self.hut.house.guest.pose(self.clock)[0], "study")
        self.assertEqual(self.hut.house.company, ())
        self.assertIn("在看书", s.absent())
        self.assertIn("陪读中", s.play("coffee"))
        s.say("看完了吗")
        self.assertIsNone(s.pending)
        self.run_for(700)
        self.assertTrue(s.seated)  # 看书时不会因为没说话被请走
        self.says("看完啦，过来坐。")
        f.stop()
        self.until(lambda: s.talk["said"][-1][0] != "owner", 60)

    def test_minutes_cut_at_the_edges(self):
        f = self.timer()
        t = datetime(2026, 12, 20, tzinfo=timezone.utc).timestamp()  # 周日零点
        f.log = [dict(start=t - 600, secs=1500, plan=25, subject="x", done=True)]
        self.assertEqual((f.minutes(t - 3600, t), f.minutes(t, t + 3600), f.minutes(t + 3600, t + 7200)), (10, 15, 0))
        self.assertEqual([n for _, n in f.week(t + 3600)][-2:], [10, 15])
        self.assertEqual(f.totals(t + 3600), (15, 25))
        self.assertEqual(f.totals(t + 86400 + 3600), (0, 0))  # 周一重新算

    def test_bad_files(self):
        self.live()
        for bad in ("{坏", "[]", '{"now": {"start": "x"}, "log": 5, "length": "y"}', '{"now": {"start": 5, "plan": 99, "subject": ""}, "log": [{"start": 1}, null, {"start": 5, "secs": 99999999, "plan": 1, "subject": "", "done": true}]}'):
            self.keep("focus.json", bad)
            f = focus.Focus(self.hut)
            self.assertEqual((f.log, f.now, f.length), ([], None, 25), bad)
        self.assertTrue(Path(self.home, "focus.json.bad").exists())
        with mock.patch.object(reply, "save_json", side_effect=OSError):
            f.start(15)
        self.assertTrue(f.store.failed)

    def test_private_hides_the_subject(self):
        f = self.timer(private=True)
        f.start(25, "线性代数")
        self.run_for(1)
        self.assertEqual(self.hut.nook_seen[3], "还剩 25 分钟")


class Window(Live):
    def agenda(self, *titles):
        d = datetime.fromtimestamp(START, timezone.utc)
        self.keep("agenda.json", {"updated": d.isoformat(), "coverage": (d + timedelta(days=30)).isoformat(),
                                  "items": [{"kind": "课程" if i % 2 else "任务", "title": t, "start": (d + timedelta(days=i + 1)).isoformat()} for i, t in enumerate(titles)]})

    def test_choose_start_stop(self):
        self.agenda("写报告", "离散数学", "离散数学", "很长很长的课程名字" * 5, "复习", "第六件")
        self.live()
        f = self.hut.nook["focus"]
        self.assertEqual(f.subjects()[:2], ["写报告", "离散数学"])
        self.assertEqual(len(f.subjects()), 4)
        w = self.sheet(f)
        self.check_layout(self.hut, "陪读", w.cv)
        w.choose(length=45)
        w.choose(subject="离散数学")
        w.begin()
        self.assertEqual((f.now["plan"], f.now["subject"]), (45, "离散数学"))
        self.run_for(120)
        self.check_layout(self.hut, "陪读中", w.cv)
        self.assertIn("43:00", self.words_on(f))
        w.stop()
        self.assertTrue(f.now)
        self.assertIn("确定结束", self.words_on(f))
        self.check_layout(self.hut, "确定结束", w.cv)
        w.stop()
        self.assertIsNone(f.now)
        self.assertIn("看了 2 分钟", self.words_on(f))
        w.fields["subject"].insert(0, "自己写的")
        w.begin()
        self.assertEqual((f.now["plan"], f.now["subject"]), (45, "自己写的"))
        w.stop(), w.stop()
        self.assertIn("还不到一分钟", self.words_on(f))

    def test_after_the_bell_and_week_bars(self):
        self.live()
        f = self.hut.nook["focus"]
        for i in range(7):
            f.log.append(dict(start=START - i * 86400 - 7200, secs=i * 1500, plan=45, subject="x", done=True))
        w = self.sheet(f)
        self.check_layout(self.hut, "有一周记录", w.cv)
        self.assertIn("自己写就行", self.words_on(f))
        w.begin()
        self.run_for(1505)
        self.assertIn("歇 5 分钟再来", self.words_on(f))
        self.check_layout(self.hut, "到点以后", w.cv)
        w.begin(f.last["plan"], f.last["subject"])
        self.assertEqual(f.now["subject"], "看书")
