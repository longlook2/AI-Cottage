"""礼物和猫咪互动只在临时小屋里验收。"""
from tests.live import Live
from src.activities.seat import Seat


class Presents(Live):
    def test_give_on_arrival_and_interrupt(self):
        a = self.live(owner_walk=False)
        h, home = a.house, a.nook["resident"]
        s = a.nook["seat"]
        home.act("gift", "claude")
        self.turn("claude", "busy")
        self.run_for(3)
        self.assertEqual(s.friends.score("claude"), 0)
        home.act("gift", "muse")
        self.until(lambda: not home.request, 40)
        self.assertEqual(s.friends.score("muse"), 2)
        self.assertEqual(h.owner.pose(self.clock)[0], "gift")
        self.assertEqual(a.views[0].words[0], "muse")
        home.act("gift", "muse")
        self.assertIsNone(home.request)
        self.assertEqual(s.friends.score("muse"), 2)
        self.assertFalse(Seat(a).friends.can_give("muse", self.clock))
        self.assertTrue(s.friends.can_give("muse", self.clock + 86400))
        self.assertFalse(self.jobs)

    def test_milestones_and_restore(self):
        a = self.live()
        home, s = a.nook["resident"], a.nook["seat"]
        f = s.friends
        for level in (3, 15, 40):
            f.rows["gpt"]["score"] = level - 1
            self.assertFalse(home.collect("gpt", level))
            f.rows["gpt"]["score"] = level
            self.assertTrue(home.collect("gpt", level))
            self.assertEqual(f.display, ("gpt", level))
            self.assertFalse(home.collect("muse", level))
            self.assertEqual(Seat(a).friends.display, ("gpt", level))
        self.assertEqual(Seat(a).friends.rows["gpt"]["opened"], [3, 15, 40])
        self.assertEqual(f.pending(), 0)
        self.assertEqual(Seat(a).friends.toy, "gpt")
        self.assertFalse(self.jobs)

    def test_cat_trust_and_follow(self):
        a = self.live("busy", owner_walk=False)
        h, home, s = a.house, a.nook["resident"], a.nook["seat"]
        home.follow()
        self.assertFalse(home.follow_until)
        for k, points in (("wand", 1), ("wand", 1), ("pet", 2), ("treat", 3)):
            home.act(k)
            self.until(lambda: not home.request, 40)
            self.assertEqual(s.kitty.score, points)
            self.assertEqual(h.owner.pose(self.clock)[0], k)
        self.assertEqual(Seat(a).kitty.score, 3)
        home.act("treat")
        self.assertIsNone(home.request)
        home.follow()
        home.walk(277, 146)
        self.until(lambda: h.cat.room == "deck" and not h.cat.path and not h.owner.path, 45)
        self.assertLessEqual(abs(h.owner.x - h.cat.x), 22)
        self.assertGreater(home.follow_until, self.clock)
        self.run_for(65)
        self.assertFalse(home.follow_until)
        self.assertFalse(self.jobs)

    def test_cat_yields_and_cancelled_actions_do_not_score(self):
        a = self.live("busy")
        h, home, s = a.house, a.nook["resident"], a.nook["seat"]
        home.act("treat")
        home.walk(45, 103)
        self.run_for(12)
        self.assertEqual(s.kitty.score, 0)
        s.kitty.row['score'] = 3
        home.follow()
        self.run_for(1)
        a.nook["focus"].start(15)
        self.run_for(1)
        self.assertEqual(home.follow_until, 0)
        home.act("wand")
        self.assertIsNone(home.request)
        self.assertEqual(s.kitty.score, 3)

    def test_selected_toy_reaches_the_canvas_then_disappears(self):
        from unittest.mock import patch
        from src.art import gift_art
        a = self.live("busy")
        home, s, h = a.nook["resident"], a.nook["seat"], a.house
        h.still = True
        s.friends.rows["gemini"]["score"] = 15
        home.collect("gemini", 15)
        self.assertEqual(Seat(a).friends.toy, "gemini")
        with patch.object(gift_art, "toy", wraps=gift_art.toy) as draw:
            home.act("wand")
            self.run_for(1)
            self.assertIn("cat-toy", a.views[0].items)
            draw.assert_called_with("gemini")
        self.run_for(6)
        self.assertNotIn("cat-toy", a.views[0].items)

    def test_old_scores_and_malformed_rewards(self):
        a = self.live()
        self.keep("seat.json", {"v": 1, "desk": "窗边看书", "friends": {
            "gemini": {"score": 15}, "claude": {"score": 3, "opened": [3, 3, 15, 40]}},
            "display": ["claude", 40], "toy": "claude", "kitty": {"done": None, "score": "坏"}})
        s = Seat(a)
        self.assertEqual(s.desk, "窗边看书")
        self.assertEqual(s.friends.score("gemini"), 15)
        self.assertEqual(s.friends.pending(), 2)
        self.assertIsNone(s.friends.display)
        self.assertIsNone(s.friends.toy)
        self.assertEqual(s.kitty.score, 0)

    def test_full_score_and_london_day(self):
        from datetime import datetime, timezone
        from src.residents.owner_friends import Friends, Kitty
        f, cat = Friends({"gpt": {"score": 100}}), Kitty({})
        before = datetime(2026, 7, 2, 22, 59, tzinfo=timezone.utc).timestamp()
        self.assertTrue(f.add("gpt", "gift", before))
        self.assertEqual(f.score("gpt"), 100)
        self.assertTrue(cat.add("treat", before))
        for offset, ready in ((0, False), (-90000, False), (61, True)):
            self.assertEqual(f.can_give("gpt", before + offset), ready)
            self.assertEqual(cat.can_treat(before + offset), ready)

    def test_follow_yields_to_other_cat_routes(self):
        a = self.live("busy")
        h, home, s = a.house, a.nook["resident"], a.nook["seat"]
        s.kitty.row["score"] = 3
        home.follow()
        self.run_for(1)
        h.cat.go("lounge", 213, 112)
        new_path = h.cat.path
        home.tick(self.clock)
        self.assertFalse(home.follow_until)
        self.assertIs(h.cat.path, new_path)
        self.assertEqual(h.cat.path[-1], (213, 112))

    def test_layout_and_display(self):
        a = self.live()
        home, seat = a.nook["resident"], a.nook["seat"]
        for scale in (1, 1.25, 1.5):
            a.scale, a.fonts = scale, {}
            win = self.sheet(home)
            for tab in ("home", "cat", "gifts", "friends", "room"):
                win.page(tab)
                self.check_layout(a, tab, win.cv)
            for w in a.house.people:
                seat.friends.rows[w]["score"] = 40
                win.page("gifts")
                win.pick(w)
                for n in (3, 15, 40):
                    home.collect(w, n)
                    self.check_layout(a, "回礼", win.cv)
                    win.page("room")
                    win.page("gifts")
            win.page("cat")
            self.check_layout(a, "猫玩具", win.cv)
            win.close()
