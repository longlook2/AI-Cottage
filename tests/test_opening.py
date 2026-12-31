"""点「进入小屋」以后：旧记录再多，也要马上看见屋子。"""
import gc
import json
import os
import tempfile
import time
import tkinter as tk
import unittest
import weakref
from pathlib import Path
from unittest import mock

from src.core import app
from src.ui import onboarding
from src.usage import records
from tests.hut import Room, words

POLL = app.App.poll  # 测试用的小屋会换掉它，先留一份真的


class Reading(unittest.TestCase):
    def test_who_is_open_comes_before_old_records(self):
        with tempfile.TemporaryDirectory(prefix="opening-test-") as home:
            logs = Path(home, "claude", "projects", "one")
            logs.mkdir(parents=True)
            for n in range(3):
                Path(logs, f"{n}.jsonl").write_text('{"type":"x"}\n' * 200, encoding="utf-8")
            with mock.patch.object(records, "process_names", lambda muse, gemini: gemini.update({7: "反重力"}) or {"codex.exe"}):
                r = records.Records(os.path.join(home, "claude"), os.path.join(home, "codex"), home)
                job = r.refresh()
                next(job)
                self.assertEqual((r.running, r.gemini_pids, r.files, r.progress()), (True, {7: "反重力"}, {}, 0))
                seen = [r.progress() for _ in job]
                self.assertEqual(seen, sorted(seen))
                self.assertLess(max(seen), 100)
                self.assertIsNone(r.progress())
                self.assertEqual((len(r.files), r.got), (3, r.todo))
                next(r.refresh(), None)
                self.assertIsNone(r.progress())  # 以后每一轮都不再算「正在读取」


class FirstVisit(unittest.TestCase):
    def test_introduction_pictures_are_gone_before_the_cottage_opens(self):
        """介绍的图片要在主线程里清完。留给后台备份线程去清，界面会停四十多秒。"""
        made, start = [], tk.Image.__init__

        def watch(image, *args, **options):
            start(image, *args, **options)
            made.append(weakref.ref(image))
        self.addCleanup(gc.enable)
        gc.disable()  # 不靠碰巧轮到的回收
        with tempfile.TemporaryDirectory(prefix="first-visit-") as home, mock.patch.object(tk.Image, "__init__", watch), \
                mock.patch.object(tk.Misc, "wait_window", lambda root, win: win.destroy()):
            self.assertFalse(onboarding.welcome(home))
        self.assertTrue(made)
        self.assertEqual(sum(ref() is not None for ref in made), 0)


class Opening(Room):
    def slow(self, hut):
        """旧记录很多：先交出谁开着，然后要读很久。"""
        def job():
            yield
            time.sleep(.2)
            hut.records.got = 42
            yield
            hut.records.got = 80
            yield
            time.sleep(.02)
            hut.records.ready = True
        hut.records.ready, hut.records.todo, hut.records.got = False, 100, 0
        hut.records.refresh = job
        with mock.patch.object(hut.root, "after", lambda *a: None):
            POLL(hut)
        return hut

    def test_window_waits_for_the_first_picture(self):
        order = []
        with mock.patch.object(app.App, "poll", lambda s: order.append("data")), mock.patch.object(app.App, "beat", lambda s, once=False: order.append("picture")), \
                mock.patch.object(tk.Tk, "deiconify", lambda s: order.append("window")):
            hut = self.open()
            self.assertEqual(order, ["data", "picture", "window"])
            hut.build()  # 以后换大小窗照旧会自己露面
            self.assertEqual(order[-1], "window")

    def test_room_is_there_while_records_load(self):
        hut = self.slow(self.open())
        self.assertIsNotNone(hut.data)
        said = list(words(hut.root))
        self.assertIn(app.LOADING, said)
        self.assertIn("42%", said)
        self.assertNotIn("去填写 →", said)  # 还没读完，不能说没有
        with mock.patch.object(hut.root, "after", lambda *a: None):
            for _ in range(5):
                if hut.loading is None:
                    break
                POLL(hut)
        self.assertIsNone(hut.loading)
        said = list(words(hut.root))
        self.assertNotIn(app.LOADING, said)
        self.assertIn("去填写 →", said)

    def test_few_records_open_with_numbers(self):
        hut = self.open()
        with mock.patch.object(hut.root, "after", lambda *a: None):
            POLL(hut)
        self.assertIsNone(hut.loading)
        self.assertNotIn(app.LOADING, words(hut.root))

    def test_loading_words_fit(self):
        hut = self.slow(self.open())
        for lang in ("zh", "en", "ja", "ko", "es", "fr", "de"):
            for mini in (False, True):
                with self.subTest(lang=lang, mini=mini):
                    hut.settings.update(language=lang, mini=mini)
                    hut.build()
                    ui = hut.ui
                    said = [ui.itemcget(i, "text") for i in ui.find_all() if ui.type(i) == "text"]
                    self.assertEqual(said.count(app.tr(hut, app.LOADING)), 2 if mini else 3)
                    boxes = [(ui.itemcget(i, "text"), ui.bbox(i)) for i in ui.find_all() if ui.type(i) == "text" and
                             ui.itemcget(i, "text") in (app.tr(hut, app.LOADING), "42%")]
                    for n, (a, p) in enumerate(boxes):
                        for b, q in boxes[n + 1:]:
                            self.assertFalse(p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3], f"「{a}」和「{b}」叠在一起")


if __name__ == "__main__":
    unittest.main()
