"""小屋导览：清单从各部件现取，点得开，没看过的记得住，横幅不抢要紧的话。"""
from src.art import art
from src.ui import guide
from src.ui import guide_ui
from src.core import nook
from tests.live import Live


class Extra(nook.Part):
    """以后新添的东西，导览里没写它是干什么的。"""

    def __init__(self, app, key, spots=()):
        super().__init__(app)
        self.key, self.label, self.spots, self.asked = key, "新东西" + key, spots, []

    def open(self, spot=""):
        self.asked.append(spot)


class Map(Live):
    def part(self, **k):
        self.live(**k)
        return self.hut.nook["guide"]

    def add(self, *parts):
        hut = self.hut
        hut.nook.update({p.key: p for p in parts})
        hut.house.spots = tuple(s for p in hut.nook.values() for s in p.spots)

    def test_size_matches_the_room(self):
        self.assertEqual(guide.ROOM, (art.W, art.H))

    def test_everything_clickable_is_listed_once(self):
        g = self.part()
        self.assertEqual(next(iter(self.hut.nook)), "guide")
        rows = g.things()
        self.assertEqual({r[0] for r in rows if r[4]}, {s[0] for s in self.hut.house.spots})
        self.assertEqual({r[1].key for r in rows}, set(self.hut.nook) - {"guide"})
        self.assertEqual([bool(r[4]) for r in rows], sorted((bool(r[4]) for r in rows), reverse=True))  # 没位置的排最后
        self.assertTrue(all(r[3] for r in rows))

    def test_new_part_shows_up_by_itself(self):
        g = self.part()
        win = self.sheet(g)
        self.add(Extra(self.hut, "lamp", (("lamp", 60, 140, 10, 10, "台灯"),)), Extra(self.hut, "diary"))
        self.run_for(1)
        self.assertIn("台灯", self.words_on(g))
        self.assertIn("新东西diary", self.words_on(g))
        self.check_layout(self.hut, "多了两样", win.cv)

    def test_dots_do_not_cover_each_other(self):
        g = self.part()
        boxes = [r[4] for r in g.things() if r[4]]
        many = [(x, y, 8, 8) for x in range(0, 420, 40) for y in (2, 80, 165)]
        for boxes in (boxes, many):
            at = guide.dots(boxes)
            for n, (a, b) in enumerate(at):
                self.assertTrue(guide.DOT <= a <= art.W - guide.DOT and guide.DOT <= b <= art.H - guide.DOT)
                self.assertTrue(all((a - u) ** 2 + (b - v) ** 2 >= (2 * guide.DOT) ** 2 for u, v in at[:n]))

    def test_layout(self):
        g = self.part()
        hut = self.hut
        for more in ((), [Extra(hut, f"x{i}", ((f"x{i}", 20 + 40 * i, 140, 9, 9, f"第 {i} 样新添的东西名字很长"),)) for i in range(9)]):
            self.add(*more)
            for hut.scale in (1, 1.25, 1.5):
                hut.fonts = {}
                win = self.sheet(g)
                self.assertLessEqual(win.H, 640)
                for page in range(2 if more else 1):
                    win.turn(page)
                    self.assertEqual(win.page, page)
                    self.check_layout(hut, f"导览 {hut.scale} {page}", win.cv)
                win.close()

    def test_row_and_dot_light_up_together_and_open(self):
        g = self.part()
        hut, win = self.hut, self.sheet(g)
        names = [r[0] for r in g.things()]
        i, opened = names.index("mint"), []
        hut.nook["crafts"].open = opened.append
        fill = lambda tag: win.cv.itemcget(f"{tag}{i}", "fill")
        rest = fill("back"), fill("ring")
        win.point(i)
        self.assertEqual((fill("back"), fill("ring")), (guide_ui.LIT, guide_ui.GOLD))
        win.light(None)
        self.assertEqual((fill("back"), fill("ring")), rest)
        for tag in (f"row{i}", f"dot{i}"):  # 两边都绑了同样的反应
            for ev in ("<Enter>", "<Leave>", "<Button-1>"):
                self.assertTrue(win.cv.tag_bind(tag, ev), (tag, ev))
        win.go(i)
        self.assertEqual(opened, ["mint"])
        self.assertEqual(set(self.saved("guide.json")["seen"]), {"mint"})

    def test_mark_goes_away_after_opening_any_way(self):
        g = self.part()
        hut, win = self.hut, self.sheet(g)
        self.assertEqual(self.words_on(g).count(" 没看过"), len(g.things()))
        hut.nook_open(hut.nook["keep"])       # 菜单
        hut.nook_open(hut.nook["crafts"], "photos")  # 房间
        hut.nook["notes"].open()               # 横幅
        for k in ("keep", "crafts", "notes"):
            hut.nook[k].win.top.withdraw()
        self.run_for(1)
        self.assertEqual(g.seen, {"keep", "photos", "notes"})
        self.assertEqual(self.words_on(g).count(" 没看过"), len(g.things()) - 3)
        self.assertEqual(guide.Guide(hut).seen, g.seen)  # 重开还记得

    def test_keyboard(self):
        g = self.part()
        win, opened = self.sheet(g), []
        self.hut.nook_open = lambda part, spot="": opened.append((part.key, spot))
        win.move(1), win.move(1), win.move(guide_ui.SIDE), win.move(-1)
        self.assertEqual(win.on, guide_ui.SIDE)
        win.go(win.on)
        self.assertEqual(opened, [(g.things()[win.on][1].key, g.things()[win.on][0])])

    def test_bad_file(self):
        self.live()
        for bad in ("坏的", [], {"seen": 3, "days": [1], "opened": "是"}):
            self.keep("guide.json", bad)
            g = guide.Guide(self.hut)
            self.assertEqual((g.opened, g.seen, g.days), (False, set(), []))


