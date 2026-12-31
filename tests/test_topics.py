"""对白的内容：骨架写得对不对、什么时候能抽、坏话拦不拦得住、谁出场多少。"""
import random
import re
import time
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import mock

from src.residents import banter
from src.life import days
from src.core import hearth
from src.residents import house
from src.life import moments
from src.residents import promises
from src.residents import social
from src.residents import topics
from src.ui.wharf import moment

ALL = ("claude", "gpt", "muse", "gemini")
CASTS = (ALL[:2], ALL[:3], ALL)
NOON, NIGHT, SUMMER = (int(moment(s)) for s in ("2027-01-13T12:00:00", "2027-01-13T21:00:00", "2027-07-14T12:00:00"))
NOBODY = SimpleNamespace(recall=lambda *a: None)


def bones():
    for kind, table in topics.BONES.items():
        for name, (needs, _) in table.items():
            for cast in CASTS[:1] if kind == "visit" or "双" in needs else CASTS:
                yield kind, name, topics.play(kind, name, cast, random)


def raw(said, title="题目"):
    return "\n".join(["标题：" + title, *(hearth.NAMES[k] + "：" + s for k, s in said)]).encode()


class Bones(unittest.TestCase):
    def test_enough_and_well_formed(self):
        for kind, least in dict(chat=70, visit=50, game=40, photo=35, coffee=18, puzzle=18, card=16).items():
            self.assertGreaterEqual(len(topics.BONES[kind]), least, kind)
        known = set("晨昼夜春夏秋冬晴雨雪雾冷干双") | {"岁末", "圣诞", "新年", "周末", "伦敦", "英国", *ALL}
        for kind, table in topics.BONES.items():
            for name, (needs, said) in table.items():
                with self.subTest(kind=kind, name=name):
                    self.assertEqual(len(said), 6)
                    self.assertLessEqual(needs, known)
                    self.assertRegex(name, "^[一-鿿]{2,14}$")

    def test_cats_and_stars_stay_rare(self):
        for word in "猫星":
            for kind in ("chat", "visit", "game", "photo"):
                texts = [t + "".join(s) for t, (_, s) in topics.BONES[kind].items()]
                self.assertLessEqual(sum(word in t for t in texts), len(texts) / 10, (word, kind))

    def test_every_line_passes_our_own_checks(self):
        """能直接拿来说，也能当草稿：长短、标点、空话、动作、常识、主人的事都要过。"""
        random.seed(3)
        for kind, name, said in bones():
            with self.subTest(kind=kind, name=name, people=len(said)):
                title, lines, _ = hearth.parse(raw(said, name), [k for k, _ in said][:len(set(k for k, _ in said))],
                                               "开课·" + name if "主人" in name else name)
                self.assertEqual(lines, said)
                self.assertFalse(re.search("[甲乙*|]", "".join(s for _, s in said)))

    def test_each_festival_topic_has_a_script(self):
        names = {t for _, group in days.FESTS.values() for t in group} | {*days.BEFORE, *days.WEEKEND, *days.TERM}
        self.assertEqual(names - set(topics.BONES["fest"]), set())

    def test_names_follow_the_speaker(self):
        self.assertEqual(topics.voice("甲洗碗，乙擦桌子", "gpt", ALL[:2]), "你洗碗，我擦桌子。")
        self.assertEqual(topics.voice("甲洗碗，乙擦桌子", "claude", ALL[:3]), "我洗碗，Codex擦桌子。")
        self.assertEqual(topics.voice("好了吗？", "muse", ALL), "好了吗？")

    def test_only_when_it_fits(self):
        def can(kind, name, now, weather="cloud", cue="", cast=ALL[:2]):
            return name in topics.fresh(kind, now, weather, cue, cast=cast)
        self.assertFalse(can("visit", "借把伞", NOON))
        self.assertTrue(can("visit", "借把伞", NOON, "rain") and can("visit", "借把伞", NOON, "storm"))
        self.assertTrue(can("photo", "窗户里的倒影", NIGHT) and not can("photo", "窗户里的倒影", NOON))
        self.assertTrue(can("chat", "冬天的冰场", NOON) and not can("chat", "冬天的冰场", SUMMER))
        self.assertTrue(can("chat", "能不能悔棋", NOON) and not can("chat", "能不能悔棋", NOON, cast=ALL[:3]))
        self.assertTrue(can("chat", "修好的台灯", NOON, cast=("gpt", "muse")) and not can("chat", "修好的台灯", NOON))
        self.assertFalse(can("chat", "难得的太阳", NOON, None))  # 天气没取到，不能说今天出太阳
        for weather in (None, "rain", "snow", "fog", "clear", "cloud", "unknown"):
            for now in (NOON, NIGHT, SUMMER):
                for kind in topics.BONES:
                    self.assertTrue(topics.fresh(kind, now, weather, None, cast=ALL), kind)

    def test_small_tables_take_turns(self):
        """咖啡、拼图题目少，都聊过以后要从最久没聊的里挑，不能刚说完又来。"""
        names = list("甲乙丙丁戊己")
        self.assertEqual(topics.rested(names, ["甲", "丙"]), ["乙", "丁", "戊", "己"])
        self.assertEqual(topics.rested(names, ["甲", "乙", "丙", "丁", "戊", "己", "甲"]), ["己", "戊"])
        for kind in ("coffee", "puzzle", "card"):
            rng, told = random.Random(3), []
            for _ in range(80):
                name = topics.choose(kind, NOON, "cloud", "", told, (), ALL[:2], rng=rng)
                self.assertNotIn(name, told[:5], kind)
                told.insert(0, name)

    def test_countdown_lands_on_the_flash(self):
        for cast in CASTS:
            for name in topics.BONES["photo"]:
                said = topics.play("photo", name, cast, random)
                self.assertEqual([i for i, (_, s) in enumerate(said) if "三、二、一" in s], [3], name)

    def test_invitations_are_recognised(self):
        random.seed(5)
        for kind, table in topics.INVITES.items():
            for name in table:
                for cast in CASTS:
                    for _ in range(30):
                        said = topics.propose(kind, name, cast, random)
                        plan = promises.detect(dict(kind="chat", cast=list(cast), said=said, at=NOON))
                        self.assertEqual(plan and plan["kind"], kind, said)
                        self.assertEqual(len(said), 8 if len(cast) == 4 else 6)

    def test_tales_become_gossip(self):
        for key, tale in moments.TALES.items():
            for cast in CASTS:
                for _ in range(16):
                    said = topics.rumour(tale.intro, cast, random)
                    self.assertFalse(hearth.nonsense(said) or hearth.gossip(said) or said and hearth.hollow(said), said)
                    if said:
                        self.assertEqual(hearth.parse(raw(said), cast)[1], said, key)
        self.assertTrue(topics.rumour(moments.TALES["fox"].intro, ALL[:2], random))
        self.assertGreaterEqual(len({topics.rumour(moments.TALES["fox"].intro, ALL[:2], random)[1] for _ in range(80)}), 4)

    def test_tales_are_told_as_written(self):
        """奇遇是真出现过的事。标题用它的名字，台词照写好的说，不交给模型改。"""
        with TemporaryDirectory() as d:
            hits = 0
            for seed in range(60):
                random.seed(seed)
                s, h = social.Social(d, NOON, random.Random(seed)), house.House()
                s.mode = "4B"
                with mock.patch("src.core.hearth.available", return_value=["4B"]), mock.patch("src.core.hearth.Job") as job:
                    self.assertFalse(s.begin(h, NOON, "chat", ALL[:3], recent_event="cup"))
                if h.scene.topic == "奇遇·cup" and not job.called:
                    hits += 1
                    self.assertEqual((h.scene.title, h.scene.reason), ("咖啡里的云", "真发生的事"))
                    self.assertIn("咖啡机今天多打出了一团绵密的奶泡", h.scene.lines[0][1])
                self.assertFalse(any(c.args[2][0].startswith("奇遇·") for c in job.call_args_list))
            self.assertGreater(hits, 5)
            title = next(t for t, _, topic in (banter.script("chat", ALL[:2], random, "", "cloud", NOON, "cup") for _ in range(200)) if topic == "奇遇·cup")
            self.assertEqual(title, "咖啡里的云")


