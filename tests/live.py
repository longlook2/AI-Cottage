"""让测试小屋真的过日子：自己拨钟，照正常顺序走每一秒，本地模型用假的。"""
import json
import random
from pathlib import Path
from time import monotonic
from types import SimpleNamespace
from unittest import mock

from src.core import hearth
from tests.hut import Room

START = 1_798_300_000  # 伦敦 2026 年 12 月的一个下午


class Live(Room):
    def setUp(self):
        super().setUp()
        self.clock, self.jobs, self.answer, self.note, self.slow = START, [], None, "电池模式", 3
        random.seed(5)

        class Job:
            """照真的那样先写再检查，写坏了就报没通过。"""
            def __init__(job, root, cast, script, mode="智能", background=False, reader=None, limit=None):
                job.cast, job.script, job.started, job.background = tuple(cast), script, monotonic(), background
                job.reader, job.limit, job.left, job.stopped = reader, limit, self.slow, False
                job.done, job.lines, job.note, job.model, job.detail, job.title, job.topic, job.memo = False, None, "本地生成中", "", "", "", "", ""
                self.jobs.append(job)

            def cancel(job):
                job.stopped = job.done = True

            def step(job):
                job.left -= 1
                if job.done or job.left > 0:
                    return
                job.done, raw = True, self.answer and job.reader and self.answer(job.cast, job.script)
                if not raw:
                    job.note = self.note
                    return
                try:
                    job.title, job.lines, job.memo = job.reader(raw.encode(), job.cast, "")
                    job.note = "本地生成"
                except ValueError as e:
                    job.note, job.detail = "对白未通过检查", str(e)
        for p in (mock.patch("time.time", lambda: self.clock), mock.patch.object(hearth, "Job", Job),
                  mock.patch.object(hearth, "available", return_value=["4B"]), mock.patch.object(hearth, "power_guard", return_value="")):
            p.start()
            self.addCleanup(p.stop)

    def tearDown(self):
        """部件出错会被小屋接住，只写日志。测试里不许有。"""
        if hasattr(self, "hut"):
            self.assertEqual(self.hut.nook_bad, set())

    def live(self, states="idle", model=True, **settings):
        """开一间有数据的小屋。states 可以是一个词，也可以是 {谁: 状态}。"""
        hut = self.hut = self.open(**{"mini": True, "local_chat": "智能" if model else "关闭", **settings})
        # Simulate walking regardless of the desktop animation preference.
        hut.house.still = False
        hut.update()
        hut.social.delay = 1e9
        hut.notify = mock.Mock()
        for w in hut.data:
            self.turn(w, states if isinstance(states, str) else states.get(w, "idle"))
        self.run_for(2)
        return hut

    def turn(self, who, state):
        """真实状态变了：忙起来、空下来、关掉。"""
        d = self.hut.data[who]
        d["state"], d["doing"] = state, [{"busy": "write", "waiting": "ask"}.get(state, ""), "写文件"]
        self.hut.direct()

    def run_for(self, seconds, step=1):
        hut = self.hut
        away = step > 1  # 最小化时四秒一次
        for i in range(max(1, int(seconds / step))):
            self.clock += step
            if not i % 2:
                hut.direct()  # 真实小屋约两秒读一次记录
            for job in self.jobs:
                job.step()
            hut.social_tick(self.clock, background=away)
            hut.nook_model(self.clock)
            for _ in range(4 if not away else 1):
                hut.house.tick(self.clock, step / 4 if not away else step)
            hut.nook_tick(self.clock)
            if not away:
                for v in hut.views:
                    v.draw(self.clock)
                hut.draw_banner(self.clock)
                hut.show()

    def until(self, test, limit=90, why=""):
        """最多等 limit 秒，返回实际等了多久。"""
        for n in range(limit):
            if test():
                return n
            self.run_for(1)
        self.fail(why or f"等了 {limit} 秒也没等到")

    def says(self, *lines):
        """模型依次写出这些话，说话人照要求填好。写完了就一直用最后一句。"""
        left = list(lines)

        def write(cast, script):
            return "\n".join(f"{hearth.NAMES[w]}：{left.pop(0) if len(left) > 1 else left[0]}" for w in cast)
        self.answer = write

    def saved(self, name):
        return json.loads(Path(self.home, name).read_text(encoding="utf-8"))

    def keep(self, name, data):
        Path(self.home, name).write_text(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def words_on(self, part):
        from tests.hut import words
        return " ".join(words(part.win.top))

    def sheet(self, part):
        """打开窗口但不显示。"""
        part.open()
        part.win.top.withdraw()
        return part.win

    @staticmethod
    def fake_event(x, y, view):
        return SimpleNamespace(x=x * view.zoom, y=y * view.zoom)
