"""小人动得顺不顺：走路、停步、呼吸眨眼、背景和省电。"""
import colorsys
from pathlib import Path
import unittest
from types import SimpleNamespace
from unittest import mock

from src.life import ambient
from src.art import art
from src.core import hearth
from src.residents import motion
from src.art import owner_art
from src.residents.house import Cat, House, Walker
from tests.live import Live

START = 1798300000.0


def shot(p):
    return bytes(p.buf)


def hue(color):
    return colorsys.rgb_to_hls(*(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)))[0]


class Palette(unittest.TestCase):
    def test_rooms_cards_and_screens_match_the_clothes(self):
        """衣服换了色，房间、床、卡片、对白名字和电脑特写也得跟着换，别认错人。"""
        from src.core import app
        from src.residents import banter
        from src.ui import intro
        from src.art import lens
        from src.ui import pocket
        shirts = {w: hue(k["shirt"]) for w, k in art.LOOK.items()}
        for who, look in art.LOOK.items():
            _, _, carpet, edge = look["walls"]
            places = dict(carpet=carpet, edge=edge, quilt=look["quilt"][0], sheet=look["quilt"][1], graph=app.COLOR[who], card=pocket.ACCENT[who],
                          rim=pocket.EDGE[who], name=banter.COLORS[who], screen=lens.SCENERY[who][1], intro=intro.INKS[who])
            for place, color in places.items():
                near = min(shirts, key=lambda w: abs((hue(color) - shirts[w] + .5) % 1 - .5))
                self.assertEqual(near, who, f"{who} 的 {place} {color}")