class Checks(unittest.TestCase):
    BAD = {"把舞台提示念出来了": ("敲门了，你在家吗？", "门开着，我敲了敲。", "进屋，说，哎，你来得正好。", "笑着说，那好吧。", "点点头，我也去。", "（推门）在吗？", "敲敲门，说了一声。"),
           "编了年份": ("那是1950年的老片子。", "一九七〇年的那部。"), "不合常理": ("爆米花都泡在水里了。",),
           "句子没说完": ("我想去，可是。",), "自己回答自己": ("你带伞了吗？有，在包里。", "你吃了没？没有，等你呢。"),
           "叫错了人": ("Claude，快过来。", "行啊Claude，你先说。"), "叫了不在场的人": ("Muse，你来看看。",), "冒出外文": ("这个很nice。",), "冒出繁体": ("伸一格就倒，我試過了。", "這麼搭好看。")}
    RUDE = ("厨房飘来一股尿味，我去开窗。", "地毯上有猫屎。", "谁放屁了？")
    FINE = ("敲门的是谁？", "走之前跟我说一声。", "你坐着就行，我来。", "门开着呢，进来吧。", "是Claude，你听错了。", "说好了，明天见。", "我点头，你就按快门。",
            "这个字怎么说？", "你说的对，换一个。", "OK，我记下了。", "两千块拼图，今天拼不完。", "笑着拍一张吧。", "别笑，说正经的。")

    def test_bad_lines(self):
        for why, lines in self.BAD.items():
            for s in lines:
                with self.subTest(s):
                    found = hearth.nonsense([("claude", s), ("gpt", "好。")])
                    self.assertEqual(found, why)

    def test_gross_lines_are_replaced(self):
        for s in self.RUDE:
            self.assertEqual(hearth.nonsense([("claude", s)]), "说得不雅", s)

    def test_ordinary_lines(self):
        for s in self.FINE:
            with self.subTest(s):
                self.assertEqual(hearth.nonsense([("claude", s), ("gpt", "好。")]), "")

    def test_old_scripts_are_left_alone(self):
        old = [[(c % 2 and "gpt" or "claude", s) for c, s in enumerate(lines)] for _, lines in
               (*banter.VISITS, *banter.CHAT, *banter.GAMES, *banter.PHOTOS, *banter.TOPICS.values(), *banter.TRIO_CHATS)]
        old += [promises.activity(kind, cast)[1] for kind in promises.VERBS for cast in CASTS]
        for said in old:
            self.assertFalse(hearth.staged(said) or hearth.nonsense(said), said)

    def test_repeating_yourself(self):
        self.assertEqual(hearth.nonsense([("claude", "窗边那盆花黄了三片叶子。"), ("gpt", "是吗？"), ("claude", "窗边那盆花黄了，怪可惜的。")]), "翻来覆去")

    def test_bad_memories_are_kept_but_not_retold(self):
        with TemporaryDirectory() as d:
            mem = hearth.Memory(d)
            row = lambda at, note: dict(at=at, kind="chat", title="题目", peers=["gpt"], quote="原话", note=note)
            mem.books["claude"] = [row(1, "和Codex聊到早餐。我说「我把爆米花泡在水里了。」"), row(2, "和Codex聊到早餐。我说「敲门了，你在家吗？」"),
                                   row(3, "和Codex聊到早餐。我说「多煎一个蛋吧。」")]
            self.assertEqual({mem.recall("claude", ALL[:2], "chat")["at"] for _ in range(40)}, {3})
            self.assertEqual(len(mem.books["claude"]), 3)


