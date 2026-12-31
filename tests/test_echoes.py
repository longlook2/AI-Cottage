"""前一两天真发生过的事会被聊起：只说记录里有的，每件一次，一天最多两次。"""
import random
import re
import unittest
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import mock

from src.art import crafts_art
from src.residents import echoes
from src.core import hearth
from src.residents import promises
from src.activities.plays import EPISODES, PLAYS
from tests.live import Live
from src.ui.wharf import moment

ALL = ("claude", "gpt", "muse", "gemini")
CASTS = (ALL[:2], ALL[:3], ALL, ("gemini", "gpt"), ("muse", "gemini", "claude"))
NOON, EVE = int(moment("2027-01-13T14:00:00")), int(moment("2027-01-12T20:30:00"))


def parts(who=ALL[:2], play="mars", ep=2, at=EVE):
    show = SimpleNamespace(log=[dict(play=play, ep=ep, at=at, night="2027-01-12", cast=list(who), replay=False)])
    craft = SimpleNamespace(finished=lambda: [(1, at, 6, list(who))], name=lambda n: crafts_art.PICTURES[n][0], mint=dict(cuts=[dict(id="m", at=at, cast=list(who))]),
                            photos=[dict(id="p", at=at, cast=list(who), quote=["gpt", "三、二、一，别动！"])])
    paper = SimpleNamespace(reports=[dict(week="2027-01-04", made=at, count=23, here=dict(claude=9, gpt=5, muse=12, gemini=7), quotes=[dict(who="muse", text="桥连上了，两边的岸也有了。")])])
    return dict(theatre=show, crafts=craft, weekly=paper)


def dates(who=ALL[:2], at=EVE):
    return ([dict(kind="coffee", plan="x", cast=list(who), at=at, finished=at + 60, said=[])], [dict(id="x", cast=list(who))])


