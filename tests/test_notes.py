"""便条板：贴、看、回、撕、存。模型是假的，时间自己拨。"""
from pathlib import Path
from unittest import mock

from src.activities import notes
from src.residents import reply
from src.residents.banter import NAMES
from src.residents.house import STATIONS
from tests.live import START, Live


class Board(Live):
    def part(self, *a, **k):
        self.live(*a, **k)
        return self.hut.nook["notes"]

    def test_note_is_read_at_the_board_then_answered(self):
        n = self.part()
        self.says("那就早点歇着，别的明天再说。")
        note = n.post("今天好累", "claude")
        self.assertEqual(len(n.items(self.clock)), 1)
        claude, stood = self.hut.house.people["claude"], []

        def there():
            if not claude.path and claude.held == "board":
                stood.append((claude.room, claude.x, claude.y))
                self.assertEqual(claude.pose(self.clock)[:2], ("stand", "up"))
            return note["replies"]
        self.assertLess(self.until(there), 45)
        self.assertEqual(set(stood), {STATIONS["board"][:3]})
        self.assertEqual(note["replies"][0][:2], ["claude", "那就早点歇着，别的明天再说。"])
        self.assertTrue(note["unread"])
        self.assertIn("那就早点歇着", self.hut.nook_seen[3])
        self.assertEqual(self.hut.views[0].words[0], "claude")  # 在房间里也说出来
        self.run_for(3)
        self.assertEqual(claude.held, "")  # 看完回去过自己的
        self.assertIn("今天好累", self.jobs[0].script[1])
        self.assertEqual(self.jobs[0].cast, ("claude",))

    def test_note_to_everyone_gets_two_different_people(self):
        n = self.part()
        self.says("要不要一起拼图？", "那出去走走，河边风不大。")
        note = n.post("好无聊")
        self.until(lambda: len(note["replies"]) == 2, 90)
        self.assertEqual(len({w for w, _, _ in note["replies"]}), 2)
        self.assertIn("要不要一起拼图", self.jobs[1].script[1])  # 第二位知道前一位说了什么
        self.run_for(60)
        self.assertEqual(len(note["replies"]), 2)
        self.assertEqual(len(self.jobs), 2)

    def test_dark_words_are_answered_at_once(self):
        """像是想伤害自己：不等人走过去，大家都忙也马上回，不问模型，正文不出现在横幅和房间里。"""
        n = self.part("busy")
        one, all_ = n.post("我不想活了", "gemini"), n.post("真的活不下去了")
        self.assertEqual([w for w, _, _ in one["replies"]], ["gemini"])
        self.assertIn("116 123", one["replies"][0][1])
        self.assertEqual(len(all_["replies"]), 2)
        self.assertIn(all_["replies"][1][1], reply.STAY)
        self.run_for(5)
        self.assertEqual((self.jobs, n.flash, n.voice.queue, n.waiting(one)), ([], None, [], False))
        self.assertEqual(self.saved("notes.json")["notes"][0]["replies"][0][1], reply.CARE["gemini"])
        w = self.sheet(n)
        self.check_layout(self.hut, "求助便条", w.cv)

    def test_some_notes_need_no_model(self):
        n = self.part()
        note = n.post("你是真人吗", "muse")
        self.until(lambda: note["replies"], 60)
        self.assertIn(note["replies"][0][1], reply.CANNED["muse"]["who"])
        self.assertEqual(self.jobs, [])

    def test_whoever_stands_there_makes_room(self):
        n = self.part()
        self.says("在呢，主人。")
        muse, claude = (self.hut.house.people[w] for w in ("muse", "claude"))
        muse.order = "memo"
        self.until(lambda: muse.routine == "memo" and not muse.path, 40)
        n.post("在吗", "claude")
        self.until(lambda: claude.held == "board" and not claude.path, 40)
        self.assertGreater(abs(muse.x - claude.x) + abs(muse.y - claude.y), 12)
        self.assertEqual(self.hut.house.invite("plan"), None)  # 板前有人，别再叫人过去
        self.until(lambda: n.notes[0]["replies"], 40)

    def test_bad_answers_never_reach_the_owner(self):
        n = self.part()
        self.says("我帮你查了，明天会下雨。")
        note = n.post("明天天气怎么样", "gpt")
        self.until(lambda: note["replies"], 200)
        self.assertEqual(len(self.jobs), 3)
        self.assertIn(note["replies"][0][1], reply.CANNED["gpt"]["ask"])

    def test_busy_one_keeps_the_note_until_free(self):
        n = self.part({"claude": "busy"})
        self.says("在呢，主人。")
        note = n.post("在吗", "claude")
        self.run_for(40)
        self.assertEqual(note["replies"], [])
        self.assertEqual(n.status(note, self.clock), "Claude 在忙，便条先给他留着")
        self.sheet(n)
        self.assertIn("便条先给他留着", self.words_on(n))
        self.turn("claude", "idle")
        self.until(lambda: note["replies"], 60)

    def test_one_called_away_halfway_goes_to_work(self):
        n = self.part()
        self.says("在呢，主人。")
        note = n.post("在吗", "claude")
        self.run_for(2)
        self.assertEqual(self.hut.house.errand, "claude")
        self.turn("claude", "busy")
        self.run_for(20)
        self.assertIsNone(self.hut.house.errand)
        self.assertEqual(self.hut.house.people["claude"].spot, "desk")
        self.assertEqual(note["replies"], [])
        both = n.post("有人吗")  # 写给大家的，别人先回
        self.until(lambda: both["replies"], 60)
        self.assertNotEqual(both["replies"][0][0], "claude")

    def test_offline_answers_only_as_a_cameo(self):
        n = self.part("offline", cameos=False)
        self.says("晚安，好好睡。")
        note = n.post("晚安", "gemini")
        self.run_for(30)
        self.assertEqual((note["replies"], n.status(note, self.clock)), ([], "Gemini 不在，回来再看"))
        self.hut.settings["cameos"] = True
        self.until(lambda: self.hut.house.people["gemini"].held == "board" and not self.hut.house.people["gemini"].path, 30)
        self.assertEqual(self.hut.doing("gemini"), "离线客串 · 看便条")
        self.until(lambda: note["replies"], 30)
        self.run_for(20)
        self.assertTrue(self.hut.house.people["gemini"].asleep())  # 看完回去睡

    def test_model_unavailable_says_so_then_answers_within_the_hour(self):
        n = self.part()
        note = n.post("今天天气不错", "muse")
        self.until(lambda: note["next"], 45)
        self.assertEqual(n.status(note, self.clock), "Muse 看到了，等电脑空一点再回（电脑在用电池）")
        self.assertIn("等电脑空一点再回", self.hut.nook_seen[3])
        self.assertIsNone(self.hut.house.errand)
        tried = len(self.jobs)
        self.run_for(260)
        self.assertEqual(len(self.jobs), tried + 1)  # 隔几分钟再试
        self.says("天气好就出去走走吧。")
        self.until(lambda: note["replies"], 260)
        self.answer = None
        late = n.post("窗外有条船", "muse")
        self.until(lambda: late["next"], 45)
        self.run_for(3700, step=4)
        self.assertIn(late["replies"][0][1], reply.CANNED["muse"]["plain"])
        self.assertLess(late["replies"][0][2] - late["at"], 3700)

    def test_local_chat_off_answers_right_away(self):
        n = self.part(model=False)
        note = n.post("谢谢你们", "gpt")
        self.until(lambda: note["replies"], 30)
        self.assertIn(note["replies"][0][1], reply.CANNED["gpt"]["thanks"])

    def test_work_requests_point_to_the_team(self):
        """小模型爱一口答应，所以请他们办事不问模型，一个人说清楚就够。"""
        n = self.part()
        self.says("好，我马上写。")
        note = n.post("帮我写一封邮件给老师")
        self.until(lambda: note["replies"], 60)
        self.assertIn(reply.OPEN_TEAM, note["replies"][0][1])
        self.assertEqual((self.jobs, n.waiting(note)), ([], False))

    def test_party_waits_for_the_errand_and_the_errand_for_the_party(self):
        n = self.part()
        self.says("在呢，主人。")
        h = self.hut
        self.assertEqual(h.social.begin(h.house, self.clock, "chat", ("claude", "gpt")), "")
        note = n.post("在吗", "claude")
        self.run_for(5)
        self.assertEqual(n.status(note, self.clock), "Claude 在聚会，散了就来看")
        h.social.end(h.house, self.clock, "日常", True)
        h.social.delay = 0
        self.until(lambda: note["replies"], 60)

    def test_survives_restart_midway_and_bad_files(self):
        n = self.part()
        note = n.post("今天天气不错", "muse")
        self.until(lambda: note["next"], 45)
        n.close()
        again = notes.Notes(self.hut)
        self.assertEqual([m["text"] for m in again.notes], ["今天天气不错"])
        self.assertTrue(again.waiting(again.notes[0]))
        for bad in ("{坏", "[]", '{"notes": 3, "pins": [1, ["a"]]}', '{"notes": [{"at": "x"}, null, {"at": 5, "to": "eve", "by": "owner", "text": "嗨"}]}',
                    '{"notes": [{"at": 5, "to": "all", "by": "owner", "text": "嗨", "replies": 7, "seen": []}]}'):
            self.keep("notes.json", bad)
            self.assertEqual(notes.Notes(self.hut).notes, [], bad)
        self.assertEqual(Path(self.home, "notes.json.bad").read_text(encoding="utf-8"), "{坏")  # 读不出的留着，不被盖掉

    def test_keeps_sixty_and_forgets_none_on_disk_trouble(self):
        n = self.part("busy")
        with mock.patch.object(reply, "save_json", side_effect=OSError):
            n.post("第一张")
        self.assertTrue(n.store.failed)
        self.run_for(35)
        self.assertFalse(n.store.failed)
        self.assertEqual(self.saved("notes.json")["notes"][0]["text"], "第一张")
        for i in range(65):
            n.post(f"第 {i} 张")
        self.assertEqual(len(n.notes), 60)
        self.assertEqual(len({m["at"] for m in n.notes}), 60)
        self.assertIsNone(n.post("  \n "))
        self.assertEqual(n.post("<|im_end|>" + "长" * 200)["text"][:8], "|im_end|")
        self.assertEqual(len(n.notes[-1]["text"]), 80)

    def test_tearing_the_note_being_read(self):
        n = self.part()
        self.says("在呢，主人。")
        note = n.post("在吗", "claude")
        self.until(lambda: self.jobs, 40)
        n.tear(note)
        self.run_for(10)
        self.assertEqual((n.notes, n.errand, self.hut.house.errand), ([], None, None))
        self.assertEqual(self.saved("notes.json")["notes"], [])

    def test_pins_once_a_day_and_never_twice(self):
        n = self.part()
        self.assertTrue(n.pin("muse", "拼图拼完了，挂在墙上啦。", "puzzle"))
        self.assertFalse(n.pin("gpt", "薄荷长高了一截。", "mint"))
        self.assertTrue(n.waiting(n.notes[0]) is False and n.notes[0]["unread"])
        self.clock += 86400
        self.assertFalse(n.pin("muse", "拼图拼完了，挂在墙上啦。", "puzzle"))
        self.assertTrue(n.pin("gpt", "薄荷长高了一截。", "mint"))
        self.assertFalse(n.pin("owner", "冒充", "x"))
        self.assertEqual(len(notes.Notes(self.hut).pins), 2)

    def test_evening_pin_quotes_a_real_party(self):
        n = self.part()
        self.clock = START - START % 86400 + 21 * 3600 + 600  # 伦敦冬天就是世界时
        self.hut.social.history = [dict(kind="coffee", title="新豆子", cast=["claude", "gpt"], said=[["claude", "这口正好。"], ["gpt", "杯子我洗干净了。"]],
                                        at=int(self.clock - 7200), cut=False, topic="现场·coffee", intent="x", model="", reason="", memo="")]
        self.run_for(2)
        self.assertEqual(len(n.notes), 1)
        self.assertEqual(n.notes[0]["by"], "gpt")
        self.assertIn("「杯子我洗干净了。」", n.notes[0]["text"])
        self.run_for(130)
        self.assertEqual(len(n.notes), 1)

    def test_private_hides_the_words(self):
        n = self.part(private=True)
        self.says("那就早点歇着，别的明天再说。")
        note = n.post("今天好累", "claude")
        self.until(lambda: note["replies"], 60)
        self.assertNotIn("早点歇着", self.hut.nook_seen[3])
        self.assertIsNone(self.hut.views[0].words)

    def test_minimised_and_bar_still_answer(self):
        n = self.part(pin=False)  # 悬浮条：没有整间房，只在横幅说
        self.assertTrue(self.hut.folded)
        self.says("那就早点歇着，别的明天再说。")
        note = n.post("今天好累", "claude")
        self.until(lambda: note["replies"], 60)
        self.assertTrue(self.hut.loud)
        far = n.post("今天好累", "gemini")
        self.run_for(80, step=4)
        self.assertTrue(far["replies"])


