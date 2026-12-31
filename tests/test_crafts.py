"""共同作品：拼图、薄荷、合照。自己拨钟过日子，不碰真实存档。"""
import json
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

from src.activities import crafts
from src.art import crafts_art as pics
from tests.live import START, Live
from src.ui.wharf import london

TODAY = london(START).date()


def entry(kind="puzzle", at=START - 5000, cast=("claude", "gpt"), key=None, said=None, **kw):
    return dict(kind=kind, title="试一场", cast=list(cast), at=at, finished=at + 60, event_id=key or f"{at}-{kind}", cut=False, origin="auto",
                said=said or [[cast[0], "先把四个角找出来吧。"], [cast[1], "好。"]], **kw)


class Drawing(Live):
    def test_puzzle_grows_from_the_edge_and_hides_the_surprise(self):
        looks = set()
        for n in range(len(pics.PICTURES)):
            order, late = pics.order(n), pics.spot(n)
            self.assertEqual(sorted(order), list(range(pics.PIECES)))
            self.assertEqual(set(order[-len(late):]), late)
            edge = [i for i in order if i // pics.COLS in (0, 9) or i % pics.COLS in (0, 11)]
            self.assertEqual(edge[:30], list(order[:30]))
            self.assertLess(len(late), 30)
            looks |= {pics.puzzle(n, got).png() for got in (0, 48, pics.PIECES)}
            self.assertEqual((pics.picture(n).w, pics.picture(n).h), (60, 40))
        self.assertEqual(len(looks), 1 + 2 * len(pics.PICTURES))  # 一块没拼时都是空板子
        self.assertNotEqual(pics.table(0, 11).png(), pics.table(0, 60).png())
        self.assertEqual((pics.table(0, 60).w, pics.table(0, 60).h), (14, 8))

    def test_mint_and_photos_draw_every_way(self):
        self.assertEqual(len({f(s, d).png() for f in (pics.mint, pics.windowsill) for s in range(6) for d in (False, True)}), 24)
        for sky in pics.SKY:
            for w in crafts.WEATHERS:
                pics.photo(["claude", "gpt", "muse", "gemini"], sky, w)
            self.assertEqual((pics.small_photo(["gpt", "muse"], sky).w, pics.small_puzzle(0).h), (9, 10))


class Mint(Live):
    def pot(self, *days, base=0, since=0):
        return dict(born="2026-01-01", since=(TODAY - timedelta(since)).isoformat(), base=base, water=[[(TODAY - timedelta(d)).isoformat(), w] for d, w in days], cuts=[])

    def test_grows_by_the_day_only_when_watered(self):
        self.assertEqual(crafts.units(self.pot(since=9), TODAY), 0)
        self.assertEqual(crafts.units(self.pot((3, "muse"), since=3), TODAY), 2)  # 浇一次，第二天长，再往后就停
        self.assertEqual(crafts.units(self.pot(*[(d, "gpt") for d in range(5)], since=5), TODAY), 10)
        self.assertEqual(crafts.units(self.pot(*[(d, w) for d in range(5) for w in ("gpt", "owner")], since=5), TODAY), 15)  # 主人浇的长得快一点
        grown = self.pot(*[(d, "gpt") for d in range(30)], since=30)
        self.assertEqual([crafts.stage(crafts.units(grown, TODAY - timedelta(30 - d))) for d in (0, 1, 3, 6, 10, 14, 30)], [0, 1, 2, 3, 4, 5, 5])

    def test_clock_change_and_going_backwards(self):
        spring = dict(born="2027-03-27", since="2027-03-27", base=0, water=[["2027-03-27", "muse"], ["2027-03-28", "muse"], ["2027-03-29", "muse"]], cuts=[])
        self.assertEqual(crafts.units(spring, date(2027, 3, 29)), 4)
        self.assertEqual(crafts.units(spring, date(2027, 3, 1)), 0)

    def test_owner_waters_once_a_day_and_it_wilts_without_dying(self):
        hut = self.live()
        c = hut.nook["crafts"]
        hut.social.mode = "关闭"
        self.assertTrue(c.water("owner", self.clock))
        self.assertFalse(c.water("owner", self.clock + 60))
        self.assertTrue(c.water("owner", self.clock + 86400))
        self.assertEqual(c.dry(self.clock + 5 * 86400), 4)
        fresh, tired = (next(i for i in c.items(t) if i[0] == "mint")[1] for t in (self.clock + 86400, self.clock + 6 * 86400))
        self.assertFalse(fresh[1])
        self.assertTrue(tired[1])
        c.water("muse", self.clock + 6 * 86400)
        self.assertFalse(next(i for i in c.items(self.clock + 6 * 86400) if i[0] == "mint")[1][1])
        self.assertGreaterEqual(c.stage(self.clock + 6 * 86400), 1)

    def test_watering_plants_reaches_the_mint(self):
        hut = self.live()
        c = hut.nook["crafts"]
        c.mint["water"].clear()
        self.assertEqual(hut.house.invite("water", "gpt"), "gpt")
        self.until(lambda: c.mint["water"], 40)
        self.assertEqual(c.mint["water"], [[london(self.clock).date().isoformat(), "gpt"]])
        self.run_for(4)
        self.assertEqual(len(c.mint["water"]), 1)
        self.assertEqual(self.saved("crafts.json")["mint"]["water"], c.mint["water"])

    def test_ripe_mint_becomes_tea_then_grows_again(self):
        hut = self.live(model=False)
        c = hut.nook["crafts"]
        c.mint = dict(self.pot(*[(d, "muse") for d in range(20)], since=20), born=(TODAY - timedelta(20)).isoformat())
        self.assertEqual(c.stage(self.clock), 5)
        self.sheet(c)
        c.win.turn("mint")
        self.check_layout(hut, "薄荷长成", c.win.cv)
        next(b for b in c.win.pool if b["text"] == "采来泡茶").invoke()
        self.assertEqual(hut.house.scene.kind, "coffee")
        self.until(lambda: hut.house.scene is None, 120)
        self.assertEqual(len(c.mint["cuts"]), 1)
        self.assertEqual(c.stage(self.clock), 2)
        self.assertIn("采了一把薄荷，泡了第 1 壶茶。", [n["text"] for n in hut.nook["notes"].notes])
        c.win.turn("mint")
        self.check_layout(hut, "薄荷采过", c.win.cv)
        self.assertIn("采过 1 次", self.words_on(c))


class Puzzle(Live):
    def test_a_real_scene_adds_pieces_once(self):
        hut = self.live(model=False)
        c = hut.nook["crafts"]
        self.assertEqual(c.gather("puzzle", "主人请大家拼图"), "")
        self.assertIn("聚完", c.gather("puzzle", "主人请大家拼图"))
        self.until(lambda: hut.house.scene is None, 120)
        self.assertEqual(len(c.parties), 1)
        self.assertTrue(9 <= c.parties[0]["add"] <= 14)
        c.done(hut.social.history[0], False)
        self.assertEqual(len(c.parties), 1)
        self.assertEqual(self.saved("crafts.json")["puzzle"], c.parties)
        self.assertEqual(next(i for i in hut.house.extras if i[0] == "puzzle")[1], (0, c.parties[0]["add"]))

    def test_cut_short_counts_for_nothing(self):
        hut = self.live(model=False)
        c = hut.nook["crafts"]
        c.gather("puzzle", "主人请大家拼图")
        self.run_for(3)
        hut.end_chat()
        for kind in ("puzzle", "photo", "coffee"):
            c.done(entry(kind, key="cut"), True)
        self.assertEqual((c.parties, c.photos, c.mint["cuts"]), ([], [], []))

    def test_finishing_hangs_it_up_and_starts_another(self):
        hut = self.live()
        c = hut.nook["crafts"]
        n = 0
        while c.board()[0] == 0:
            n += 1
            c.done(entry(at=START + n * 100, cast=("gemini", "gpt")), False)
            self.assertLess(n, 15)
        self.assertEqual((c.pieces(0), c.board(), c.shown()), (120, (1, 0), (0, 120)))  # 桌上先留着，下一场才换
        self.assertIn("拼完了", hut.notice)
        self.assertIn("poster", [i[0] for i in c.items(self.clock)])
        hut.notice_end = 0
        self.run_for(1)
        self.assertEqual(c.news(self.clock)[:1] + c.news(self.clock)[3:], ("拼图", "一幅拼图拼完了，点开看看", False))
        self.assertIsNone(c.news(self.clock + crafts.SAY + 5))  # 不一直占着那行字
        self.sheet(c)
        self.assertIsNone(c.fresh)
        self.assertIsNone(c.news(self.clock))
        self.assertIn("栏杆边站着四个人", self.words_on(c))
        self.check_layout(hut, "拼完", c.win.cv)
        c.done(entry(at=START + 9000), False)
        self.assertEqual(c.shown()[0], 1)
        self.assertIn("第 2 幅", self.words_on(c))
        c.win.pick(0)
        self.check_layout(hut, "回看", c.win.cv)
        next(b for b in c.win.pool if b["text"] == "回到茶几上").invoke()
        self.assertIn("第 2 幅", self.words_on(c))

    def test_all_six_then_round_again(self):
        hut = self.live()
        c = hut.nook["crafts"]
        for i in range(90):
            c.take(entry(at=START - 90000 + i * 100), False)
        self.assertGreater(c.board()[0], 6)
        self.sheet(c)
        self.check_layout(hut, "画廊满了", c.win.cv)
        self.assertNotIn("还没拼到", self.words_on(c))


class Album(Live):
    def test_photo_keeps_who_sky_and_one_real_line(self):
        hut = self.live()
        c = hut.nook["crafts"]
        hut.house.sky, hut.house.weather = "dusk", "rain"
        said = [["muse", "主人昨天也想拍一张呢，快来快来。"], ["claude", "（笑着）好，站好了我来数三个数。"], ["muse", "头再歪一点，猫快跑出去了！"], ["claude", "好了吗？"]]
        c.done(entry("photo", cast=("muse", "claude"), said=said), False)
        r = c.photos[0]
        self.assertEqual((r["sky"], r["weather"], r["cast"]), ("dusk", "rain", ["muse", "claude"]))
        self.assertEqual(r["quote"], ["muse", "头再歪一点，猫快跑出去了！"])  # 关于主人的和带动作的不引
        self.assertIn("photo", [i[0] for i in c.items(self.clock)])

    def test_sixty_at_most_and_pages_turn(self):
        hut = self.live()
        c = hut.nook["crafts"]
        for i in range(63):
            c.take(entry("photo", at=START - 90000 + i * 100, cast=("claude", "gpt", "muse", "gemini")[:2 + i % 3]), False)
        c.save()
        self.assertEqual(len(self.saved("crafts.json")["photos"]), 60)
        self.assertEqual(c.photos[-1]["at"], START - 90000 + 6260)
        self.sheet(c)
        c.win.turn("photos")
        for page in range(15):
            self.check_layout(hut, f"相册第 {page} 页", c.win.cv)
            later = next(b for b in c.win.pool if b["text"] == "早一点 ›")
            self.assertEqual(later["state"], "disabled" if page == 14 else "normal")
            later.invoke()


class Saving(Live):
    def logs(self):
        Path(self.home, "life_logs").mkdir()
        row = lambda e, event="chat": dict({k: v for k, v in e.items() if k not in ("event_id", "finished")}, id=e["event_id"], at=e["finished"], who=e["cast"][0], event=event)
        day = lambda at: london(at).date().isoformat()
        old = START - 86400
        self.keep(f"life_logs/{day(old)}.json", [row(entry("photo", old)), row(entry("puzzle", old + 500), "done"), row(entry("puzzle", old + 900), "cut"), row(entry("chat", old + 999)),
                                                 dict(row(entry("puzzle", old + 1500)), said="坏的")])
        self.keep(f"life_logs/{day(START)}.json", [row(entry("puzzle", START - 600))])

    def test_first_run_picks_up_what_already_happened_only_once(self):
        self.logs()
        hut = self.live()
        c = hut.nook["crafts"]
        self.assertEqual((len(c.parties), len(c.photos)), (2, 1))
        self.assertEqual([r["at"] for r in c.parties], sorted(r["at"] for r in c.parties))
        self.assertTrue(self.saved("crafts.json")["filled"])
        with mock.patch.object(crafts.Crafts, "backfill", side_effect=AssertionError("只补一次")):
            again = crafts.Crafts(hut)
        self.assertEqual(again.parties, c.parties)

    def test_catches_up_after_a_rushed_exit(self):
        hut = self.live()
        hut.social.history = [entry("photo", START - 200), entry("puzzle", START - 400)]
        again = crafts.Crafts(hut)
        self.assertEqual((len(again.parties), len(again.photos)), (1, 1))
        self.assertEqual(len(crafts.Crafts(hut).parties), 1)

    def test_broken_file_never_stops_the_hut(self):
        ok = dict(id="a", at=START - 50, cast=["claude", "muse"], n=0, add=10)
        photo = dict(id="p", at=START - 50, cast=["claude", "muse"], title="合照", quote=["muse", "看镜头。"], sky="day", weather="clear")
        bad = [None, 3, {}, dict(ok, cast=["claude", "owner"]), dict(ok, cast="ab"), dict(ok, add=999), dict(ok, n=-1), dict(ok, at="今天"), dict(ok, cast=["claude", "claude"]), dict(ok, cast=[[], {}])]
        worse = [None, dict(photo, sky="green"), dict(photo, weather=[]), dict(photo, quote=["muse"]), dict(photo, quote=["x", "y"]), dict(photo, title=None), dict(photo, sky={})]
        for i, data in enumerate(("{坏", "[]", "3", {"filled": True, "puzzle": [*bad, ok], "photos": [*worse, photo], "fresh": "x", "mint": {"born": "2026-13-45"}},
                                  {"filled": True, "puzzle": 5, "photos": {}, "mint": {"born": "2026-12-01", "since": "2026-12-01", "base": 0, "water": [1, ["x", "muse"], ["2026-12-01", "谁"], ["2026-12-01", "muse"]], "cuts": [None]}})):
            with self.subTest(i):
                self.keep("crafts.json", data)
                if i == 0:
                    hut = self.live()
                c = crafts.Crafts(hut)
                self.assertEqual(len(c.parties), int(i == 3))
                self.assertEqual(len(c.photos), int(i == 3))
                self.assertEqual(c.mint["water"], [["2026-12-01", "muse"]] if i == 4 else [])
                c.items(self.clock)
        self.assertTrue(Path(self.home, "crafts.json.bad").exists())  # 读不出来的留着，没有丢掉

    def test_no_room_to_save_keeps_going_and_retries(self):
        hut = self.live()
        c = hut.nook["crafts"]
        with mock.patch("src.residents.reply.save_json", side_effect=OSError("满了")):
            c.done(entry(), False)
            self.sheet(c)
            self.assertIn("没存上", self.words_on(c))
        self.run_for(40)
        self.assertFalse(c.store.failed)
        self.assertEqual(len(self.saved("crafts.json")["puzzle"]), 1)


class Window(Live):
    def test_every_page_from_every_spot_in_both_sizes(self):
        hut = self.live(mini=False)
        c = hut.nook["crafts"]
        for scale in (1, 1.25, 1.5):
            hut.scale = scale
            hut.fonts.clear()
            if c.win:
                c.win.close()
            for spot, say in (("puzzle", "还没开始"), ("mint", "刚插下的小枝"), ("photos", "还没有合照"), ("", "还没有合照")):
                hut.nook_open(c, spot)
                c.win.top.withdraw()
                self.assertIn(say, self.words_on(c))
                self.check_layout(hut, f"{spot} {scale}", c.win.cv)

    def clicks(self, mini):
        hut = self.live(mini=mini)
        c, w, view = hut.nook["crafts"], hut.nook["weekly"], hut.views[0]
        for p in hut.house.people.values():
            p.x, p.y = 160, 160
        hut.house.cat.x = 160
        for part, x, y, want in ((c, 199, 81, "幅"), (c, 267, 19, "小枝"), (c, 301, 8, "合照"), (c, 301, 19, "合照"), (w, 356, 60, "小屋周报")):
            hut.poke(self.fake_event(x, y, view))
            part.win.top.withdraw()
            self.assertIn(want, self.words_on(part))

    def test_clicking_the_small_room(self):
        self.clicks(True)

    def test_clicking_the_big_room(self):
        self.clicks(False)

    def test_buttons_answer_when_they_cannot(self):
        hut = self.live(model=False)
        c = hut.nook["crafts"]
        self.sheet(c)
        c.win.turn("mint")
        next(b for b in c.win.pool if b["text"] == "浇水").invoke()
        self.assertIn("浇好了", self.words_on(c))
        self.assertIn("今天浇过了", self.words_on(c))
        c.win.turn("photos")
        hut.house.quiet = True
        next(b for b in c.win.pool if b["text"] == "拍一张").invoke()
        self.assertIn("大家正在陪读", self.words_on(c))
        self.check_layout(hut, "拍不了", c.win.cv)
        hut.house.quiet = False
        next(b for b in c.win.pool if b["text"] == "拍一张").invoke()
        self.assertEqual(hut.house.scene.kind, "photo")
        self.until(lambda: hut.house.scene is None, 120)
        self.assertEqual(len(c.photos), 1)
        bare = lambda s: s.replace(" ", "")  # 长的话会折成两行
        self.assertIn(bare(c.photos[0]["quote"][1]), bare(self.words_on(c)))