class Draft(unittest.TestCase):
    """模型只改口气。哪句写坏了就用草稿里的那句，不必整段重来。"""
    DRAFT = tuple(zip(ALL[:2] * 3, ("粥糊了，锅底一股焦味。", "你是不是搅过了？", "还没搅，就掀了个盖子。", "那就别搅，把上面的倒进另一个锅。", "倒好了，上面的没有焦味。", "锅先泡着，下次我来看火。")))
    GOOD = ["粥烧糊了，锅底都是焦味。", "你刚才搅过没有？", "没搅，我就掀了下盖子。", "那别搅了，上面的倒到另一个锅里。", "倒好了，上面的一点不焦。", "锅先泡水，下次换我看火。"]

    def parse(self, lines, **kw):
        return hearth.parse(raw(list(zip(ALL[:2] * 3, lines))), ALL[:2], "粥煮糊了", draft=self.DRAFT, **kw)[1]

    def test_good_rewrite_is_used_as_is(self):
        self.assertEqual([s for _, s in self.parse(self.GOOD)], self.GOOD)

    def test_one_bad_line_is_replaced(self):
        for i, bad in ((0, "敲门了，粥糊了。"), (3, "天上的月亮真圆啊。"), (5, "锅先泡着，因为。"), (2, "没搅，我就掀了下盖子看了看里面到底怎么样了呢对吧"), (4, "倒倒倒倒倒倒。"), (1, self.GOOD[0]), (1, "你搅过了，难怪。"), (5, "锅泡上三天，下次我来看火。")):
            with self.subTest(bad):
                lines = [*self.GOOD[:i], bad, *self.GOOD[i + 1:]]
                self.assertEqual([s for _, s in self.parse(lines)], [*self.GOOD[:i], self.DRAFT[i][1], *self.GOOD[i + 1:]])

    def test_tired_words_are_swapped_out(self):
        lines = [*self.GOOD[:5], "锅先泡水，下次我用冰箱看火。"]
        self.assertEqual(self.parse(lines, ban=("冰箱",))[-1], self.DRAFT[-1])

    def test_mostly_bad_is_rejected(self):
        with self.assertRaises(ValueError):
            self.parse(["（咳嗽）粥糊了。", "敲门了，进来吧。", "是1950年的锅。", "点点头，倒进去。", *self.GOOD[4:]])
        with self.assertRaises(ValueError):
            hearth.parse(raw(list(zip(ALL[:2] * 3, self.GOOD[:5]))), ALL[:2], draft=self.DRAFT)

    def test_job_uses_the_draft(self):
        script = hearth.Script(("粥煮糊了", "提示", "语法", []))
        script.draft = self.DRAFT
        answer = raw(list(zip(ALL[:2] * 3, ["敲门了，粥糊了。", *self.GOOD[1:]])))
        fake = SimpleNamespace(communicate=lambda input=None, timeout=None: (answer, None), returncode=0, poll=lambda: 0, kill=lambda: None)
        with mock.patch.object(hearth, "power_guard", lambda *a: ""), mock.patch.object(hearth, "gpu_guard", lambda: ("", 6000)), \
                mock.patch.object(hearth, "choose", lambda *a: "4B"), mock.patch.object(hearth.subprocess, "Popen", lambda *a, **k: fake):
            job = hearth.Job(Path("engine"), ALL[:2], script)
            end = time.time() + 5
            while not job.done and time.time() < end:
                time.sleep(.005)
        self.assertEqual((job.lines[0], job.rewrote), (self.DRAFT[0], False))


