"""跑久了、连着用才冒出来的毛病。都是过日子脚本里抓到的，各留一条。"""
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from src.core import app
from src.core import hearth
from src.residents import life
from src.usage import records
from tests.live import START, Live


class Crowd(Live):
    def test_two_people_who_make_room_do_not_stand_on_each_other(self):
        """聚会要用沙发，咖啡机和日程板前的两位都得让开，不能都挤到露台同一个位置。"""
        hut = self.live(model=False)
        people = hut.house.people
        people["muse"].order, people["gemini"].order = "plan", "brew"
        self.run_for(1)
        self.assertEqual(hut.social.begin(hut.house, self.clock, "game", ("claude", "gpt")), "")
        self.run_for(9)
        a, b = people["muse"], people["gemini"]
        self.assertNotIn(a.routine, ("plan", "brew"))
        self.assertNotIn(b.routine, ("plan", "brew"))
        self.assertGreater(abs(a.x - b.x) + abs(a.y - b.y), 8)

    def test_muse_makes_room_at_the_board_while_studying(self):
        """陪读时 Muse 在秘书室看书，别人来看便条，两个人不能挤在板前。"""
        hut = self.live()
        hut.nook["focus"].start(25, "", self.clock)
        self.run_for(15)
        muse, codex = hut.house.people["muse"], hut.house.people["gpt"]
        self.assertEqual((muse.routine, muse.path), ("study", []))
        hut.nook["notes"].post("辛苦啦", "gpt", self.clock)
        self.until(lambda: codex.held == "board" and not codex.path, 40)
        self.run_for(2)
        self.assertGreater(abs(muse.x - codex.x), 14)
        self.until(lambda: hut.house.errand is None and not muse.path and muse.x == 353, 120)


    def test_reader_steps_aside_when_claude_goes_to_the_shelf(self):
        """Claude 去书架查资料，正在同一处翻书的人要让开。"""
        hut = self.live(model=False)
        people = hut.house.people
        people["gemini"].order = "novel"
        self.until(lambda: people["gemini"].routine == "novel" and not people["gemini"].path, 40)
        self.turn("claude", "busy")
        hut.data["claude"]["doing"] = ["read", "翻资料"]
        self.until(lambda: people["claude"].spot == "shelf" and not people["claude"].path, 40)
        self.run_for(2)
        a, b = people["claude"], people["gemini"]
        self.assertGreater(abs(a.x - b.x) + abs(a.y - b.y), 8)


    def test_clock_set_back_does_not_keep_anyone_at_the_board(self):
        """正看着便条，电脑时钟被往回调了两小时，不能一直站在板前等时间追上来。"""
        hut = self.live()
        notes = hut.nook["notes"]
        self.says("在呢，刚回来。")
        notes.post("在吗", "gpt", self.clock)
        self.until(lambda: notes.errand and notes.errand["stage"] == "look", 60)
        self.clock -= 7200
        self.until(lambda: notes.errand is None and hut.house.errand is None, 60)
        self.until(lambda: notes.notes[-1]["replies"], 300)


class Saves(Live):
    OURS = ("memories", "promises", "social", "bonds", "moments", "theatre", "decor", "settings", "term")

    def test_unreadable_save_is_kept_aside(self):
        """存档坏了照常开，但坏的那份要留着，不能被空记录盖掉。"""
        for name in self.OURS:
            self.keep(name + ".json", "{坏" + name)
        hut = app.App(self.home)
        self.addCleanup(hut.root.destroy)
        hut.root.withdraw()
        for name in self.OURS:
            with self.subTest(name):
                self.assertEqual(Path(self.home, name + ".json.bad").read_text(encoding="utf-8"), "{坏" + name)

    def test_save_in_use_for_a_moment_is_not_taken_for_empty(self):
        """杀毒软件或备份正占着文件，等一下再读，不当成没有。"""
        path, real, tries = str(Path(self.home, "a.json")), open, []
        records.save_json(path, [1])

        def busy(*a, **k):
            tries.append(a)
            if len(tries) < 3:
                raise PermissionError(13, "占用")
            return real(*a, **k)
        with mock.patch.object(records, "open", busy, create=True):
            self.assertEqual(records.load_save(path), [1])

    def test_diary_lines_missed_by_a_full_disk_are_written_the_next_day(self):
        """午夜前没存上的那几行，第二天一有新记录就补上。"""
        diary = life.Diary(self.home, [], mock.Mock(items=[]))
        row = lambda i, at: dict(id=str(i), at=at, kind="chat", title="聊天", cast=["claude", "gpt"], who="claude", said=[["claude", "好"]])
        with mock.patch.object(life, "save_json", side_effect=OSError(28, "满")):
            diary.add(row(1, START))
        self.assertTrue(diary.failed)
        diary.add(row(2, START + 86400))
        self.assertFalse(diary.failed)
        again = life.Diary(self.home, [], mock.Mock(items=[]))
        self.assertEqual([[r["id"] for r in again.get(life.day(at))] for at in (START, START + 86400)], [["1"], ["2"]])


class Queue(Live):
    def test_a_question_nobody_waits_for_does_not_run_later(self):
        """最小化又选了“暂停”，模型不跑。等回来时早就过时的问题不该再占显卡。"""
        hut = self.live()
        hut.house.scene = mock.Mock(job=mock.Mock(done=False))
        said = []
        for _ in range(3):
            hut.ask(("muse",), ("", "", "", ()), None, 60, lambda lines, why: said.append(why))
        hut.house.scene = None
        self.clock += 200
        for _ in range(4):
            hut.nook_model(self.clock)
        self.assertEqual((self.jobs, said), ([], ["生成超时"] * 3))
        self.assertFalse(hut.asking)


class OneModel(unittest.TestCase):
    def test_two_jobs_never_run_together(self):
        """主人边等回话边点了聚会：第二个等第一个写完再启动。"""
        running, most, gate = [], [], threading.Lock()

        class Popen:
            returncode = 0

            def __init__(self, *a, **k):
                with gate:
                    running.append(self)
                    most.append(len(running))

            def communicate(self, input=None, timeout=None):
                time.sleep(.15)
                with gate:
                    running.remove(self)
                return "好".encode(), None

            def poll(self):
                return 0
        with mock.patch.object(hearth, "power_guard", lambda *a: ""), mock.patch.object(hearth, "gpu_guard", lambda: ("", 8000)), \
                mock.patch.object(hearth, "choose", lambda *a: "4B"), mock.patch.object(hearth.subprocess, "Popen", Popen):
            read = lambda raw, cast, topic: ("", [("muse", raw.decode())], "")
            jobs = [hearth.Job(Path("engine"), ("muse",), ("", "提示", "语法", []), reader=read) for _ in range(3)]
            end = time.monotonic() + 10
            while not all(j.done for j in jobs) and time.monotonic() < end:
                time.sleep(.02)
        self.assertEqual((max(most), len(most)), (1, 3))
        self.assertTrue(all(j.lines for j in jobs))
