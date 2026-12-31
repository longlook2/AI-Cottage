"""界面卡住的记录，和电脑很忙时一帧要让出多少空。"""
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest import mock

from src.core import app
from src.life import pulse
from tests.hut import Room

BEAT = app.App.beat  # hut.py 会把它换成空的，先留一份


class Beats(unittest.TestCase):
    def run_at(self, p, at, parked=False):
        with mock.patch.object(pulse, "awake", return_value=at):
            return p.beat(parked, lambda: "开着：小窗。")

    def test_only_a_real_stall_is_written_and_once_an_hour(self):
        p = pulse.Pulse()
        self.assertEqual([self.run_at(p, t) for t in (100, 101, 105.9)], ["", "", ""])
        pulse.slowest[:] = "poll", 6.25
        text = self.run_at(p, 113)
        for part in ("界面停了 7.1 秒", "poll，6.2 秒", "开着：小窗。"):
            self.assertIn(part, text)
        self.assertEqual(pulse.slowest, ["", 0.0])
        self.assertEqual(self.run_at(p, 200), "")
        self.assertEqual(self.run_at(p, 3712), "")
        self.assertIn("没有哪一步超过半秒", self.run_at(p, 3720))

    def test_minimized_menus_and_sleep_do_not_count(self):
        p = pulse.Pulse()
        for at, parked in ((100, False), (120, True), (140, True), (160, False), (161, False)):
            self.assertEqual(self.run_at(p, at, parked), "")
        p.rest()
        self.assertEqual(self.run_at(p, 200), "")
        a = pulse.awake()  # 真的系统计时：在走，而且不含睡眠，所以不会比开机时间长
        time.sleep(.05)
        self.assertTrue(a < pulse.awake() <= time.monotonic() + 1)


class InTheHut(Room):
    def test_errors_and_answers_still_come_through(self):
        """计时那层外壳只看时间：出错照样报，返回值和参数都不变。"""
        hut = self.open()
        hut.root.report_callback_exception = oops = mock.Mock()
        hut.root.tk.call(hut.root.register(lambda: 1 / 0))
        self.assertIs(oops.call_args[0][0], ZeroDivisionError)
        self.assertEqual(int(hut.root.tk.call(hut.root.register(lambda a: int(a) + 1), 4)), 5)

    def test_stall_goes_to_the_error_log(self):
        hut = self.open(mini=False)
        hut.nook_open(hut.nook["keep"])
        with mock.patch.object(hut.root, "state", return_value="normal"):
            with mock.patch.object(pulse, "awake", return_value=50):
                hut.heartbeat()
            hut.root.after(0, lambda: time.sleep(.6))
            time.sleep(.01)
            hut.root.update()
            self.assertGreater(pulse.slowest[1], .5)
            with mock.patch.object(pulse, "awake", return_value=59):
                hut.heartbeat()
        text = Path(self.home, "error.log").read_text(encoding="utf-8")
        self.assertIn("界面停了 9.0 秒", text)
        self.assertIn("test_stall_goes_to_the_error_log", text)
        self.assertIn("开着：大窗", text)

    def test_a_slow_frame_leaves_room_for_the_next(self):
        hut = self.open(mini=True)
        hut.update()
        waits = []
        with mock.patch.object(hut.root, "after", side_effect=lambda ms, fn: waits.append(ms)), mock.patch.object(
                hut.root, "state", return_value="normal"), mock.patch.object(hut, "give_way", return_value=False):
            with mock.patch.object(hut.house, "tick", return_value=70):
                BEAT(hut)  # 第一帧要画整间屋子，慢一点正常
                hut.due = time.perf_counter() + 1
                BEAT(hut)
            with mock.patch.object(hut.house, "tick", side_effect=lambda *_: time.sleep(.2) or 70):
                BEAT(hut)
                hut.due = time.perf_counter() - 30  # 刚从睡眠里醒来
                BEAT(hut)
        self.assertEqual(waits[1], 70)
        self.assertGreaterEqual(waits[2], 200)
        self.assertEqual(waits[3], 1000)

    def test_update_returns_even_when_frames_are_slow(self):
        """以前一帧和一次刷新都比间隔久时，update() 会一直转下去，截图脚本就卡在这里。"""
        hut = self.open(mini=True)
        hut.update()
        end = time.time() + 6  # 到点恢复正常速度，坏了也不会真的卡死

        def slow(s):
            if time.time() < end:
                time.sleep(s)

        def tick(now, dt):
            slow(.08)
            hut.root.after_idle(slow, .03)
            return 20
        with mock.patch.object(app.App, "beat", BEAT), mock.patch.object(hut.house, "tick", tick), mock.patch.object(hut, "give_way", return_value=False):
            hut.beat()
            hut.root.update()
            hut.root.after_cancel(hut.beat_timer)
        self.assertLess(time.time(), end)


if __name__ == "__main__":
    unittest.main()