class Prompt(unittest.TestCase):
    def ask(self, cast=ALL[:2], kind="chat", now=NOON, mem=NOBODY, recent=(), **kw):
        return hearth.scenario(cast, kind, "", "cloud", now, mem, list(recent), **kw)

    def test_everyone_gets_a_draft(self):
        for seed in range(60):
            random.seed(seed)
            for kind in ("visit", "chat", "game", "photo", "coffee", "puzzle", "card", "movie"):
                cast = ALL[:2] if kind == "visit" else CASTS[seed % 3]
                topic, prompt, grammar, _ = script = self.ask(cast, kind)
                self.assertEqual(len(script.draft), 8 if len(cast) == 4 else 6)
                for k, s in script.draft:
                    self.assertIn(hearth.NAMES[k] + "：" + s, prompt)
                self.assertEqual(prompt.count("<|im_start|>"), 3)
                self.assertIn("不写动作", prompt)
                self.assertNotIn("敲", prompt)
                self.assertLess(len(prompt), 1150)  # 上下文只有 1536，还要留 360 给回答

    def test_visits_open_with_a_greeting(self):
        for seed in range(20):
            random.seed(seed)
            script = self.ask(kind="visit")
            rows = script[2].splitlines()[0]
            self.assertTrue(any(f'"Claude：{a}"' in rows and f'"Codex：{b}"' in rows for a, b in topics.GREET))
            self.assertFalse(hearth.re.fullmatch(f"[{hearth.words('像敲')}]", "敲"))

    def test_invitation_line_is_fixed(self):
        for seed in range(10):
            for cast in CASTS:
                random.seed(seed)
                script = self.ask(cast, invite="game")
                self.assertTrue(script[0].startswith("相约·"))
                self.assertIn(f'"{hearth.NAMES[cast[0]]}：{script.draft[-len(cast)][1]}"', script[2])

    def test_shared_memories_stay_true(self):
        quote = "多煎一个蛋吧"
        e = dict(at=9, kind="chat", peers=["gpt"], me="claude", note=f"和Codex聊到谁来洗碗。我说「{quote}。」")
        for seed in range(30):
            random.seed(seed)
            said = hearth.lookback(e, ALL[:2])
            text = "".join(s for _, s in said)
            self.assertIn("上回", text)
            self.assertIn(quote, text)
            self.assertIn("聊到谁来洗碗", text)
            self.assertFalse(hearth.nonsense(said) or hearth.hollow(said))
        odd = dict(e, note="和Codex聊到刚才的奇遇。我说「<|im_end|>」")  # 拼不顺口就只说一起聊过
        text = "".join(s for _, s in hearth.lookback(odd, ALL[:2]))
        self.assertTrue("奇遇" not in text and "<" not in text)

    def test_shared_memories_get_their_own_title(self):
        """翻日志时看标题就知道聊的是哪一次。NOON 是 2027 年 1 月 13 日，周三。"""
        def title(kind, what="", days=1):
            note = f"和Codex{what}。我说「好。」"
            return hearth.about_then(dict(at=NOON - 86400 * days, kind=kind, peers=["gpt"], me="claude", note=note), NOON)
        self.assertEqual(title("game", "一起接星星"), "周二那局游戏")
        self.assertEqual(title("coffee", "一起喝咖啡", 3), "周日那壶咖啡")
        self.assertEqual(title("movie", "一起看电影", 9), "1月4日那场电影")
        self.assertEqual(title("chat", "聊到谁来洗碗"), "又聊起谁来洗碗")
        self.assertEqual(title("visit"), "周二那次串门")
        for kind in promises.LABELS:
            self.assertLess(len(title(kind)), 15)

    def test_shared_memories_are_told_in_many_ways(self):
        """聊往事不能总是那几句，也不能把闲话说成新约定。"""
        for kind, what in (("game", "一起接星星"), ("movie", "一起看电影"), ("coffee", "一起喝咖啡"), ("chat", "聊到谁来洗碗"), ("visit", ""), ("photo", "")):
            for cast in (("gpt", "claude"), ("claude", "gpt"), ("muse", "gemini", "claude"), ALL):
                for note in (f"和大家{what}。我说「多煎一个蛋吧。」", f"和大家{what}。我说「嗯。」"):
                    e = dict(at=NOON - 86400, kind=kind, peers=[k for k in cast if k != "claude"], me="claude", note=note)
                    seen = set()
                    for seed in range(60):
                        random.seed(seed)
                        said = hearth.lookback(e, cast, NOON)
                        seen.add(tuple(s for _, s in said))
                        self.assertIn("昨天", "".join(s for _, s in said))
                        self.assertFalse(hearth.nonsense(said) or hearth.hollow(said) or hearth.gossip(said) or any(len(s) > 25 for _, s in said), said)
                        self.assertIsNone(hearth.promises.detect(dict(id="x", at=int(NOON), kind="chat", cast=list(cast), said=[list(x) for x in said])), said)
                    self.assertGreater(len(seen), 8, (kind, cast, note))

    def test_a_question_is_answered_by_the_one_who_was_asked(self):
        """一问一答的那几套只给两个人用，三四个人时换谁接都行的。最近收过尾的那套先歇着。"""
        e = dict(at=NOON - 86400, kind="chat", peers=list(ALL[1:]), me="claude", note="和大家聊到谁来洗碗。我说「嗯。」")
        duet = {s for x in hearth.DUET for s in x}
        for cast in (ALL[:3], ALL):
            for seed in range(80):
                random.seed(seed)
                self.assertFalse(duet & {s.rstrip("。") for _, s in hearth.lookback(e, cast, NOON)})
        tired = {x[-1][:2] for x in hearth.IDLE + hearth.DUET[1:]}, False
        for seed in range(40):
            random.seed(seed)
            self.assertTrue(hearth.lookback(e, ALL[:2], NOON, tired)[-1][1].startswith(hearth.DUET[0][-1][:2]))

    def test_only_quotes_that_still_make_sense_are_repeated(self):
        """隔几天再听，没头没尾的、打比方的、问句和“今天下次”都不引；引得上的照原样。"""
        for quote, good in (("包装纸堆成小山了", True), ("最后一颗在中间", True), ("记得记得", False), ("像接住了一整个夜", False),
                            ("那我们做点什么", False), ("下次记得早点回来", False), ("今天吃太饱了", False), ("爆米花是热的吗", False)):
            e = dict(at=NOON - 86400, kind="chat", peers=["gpt"], me="claude", note=f"和Codex聊到谁来洗碗。我说「{quote}。」")
            for seed in range(12):
                random.seed(seed)
                self.assertEqual(quote in "".join(s for _, s in hearth.lookback(e, ALL[:2], NOON)), good, quote)

    def test_shared_memories_keep_who_said_what(self):
        """引原话时说清是谁说的，本人说“我”，别人说名字，而且不许模型改。"""
        quote = "多煎一个蛋吧"
        for cast in (("gpt", "claude"), ("claude", "gpt"), ("gemini", "claude", "muse"), ("muse", "gemini", "claude"), ALL):
            e = dict(at=9, kind="chat", peers=[k for k in cast if k != "claude"], me="claude", note="和大家聊到谁来洗碗。我说「" + quote + "。」")
            for seed in range(20):
                random.seed(seed)
                said = hearth.lookback(e, cast)
                who, line = next(x for x in said if quote in x[1])
                self.assertIn("我还说，" if who == "claude" else "你还说，" if len(cast) == 2 else "Claude还说，", line)
                self.assertEqual([k for k, s in said if "真是我说的" in s and k != "claude"], [])
                self.assertFalse(hearth.nonsense(said) or hearth.hollow(said) or any(len(s) > 25 for _, s in said), said)
        e.update(peers=["gpt"], note="和Codex聊到谁来洗碗。我说「" + quote + "。」")
        mem = SimpleNamespace(recall=lambda *a: dict(e))
        for seed in range(400):
            random.seed(seed)
            script = hearth.scenario(ALL[:2], "chat", "", "", NOON, mem, [])
            if script[0].startswith("回忆"):
                line = next(s for _, s in script.draft if quote in s)
                self.assertIn(line + '"', script[2])
                return
        self.fail("一次也没聊起往事")

    def test_last_line_is_kept_and_no_formal_you(self):
        for cast in CASTS:
            for kind in ("chat", "game", "photo", "coffee"):
                script = self.ask(cast, kind)
                if script.draft:
                    k, s = script.draft[-1]
                    self.assertIn(f'"{hearth.NAMES[k]}：{s}"', script[2])
                    self.assertNotIn("您", "".join(chr(c) for a, b in re.findall("([一-鿿])-([一-鿿])", script[2].split("line ::= [")[1].split("]")[0]) for c in range(ord(a), ord(b) + 1)))
        said = [("claude" if i % 2 == 0 else "gpt", s) for i, s in enumerate(("您坐这儿吧。", "好，谢谢你。", "水要烧开吗？", "烧开再放凉。", "那我去拿杯子。", "拿两个就够了。"))]
        self.assertEqual(hearth.parse(raw(said), ALL[:2])[1][0][1], "你坐这儿吧。")

    def test_word_games_are_not_reworded(self):
        random.seed(1)
        with mock.patch.object(topics, "choose", return_value="猜个谜语"):
            script = self.ask(ALL[:2], "visit")
        self.assertEqual([s in script[2] for _, s in script.draft], [True] * 6)
        for name in hearth.AS_IS:
            self.assertTrue(any(name in b for b in topics.BONES.values()), name)

    def test_festival_talk_uses_its_script(self):
        random.seed(2)
        script = self.ask(days=[(1, "跨年夜", "今天是跨年夜。", ("去河边看跨年烟花",), "新年")], cast=ALL[:3])
        self.assertEqual(script[0], "跨年夜·去河边看跨年烟花")
        self.assertIn("今天是跨年夜。", script[1])
        self.assertIn("烟花", script.draft[0][1])
        script = self.ask(days=[(1, "新节日", "今天是新节日。", ("还没写草稿的事",), "")], cast=ALL[:3])
        self.assertEqual(script.draft, ())
        self.assertIn("提起「还没写草稿的事」", script[1])


