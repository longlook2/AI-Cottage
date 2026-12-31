"""日常动作和伙伴邀请只在临时小屋、假时钟下测试。"""
from unittest.mock import patch

from src.activities.seat import Seat
from tests.live import Live


class OwnerLife(Live):
    def test_finish_save_and_cancel(self):
        a = self.live()
        home = a.nook["resident"]
        win = self.sheet(home)
        win.page("room")
        win.fields["memo"].insert(0, "看一页书")
        for kind in ("eat", "bath", "sleep"):
            win.daily(kind)
            self.assertEqual(home.day.action, kind)
            self.assertFalse(a.house.owner)
            self.assertFalse(a.house.reserved)
            self.until(lambda: not home.day.action, 90)
            self.assertTrue(Seat(a).daily[kind])
            self.assertEqual(win.value("memo"), "看一页书")
        last = Seat(a).daily.copy()
        win.daily("sleep")
        self.run_for(2)
        win.close()
        self.assertFalse(home.day.action)
        self.assertIsNotNone(a.house.owner)
        self.assertEqual(Seat(a).daily, last)
        self.assertEqual(Seat(a).desk, "看一页书")
        self.assertFalse(self.jobs)

    def test_focus_interrupt_and_limit(self):
        a = self.live()
        home = a.nook["resident"]
        win = self.sheet(home)
        win.page("room")
        win.daily("bath")
        a.nook["focus"].start(15)
        self.run_for(2)
        self.assertFalse(home.day.action)
        win.daily("eat")
        self.assertFalse(home.day.action)
        self.assertFalse(a.nook["seat"].daily)
        win.close()

    def test_pages(self):
        a = self.live()
        home = a.nook["resident"]
        for a.scale in (1, 1.25, 1.5):
            a.fonts = {}
            win = self.sheet(home)
            for name in ("home", "invites", "room"):
                win.page(name)
                self.check_layout(a, name, win.cv)
            for k in ("eat", "sleep", "bath"):
                win.daily(k)
                self.check_layout(a, k, win.cv)
                win.sit("desk")
            win.close()


class Invitations(Live):
    def setup_invites(self, sky="night"):
        self.keep("guide.json", {"opened": True})
        a = self.live(owner_walk=False, owner_visits=False, chat_freq="日常")
        self.homepart = a.nook["resident"]
        self.day = self.homepart.day
        self.day.next_offer = self.clock
        self.sky = a.house.sky = sky
        a.wx.sky = lambda now: self.sky
        return a

    def test_stars_only_after_dark(self):
        a = self.setup_invites("day")
        for w in a.house.people:
            self.turn(w, "idle" if w == "gemini" else "busy")
        for light in ("day", "dusk"):
            self.sky = a.house.sky = light
            self.day.next_offer = self.clock
            self.day.tick(self.clock)
            self.assertIsNone(self.day.offer)
        self.sky = a.house.sky = "night"
        self.day.next_offer = self.clock
        self.until(lambda: self.day.offer, 80)
        self.assertEqual(self.day.offer, "gemini")

    def test_does_not_take_over_the_banner(self):
        a = self.setup_invites()
        a.nook_seen = ("早报", "", None, "今天的消息", False)
        self.day.tick(self.clock)
        self.assertIsNone(self.day.offer)
        self.assertFalse(a.nook["seat"].invited)

    def test_wait_for_choice_expire_and_disable(self):
        a = self.setup_invites()
        self.until(lambda: self.day.offer, 40)
        self.assertFalse(self.homepart.win)
        self.assertFalse(a.house.outing)
        self.assertFalse(a.house.reserved)
        self.assertFalse(self.jobs)
        self.assertIn("邀请", self.homepart.news(self.clock)[3])
        self.homepart.news(self.clock)[2]()
        win = self.homepart.win
        win.top.withdraw()
        self.assertEqual(win.tab, "invites")
        self.day.decline()
        self.assertIsNone(self.day.offer)
        self.assertFalse(a.house.outing)
        self.assertFalse(self.jobs)
        self.assertGreater(self.day.next_offer, self.clock + 600)
        self.day.toggle()
        self.assertFalse(self.saved("settings.json")["owner_invites"])
        self.day.next_offer = self.clock
        self.run_for(10)
        self.assertFalse(self.day.offer)

    def test_each_partner_joins_and_finishes(self):
        a = self.setup_invites()
        h = a.house
        for i, who in enumerate(("claude", "gpt", "muse", "gemini")):
            self.clock += 1900
            for w in h.people:
                self.turn(w, "idle" if w == who else "busy")
            self.day.next_offer = self.clock
            self.until(lambda: self.day.offer, 80)
            self.assertEqual(self.day.offer, who)
            self.assertTrue(self.day.accept())
            self.assertEqual(h.outing[0], who)
            self.until(lambda: self.day.joined, 40)
            self.assertEqual(h.people[who].held, h.outing[1])
            self.assertFalse(h.owner.path)
            self.until(lambda: not h.outing, 40)
            self.assertEqual(a.nook["seat"].friends.score(who), 2)
            self.run_for(2)
            self.assertFalse(h.people[who].held)
        self.assertFalse(self.jobs)

    def test_busy_and_due_plans_take_priority(self):
        a = self.setup_invites()
        h = a.house
        with patch.object(a.social.plans, "waiting", return_value=[{"due": self.clock+45}]):
            self.day.tick(self.clock)
            self.assertFalse(self.day.offer)
        self.until(lambda: self.day.offer, 70)
        who = self.day.offer
        self.turn(who, "busy")
        self.assertFalse(self.day.accept())
        self.assertFalse(h.outing)
        self.assertFalse(self.day.offer)
        self.clock += 1900
        self.until(lambda: self.day.offer, 70)
        who = self.day.offer
        self.assertTrue(self.day.accept())
        self.turn(who, "waiting")
        self.run_for(2)
        self.assertFalse(h.outing)
        self.assertFalse(h.people[who].held)
        self.assertEqual(a.nook["seat"].friends.score(who), 0)

    def test_privacy_and_room(self):
        a = self.setup_invites()
        a.settings["private"] = True
        self.run_for(4)
        self.assertFalse(self.day.offer)
        a.settings["private"] = False
        self.day.next_offer = self.clock
        win = self.sheet(self.homepart)
        win.page("room")
        self.run_for(4)
        self.assertFalse(self.day.offer)
        win.close()
        self.day.next_offer = self.clock
        self.until(lambda: self.day.offer, 45)
        self.clock += 125
        self.assertFalse(self.day.accept())
        self.assertFalse(a.house.outing)
        self.assertFalse(self.jobs)