class Echo(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        self.e = echoes.Echoes(self.home, random.Random(4))

    def test_nothing_recorded_nothing_said(self):
        self.assertIsNone(self.e.pick(ALL[:2], NOON))

    def test_table_matches_the_plays(self):
        self.assertEqual(set(echoes.SCENES), set(PLAYS))
        self.assertTrue(all(len(v) == EPISODES and all(len(r) == 3 for r in v) for v in echoes.SCENES.values()))
        self.assertEqual(len(echoes.HIDDEN), len(crafts_art.PICTURES))

    def test_no_name_before_it_is_told(self):
        for key, rows in echoes.SCENES.items():
            for ep, row in enumerate(rows, 1):
                for name, first in PLAYS[key].names.items():
                    self.assertFalse(first > ep and name in "".join(row), (key, ep, name))

    def test_every_set_is_clean(self):
        """每一套、每种人数都念得通：没有空格子，过得了检查，也不会被当成新的约定。"""
        for ep in range(1, 7):
            for play in PLAYS:
                for who in (ALL[:2], ALL[:3], ALL):
                    self.e.parts = lambda: parts(who, play, ep)
                    for key, kind, there, words, topic in self.e.events(NOON, *dates(who)):
                        for cast in CASTS:
                            if not there & set(cast):
                                continue
                            for _ in range(4):
                                said = self.e.tell(kind, there, words, cast)
                                self.assertEqual({k for k, _ in said}, set(cast))
                                for i, (k, s) in enumerate(said):
                                    with self.subTest(s):
                                        self.assertRegex(s, "^([一-鿿，、《》A-Za-z]+[。？！])+$")
                                        self.assertLessEqual(len(s), 27)
                                        self.assertEqual(hearth.flaw(k, s.replace("《", "").replace("》", ""), [], set(cast)), "")
                                        self.assertNotIn("主人", s)
                                self.assertIsNone(promises.detect(dict(kind="chat", cast=list(cast), said=said, at=NOON)))
                                self.assertIsNone(hearth.owed([dict(kind="chat", cast=list(cast), said=said, at=NOON, topic=topic)], cast, NOON))

    def test_the_one_who_missed_it_asks(self):
        self.e.parts = lambda: dict(theatre=parts(("gpt", "muse"))["theatre"])
        title, said, topic, key = self.e.pick(("gpt", "claude"), NOON)
        self.assertEqual(said[0][0], "claude")
        self.assertIn("没看" if "没看" in said[0][1] else "听说", said[0][1])
        self.assertEqual(key, "show-mars-2")
        self.assertIsNone(self.e.pick(("gemini", "claude"), NOON))  # 都没看过，聊不起来

    def test_when(self):
        self.assertEqual([echoes.ago(EVE, NOON + d * 86400, True) for d in (0, 1, 2)], ["昨晚", "前天晚上", ""])
        self.assertEqual(echoes.ago(NOON - 600, NOON), "")
        self.assertEqual(echoes.ago(NOON - 3 * 3600, NOON), "今天")
        self.assertEqual(echoes.ago(EVE, int(moment("2027-01-13T02:00:00"))), "")  # 半夜说昨天容易乱

    def test_once_each_and_twice_a_day(self):
        self.e.parts = lambda: parts()
        got = []
        for hour in range(9):
            now = NOON + hour * 3600
            if one := self.e.pick(ALL[:2], now):
                got.append(one[3])
                self.e.mark(one[3], now)
        self.assertEqual(len(got), 2)
        self.assertEqual(len(set(got)), 2)
        again = echoes.Echoes(self.home)
        again.parts = self.e.parts
        self.assertFalse({k for k, *_ in again.events(NOON)} & set(got))

    def test_quotes_worth_repeating(self):
        self.assertEqual(echoes.clause("三、二、一，别动！"), "")
        self.assertEqual(echoes.clause("桥连上了，两边的岸也有了。"), "桥连上了")
        self.assertEqual(echoes.clause("主人昨天说的。"), "")

    def test_bad_file(self):
        for text in ("[]", "{", '{"told": [1, ["a"], ["b", "c"], ["ok", 5]]}'):
            with open(self.home + "/echoes.json", "w", encoding="utf-8") as f:
                f.write(text)
            self.assertLessEqual(len(echoes.Echoes(self.home).told), 1)
        for at in ("1e30", "NaN", "-1e30", "1" + "0" * 400):  # 不可能的时间一算日期就出错，聊天会开不了头
            with open(self.home + "/echoes.json", "w", encoding="utf-8") as f:
                f.write('{"told": [["a", %s]]}' % at)
            self.assertTrue(echoes.Echoes(self.home).ready(NOON), at)


class InTheHut(Live):
    def test_last_night_is_talked_about_once(self):
        """昨晚放过一集，今天聊天时照实说，不请模型，聊完记下来。"""
        hut = self.live()
        t = hut.nook["theatre"]
        at = self.clock - 86400
        t.log = [dict(id="a", play="mars", ep=1, at=int(at), night="2026-12-25", cast=["claude", "gpt"], quote=["gpt", "好。"], replay=False)]
        soc = hut.social
        soc.rng = random.Random(1)
        when = echoes.ago(at, self.clock, True) or self.fail("时间没对上")
        hits = 0
        for _ in range(60):
            jobs = len(self.jobs)
            self.assertEqual(soc.begin(hut.house, self.clock, "chat", ("claude", "gpt")), "")
            s = hut.house.scene
            if s.echo:
                hits += 1
                self.assertEqual((s.echo, s.reason, len(self.jobs)), ("show-mars-1", "真发生的事", jobs))
                self.assertRegex("".join(x for _, x in s.lines), "慢船去火星")
                self.until(lambda: not hut.house.scene, 90)
                self.assertEqual(soc.history[0]["topic"], "旧事·《慢船去火星》第一集")
                self.assertIn("慢船去火星", hearth.happened(soc.history[0], "claude"))
            else:
                soc.end(hut.house, self.clock, "日常", True)
        self.assertEqual(hits, 1)
        self.assertEqual(self.saved("echoes.json")["told"][0][0], "show-mars-1")
        self.assertTrue(when)

    def test_true_events_wait_until_the_window_is_open(self):
        """每件只聊一次，最小化时主人看不见，就先留着。"""
        hut = self.live(model=False)
        hut.social.rng = random.Random(1)
        with mock.patch.object(hut.social.echoes, "pick", return_value=None) as pick:
            for background in (True, False):
                for _ in range(60):
                    self.assertEqual(hut.social.begin(hut.house, self.clock, "chat", ("claude", "gpt"), background=background), "")
                    hut.social.end(hut.house, self.clock, "日常", True)
                self.assertEqual(pick.called, not background)

    def test_shared_memories_skip_the_model(self):
        """聊往事照记录说，不交给模型改。"""
        hut = self.live()
        soc = hut.social
        soc.memory.books["claude"] = [dict(id="m1", at=int(self.clock) - 86400, kind="chat", title="洗碗", peers=["gpt"], quote="包装纸堆成小山了", note="和Codex聊到谁来洗碗。我说「包装纸堆成小山了。」")]
        hits = 0
        for _ in range(150):
            self.assertEqual(soc.begin(hut.house, self.clock, "chat", ("claude", "gpt")), "")
            s = hut.house.scene
            if s.topic.startswith("回忆·") and not s.job:
                hits += 1
                self.assertEqual((s.title, s.reason), ("又聊起谁来洗碗", "真发生的事"))
                self.assertIn("昨天", "".join(x for _, x in s.lines))
            soc.end(hut.house, self.clock, "日常", True)
        self.assertGreater(hits, 0)
        self.assertEqual([j.script[0] for j in self.jobs if j.script[0].startswith("回忆·")], [])