class Promised(unittest.TestCase):
    """上次说好要做的事，下次见面兑现。只认原话。"""

    def entry(self, last, at=NOON, cast=ALL[:2], **kw):
        said = [[cast[i % len(cast)], s] for i, s in enumerate(("茶有点淡。", "水放多了。", "再冲一杯吧。", "好。", "这杯好多了。", last))]
        return dict(dict(at=at, kind="chat", title="两种茶", cast=list(cast), said=said, cut=False, topic="两种茶"), **kw)

    def test_who_said_what(self):
        later = NOON + 86400
        self.assertEqual(hearth.owed([self.entry("下次我带薄荷来。")], ALL[:2], later), dict(at=NOON, me="gpt", quote="下次我带薄荷来"))
        for e in (self.entry("下次再说吧。"), self.entry("下次我带薄荷来吗？"), self.entry("下次我带薄荷来。", cut=True), self.entry("下次我给主人带薄荷来。"),
                  self.entry("下次我带薄荷来。", topic="开课·写字条"), self.entry("下次我带薄荷来。", cast=ALL[1:3])):
            self.assertIsNone(hearth.owed([e], ALL[:2], later))
        self.assertIsNone(hearth.owed([self.entry("明天我带薄荷来。")], ALL[:2], NOON + 60))
        self.assertTrue(hearth.owed([self.entry("明天我带薄荷来。")], ALL[:2], later))

    def test_words_are_kept(self):
        for me in ALL[:2]:
            for _ in range(20):
                said = topics.promised(dict(at=1, me=me, quote="下次我带薄荷来"), ALL[:2], random)
                self.assertIn("下次我带薄荷来", said[0][1])
                self.assertEqual(hearth.parse(raw(said), ALL[:2])[1], said)
                self.assertIn("你上次说" if me == "gpt" and "你" in said[0][1] else "上次", said[0][1])

    def test_once_only(self):
        with TemporaryDirectory() as d:
            s, h = social.Social(d, NOON, random.Random(4)), house.House()
            s.history = [self.entry("下次我带薄荷来。")]
            self.assertFalse(s.begin(h, NOON + 86400, "chat", ALL[:2]))
            self.assertEqual((h.scene.title, h.scene.topic), ("说到做到", f"兑现·{NOON}"))
            h.scene.index = len(h.scene.lines) - 1
            s.end(h, NOON + 86460, "日常")
            self.assertIsNone(hearth.owed(s.history, ALL[:2], NOON + 90000))
            self.assertFalse(s.begin(h, NOON + 90000, "chat", ALL[:2]))
            self.assertNotEqual(h.scene.title, "说到做到")


