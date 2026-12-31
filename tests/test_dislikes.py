"""「不喜欢这段」：题目不再抽到，原句不再出现，能撤回，屏蔽多了也不会没话说。"""
import random
import tkinter as tk
import unittest
from unittest import mock
from tempfile import TemporaryDirectory

from src.residents import banter
from src.core import hearth
from src.residents import reply
from src.residents import topics
from tests.hut import words
from tests.live import Live
from tests.test_topics import ALL, NOON, NOBODY, raw


def entry(table="chat", name="洋葱辣眼睛", cast=ALL[:2], at=NOON, **more):
    kind = more.pop("kind", table)
    said = topics.play(table, name, cast, random) if name in topics.BONES[table] else [(cast[i % len(cast)], s) for i, s in enumerate(more.pop("lines"))]
    return {**dict(kind=kind, title=name, cast=list(cast), said=[list(x) for x in said], at=at, topic=name, event_id=f"{at}-{name}"), **more}


class Dislike(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        self.no = topics.Dislikes(self.home)

    def pool(self, kind="chat"):
        return topics.fresh(kind, NOON, "cloud", "", cast=ALL[:2], no=self.no)

    def test_topic_goes_and_comes_back(self):
        e = entry()
        self.assertIn("洋葱辣眼睛", self.pool())
        self.no.add(e)
        self.assertNotIn("洋葱辣眼睛", self.pool())
        self.assertTrue(topics.Dislikes(self.home).has(e))  # 重开还记得
        self.no.undo(e)
        self.assertIn("洋葱辣眼睛", self.pool())
        self.assertFalse(topics.Dislikes(self.home).items)

    def test_unsaved_is_tried_again(self):
        """磁盘满了没存上，隔半分钟再试。中间时钟往回调过也不会一直等。"""
        e, store = entry(), reply.Store(self.home, "x.json")
        with mock.patch("src.residents.topics.save_json", side_effect=OSError), mock.patch("src.residents.reply.save_json", side_effect=OSError):
            self.no.add(e)
            store.save({})
        for thing, again in ((self.no, self.no.retry), (store, lambda now: store.due(now) and store.save({}))):
            again(thing.again - 5)
            self.assertTrue(thing.failed)
            again(thing.again - 86400)
            self.assertFalse(thing.failed)
        self.assertTrue(topics.Dislikes(self.home).has(e))

    def test_subject(self):
        s = self.no.subject
        self.assertEqual(s(entry()), ("chat", "洋葱辣眼睛"))
        self.assertEqual(s(entry(topic="")), ("chat", "洋葱辣眼睛"))  # 旧记录看标题
        self.assertEqual(s(entry("coffee", "少放一勺糖", topic="现场·coffee·少放一勺糖")), ("coffee", "少放一勺糖"))
        self.assertEqual(s(entry("coffee", "少放一勺糖", topic="赴约·coffee·少放一勺糖", plan="x")), ("", ""))
        self.assertEqual(s(entry(topic="回忆·1798328606", title="记得那天")), ("", ""))
        self.assertEqual(s(entry(topic="圣诞·偷偷猜礼物盒里是什么", title="偷偷猜礼物盒里是什么")), ("fest", "偷偷猜礼物盒里是什么"))
        self.assertEqual(s(entry(topic="相约·玩游戏", title="差十秒的那关")), ("约game", "差十秒的那关"))
        self.assertEqual(s(entry(topic="", title="模型自己起的")), ("", ""))

    def test_real_events_only_lose_their_lines(self):
        e = entry("coffee", "少放一勺糖", topic="赴约·coffee·少放一勺糖", plan="x")
        e["said"] = [["claude", "这壶水烧得刚刚好呀。"], ["gpt", "嗯，我看行。"]]
        self.no.add(e)
        self.assertIn("少放一勺糖", self.pool("coffee"))
        self.assertTrue(self.no.heard([("muse", "这壶水烧得刚刚好呀！")]))
        self.assertFalse(self.no.heard([("muse", "嗯，我看行。")]))  # 应声的短话谁都会说

    def test_always_something_left(self):
        for kind in ("chat", "visit", "game", "photo", "coffee", "puzzle", "card"):
            names = topics.fresh(kind, NOON, "cloud", "", cast=ALL[:2])
            for i, name in enumerate(names):
                self.no.items.append(dict(id=name, at=NOON, when=i, kind=kind, name=name, lines=[]))
            self.no.sort()
            left = self.pool(kind)
            self.assertGreaterEqual(len(left), min(4, len(names)), kind)
            self.assertEqual(set(left), set(names[:len(left)]), kind)  # 最早说的先放回来

    def test_repeating_a_good_one_beats_a_disliked_one(self):
        """咖啡只有十个题目，不喜欢七个、剩下的都刚聊过，也不把不喜欢的搬出来。"""
        names = topics.fresh("coffee", NOON, "cloud", "", cast=ALL[:2])
        for i, name in enumerate(names[:-3]):
            self.no.items.append(dict(id=name, at=NOON, when=i, kind="coffee", name=name, lines=[]))
        self.no.sort()
        left = topics.fresh("coffee", NOON, "cloud", "", names[-3:], cast=ALL[:2], no=self.no)
        self.assertEqual(set(left), set(names[-2:]))  # names[-3] 是最近一次聊的，先歇着

    def test_model_cannot_say_it_again(self):
        draft = topics.play("chat", "水壶长水垢", ALL[:2], random)
        said = [list(x) for x in draft]
        said[3][1] = "倒些柠檬汁煮开，泡一会儿再刷干净。"
        kept = hearth.parse(raw(said), ALL[:2], "", draft)[1]
        self.assertEqual(kept[3][1], said[3][1])
        got = hearth.parse(raw(said), ALL[:2], "", draft, (), {topics.bare(said[3][1])})[1]
        self.assertEqual(got[3], draft[3])

    def test_scenario_and_script_stay_away(self):
        for name in ("水壶长水垢", "剩两个鸡蛋"):
            self.no.add(entry(name=name, at=NOON + len(name)))
        random.seed(2)
        for _ in range(300):
            self.assertNotIn(banter.script("chat", ALL[:2], random, "", "cloud", NOON, no=self.no)[0], ("水壶长水垢", "剩两个鸡蛋"))
            s = hearth.scenario(ALL[:2], "chat", "", "cloud", NOON, NOBODY, [], hate=self.no)
            self.assertNotIn("水壶长水垢", s[0])
            self.assertEqual(s.banned, self.no.lines)

    def test_weekend_topics_too(self):
        self.no.add(entry("fest", "周末睡个懒觉", kind="chat", topic="周末·周末睡个懒觉"))
        row = (1, "周末", "说。", ("周末睡个懒觉", "去逛周末集市"), None)
        self.assertEqual(self.no.days((row,))[0][3], ("去逛周末集市",))

    def test_bad_file(self):
        for text in ("[]", "{", '{"items": [1, {"id": 3}, {"id": "a", "kind": "chat", "name": "x", "at": 1, "when": 1, "lines": [2]}]}'):
            with open(self.home + "/dislikes.json", "w", encoding="utf-8") as f:
                f.write(text)
            self.assertEqual(topics.Dislikes(self.home).items, [])


class Window(Live):
    def button(self, text):
        return next(b for b in self.hut.chat_win.winfo_children()[0].winfo_children() if isinstance(b, tk.Button) and text in b["text"])

    def test_button_marks_and_undoes_at_every_size(self):
        hut = self.live()
        rows = [entry(), entry(cast=ALL, at=NOON - 9, name="水壶长水垢"), entry(at=NOON - 20, topic="", title="旧的一段"),
                entry("movie", "放片", lines=["开始了。"] * 6, show=dict(play="mars", ep=1, replay=False), title="《慢船去火星》第 1 集")]
        rows[1]["said"] += [["claude", "再说一句。"], ["gpt", "好，就这样定了。"]]
        for hut.scale in (1, 1.25, 1.5):
            hut.social.history = [dict(r) for r in rows]
            hut.open_chat()
            hut.chat_win.withdraw()
            for i, e in enumerate(rows, 1):
                hut.chat_idx = i
                hut.draw_chat()
                self.check_layout(hut, f"{hut.scale} 第 {i} 段")
                if e.get("show"):
                    self.assertNotIn("不喜欢这段", " ".join(words(hut.chat_win)))
                    continue
                self.button("不喜欢这段").invoke()
                self.check_layout(hut, f"{hut.scale} 第 {i} 段点过")
                self.assertIn("以后不聊这个 · 撤回" if i < 3 else "这几句不再说 · 撤回", self.button("记下了")["text"])
                self.assertEqual(len(self.saved("dislikes.json")["items"]), 1)
                self.button("撤回").invoke()
                self.assertEqual(self.saved("dislikes.json")["items"], [])

    def test_page_stays_when_a_party_ends_meanwhile(self):
        """聚会正开着，主人在回看以前的一段。散场时多了一段，眼前这段不能换成别的，不然会点错。"""
        hut = self.live(model=False)
        hut.social.history = [entry(), entry(name="水壶长水垢", at=NOON - 9), entry(at=NOON - 20, topic="", title="旧的一段")]
        hut.open_chat()
        hut.chat_win.withdraw()
        self.assertEqual(hut.social.begin(hut.house, self.clock, "movie", ("muse", "gemini")), "")
        self.run_for(1)
        hut.chat_idx = 2
        hut.draw_chat()
        self.assertIn("水壶长水垢", " ".join(words(hut.chat_win)))
        self.until(lambda: hut.house.scene and hut.house.scene.index >= 1, 90)
        hut.end_chat()
        self.assertEqual(len(hut.social.history), 4)
        self.assertIn("水壶长水垢", " ".join(words(hut.chat_win)))
        self.button("不喜欢这段").invoke()
        self.assertEqual([r["name"] for r in hut.social.dislikes.items], ["水壶长水垢"])

    def test_page_stays_when_a_party_starts_meanwhile(self):
        """主人在翻以前的对话，新聚会自己开始了，页面不动，「看现场」亮着等他点。"""
        hut = self.live(model=False)
        hut.social.history = [entry(), entry(name="水壶长水垢", at=NOON - 9), entry(at=NOON - 20, topic="", title="旧的一段")]
        hut.open_chat()
        hut.chat_win.withdraw()
        for look, stay in ((2, True), (1, False)):  # 停在最新一段不算在翻旧的，照样跟到现场
            hut.chat_idx = look
            hut.draw_chat()
            self.assertEqual(hut.social.begin(hut.house, self.clock, "movie", ("muse", "gemini")), "")
            hut.sync_chat(self.clock, None)
            self.assertEqual(hut.chat_idx, look if stay else 0)
            if stay:
                self.assertIn("水壶长水垢", " ".join(words(hut.chat_win)))
                self.button("看现场").invoke()
                self.assertEqual(hut.chat_idx, 0)
            hut.house.scene, hut.chat_signature = None, None

    def test_disk_full_says_so_and_tries_again(self):
        hut = self.live()
        hut.social.history = [entry()]
        hut.open_chat()
        hut.chat_win.withdraw()
        from unittest import mock
        with mock.patch.object(topics, "save_json", side_effect=OSError):
            self.button("不喜欢这段").invoke()
            self.assertIn("没存上", self.button("撤回")["text"])
        self.run_for(40)
        self.assertEqual(len(self.saved("dislikes.json")["items"]), 1)

    def test_not_drawn_again_for_real(self):
        hut = self.live(model=False)
        soc = hut.social
        random.seed(3)
        for name in list(topics.BONES["chat"])[:40]:
            soc.dislikes.items.append(dict(id=name, at=NOON, when=1, kind="chat", name=name, lines=[]))
        soc.dislikes.sort()
        for _ in range(80):
            self.assertEqual(soc.begin(hut.house, self.clock, "chat", ("claude", "gpt")), "")
            self.assertNotIn(hut.house.scene.title, list(topics.BONES["chat"])[:40])
            soc.end(hut.house, self.clock, "日常", True)
