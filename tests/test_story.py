"""故事和对白换成界面语言：六种译文都齐、拼出来的每句都认得，主人写的字不动。"""
import random
import re
import time
from unittest import TestCase

from src.i18n import abroad
from src.residents import echoes
from src.core import hearth
from src.residents import house
from src.life import moments
from src.activities import plays
from src.residents import reply
from src.life import story
from src.activities import theatre
from src.residents import topics
from src.residents.banter import NAMES
from tests.live import Live
from src.i18n.translations import pack

CODES = "en", "ja", "ko", "es", "fr", "de"
STAMP = 3948954233  # 改了中文台词，先把六个 tale_*.py 对应那行也改好，再换成 story.stamp() 的新值
HAN = re.compile("[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")


def every(rng):
    """小屋里会冒出来的话，每种拼法都来几句。"""
    who, now = list(NAMES), time.time()
    for size in (2, 3, 4) * 2:
        cast = rng.sample(who, size)
        for kind, tab in topics.BONES.items():
            for name in tab:
                yield name
                said = topics.play(kind, name, cast, rng)
                yield from (s for _, s in (topics.greet(said, rng)[1] if kind == "visit" else said))
        for kind, tab in topics.INVITES.items():
            for name in tab:
                yield from (s for _, s in topics.propose(kind, name, cast, rng))
        for tale in moments.TALES.values():
            yield from (s for _, s in topics.rumour(tale.intro, cast, rng))
        for play, rows in echoes.SCENES.items():
            for ep, (scene, ask, guess) in enumerate(rows, 1):
                slots = dict(昨=rng.choice(("昨晚", "前天晚上")), 剧=plays.PLAYS[play].name, 集=echoes.count(ep), 幕=scene, 问=ask, 猜=guess)
                key = "last" if ep == 6 else "show"
                for some in echoes.TOGETHER[key]:
                    yield from (echoes.fill(s, w, cast, slots) for w, s in zip(cast * 3, some))
                for some in echoes.ASKING[key]:
                    yield from (echoes.fill(s, w, cast, slots) for w, (_, s) in zip(cast * 3, some))
        for w in cast[:2]:
            yield from (s for _, s in topics.promised(dict(quote="好啊，我带上小毯子", me=w), cast, rng))
    for did in ("一起看电影", "一起玩游戏，聊到渡船队长", "聊到洋葱辣眼睛", "聊到上次的《洋葱辣眼睛》", "聊到刚才的奇遇", "约好一起拼图", "一起看了《慢船去火星》第 2 集"):
        note = "和Codex" + did + "。我说「就没那么辣了」"
        yield from (note, "今天" + note)
        for days in (0, 1, 2, 5, 30):
            then = dict(at=now - 86400 * days - 60, kind="chat", peers=["gpt"], note=note, me="claude")
            yield from (s for _, s in hearth.lookback(then, ["claude", "gpt"], now))
            yield hearth.about_then(then, now)
    for some in reply.CANNED.values():
        for said in some.values():
            yield from said
    for w in who:
        for kind in ("busy", "asleep", "with", "going", "after", "rest", "doing"):
            yield reply.about(w, (kind, "看你的便条", "Muse", ""))
        yield reply.CARE[w]
    yield from (*reply.STAY, *reply.AFTER, *(s for some in reply.WORTH.values() for s in some))
    for play in plays.PLAYS:
        for ep in range(1, 7):
            show = theatre.Show(play, ep)
            yield from (show.title, *show.captions, *(s for _, s in show.said(who)))


