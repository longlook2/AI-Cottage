"""主人房间、书桌与来访。只用临时小屋和模拟回复。"""
from tests.live import Live


class MyRoom(Live):
    def test_my_desk_is_separate_from_chat(self):
        a = self.live()
        h, home, seat = a.house, a.nook["resident"], a.nook["seat"]
        win = self.sheet(home)
        win.page("room")
        self.assertIsNone(h.owner)
        self.assertFalse(h.reserved)
        self.run_for(4)
        self.assertNotIn("owner", a.views[0].items)
        win.fields["memo"].insert(0, "明天读第二章")
        win.lamp()
        self.assertEqual(win.value("memo"), "明天读第二章")
        win.close()
        self.assertIsNotNone(h.owner)
        self.assertEqual(self.saved("seat.json")["desk"], "明天读第二章")
        self.assertFalse(seat.talks)
        self.assertFalse(seat.quotes(self.clock))
        self.assertFalse(self.jobs)
        win = self.sheet(home)
        win.page("room")
        self.assertEqual(win.value("memo"), "明天读第二章")
        seat.sit()
        self.assertTrue(h.guest)
        self.assertEqual(win.tab, "home")
        win.close()

    def test_all_pages(self):
        a = self.live(mini=False)
        for a.scale in (1, 1.25, 1.5):
            a.fonts = {}
            win = self.sheet(a.nook["resident"])
            for tab in ("home", "room", "friends"):
                win.page(tab)
                self.check_layout(a, tab, win.cv)
            win.close()

    def test_greeting_counts_on_arrival_once_per_day(self):
        a = self.live()
        home = a.nook["resident"]
        f = a.nook["seat"].friends
        home.act("wave", "claude")
        home.walk(235, 120)
        self.assertEqual(f.score("claude"), 0)
        for kind, total in (("wave", 1), ("five", 3), ("five", 3)):
            home.act(kind, "claude")
            self.until(lambda: not home.request, 40)
            self.assertEqual(f.score("claude"), total)
        self.assertEqual(f.score("gpt"), 0)
        self.assertTrue(f.add("claude", "wave", self.clock + 86400))
        self.assertEqual(f.score("claude"), 4)

    def test_chat_and_game_only_on_completion(self):
        a = self.live(model=False)
        s, home = a.nook["seat"], a.nook["resident"]
        home.act("solo", "muse")
        s.win.top.withdraw()
        self.run_for(14)
        self.assertEqual(s.friends.score("muse"), 0)
        s.say("你好呀")
        self.assertEqual(s.friends.score("muse"), 3)
        s.win.close()
        home.act("coffee")
        s.win.top.withdraw()
        group = set(a.house.scene.cast)
        self.until(lambda: not a.house.scene, 180)
        for w in a.house.people:
            self.assertEqual(s.friends.score(w), 2 * (w in group) + 3 * (w == "muse"))
        from src.activities.seat import Seat
        restored = Seat(a)
        self.assertEqual(restored.friends.score("muse"), s.friends.score("muse"))
        self.assertTrue(restored.talks)

    def test_visit_can_be_interrupted_without_blocking_work(self):
        a = self.live(owner_walk=False)
        h, home = a.house, a.nook["resident"]
        s = a.nook["seat"]
        s.friends.add("gpt", "chat", self.clock)
        home.next_visit = self.clock
        self.until(lambda: h.visit_owner, 60)
        self.assertFalse(h.reserved)
        self.turn("gpt", "busy")
        self.run_for(2)
        self.assertIsNone(h.visit_owner)
        self.assertFalse(h.people["gpt"].held)
        self.assertFalse(self.jobs)

    def test_visit_once_then_quiet(self):
        a = self.live(owner_walk=False)
        h, home = a.house, a.nook["resident"]
        s = a.nook["seat"]
        s.friends.add("claude", "chat", self.clock)
        home.next_visit = self.clock
        self.until(lambda: a.views[0].words and a.views[0].words[0] == "claude", 90)
        self.assertEqual(s.friends.score("claude"), 3)
        self.assertFalse(self.jobs)
        self.run_for(12)
        self.assertIsNone(h.visit_owner)
        self.assertFalse(h.people["claude"].held)
        self.assertGreater(home.next_visit, self.clock + 600)
        home.toggle_visits()
        self.assertFalse(self.saved("settings.json")["owner_visits"])
        home.next_visit = self.clock
        self.run_for(10)
        self.assertFalse(h.visit_owner)

    def test_missing_and_bad_fields_and_daily_limit(self):
        from src.residents.owner_friends import Friends
        from datetime import datetime, timezone
        f = Friends({"gpt": {"score": [], "last": "x", "day": None, "done": 4},
                     "muse": {"score": 99}, "gemini": None})
        self.assertEqual(f.score("gpt"), 0)
        before = datetime(2026, 7, 2, 22, 59, tzinfo=timezone.utc).timestamp()
        self.assertTrue(f.add("gpt", "chat", before))
        self.assertFalse(f.add("gpt", "chat", before + 20))
        self.assertTrue(f.add("gpt", "chat", before + 60))
        self.assertFalse(f.add("gpt", "chat", before))
        self.assertEqual(f.score("gpt"), 6)
        f.add("muse", "chat", before)
        self.assertEqual(f.score("muse"), 100)

    def test_saving_failure_keeps_desk_and_can_retry(self):
        from unittest.mock import patch
        a = self.live()
        home, s = a.nook["resident"], a.nook["seat"]
        win = self.sheet(home)
        win.page("room")
        win.fields["memo"].insert(0, "桌上草稿")
        with patch("src.residents.reply.save_json", side_effect=OSError):
            win.close()
            self.assertTrue(win.alive())
            a.close()
            win.top.withdraw()
            self.assertTrue(win.alive())
            s.sit()
            self.run_for(2)
            self.assertEqual(win.tab, "home")
            self.assertTrue(s.store.failed)
        self.run_for(32)
        s.leave()
        win.page("room")
        self.assertEqual(win.value("memo"), "桌上草稿")
        self.assertEqual(self.saved("seat.json")["desk"], "桌上草稿")
        win.close()

    def test_no_surprises_in_room_or_when_occupied(self):
        a = self.live(owner_walk=False)
        h, home = a.house, a.nook["resident"]
        a.nook["seat"].friends.add("muse", "chat", self.clock)
        home.next_visit = self.clock
        win = self.sheet(home)
        win.page("room")
        self.run_for(5)
        self.assertIsNone(h.visit_owner)
        win.close()
        for attr, value in (("quiet", True), ("cue", "class"), ("errand", "claude")):
            old = getattr(h, attr)
            setattr(h, attr, value)
            home.next_visit = self.clock
            self.run_for(3)
            self.assertIsNone(h.visit_owner)
            setattr(h, attr, old)
        a.settings["private"] = True
        self.run_for(5)
        self.assertIsNone(h.visit_owner)

    def test_cut_or_unattended_games_do_not_count(self):
        a = self.live(model=False)
        seat = a.nook["seat"]
        seat.play("coffee")
        self.until(lambda: a.house.scene.index >= 0, 70)
        a.end_chat()
        seat.play("puzzle")
        seat.leave()
        self.until(lambda: not a.house.scene, 200)
        self.assertFalse(any(seat.friends.score(w) for w in a.house.people))
