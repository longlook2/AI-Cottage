"""主人平时在家，只有坐下聊天才留出客厅。"""
from tests.live import Live


class AtHome(Live):
    def test_walk_click_and_leave_chair(self):
        a = self.live(owner_look={"top": "藏青"})
        h, v = a.house, a.views[0]
        g = h.resident
        self.assertIs(h.actor("owner"), g)
        self.assertFalse(h.reserved)
        self.assertIn("owner", v.items)
        self.assertIn("藏青", g.look)
        a.poke(self.fake_event(g.x, g.y - 10, v))
        home = a.nook["resident"]
        home.win.top.withdraw()
        self.check_layout(a, "小屋主人", home.win.cv)
        home.win.close()
        a.poke(self.fake_event(120, 120, v))
        self.until(lambda: not g.path)
        self.assertEqual((g.x, g.y), (120, 120))
        s = a.nook["seat"]
        s.sit()
        self.assertIsNone(h.resident)
        self.assertTrue(h.reserved)
        self.assertEqual(h.owner.x, 120)
        s.leave()
        self.assertIsNone(h.guest)
        self.assertFalse(h.reserved)
        self.assertIsNotNone(h.resident)

    def test_care_on_arrival_and_cancel(self):
        a = self.live("busy", model=False)  # 不让其他人同时去摸猫
        h, home = a.house, a.nook["resident"]
        g = h.resident
        home.act("feed")
        self.assertIn("鱼缸", a.notice)
        home.act("pet")
        self.assertFalse(h.heart)
        home.walk(30, 100)
        self.run_for(12)
        self.assertFalse(h.heart)
        home.act("pet")
        self.until(lambda: h.heart > self.clock)
        self.assertEqual(g.pose(self.clock)[0], "pet")
        h.still = True
        home.act("water")
        self.assertEqual(g.pose(self.clock)[0], "water")
        h.layout = (*h.layout[:3], "tank", *h.layout[4:])
        home.act("feed")
        self.assertEqual(g.pose(self.clock)[0], "feed")
        home.act("watch")
        self.assertEqual(g.room, "deck")
        self.assertFalse(self.jobs)

    def test_response_and_work_priority(self):
        a = self.live()
        h, home = a.house, a.nook["resident"]
        home.act("wave", "gpt")
        self.turn("gpt", "busy")
        self.run_for(2)
        self.assertIsNone(home.request)
        self.assertFalse(h.reserved)
        self.assertFalse(self.jobs)
        home.act("five", "claude")
        self.until(lambda: h.resident.pose(self.clock)[0] == "five", 35)
        self.assertEqual(a.views[0].words[0], "claude")
        self.assertFalse(self.jobs)
        self.assertFalse(h.reserved)

    def test_one_companion_then_group(self):
        a = self.live(model=False)
        s = a.nook["seat"]
        a.nook["resident"].act("solo", "muse")
        s.win.top.withdraw()
        self.run_for(15)
        self.assertEqual(s.around(), ["muse"])
        s.say("大家好")
        self.assertEqual(s.talk["said"][-1][0], "muse")
        s.win.close()
        s.sit()
        self.assertEqual(len(s.around()), 3)
        self.assertFalse(s.mine())
        self.assertFalse(s.quotes(self.clock))
        self.assertFalse(s.remember(self.clock))
        self.assertFalse(s.voice.queue)
        self.assertEqual(self.saved("seat.json")["talks"][-1]["solo"], "muse")

    def test_away_and_manual_mode(self):
        a = self.live(owner_home=False)
        h, home = a.house, a.nook["resident"]
        self.assertIsNone(h.owner)
        home.toggle_home()
        home.toggle_walk()
        home.walk(180, 120)
        self.run_for(85, 4)
        self.assertEqual(h.owner.x, 180)
        self.assertFalse(self.saved("settings.json")["owner_walk"])
        home.toggle_home()
        self.assertIsNone(h.owner)
        self.assertFalse(self.saved("settings.json")["owner_home"])

    def test_free_walk_and_shift_click(self):
        a = self.live(mini=False)
        h, v = a.house, a.views[0]
        g = h.resident
        h.still = False
        a.parked = False
        self.until(lambda: g.path, 45)
        event = self.fake_event(140, 40, v)
        event.state = 1
        a.poke(event)
        self.until(lambda: not g.path)
        self.assertEqual((g.room, g.x, g.y), ("lounge", 140, 80))
        self.assertFalse(h.reserved)
        v.name_spot("owner")
        self.assertTrue(v.cv.find_withtag("spot"))

    def test_games_and_reading(self):
        a = self.live(model=False)
        h, home = a.house, a.nook["resident"]
        for kind in ("coffee", "puzzle"):
            home.act(kind)
            a.nook["seat"].win.top.withdraw()
            self.assertEqual(h.scene.kind, kind)
            self.until(lambda: not h.scene, 200)
            a.nook["seat"].win.close()
        home.act("focus")
        focus = a.nook["focus"]
        focus.win.top.withdraw()
        focus.start(15)
        self.run_for(10)
        self.assertEqual(h.owner.pose(self.clock)[0], "read")
        self.assertFalse(self.jobs)

    def test_layout_and_costumes(self):
        a = self.live()
        home = a.nook["resident"]
        for a.scale in (1, 1.25, 1.5):
            a.fonts = {}
            win = self.sheet(home)
            self.check_layout(a, "主人面板", win.cv)
            win.close()
        g = a.house.owner
        poses = ("stand", "wave", "five", "pet", "water", "feed", "watch", "read")
        shots = {bytes(g.image(p, "left", 1).buf) for p in poses}
        self.assertEqual(len(poses), len(shots))
        home.act("dress")
        seat = a.nook["seat"]
        self.assertTrue(seat.win.closet)
        seat.dress("extra", "帽子")
        seat.win.close()
        self.assertIn("帽子", a.house.resident.look)

    def test_offline_and_quiet(self):
        a = self.live("offline", cameos=False)
        home = a.nook["resident"]
        home.act("solo", "gemini")
        self.assertFalse(a.nook["seat"].seated)
        a.settings["cameos"] = True
        home.act("solo", "gemini")
        s = a.nook["seat"]
        s.win.top.withdraw()
        self.assertEqual(s.around(), ["gemini"])
        s.win.close()
        a.house.quiet = True
        self.assertFalse(home.available("gemini", True))

    def test_wave(self):
        a = self.live()
        home = a.nook["resident"]
        home.act("wave", "muse")
        self.until(lambda: a.house.owner.pose(self.clock)[0] == "wave", 35)
        self.assertEqual(a.views[0].words[0], "muse")
        self.assertFalse(self.jobs)
