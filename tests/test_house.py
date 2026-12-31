"""小人自己的活动：约着喝咖啡不能卡住，卡住时自动聚会和赴约都会停。"""
import unittest

from src.residents.house import House

START = 1798300000.0


class Coffee(unittest.TestCase):
    def house(self):
        h = House()
        h.cue, h.fresh, h.last_round = "day", False, START
        for p in h.people.values():
            p.state = "idle"
        return h

    def run_for(self, h, now, seconds, step):
        """往前走，返回喝咖啡的约定最长拖了几秒、两人有没有坐到一起。"""
        longest = waited = 0
        met, end = False, now + seconds
        while now < end:
            now += step
            h.tick(now, step)
            waited = waited + step if h.coffee_queue else 0
            longest, met = max(longest, waited), met or h.together
        return longest, met

    def test_muse_waits_for_the_desk(self):
        """Codex 正在桌边看日程，Muse 头一件事是写便签，也不能站到他身上。"""
        h = self.house()
        h.invite("plan", "gpt")
        h.people["muse"].state = "offline"
        for n in range(20):
            h.tick(START + n, 1)
        self.assertEqual(h.people["gpt"].routine, "plan")
        h.people["muse"].set("idle", "", START + 20)
        h.people["gpt"].until = START + 999
        for n in range(21, 50):
            h.tick(START + n, 1)
            self.assertNotEqual(h.people["muse"].routine, "memo")

    def test_nobody_takes_the_desk_while_someone_heads_for_the_board(self):
        """刚派人去看便条板的那一刻，别人不能又挑中旁边的日程桌，两人会叠在一起。"""
        h = self.house()
        self.assertTrue(h.available(h.people["gpt"], "plan"))
        h.errand = "gemini"
        self.assertFalse(h.available(h.people["gpt"], "plan"))
        self.assertFalse(h.available(h.people["muse"], "memo"))

    def test_partner_who_just_finished_does_not_block_everyone(self):
        for step in (.25, 1, 4):  # 前台、普通、最小化后的节奏
            for who, other in (("claude", "gpt"), ("gpt", "claude")):
                with self.subTest(step=step, first=who):
                    h = self.house()
                    a, b = h.people[who], h.people[other]
                    a.routine = a.spot = "sip"  # 正好在相约的那一刻喝完
                    a.arrived, a.until = START - 26, START
                    b.routine = b.spot = "pet"
                    b.arrived, b.until = START, START + 60
                    h.last_round = START - 300
                    h.tick(START, step)
                    self.assertIsNotNone(h.coffee_queue)
                    self.assertLess(self.run_for(h, START, 600, step)[0], 120)

    def test_they_still_get_to_drink_together(self):
        for step in (.25, 1, 4):
            with self.subTest(step=step):
                h = self.house()
                self.assertTrue(h.share_coffee(START))
                longest, met = self.run_for(h, START, 240, step)
                self.assertTrue(met)
                self.assertLess(longest, 120)


class Desk(unittest.TestCase):
    def test_muse_does_not_stand_on_whoever_reads_the_schedule(self):
        """Muse 一闲下来先去写便签，有人正站在那儿看日程就先做别的。"""
        h = House(still=True)
        gpt, muse = h.people["gpt"], h.people["muse"]
        gpt.order = "plan"
        gpt.leisure(START, True, h)
        muse.leisure(START + 1, True, h)
        self.assertEqual(gpt.routine, "plan")
        self.assertNotEqual((muse.x, muse.y), (gpt.x, gpt.y))


if __name__ == "__main__":
    unittest.main()
