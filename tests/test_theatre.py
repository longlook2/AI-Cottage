"""连载剧场：剧本写得合不合规矩，画面画不画得出，一晚一集准不准。"""
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from src.core import hearth
from src.residents import promises
from src.art import theatre_art
from src.activities.plays import EPISODES, ORDER, PLAYS
from src.residents.social import Social
from src.activities.theatre import Show, evening, night
from tests.live import Live

ALL = ("claude", "gpt", "muse", "gemini")
DAY = 86400


def at(day, hour, minute=0):
    return int(datetime(2026, 12, day, hour, minute, tzinfo=timezone.utc).timestamp())  # 十二月伦敦正好是标准时间


class Scripts(unittest.TestCase):
    def test_every_episode_is_complete(self):
        self.assertGreaterEqual(len(ORDER), 5)
        for key, p in PLAYS.items():
            self.assertEqual(len(p.eps), EPISODES)
            for n, e in enumerate(p.eps, 1):
                with self.subTest(play=key, ep=n):
                    self.assertEqual((len(e.shots), len(e.said), len(e.hook)), (4, 8, 2))
                    for s in (e.recap, e.hook[0], *(s for s, _ in e.shots), *e.said):
                        self.assertLessEqual(len(s), 22, s)
                        self.assertRegex(s, "[。！？]$")
                        self.assertNotRegex(s, "[—<>]|主人")
                    seen = e.recap + e.hook[0] + "".join(s for s, _ in e.shots)
                    for name, first in p.names.items():
                        if n < first:
                            self.assertNotIn(name, seen + "".join(e.said), "名字出来得太早")

    def test_lines_pass_the_same_check_as_the_model(self):
        """写好的台词自己也不能念字幕、不能剧透。"""
        for key in ORDER:
            for n in range(1, EPISODES + 1):
                show = Show(key, n)
                for size in (2, 3, 4):
                    cast = ALL[:size]
                    said = show.said(cast)
                    self.assertEqual(len(said), 8 if size == 4 else 6)
                    self.assertEqual({w for w, _ in said}, set(cast))
                    raw = "标题：看剧的晚上\n" + "\n".join(f"{hearth.NAMES[w]}：{s}" for w, s in said)
                    with self.subTest(play=key, ep=n, size=size):
                        self.assertEqual(show.read(raw.encode(), cast, "现场·movie")[0], show.title)

    def test_model_gets_only_this_episode(self):
        topic, prompt, grammar, ban = Show("mars", 2).script(["gpt", "muse"])
        self.assertIn("小满撒了一地面粉", prompt)
        for word in ("脚印", "豆子", "阿禾", "小铁手", "树苗"):
            self.assertNotIn(word, prompt)
        self.assertEqual(prompt.count("<|im_start|>"), 3)
        self.assertEqual(grammar.count("：\" line"), 6)
        with self.assertRaises(ValueError):
            raw = "标题：谁喝了水\n" + "\n".join(f"{hearth.NAMES[w]}：{s}" for w, s in zip(("gpt", "muse") * 3, ("豆子在里面吧！",) + tuple("这水怎么少了？ 快去看看！ 谁干的呀？ 真有意思！ 等着瞧吧！".split())))
            Show("mars", 2).read(raw.encode(), ["gpt", "muse"], "现场·movie")


class Pictures(unittest.TestCase):
    def test_every_shot_draws_and_moves(self):
        for key in ORDER:
            scenes, stills = set(), set()
            for n in range(1, EPISODES + 1):
                for shot in range(6):
                    with self.subTest(play=key, ep=n, shot=shot):
                        still = bytes(theatre_art.picture(key, n, shot, 8).buf)
                        stills.add(still)
                        self.assertTrue(any(bytes(theatre_art.picture(key, n, shot, t).buf) != still for t in range(25, 45)), "人走到位以后，画面就不动了")
                scenes |= {s.split()[0].split("/")[0] for _, s in PLAYS[key].eps[n - 1].shots}
            self.assertGreaterEqual(len(scenes), 3)
            self.assertEqual(len(stills), EPISODES * 6, "有两个镜头一模一样")

    def test_posters(self):
        self.assertEqual(len({bytes(theatre_art.poster(k).buf) for k in ORDER}), len(ORDER))
        self.assertEqual(len({bytes(theatre_art.wall(k, new).buf) for k in ORDER for new in (0, 1)}), 2 * len(ORDER))