class Story(TestCase):
    def test_every_file_lines_up(self):
        """一行对一行，格数和空格里要填的东西都一样。"""
        rows = story.sources()
        self.assertEqual(story.stamp(), STAMP, "中文台词改了，六种译文也要改")
        for code in CODES:
            tale = story.read(__import__("src.i18n.tale_" + code, fromlist=["*"]).TEXT)
            self.assertEqual(list(tale), list(rows), code)
            for part, some in rows.items():
                self.assertEqual([len(r) for r in tale[part]], [len(r) for r in some], (code, part))
                for zh, said in zip(some, tale[part]):
                    for a, b in zip(zh, said):
                        if part != "words":
                            self.assertTrue(b.strip(), (code, part, a))
                        self.assertLessEqual(set(re.findall(r"\{(\w*)\}", b)), set(re.findall(r"\{(\w*)\}", a)) | set("昨甲乙"), (code, part, a, b))

    def test_everything_they_say_is_translated(self):
        said = list(dict.fromkeys(every(random.Random(5))))
        self.assertGreater(len(said), 3000)
        for code in CODES:
            left = []
            for zh in said:
                text = pack(code).translate(zh)
                if text == zh or "{" in text or code != "ja" and HAN.search(text):
                    left.append((zh, text))
            self.assertEqual(left, [], (code, len(left)))

    def test_what_the_owner_wrote_stays(self):
        for code in CODES:
            for s in ("明天要交论文", "帮我想想周末去哪", "论文 v2 最终版", "今天和同学吃饭，有点累"):
                self.assertEqual(pack(code).translate(s), s)

    def test_card_status_stays_short(self):
        """卡片上的状态照旧用短写法，说出口的才是整句。"""
        self.assertEqual([pack("en").translate(s) for s in ("在写便签", "在看河景", "在写便签。")], ["Writing a note", "Watching the river", "I'm writing a note."])
        for code in CODES:
            for w in house.LEISURE.values():
                self.assertNotEqual(pack(code).translate("在" + w), "在" + w, code)

    def test_a_slot_without_a_day_leaves_nothing_behind(self):
        self.assertEqual(story.bare("{昨}, we watched a film."), "we watched a film.")
        for code in CODES:
            self.assertNotIn("{", pack(code).translate("咱们看电影"))


class Talk(TestCase):
    def test_hurt_is_heard_in_every_language(self):
        """和界面语言无关，哪种都要接住。"""
        for s in ("我不想活了", "I want to die", "I want to disappear", "死にたい", "消えたい", "죽고 싶어", "살기 싫어", "quiero morir", "no quiero vivir",
                  "je veux mourir", "j'ai envie de mourir", "ich will sterben", "ich will nicht mehr leben"):
            self.assertTrue(reply.hurt(s), s)
        for s in ("I'm dying to see that film", "死にたくないよ", "Ich will schlafen", "j'ai envie de dormir", "quiero dormir", "자고 싶어"):
            self.assertFalse(reply.hurt(s), s)

    def test_the_gist_is_caught(self):
        for s, kind in (("mir geht's schlecht heute", "sad"), ("Mir geht es heute nicht gut", "sad"), ("Mir geht es heute wirklich gar nicht gut", "sad"), ("wie geht's?", "ask"), ("？ … 123", "")):
            self.assertEqual(abroad.mood(s), kind, s)

    def test_a_reply_in_the_wrong_language_is_refused(self):
        self.assertTrue(abroad.flaw("de", "我在呢。"))
        self.assertTrue(abroad.flaw("ko", "I am here with you."))
        self.assertTrue(abroad.flaw("en", "I've sent the email for you."))
        for code, s in (("en", "That sounds like a long day."), ("ja", "今日は大変だったね。"), ("ko", "오늘 많이 힘들었겠어요."), ("fr", "Quelle journée, dis donc.")):
            self.assertEqual(abroad.flaw(code, s), "", s)


    def test_a_question_about_them_is_not_a_worry_of_yours(self):
        for s in ("Hast du Angst vor Gewitter?", "雷はこわい？", "Tu as peur de l'orage ?", "What do you like to eat?"):
            self.assertEqual(abroad.mood(s), "ask", s)
            self.assertTrue(abroad.TASTE.search(s), s)
        self.assertFalse(abroad.TASTE.search("Do you think I should get a cat?"))

    def test_what_the_real_model_got_wrong(self):
        """下面这些都是真模型写过的坏话。"""
        def heard(code, raw, who="muse", text="x"):
            return abroad.reader(code, NAMES[who], who, text)(raw.encode(), (who,), "")[1][0][1]
        with self.assertRaises(ValueError):  # 答应替主人办事，英文那行就看得出来
            heard("es", "English: I'll book it for you tomorrow.\nSpanish: Mañana está hecho.")
        # 译文后面硬凑的一句不要
        self.assertEqual(heard("ja", "English: My favourite food is hot noodle soup.  \r\nJapanese: 好物は温かい汁めん。ってね。\r\n [end of text]"), "好物は温かい汁めん。")
        self.assertEqual(heard("de", "English: That sounds warm.\nGerman: Das klingt warm. einfach und wärmend."), "Das klingt warm.")
        self.assertEqual(heard("fr", "English: Did you ask him?\nFrench: Tu lui as demandé ?"), "Tu lui as demandé\u00a0?")
        with self.assertRaises(ValueError):  # 只有译文没有英文，说明格式乱了
            heard("ko", "Korean: 오늘은 쉬어요.")
        with self.assertRaises(ValueError):  # 把示范原样念出来
            heard("en", "Muse: It rose! I'm clapping over here!")
        self.assertTrue(abroad.flaw("ja", "这个很简单だよ。"))

    def test_every_example_lines_up_and_passes(self):
        for code in CODES:
            rows = [r.split("|") for r in abroad.SHOTS[code].splitlines()]
            self.assertEqual([len(r) for r in rows], [6] * 6, code)
            self.assertEqual([r[0] for r in rows], [r.split("|")[0] for r in abroad.SHOTS["en"].splitlines()])
            self.assertEqual(len(abroad.ABOUT[code].splitlines()), 4)
            self.assertEqual([(s, why) for r in rows for s in r[2:] if (why := abroad.flaw(code, s))], [], code)

    def test_weak_languages_comfort_with_written_lines(self):
        self.assertTrue(reply.written("claude", "Estoy muy cansado.", code="es"))
        self.assertTrue(reply.written("claude", "드디어 과제 끝냈어!", code="ko"))
        self.assertFalse(reply.written("claude", "I'm so tired.", code="en"))
        self.assertFalse(reply.written("gpt", "¿Qué te gusta comer?", code="es"))