class Banner(Live):
    SAY = "小屋里能玩什么"

    def part(self, **k):
        self.live(**k)
        return self.hut.nook["guide"]

    def on(self):
        seen = self.hut.nook_seen
        return bool(seen and self.SAY in seen[3])

    def test_three_days_ten_minutes_each(self):
        self.part()
        for day in range(5):
            self.assertEqual(self.on(), day < 3, day)
            self.run_for(560, 4)
            self.assertEqual(self.on(), day < 3, day)
            self.run_for(60, 4)
            self.assertFalse(self.on())
            self.clock += 86400
            self.run_for(1)

    def test_opening_ends_it_for_good(self):
        g = self.part()
        self.assertTrue(self.on())
        self.hut.nook_seen[2]()
        g.win.top.withdraw()
        self.clock += 86400
        self.run_for(1)
        self.assertFalse(self.on())
        self.assertFalse(guide.Guide(self.hut).news(self.clock))

    def test_gives_way(self):
        g = self.part()
        hut = self.hut
        self.assertTrue(self.on())
        for cue in ("soon", "class"):
            hut.house.cue = cue
            self.run_for(1)
            self.assertFalse(self.on())
        hut.house.cue = "day"
        hut.nook["focus"].start(25, "看书", self.clock)
        self.run_for(1)
        self.assertFalse(self.on())
        hut.nook["focus"].now = None
        self.turn("claude", "waiting")
        self.run_for(1)
        self.assertFalse(self.on())
        self.turn("claude", "idle")
        hut.nook["notes"].flash = "claude", "Claude 回了便条", "", self.clock + 20
        self.run_for(1)
        self.assertIn("回了便条", hut.nook_seen[3])  # 别的部件有话，让它先说
        self.run_for(25)
        self.assertTrue(self.on())

    def test_folded_bar_does_not_use_up_a_day(self):
        g = self.part(pin=False)
        self.run_for(700, 4)
        self.assertEqual((self.on(), g.days), (False, []))
        self.hut.folded = False
        self.run_for(1)
        self.assertTrue(self.on())

    def test_folding_early_keeps_the_rest_for_later(self):
        """展开看一眼就收起来，隔了很久再展开，那句话还在。"""
        self.part(pin=False)
        self.hut.folded = False
        self.run_for(5)
        self.assertTrue(self.on())
        self.hut.folded = True
        self.run_for(1200, 4)
        self.assertFalse(self.on())
        self.hut.folded = False
        self.run_for(2)
        self.assertTrue(self.on())
        self.run_for(620, 4)
        self.assertFalse(self.on())

    def test_clock_put_back(self):
        self.part()
        self.clock -= 7200
        self.run_for(700, 4)
        self.assertFalse(self.on())
