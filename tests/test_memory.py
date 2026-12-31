"""角色记忆、约定和它们的存档。"""
import ctypes
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path

from src.life import cards
from src.core import hearth
from src.residents import promises
from src.residents import reply
from src.usage.records import load_json, save_json
from src.ui.wharf import london

TALK = ["晚风真舒服。", "我带了热茶来。", "河上有条小船。", "灯影晃得好看。", "这里能坐很久。", "那就再待会儿。"]


def utc(*a):
    return int(datetime(*a, tzinfo=timezone.utc).timestamp())


def entry(cast=("claude", "muse"), kind="chat", topic="周末的早餐", said=TALK, at=utc(2026, 12, 26, 15), **more):
    return dict(at=at, kind=kind, title="测试", cast=list(cast), topic=topic, cut=False,
                said=[[cast[i % len(cast)], s] for i, s in enumerate(said)], **more)


INVITE = entry(topic="相约·看电影", said=[*TALK[:4], "待会一起看电影吗？", "好啊，我带上小毯子。"])


def hold(path, seconds):
    """像杀毒软件那样独占一个文件，过一会儿放开。"""
    k = ctypes.WinDLL("kernel32")
    k.CreateFileW.restype, k.CreateFileW.argtypes = ctypes.c_void_p, [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
    k.CloseHandle.argtypes = [ctypes.c_void_p]
    handle = k.CreateFileW(str(path), 0x80000000, 0, None, 3, 0, None)
    timer = threading.Timer(seconds, k.CloseHandle, (handle,))
    timer.start()
    return timer


class Home(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-test-")
        self.addCleanup(folder.cleanup)
        self.home = folder.name


class Memory(Home):
    def note(self, e, who):
        mem = hearth.Memory(self.home)
        mem.books = {k: [] for k in mem.books}
        mem.remember(e)
        return mem.books[who][0]["note"] if mem.books[who] else None

    def test_event_plus_own_words(self):
        self.assertEqual(self.note(entry(), "muse"), "和Claude聊到周末的早餐。我说「我带了热茶来。」")
        self.assertTrue(self.note(entry(kind="visit"), "claude").startswith("去Muse那儿串门，聊到周末的早餐。"))
        self.assertTrue(self.note(entry(kind="visit"), "muse").startswith("Claude来串门，"))
        self.assertTrue(self.note(entry(kind="card", topic="赴约·card", plan="x"), "muse").startswith("和Claude如约一起写卡片。"))

    def test_made_up_owner_stories_are_not_brought_up_again(self):
        mem = hearth.Memory(self.home)
        mem.books = {k: [] for k in mem.books}
        topic = "开课·给小屋主人写一张加油字条"
        mem.remember(entry(topic=topic, said=["写张字条吧。", "我昨天看见他收拾书架，手抖得厉害。", *TALK[2:]]))
        self.assertIn("小屋主人", mem.books["claude"][0]["note"])
        self.assertIsNone(mem.recall("muse", ("claude", "muse"), "chat"))
        self.assertEqual(len(mem.books["muse"]), 1)  # 只是不再提，记录还在
        self.assertIsNotNone(mem.recall("claude", ("claude", "muse"), "chat"))

    def test_movie_without_a_promise_still_says_movie(self):
        said = [s for _, s in promises.activity("movie", list(hearth.NAMES))[1]]
        for topic in ("", "现场·movie"):  # 原创台词没有话题，模型写的有
            e = entry(tuple(hearth.NAMES), "movie", topic, said)
            self.assertTrue(self.note(e, "claude").startswith("和Codex、Muse、Gemini一起看电影。我说「"), self.note(e, "claude"))

    def test_promise_is_remembered_by_its_own_words(self):
        self.assertEqual(self.note(INVITE, "claude"), "和Muse约好一起看电影。我说「待会一起看电影吗？」")
        self.assertIn("好啊，我带上小毯子。", self.note(INVITE, "muse"))

    def test_what_is_not_worth_keeping(self):
        self.assertIsNone(self.note({**entry(), "cut": True}, "muse"))
        circles = entry(said=["左右反了。", "左右反了呀。", "左右反了吗？", "左右反了吧。", "左右反了！", "左右反了呢。"])
        self.assertIsNone(self.note(circles, "muse"))
        self.assertIsNotNone(self.note({**circles, "plan": "x"}, "muse"))  # 兑现了的约定总要记

    def test_survives_reload_and_keeps_the_newest_80(self):
        mem = hearth.Memory(self.home)
        for i in range(85):
            mem.remember(entry(at=1798300000 + i))
        again = hearth.Memory(self.home)
        self.assertEqual(again.books, mem.books)
        self.assertEqual((len(again.books["muse"]), again.books["muse"][0]["at"]), (80, 1798300084))

    def test_recall_only_with_the_same_friends(self):
        mem = hearth.Memory(self.home)
        mem.remember(entry())
        self.assertEqual(mem.recall("muse", ["claude", "muse"], "chat")["me"], "muse")
        self.assertIsNone(mem.recall("muse", ["gpt", "muse"], "chat"))
        self.assertIsNone(mem.recall("muse", ["claude", "muse"], "chat", [f"回忆·{entry()['at']}"]))
        mem.books["muse"][0]["note"] = "Claude「早。」  Muse「早呀。」"  # 旧版的零散摘录
        self.assertIsNone(mem.recall("muse", ["claude", "muse"], "chat"))

    def test_old_fragments_are_repaired_once_and_nothing_is_lost(self):
        e, mem = entry(), hearth.Memory(self.home)
        mem.remember(e)
        mem.books["muse"][0]["note"] = "Claude「早。」  Muse「早呀。」"
        hearth.repair_notes([e], mem)
        self.assertEqual(mem.books["muse"][0]["note"], "和Claude聊到周末的早餐。我说「我带了热茶来。」")
        before = Path(mem.path).read_bytes()
        hearth.repair_notes([e], mem)
        self.assertEqual(Path(mem.path).read_bytes(), before)
        self.assertEqual([len(mem.books[k]) for k in ("claude", "muse")], [1, 1])

    def test_damaged_file_does_not_stop_the_hut(self):
        for text in ("", "{", "[]", '{"muse": 3}', '{"muse": [{"at": "x"}, null]}'):
            Path(self.home, "memories.json").write_text(text, encoding="utf-8")
            self.assertEqual(sum(map(len, hearth.Memory(self.home).books.values())), 0)


class Promises(Home):
    def test_when(self):
        at = utc(2026, 12, 26, 15)  # 伦敦周六下午三点
        for words, expected in {"今晚": (26, 20, 0), "明天下午": (27, 15, 0), "明天下午四点": (27, 16, 0), "今晚八点半": (26, 20, 30),
                                "后天早上": (28, 9, 0), "待会": (26, 15, 10), "半小时后": (26, 15, 30), "两小时后": (26, 17, 0)}.items():
            t = london(promises.when(at, words))
            self.assertEqual((t.day, t.hour, t.minute), expected, words)

    def test_summer_time(self):
        t = london(promises.when(utc(2027, 6, 1, 12), "今晚八点"))  # 夏令时，伦敦比 UTC 快一小时
        self.assertEqual((t.day, t.hour), (1, 20))

    def test_only_accepted_invitations_count(self):
        p = promises.detect(INVITE)
        self.assertEqual((p["kind"], p["cast"], p["due"]), ("movie", ["claude", "muse"], INVITE["at"] + 600))
        for answer in ("改天再说吧。", "我没空。", "好啊，不过看情况。", "晚风真舒服呀。"):
            e = entry(said=[*TALK[:4], "待会一起看电影吗？", answer])
            self.assertIsNone(promises.detect(e), answer)
        self.assertIsNone(promises.detect({**INVITE, "cut": True}))

    def test_book_keeps_one_and_marks_it_done(self):
        book = promises.Book(self.home, [])
        book.record(INVITE)
        book.record({**INVITE, "at": INVITE["at"] + 60})
        self.assertEqual(len(book.waiting()), 1)
        book.record(entry(kind="movie", plan=book.items[0]["id"], finished=INVITE["at"] + 900))
        again = promises.Book(self.home, [])
        self.assertEqual((len(again.waiting()), again.items[0]["done"]), (0, INVITE["at"] + 900))


class Files(Home):
    def test_save_and_load(self):
        path = str(Path(self.home, "x.json"))
        save_json(path, {"名字": "小屋"})
        self.assertEqual(load_json(path), {"名字": "小屋"})
        self.assertEqual([p.name for p in Path(self.home).iterdir()], ["x.json"])  # 不留临时文件
        self.assertIsNone(load_json(path + "没有"))

    def test_a_file_held_by_another_program_is_not_lost(self):
        """杀毒软件或网盘占着存档时，等一等再读；一直占着也不能拿空记录盖掉它。"""
        path = Path(self.home, "notes.json")
        for held, keep in ((.05, "旧"), (.6, None)):
            path.write_text('["旧"]', encoding="utf-8")
            free = hold(path, held)
            store = reply.Store(self.home, "notes.json")
            data = store.load()
            self.assertEqual(data, [keep] if keep else None)
            if not keep:
                self.assertFalse(store.save(["新"]))  # 还占着，先不写
            free.join()
            self.assertTrue(store.save(["新"]))
            self.assertEqual(load_json(path), ["新"])
            self.assertEqual(Path(self.home, "notes.json.bad").exists(), not keep)
        self.assertEqual(load_json(path.with_name("notes.json.bad")), ["旧"])

    def test_quiz_cards_held_by_another_program_are_not_lost(self):
        folder = Path(self.home)
        deck = cards.Deck(folder)
        deck.add("b", "书", [dict(q="问", a="答", src="", ask="", doubt="")])
        deck.save()
        free = hold(deck.path, .05)
        self.assertEqual(len(cards.Deck(folder).cards), 1)
        free.join()
        free = hold(deck.path, .6)
        late = cards.Deck(folder)
        self.assertTrue(late.error)
        self.assertRaises(OSError, late.save)
        free.join()
        late.save()
        (folder / "quiz-打不开.bin").replace(deck.path)
        self.assertEqual(len(cards.Deck(folder).cards), 1)


if __name__ == "__main__":
    unittest.main()