class Walking(unittest.TestCase):
    def walk(self, step, room="deck", x=300, y=120):
        w = Walker("deck", 130, 150, 120)
        w.go(room, x, y)
        spots, n = [(w.x, w.y, w.step)], 0
        while w.path and n < 5000:
            w.move(step)
            spots.append((w.x, w.y, w.step))
            n += 1
        self.assertEqual((w.x, w.y), (x, y))
        return spots, n * step

    def test_desk_keepsakes(self):
        # 入座、夜间侧光和截止周便签都不应盖住摆件。
        seen = {}
        for seats, sky, term in (((), "day", ""), (tuple(art.LOOK), "night", "截止周")):
            room = art.paint(set(art.ROOMS), (), seats, sky, term, None)
            for who, look in art.LOOK.items():
                pixels = {}
                art.desk_keepsake(lambda x, y, w, h, c: pixels.update({(x, y): c}), who, look["desk"])
                self.assertTrue(pixels)
                for (x, y), colour in pixels.items():
                    self.assertGreaterEqual(x - look["desk"], 10)
                    self.assertTrue(53 <= y <= 62)
                    at = (y * room.w + x) * 4
                    self.assertEqual(tuple(room.buf[at:at+4]), art.rgba(colour))
                seen[who] = tuple(pixels.values())
        self.assertEqual(len(set(seen.values())), 4)

    def test_keepsakes_move_only_on_the_desk(self):
        """狐狸摇尾巴、机器人眨眼、彩笔晃、土星环转。每一格都留在桌面右侧，不盖住别的东西。"""
        for who, look in art.LOOK.items():
            half = 17 if who == "muse" else 22
            frames = [motion.trinket(who, START + i / 2) for i in range(60)]
            self.assertIn(0, frames)
            self.assertGreater(len(set(frames)), 1)
            looks = {}
            for n in set(frames):
                pixels = {}
                art.desk_keepsake(lambda x, y, w, h, c: pixels.update({(x, y): c}), who, look["desk"], n)
                looks[n] = tuple(sorted(pixels.items()))
                for x, y in pixels:
                    self.assertTrue(10 <= x - look["desk"] < max(half, 19) and 53 <= y <= 61, (who, n, x, y))
            self.assertEqual(len(set(looks.values())), len(looks))
            # 和河水同一拍换格，不额外多画一次。
            for i in range(200):
                now = START + i * .05
                self.assertEqual(motion.trinket(who, now), motion.trinket(who, int(now * 2) / 2))

    def test_moving_keepsakes_match_the_painted_room(self):
        """摆件单独贴上去，开灯关灯、入座夜里都和画在底图里的一模一样。"""
        for lit in (set(art.ROOMS), {"lounge"}):
            for seats, sky, term in (((), "day", ""), (tuple(art.LOOK), "night", "截止周"), ((), "dusk", "开课周")):
                whole = art.paint(lit, (), seats, sky, term, None)
                bare = art.paint(lit, (), seats, sky, term, None, keepsakes=False)
                self.assertNotEqual(shot(whole), shot(bare))
                for who, look in art.LOOK.items():
                    p, left = art.keepsake(who, 0, look["room"] not in lit), art.keepsake_x(who)
                    for y in range(p.h):
                        for x in range(p.w):
                            a, b = (y * p.w + x) * 4, ((y + 53) * bare.w + x + left) * 4
                            if p.buf[a + 3]:
                                bare.buf[b:b + 4] = p.buf[a:a + 4]
                self.assertEqual(shot(whole), shot(bare))

    def test_desk_colours(self):
        def pixel(pic, x, y):
            at = (y * pic.w + x) * 4
            return tuple(pic.buf[at:at+4])

        for sky in ("day", "night"):
            empty, busy = (art.paint(set(art.ROOMS), (), seats, sky, "", None)
                           for seats in ((), tuple(art.LOOK)))
            for who, look in art.LOOK.items():
                with self.subTest(sky=sky, who=who):
                    x = look["desk"]
                    self.assertEqual(pixel(empty, x, 83), art.rgba(look["shirt"]))
                    self.assertEqual(pixel(empty, x, 60), art.rgba(look["shade"]))
                    self.assertEqual(pixel(busy, x, 60), art.rgba(look["light"]))
                    for pose in ("type", "think"):
                        self.assertEqual(pixel(art.person(who, pose), 12, 27), art.rgba(look["shirt"]))

    def test_resident_colours_follow_the_sprite(self):
        # 缩到一倍也得看得出主色，尤其是坐下被椅背挡住、侧身走路的时候。
        colours = {"claude": "#d97757", "gpt": "#10a37f", "muse": "#0866ff", "gemini": "#9981f5"}
        for who, colour in colours.items():
            with self.subTest(who=who):
                for pose, face in (("stand", "down"), ("type", "up"), ("walk", "right"), ("walk", "left")):
                    image = art.person(who, pose, face)
                    self.assertIn(bytes(art.rgba(colour)), shot(image), (who, pose, face))
                self.assertIn(bytes(art.rgba(colour)), shot(art.helper("walk", "down", who=who)))
        for pose in ("stand", "type"):
            image = shot(art.person("gemini", pose))
            for colour in ("#4285f4", "#ea4335", "#fbbc04", "#34a853"):
                self.assertIn(bytes(art.rgba(colour)), image, colour)

    def test_eight_different_steps_from_the_side(self):
        for draw in (lambda f, t: art.person("claude", "walk", f, t), lambda f, t: art.person("muse", "carry", f, t),
                     lambda f, t: owner_art.person(owner_art.look({}), "walk", f, t)):
            right = [shot(draw("right", t)) for t in range(8)]
            self.assertEqual(len(set(right)), 8)
            self.assertEqual(shot(motion.mirror(draw("right", 3))), shot(draw("left", 3)))
        self.assertGreaterEqual(len({shot(art.cat("walk", "left", t)) for t in range(8)}), 7)

    def test_feet_follow_the_distance(self):
        """脚步跟着路程走，快慢都不打滑。"""
        for step in (.04, .07, 1):
            spots, _ = self.walk(step, x=290, y=150)
            for a, b in zip(spots, spots[1:]):
                far = abs(b[0] - a[0]) + abs(b[1] - a[1])
                if b is not spots[-1] and a[1] == b[1]:
                    self.assertAlmostEqual((b[2] - a[2]) * Walker.stride / 8, far, places=5)

    def test_starts_and_stops_gently(self):
        spots, soft = self.walk(.04)
        pace = [abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(spots, spots[1:])]
        self.assertLess(pace[0], max(pace) * .4)
        self.assertLess(pace[-2], max(pace) * .7)
        _, plain = self.walk(.25)
        self.assertLess(soft - plain, 1)  # 只多花不到一秒，不耽误赴约

    def test_corners_are_rounded_and_end_is_exact(self):
        path = motion.soften([(0, 0), (0, 40), (60, 40), (60, 44)])
        self.assertEqual(path[-1], (60, 44))
        self.assertNotIn((0, 40), path)
        self.assertTrue(all(-.01 <= x <= 60.01 and -.01 <= y <= 44.01 for x, y in path))
        self.assertEqual(motion.soften([(0, 0), (0, 10), (0, 20)]), [(0, 10), (0, 20)])