class Scenes(TestCase):
    LINES = [("claude", "甲"), ("gpt", "乙"), ("claude", "丙"), ("gpt", "丁")]
    SAID = {"甲": "Were the pancakes any good on Sunday?", "乙": "The first one stuck to the pan.", "丙": "Mine always tear in the middle.", "丁": "Eat the evidence."}

    def setUp(self):
        self.pack = pack("en")
        self.addCleanup(self.pack.__dict__.pop, "fresh", None)

    def read(self, *rows):
        prompt, rules, read = abroad.scene("en", "题目", self.LINES, lambda s: self.SAID.get(s, "Pancakes"))
        self.assertIn('"Codex: Eat the evidence."', rules)  # 收尾照搬
        self.assertNotRegex(prompt + rules, "[一-鿿]")
        out = read("\r\n".join(rows).encode(), ("claude", "gpt"), "")
        self.assertEqual(out[1], self.LINES)  # 存的、记的、约定用的始终是中文原句
        return {zh: self.pack.fresh.get(zh) for zh, _ in self.SAID.items()}

    def test_good_lines_are_used_and_bad_ones_fall_back(self):
        got = self.read("Claude: Any good, the pancakes on Sunday?", "Codex: Purple boats never whistle.", "Claude: Mine always tear in the middle. What a day.", "Codex: Eat the evidence.")
        self.assertEqual(got["丙"], None)  # 多加的感叹不算
        got = self.read("Claude: Any good, the pancakes on Sunday?", "Codex: Purple boats never whistle.", "Claude: Mine always tear in the middle.", "Codex: Eat the evidence.")
        self.assertEqual(got, {"甲": "Any good, the pancakes on Sunday?", "乙": None, "丙": None, "丁": None})

    def test_day_and_question_must_survive(self):
        self.assertTrue(abroad.drift("en", "Were the pancakes any good on Saturday?", self.SAID["甲"]))
        self.assertTrue(abroad.drift("en", "The pancakes were good on Sunday.", self.SAID["甲"]))
        self.assertTrue(abroad.drift("en", "The first one stuck to the pan like a stamp.", self.SAID["乙"]))
        self.assertTrue(abroad.drift("en", "The first 3 stuck to the pan.", self.SAID["乙"]))

    def test_a_mess_is_refused(self):
        for rows in (("Claude: Hello there.",), ("Codex: a", "Claude: b", "Codex: c", "Claude: d"),
                     ("Claude: Purple boats.", "Codex: Green ideas sleep.", "Claude: Nobody knows it.", "Codex: Eat the evidence.")):
            with self.assertRaises(ValueError):
                self.read(*rows)
            self.assertFalse(self.pack.fresh)


