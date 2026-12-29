"""小人动得顺不顺：走路、停步、呼吸眨眼、背景和省电。"""
import unittest
from types import SimpleNamespace
from unittest import mock

import ambient
import art
import hearth
import motion
import owner_art
from house import Cat, House, Walker
from tests.live import Live

START = 1798300000.0


def shot(p):
    return bytes(p.buf)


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
        code = ("import sys,os;sys.path.insert(0,os.getcwd());import app;"
                "print(*[m for m in ('ssl','_hashlib','inspect','dataclasses','zipfile','subprocess','tempfile','shutil','urllib.request','calendar','zoneinfo','models','onboarding','intro','team_ui') if m in sys.modules])")
        done = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", "-c", code], capture_output=True, text=True, timeout=60, cwd=art.__file__.rpartition("art.py")[0])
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