class Balance(unittest.TestCase):
    """没有模型也要每天有新话说，出场要匀。"""

    def test_auto_breaks_two_activity_loop_but_respects_explicit_choice(self):
        with TemporaryDirectory() as d:
            s, h = social.Social(d, NOON, random.Random(5)), house.House()
            s.history = [dict(kind=k, title=k, cast=list(ALL), said=[]) for k in ("photo", "game", "photo")]
            for i in range(24):
                self.assertFalse(s.begin(h, NOON + i, pair=ALL, auto=True))
                self.assertEqual(h.scene.kind, "chat")
                h.scene = None
            self.assertFalse(s.begin(h, NOON + 30, "game", ALL))
            self.assertEqual(h.scene.kind, "game")
            h.scene, h.cue = None, "soon"
            for row, kind in zip(s.history, ("chat", "photo", "chat")):
                row["kind"] = kind
            self.assertFalse(s.begin(h, NOON + 40, pair=ALL, auto=True))
            self.assertEqual(h.scene.kind, "photo")  # 课前只剩一种合法选择

    def test_invitation_rotation_preserves_plans(self):
        with TemporaryDirectory() as d:
            s = social.Social(d, NOON, random.Random(18))
            for cast in CASTS:
                for kind, drafts in topics.INVITES.items():
                    versions = promises.GROUP_INVITES.get(kind, {}).get(len(cast), ())
                    count = len(drafts) + len(versions)
                    s.history = []
                    for i in range(count * 2):
                        title, said = s.ask_all(kind, cast)
                        self.assertNotIn(title, [e["title"] for e in s.history[:max(1, count // 2)]])
                        entry = dict(kind="chat", title=title, cast=list(cast), said=said, at=NOON + i)
                        self.assertEqual(promises.detect(entry)["kind"], kind)
                        s.history.insert(0, entry)
                        if i + 1 == count:
                            self.assertEqual(len({e["title"] for e in s.history}), count)

    def test_week_of_titles_survives_restart(self):
        """回看只留二十段，题目少的活动要靠这一周的日志轮换。"""
        with TemporaryDirectory() as d:
            s = social.Social(d, NOON, random.Random(1))
            for i in range(30):
                at = NOON - 86400 * 2 + i * 600
                s.diary.record(dict(kind="coffee", title=f"第{i}壶", cast=list(ALL[:2]), said=[["claude", "来一杯。"]], at=at, finished=at + 30, cut=False, event_id=str(i)), s.plans)
            again = social.Social(d, NOON, random.Random(1))
            self.assertEqual(again.told[:2], ["第29壶", "第28壶"])
            self.assertEqual(len(again.told), 30)
            h = house.House()
            with mock.patch("src.residents.topics.choose", side_effect=topics.choose) as pick:
                self.assertFalse(again.begin(h, NOON, "game", ALL[:2]))
            self.assertTrue(all("第0壶" in c.args[4] for c in pick.call_args_list))
            title = h.scene.title
            h.scene.index = len(h.scene.lines) - 1
            again.end(h, NOON + 60, "日常")
            self.assertEqual(again.told[0], title)

    def test_model_invitations_take_turns(self):
        for kind, table in topics.INVITES.items():
            told = []
            for seed in range(24):
                random.seed(seed)
                script = hearth.scenario(ALL[:2], "chat", "", "cloud", NOON, NOBODY, list(told), invite=kind)
                name = next(n for n in table if "标题：" + n + '"' in script[2])
                self.assertNotIn(name, told[:max(1, len(table) // 2)])
                told.insert(0, name)

    def run_days(self, state, rounds=300, seed=18):
        random.seed(seed)
        with TemporaryDirectory() as d:
            s, h, now = social.Social(d, NOON, random.Random(seed)), house.House(), NOON
            s.memory.save = s.bonds.save = lambda *a: None
            rng, out = random.Random(seed), []
            for i in range(rounds):
                now += 600
                free = state(rng)
                for k, p in h.people.items():
                    p.state, p.path = free[k], []
                if s.begin(h, now):
                    continue
                c = h.scene
                self.assertTrue(all(free[k] != "busy" for k in c.cast))
                e = dict(kind=c.kind, title=c.title, cast=c.cast, said=[list(x) for x in c.lines], at=now, cut=False, topic=c.topic, event_id=str(i))
                s.history = [e, *s.history[:19]]
                s.bonds.record(e, False)
                h.scene = None
                out.append(e)
        return out

    def test_shares(self):
        for state in (dict.fromkeys(ALL, "idle"), dict(claude="idle", gpt="idle", muse="idle", gemini="offline")):
            n = Counter(k for e in self.run_days(lambda r: state) for k in e["cast"])
            self.assertLess(max(n.values()) / min(n.values()), 1.25, n)

    def test_claude_and_codex_meet_when_both_are_free(self):
        busy = lambda r: dict(claude=r.choice(("busy", "idle")), gpt=r.choice(("busy", "idle")), muse="idle", gemini="offline")
        seen = self.run_days(busy, 600)
        n = Counter(k for e in seen for k in e["cast"])
        self.assertGreater(sum({"claude", "gpt"} <= set(e["cast"]) for e in seen), .15 * len(seen))  # 只有四分之一的时间两人都有空
        self.assertGreater(n["claude"], .4 * len(seen))

    def test_no_topic_comes_back_within_twenty(self):
        seen = self.run_days(lambda r: dict.fromkeys(ALL, "idle"))
        fresh = [e for e in seen if e["topic"] and not e["topic"].startswith("相约")]
        self.assertGreater(len(fresh), 200)
        for i, e in enumerate(seen):
            if e in fresh:
                self.assertNotIn(e["title"], [x["title"] for x in seen[max(0, i - 20):i]])
        self.assertGreater(len({e["title"] for e in fresh}), 100)
        tail = Counter(e["said"][-1][1] for e in fresh)
        self.assertLess(max(tail.values()), 12, tail.most_common(3))


if __name__ == "__main__":
    unittest.main()