class Nights(Live):
    def go(self, day, hour, **settings):
        self.clock = at(day, hour)
        hut = self.live(**{"model": False, **settings})
        self.part = hut.nook["theatre"]
        hut.moments.freq = "关闭"  # 奇遇开着时不会自动聚会，这里只看剧场
        return hut

    def play(self, cast=("claude", "gpt", "muse"), **kw):
        self.assertEqual(self.part.start(cast=list(cast), **kw), "")
        self.until(lambda: not self.hut.house.scene, 180, "演不完")

    def lean(self):
        """过一秒，不画画面，日子过得快。"""
        self.clock += 1
        self.hut.social_tick(self.clock)
        for _ in range(4):
            self.hut.house.tick(self.clock, .25)
        self.hut.nook_tick(self.clock)

    def again(self):
        """关掉小屋再开一间，用同一份存档。"""
        from src.core.app import App
        self.hut.root.withdraw()
        hut = App(self.home)
        self.addCleanup(hut.root.destroy)
        hut.root.withdraw()
        return hut

    def test_one_episode_a_night(self):
        self.go(14, 18)
        self.assertEqual(self.part.tonight(self.clock).title, "《慢船去火星》第 1 集")
        self.assertTrue(self.part.free(self.clock))
        self.assertIn("第 1 集", self.part.news(self.clock)[3])
        self.play()
        self.assertEqual(self.part.at["mars"], 1)
        self.assertFalse(self.part.free(self.clock))
        self.assertIsNone(self.part.news(self.clock))
        self.play()  # 当晚再看，是重温
        self.assertEqual((self.part.at["mars"], self.part.log[0]["replay"]), (1, True))
        self.clock = at(15, 2)  # 过了零点还是同一晚
        self.assertFalse(self.part.free(self.clock))
        self.clock = at(15, 18)
        self.play()
        self.assertEqual(self.part.at["mars"], 2)
        self.assertEqual([r["night"] for r in self.part.log], ["2026-12-15", "2026-12-14", "2026-12-14"])

    def test_screen_follows_the_story(self):
        hut = self.go(14, 18)
        self.assertEqual(self.part.start(cast=["claude", "gpt", "muse"]), "")
        seen, pictures, ends = [], [], []
        while hut.house.scene:
            s = hut.house.scene
            if s.phase == "film" and (not seen or seen[-1] != s.caption):
                seen.append(s.caption)
                self.assertIsNone(s.speaking)
            if s.phase == "say" and (not seen or seen[-1] != s.speaking[1]):
                seen.append(s.speaking[1])
            if (prop := s.prop(False)):
                pictures.append(prop[1])
            self.run_for(1)
        e = PLAYS["mars"].eps[0]
        shots = ["画面：" + s for s, _ in e.shots]
        self.assertEqual(seen, ["开场：" + e.recap, shots[0], *e.said[:2], shots[1], *e.said[2:4], shots[2], *e.said[4:6], shots[3], "片尾：" + e.hook[0]])
        self.assertEqual([k[2] for i, k in enumerate(pictures) if not i or pictures[i - 1][2] != k[2]], list(range(6)))

    def test_four_people_say_eight(self):
        self.go(14, 18)
        self.play(ALL)
        self.assertEqual(len(self.hut.social.history[0]["said"]), 8)

    def test_stopping_midway_does_not_count(self):
        hut = self.go(14, 18)
        self.assertEqual(self.part.start(cast=["claude", "gpt"]), "")
        self.until(lambda: hut.house.scene.index > 2, 90)
        hut.end_chat()
        self.assertTrue(hut.social.history[0]["cut"])
        self.assertEqual((self.part.at["mars"], self.part.log), (0, []))
        self.assertTrue(self.part.free(self.clock))
        self.assertEqual(self.part.tonight(self.clock).ep, 1)

    def test_work_in_the_middle_does_not_count(self):
        hut = self.go(14, 18)
        self.assertEqual(self.part.start(cast=["claude", "gpt"]), "")
        self.until(lambda: hut.house.scene.index > 2, 90)
        self.turn("claude", "busy")
        self.run_for(2)
        self.assertIsNone(hut.house.scene)
        self.assertEqual(self.part.at["mars"], 0)

    def test_restart_keeps_place(self):
        self.go(14, 18)
        self.play()
        part = self.again().nook["theatre"]
        self.assertEqual((part.at["mars"], len(part.log)), (1, 1))
        self.assertTrue(part.tonight(self.clock).replay)
        self.assertFalse(part.free(self.clock))

    def test_restart_after_file_lost(self):
        """剧场的存档坏了或没来得及写，从聚会记录补回来，补两遍也不多算。"""
        self.go(14, 18)
        self.play()
        self.clock = at(15, 18)
        self.play()
        for bad in ("", "[]", '{"at": 3, "log": [1, {"play": "mars"}], "play": 9}', "{"):
            self.keep("theatre.json", bad)
            part = self.again().nook["theatre"]
            self.assertEqual((part.at["mars"], len(part.log), part.play), (2, 2, "mars"), bad)
        self.keep("social.json", self.saved("social.json")[:1])  # 只剩最近一场，也不能退回第 1 集
        self.keep("theatre.json", "{")
        self.assertEqual(self.again().nook["theatre"].at["mars"], 2)
        self.assertEqual(Path(self.home, "theatre.json.bad").read_text(encoding="utf-8"), "{")

    def test_everything_finished(self):
        self.go(14, 18)
        for i, key in enumerate(ORDER):
            for n in range(1, EPISODES + 1):
                t = self.clock - (40 - i * EPISODES - n) * DAY
                self.part.done(dict(event_id=f"{key}{n}", at=t, finished=t + 90, cast=["gpt", "muse"], said=[["gpt", "好看！"]],
                                    show=dict(play=key, ep=n, replay=False)), False)
        self.assertIsNone(self.part.coming())
        show = self.part.tonight(self.clock)
        self.assertEqual((show.play, show.ep, show.replay), ("mars", 1, True))
        self.play()
        self.assertFalse(self.part.free(self.clock))
        self.clock += DAY
        self.assertEqual(self.part.tonight(self.clock).ep, 2)
        self.sheet(self.part)
        self.check_layout(self.hut, "全部演完", self.part.win.cv)

    def test_next_play_follows(self):
        self.go(14, 18)
        self.part.at["mars"] = EPISODES
        self.assertEqual(self.part.tonight(self.clock).title, "《灯塔守夜人》第 1 集")
        self.play()
        self.assertEqual(self.part.play, "light")

    def test_switch_keeps_both_places(self):
        self.go(14, 18)
        self.play()
        self.part.switch("bread")
        self.assertTrue(self.part.tonight(self.clock).replay)  # 今晚已经放过，不多放
        self.clock = at(15, 18)
        self.play()
        self.assertEqual((self.part.at["mars"], self.part.at["bread"]), (1, 1))
        self.part.switch("mars")
        self.clock = at(16, 18)
        self.assertEqual(self.part.tonight(self.clock).title, "《慢船去火星》第 2 集")
        self.assertEqual(self.saved("theatre.json")["at"]["bread"], 1)

    def test_day_time_is_quiet(self):
        hut = self.go(14, 12)
        self.assertFalse(evening(self.clock))
        self.assertFalse(self.part.free(self.clock))
        self.assertIsNone(self.part.news(self.clock))
        self.play()  # 主人自己点，白天也行，算今天的那一集
        self.assertEqual(self.part.at["mars"], 1)
        self.clock = at(14, 19)
        self.assertFalse(self.part.free(self.clock))
        self.assertEqual(night(at(15, 4)), "2026-12-14")

    def test_autonomous_evenings(self):
        """放着不管过三天：每晚正好一集，白天一场都没有。"""
        hut = self.go(14, 9, chat_freq="热闹")
        hut.social.mode = "关闭"
        hut.social.delay = 5
        while self.clock < at(17, 6):
            if hut.house.scene or evening(self.clock) and not self.part.aired(self.clock):
                self.lean()
            else:
                self.clock += 2700  # 白天跳着过
                hut.social.last = self.clock - 1
                hut.social.delay = min(hut.social.delay, 3)
                for _ in range(4):
                    self.lean()
        new = [r for r in self.part.log if not r["replay"]]
        self.assertEqual([r["ep"] for r in reversed(new)], [1, 2, 3])
        self.assertEqual(len({r["night"] for r in new}), 3)
        self.assertTrue(all(evening(r["at"]) for r in new), [r["at"] for r in new])

    def test_away_does_not_waste_new_episode(self):
        self.go(14, 18)
        self.play()
        self.clock = at(15, 19)
        self.assertFalse(self.part.free(self.clock, True))
        self.assertTrue(self.part.pick(self.clock, True).replay)
        self.assertFalse(self.part.pick(self.clock).replay)

    def test_reserved_waits(self):
        """主人在陪读或坐着，不自己开场。"""
        hut = self.go(14, 18, chat_freq="热闹")
        hut.house.quiet = True
        hut.nook["focus"].now = None
        self.assertIn("陪读", self.part.start())
        hut.house.quiet = False
        hut.data["claude"]["state"] = "waiting"
        self.assertTrue(self.part.start())

    def test_model_reads_the_shots(self):
        hut = self.go(14, 18, model=True)
        good = iter(["这船也太慢了吧！", "慢点好，稳当呀。", "怎么多了一只？", "单子上真没有吗？", "不让开，我更好奇了。", "先别碰它吧。"])
        self.answer = lambda cast, script: "标题：旧船出发\n" + "\n".join(f"{hearth.NAMES[cast[i % len(cast)]]}：{next(good)}" for i in range(6))
        self.play(["claude", "gpt"])  # 头一遍用写好的台词，不动模型
        row = hut.social.history[0]
        self.assertEqual((row["said"][0][1], row["reason"], self.jobs), (PLAYS["mars"].eps[0].said[0], "首映", []))
        self.play(["claude", "gpt"])  # 重温才让模型照着画面现编
        row = hut.social.history[0]
        self.assertEqual((row["title"], row["said"][0][1], row["reason"]), ("《慢船去火星》第 1 集", "这船也太慢了吧！", ""))
        self.assertIn("小满清点货舱", self.jobs[-1].script[1])
        self.answer = lambda cast, script: "标题：旧船出发\n乱写"
        self.play(["claude", "gpt"])
        self.assertEqual(hut.social.history[0]["said"][0][1], PLAYS["mars"].eps[0].said[0])

    def test_records_say_which_episode(self):
        hut = self.go(14, 18)
        self.play(["claude", "gpt"])
        row = hut.social.history[0]
        self.assertEqual(row["show"], {"play": "mars", "ep": 1, "replay": False})
        self.assertIsNone(promises.detect(row))  # 「下一集」不是约定
        notes = [r["note"] for k in ("claude", "gpt") for r in hut.social.memory.books[k] if r["at"] == row["at"]]
        self.assertTrue(notes)
        for s in notes:
            self.assertIn("一起看了《慢船去火星》第 1 集", s)
        old = {k: v for k, v in row.items() if k != "show"}  # 旧版不认得 show，别的都得合它的规矩
        self.assertTrue(Social.valid(row) and Social.valid(old))
        with mock.patch.object(hearth, "repair_notes", return_value=False):
            self.assertEqual(Social(self.home, self.clock).history[0]["show"]["ep"], 1)

    def test_planned_movie(self):
        """当晚第二次约好看电影，就重温，不把后面的集数看掉。"""
        hut = self.go(14, 18)
        self.play()
        plan = dict(id="p1", kind="movie", cast=["claude", "gpt"], at=int(self.clock), due=int(self.clock) + 5, ask="待会一起看连载吗？",
                    yes="好啊，我带上小毯子。", state="open")
        with mock.patch.object(promises, "pending", return_value=True):
            hut.social.plans.items.append(plan)
            self.assertEqual(hut.social.begin(hut.house, self.clock, plan=plan), "")
            self.assertTrue(hut.house.scene.show.replay)
            self.assertIn("赴约", hut.house.scene.caption)

    def test_every_way_in(self):
        """聊天窗、河湾生活的电影夜、坐进客厅、最小化时接着演，都算同一部连载。"""
        hut = self.go(14, 18)
        hut.chat_pair = ("claude", "gpt")
        hut.play_chat("movie")
        self.assertEqual(hut.house.scene.show.ep, 1)
        self.until(lambda: not hut.house.scene, 180)
        self.clock = at(15, 18)
        self.assertEqual(hut.social.begin(hut.house, self.clock, "movie", ["gpt", "muse"], intent="在沙发上看一场电影"), "")
        self.until(lambda: not hut.house.scene, 240)
        self.assertFalse(hut.social.history[0]["cut"])
        self.clock = at(16, 18)
        seat = hut.nook["seat"]
        self.sheet(seat)
        self.run_for(20)
        self.assertEqual(seat.play("show") or "", "")
        self.assertEqual(hut.house.scene.show.ep, 3)
        self.until(lambda: not hut.house.scene, 180)
        seat.win.close()
        self.clock = at(17, 18)
        self.run_for(20)
        self.assertEqual(self.part.start(cast=["claude", "gpt"]), "")
        self.run_for(20)
        self.run_for(120, step=4)
        self.assertIsNone(hut.house.scene)
        self.assertEqual([(r["ep"], r["replay"]) for r in self.part.log], [(4, False), (3, False), (2, False), (1, False)])

    def test_nobody_free(self):
        hut = self.go(14, 18, cameos=False)
        for w in ("claude", "gpt", "muse"):
            self.turn(w, "busy")
        win = self.sheet(self.part)
        next(b for b in win.pool if b["text"] == "现在放第 1 集").invoke()
        self.assertIsNone(hut.house.scene)
        self.assertIn("两位", self.words_on(self.part))
        self.check_layout(hut, "没人有空", win.cv)

    def test_window(self):
        hut = self.go(14, 18)
        win = self.sheet(self.part)
        self.check_layout(hut, "没看过", win.cv)
        text = self.words_on(self.part)
        self.assertEqual(text.count("未放映"), 6)
        self.assertNotIn("谁喝了水", text)
        self.assertIn("今晚放《慢船去火星》第 1 集", text)
        next(b for b in win.pool if b["text"] == "现在放第 1 集").invoke()
        self.assertEqual(hut.house.scene.show.ep, 1)
        self.run_for(2)
        self.assertIn("正在放", self.words_on(self.part))
        self.assertEqual(next(b for b in win.pool if "第 1 集" in b["text"])["state"], "disabled")
        self.check_layout(hut, "正在放", win.cv)
        self.until(lambda: not hut.house.scene, 180)
        self.run_for(2)
        text = self.words_on(self.part)
        for want in ("多出来的箱子", "12/14 周一", "今天放过了", "下一个晚上放《慢船去火星》第 2 集"):
            self.assertIn(want, text)
        self.check_layout(hut, "放过", win.cv)
        for key in ORDER[1:]:
            win.look(key)
            self.check_layout(hut, key, win.cv)
        next(b for b in win.pool if b["text"] == "换成这部").invoke()
        self.assertEqual(self.part.play, "bread")
        self.check_layout(hut, "换好了", win.cv)
        win.look("mars")
        next(b for b in win.pool if b["text"] == "重温" and b.place_info()).invoke()
        self.assertTrue(hut.house.scene.show.replay)
        self.until(lambda: not hut.house.scene, 180)
        self.assertEqual(self.part.at["mars"], 1)
        win.close()

    def test_wall_poster_opens_window(self):
        from src.residents.house import View
        hut = self.go(14, 18, mini=False, pin=False)
        view = next(v for v in hut.views if isinstance(v, View))
        self.assertEqual(view.hit(self.fake_event(123, 17, view)), "theatre")
        self.assertTrue([e for e in hut.house.extras if e[0] == "theatre"])
        hut.nook_open(hut.nook_spot("theatre"))
        self.part.win.top.withdraw()
        self.assertIn("连载剧场", self.words_on(self.part))

    def test_private_hides_title(self):
        self.go(14, 18, private=True)
        self.assertNotIn("慢船", self.part.news(self.clock)[3])

    def test_disk_full(self):
        self.go(14, 18)
        with mock.patch("src.residents.reply.save_json", side_effect=OSError):
            self.play()
            self.assertTrue(self.part.store.failed)
            self.assertEqual(self.part.at["mars"], 1)
            self.sheet(self.part)
            self.check_layout(self.hut, "没存下来", self.part.win.cv)


class Invites(unittest.TestCase):
    def test_every_group_invite_is_understood(self):
        """写好的邀约都要真的能变成约定。"""
        for kind, sizes in promises.GROUP_INVITES.items():
            for size, versions in sizes.items():
                self.assertGreaterEqual(len(versions), 2)
                for title, lines in versions:
                    said = list(zip((ALL[:size] * 2), lines))
                    with self.subTest(kind=kind, title=title):
                        self.assertEqual(len(lines), 2 * size)
                        got = promises.detect(dict(kind="chat", cast=list(ALL[:size]), said=said, at=at(14, 18)))
                        self.assertTrue(got, "没认出来")
                        self.assertEqual(got[0] if isinstance(got, tuple) else got["kind"], kind)


if __name__ == "__main__":
    unittest.main()