class Alive(unittest.TestCase):
    def test_everyone_breathes_and_blinks_in_their_own_time(self):
        seeds = [w.lane for w in House().people.values()]
        times = [START + i * .05 for i in range(2400)]
        shut = {s: {i for i, t in enumerate(times) if motion.life(t, s, "sit")[1]} for s in seeds}
        for s, hits in shut.items():
            self.assertTrue(20 < len(hits) < 240, (s, len(hits)))
            self.assertEqual({motion.life(t, s, "sit")[0] for t in times}, {0, 1})
        self.assertFalse(set.intersection(*shut.values()))
        self.assertEqual(motion.life(START, 5, "sit"), motion.life(START, 5, "sit"))
        self.assertTrue(all(not motion.life(t, 5, "type", "up")[1] for t in times))

    def test_lands_with_a_small_dip(self):
        self.assertEqual([motion.life(START + d, 5, "sit", landed=START)[3] for d in (0, .2, .5)], [2, 1, 0])
        sit = [shot(art.person("gpt", "sit", life=life)) for life in ((0, 0, 0, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 2))]
        self.assertEqual(len(set(sit)), 5)

    def test_every_pose_draws_every_frame(self):
        for pose in ("wave", "cheer", "stretch", "brew", "water", "feed", "pet", "vinyl", "memo", "book", "talk", "speak", "type", "craft", "pad", "victory", "knock", "watch"):
            for t in range(12):
                p = art.person("claude", pose, "down", t, life=(1, 1, 1, 0))
                self.assertEqual((p.w, p.h), (24, 38))
            self.assertGreater(len({shot(art.person("claude", pose, "down", t)) for t in range(8)}), 1, pose)

    def test_cat_blinks_and_flicks_an_ear(self):
        c = Cat()
        c.awake = START + 1000
        ticks = {c.pose(START + i * .05)[2] for i in range(2000)}
        self.assertTrue({8, 16} <= {t & 24 for t in ticks})
        self.assertEqual(len({shot(art.cat("sit", "left", t)) for t in (0, 8, 16)}), 3)


class Scenery(unittest.TestCase):
    def scene(self, now, sky="day", weather="clear", still=False, term="平时"):
        lit = frozenset({"lounge"})
        return ambient.scenery(now, (lit, frozenset(), frozenset(), sky, term, None), weather, still)

    def test_matches_sky_and_weather(self):
        names = lambda **k: {n for n, *_ in self.scene(START, **k)}
        self.assertTrue({"duck", "cloud0", "river"} <= names())
        self.assertIn("twinkle", names(sky="night"))
        self.assertNotIn("duck", names(sky="night"))
        self.assertIn("fall", names(weather="rain"))
        self.assertIn("bulbs", names(term="假期"))
        self.assertNotIn("cloud0", names(term="假期"))
        for sky in ("day", "dusk", "night"):
            for weather in ("clear", "cloud", "fog", "rain", "storm", "snow", "unknown"):
                for _, _, make, x, y in self.scene(START, sky, weather):
                    p = make()
                    self.assertTrue(0 <= x and x + p.w <= art.W and 0 <= y and y + p.h <= art.H)

    def test_nothing_moves_when_animation_is_off(self):
        a, b = ([(n, k, x, y) for n, k, _, x, y in self.scene(START + d, weather="rain", still=True)] for d in (0, 37.3))
        self.assertEqual(a, b)