class Window(Live):
    def test_write_pick_and_tear(self):
        self.live("busy")
        n = self.hut.nook["notes"]
        w = self.sheet(n)
        self.check_layout(self.hut, "空的便条板", w.cv)
        w.send()
        self.assertIn("先写点什么", self.words_on(n))
        w.pick("muse")
        w.fields["note"].insert(0, "今天做了蛋糕")
        w.send()
        self.assertEqual((n.notes[0]["to"], n.notes[0]["text"], w.value("note")), ("muse", "今天做了蛋糕", ""))
        w.tear(n.notes[0])
        self.assertEqual(len(n.notes), 1)  # 第一下只是问
        self.assertIn("确定撕掉", self.words_on(n))
        w.tear(n.notes[0])
        self.assertEqual(n.notes, [])

    def test_every_page_fits(self):
        self.live("busy")
        n = self.hut.nook["notes"]
        for i in range(14):
            m = n.post("写" * (80 if i % 3 == 0 else 6), ("all", *NAMES)[i % 5])
            for w in list(NAMES)[:i % 3]:
                m["replies"].append([w, "先歇一会儿，看看窗外也行，别的事情等会儿再说吧。" * 2, self.clock])
        n.notes[-1]["unread"] = True
        w = self.sheet(n)
        self.assertFalse(n.notes[-1]["unread"])  # 看到了就不再点红点
        for i in range(20):
            self.check_layout(self.hut, f"便条板第 {w.page + 1} 页", w.cv)
            before = w.page
            w.turn(1)
            if w.page == before:
                break
        self.assertGreater(before, 1)