class Abroad(Live):
    def test_scenes_use_written_lines_and_saves_stay_chinese(self):
        """英文以外的界面不为伙伴之间的聚会开模型。存下来的仍是中文原句，切回来不会丢。"""
        hut = self.live(language="fr")
        hut.social.begin(hut.house, self.clock, "chat", ("claude", "gpt"), True)
        scene = hut.house.scene
        self.assertIsNone(scene.job)
        self.assertEqual(self.jobs, [])
        self.until(lambda: scene.speaking, 120)
        zh = scene.speaking[1]
        self.assertRegex(zh, "[一-鿿]")
        self.assertNotRegex(hut.house.tell(zh), "[一-鿿]")

    def test_english_scenes_are_reworded_but_saved_in_chinese(self):
        self.addCleanup(pack("en").__dict__.pop, "fresh", None)
        def answer(cast, script):
            draft = script[1].rsplit("Draft:\n", 1)[1].split("\n\n")[0].splitlines()
            return "\n".join([re.sub(r"([.!?])$", r", then\1", r) for r in draft[:-1]] + draft[-1:])
        self.answer = answer
        hut = self.live(language="en")
        self.until(lambda: hut.house.scene is None, 200)
        hut.social.begin(hut.house, self.clock, "game", ("claude", "gpt"), True)
        scene = hut.house.scene
        self.assertEqual(scene.job.script.least, "4B")
        self.until(lambda: scene.speaking, 120)
        self.assertEqual(scene.reason, "")
        shown = [hut.house.tell(s) for _, s in scene.lines]
        self.assertTrue(any(", then" in s for s in shown), shown)
        self.assertTrue(all(re.search("[一-鿿]", s) for _, s in scene.lines))

    def test_chinese_scenes_may_still_use_the_model(self):
        hut = self.live()
        hut.social.begin(hut.house, self.clock, "chat", ("claude", "gpt"), True)
        self.assertTrue(hut.house.scene.job)

    def test_a_long_bubble_folds_and_a_chinese_one_does_not(self):
        view = self.live(language="de").views[0]
        text = "Am Wochenende laufen wir hin und fahren mit dem Boot zurück."
        two = view.fold(text, view.font.measure(text) // 2 + 20)
        self.assertEqual(two.replace("\n", " "), text)
        self.assertEqual(two.count("\n"), 1)
        self.assertEqual(view.fold(text, 9999), text)
        self.assertEqual(view.fold("周末走过去，坐船回来，好不好？", 20), "周末走过去，坐船回来，好不好？")

    def test_the_model_is_asked_in_the_chosen_language(self):
        hut = self.live(language="es")
        ask, read = reply.request(hut, "claude", "hoy estoy cansado", self.clock)
        self.assertIn("Spanish", ask[1])
        self.assertNotRegex(ask[1], "[一-鿿]")
        self.assertEqual(ask.least, "4B")
        said = read("English: Rest a bit, I'll keep the sofa.\nSpanish: Descansa un poco, te guardo el sofá.\n".encode(), ("claude",), "")[1]
        self.assertEqual(said, [("claude", "Descansa un poco, te guardo el sofá.")])
        with self.assertRaises(ValueError):
            read("English: Rest a bit.\nSpanish: 你先歇会儿。\n".encode(), ("claude",), "")