class Saving(Live):
    def test_fewer_frames_on_battery(self):
        h = House()
        h.fresh = False
        for p in h.people.values():
            p.state = "idle"
        h.people["gpt"].go("deck", 200, 149)
        self.assertEqual(h.tick(START, .04), 50)
        h.saving = True
        self.assertEqual(h.tick(START, .04), 70)
        for m in (*h.people.values(), h.cat):
            m.path = []
        h.cat.next = START + 999
        for p in h.people.values():
            p.decide = lambda *_: None
        self.assertEqual(h.tick(START, .04), 500)
        h.saving = False
        self.assertEqual(h.tick(START, .04), 160)

    def test_battery_state_is_read_safely(self):
        with mock.patch.object(hearth.ctypes, "windll", SimpleNamespace(kernel32=SimpleNamespace(GetSystemPowerStatus=lambda _: 0)), create=True):
            self.assertFalse(hearth.on_battery())
        with mock.patch.object(hearth.ctypes, "windll", None, create=True):
            self.assertFalse(hearth.on_battery())

    def test_pictures_stay_within_the_budget(self):
        a = self.live()
        v = a.views[0]
        for i in range(12):
            v.image(("back", i), lambda: art.Pixels(art.W, art.H, "#223344"))
        for i in range(600):
            v.image(("dot", i), lambda: art.Pixels(4, 4, "#223344"))
        self.assertLessEqual(sum(p.area for p in a.sheet.values()), max(6, 2.5 * v.zoom ** 2) * art.W * art.H)
        self.assertLessEqual(len(a.sheet), 420)
        self.assertLessEqual(a.sheet.bytes, 1 << 20)
        self.assertEqual(a.sheet.bytes, sum(map(len, a.sheet.drawn.values())))
        self.assertNotIn((v.zoom, ("back", 0)), a.sheet)
        self.assertEqual(a.sheet.area, sum(p.area for p in a.sheet.values()))
        v.image(("dot", 0), mock.Mock(side_effect=AssertionError))  # 大图扔了，原图还在，不用重画

    def test_rare_libraries_wait_until_needed(self):
        """平时用不到的标准库不加载，省内存。"""
        import subprocess, sys
        code = ("import sys,os;sys.path.insert(0,os.getcwd());from src.core import app;"
                "print(*[m for m in ('ssl','_hashlib','inspect','dataclasses','zipfile','subprocess','tempfile','shutil','urllib.request','calendar','zoneinfo','src.core.models','src.ui.onboarding','src.ui.intro','src.team.team_ui') if m in sys.modules])")
        done = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", code], capture_output=True, text=True, timeout=60, cwd=Path(art.__file__).resolve().parents[2])
        self.assertEqual((done.stdout.strip(), done.returncode), ("", 0), done.stderr[-500:])

    def test_still_house_keeps_the_same_picture(self):
        a = self.live()
        a.house.still = True
        for m in (*a.house.people.values(), a.house.cat):
            m.path = []
        v = a.views[0]
        a.house.tick = lambda *_: 1000
        for m in a.house.people.values():
            m.until = self.clock + 999
        v.draw(self.clock)
        before = {n: (i[1], i[2], i[3]) for n, i in v.items.items() if n not in ("cat", "heart")}
        v.draw(self.clock + 1.3)
        self.assertEqual(before, {n: (i[1], i[2], i[3]) for n, i in v.items.items() if n not in ("cat", "heart")})


if __name__ == "__main__":
    unittest.main()
