"""随学期变化：开课周、截止周、假期、平时。只用固定的日子，不看今天几号。"""
import json
from datetime import timedelta
from pathlib import Path
from unittest import mock

from src.art import art
from src.life import days
from tests.hut import words
from tests.live import START, Live
from src.ui.wharf import london, moment

DAY = 86400


def item(kind, at, hours=1):
    return dict(kind=kind, title=kind, at=moment(at), until=moment(at) + hours * 3600, timed=len(at) > 10)


UPDATED = moment("2026-12-25T20:34")
COVERAGE = moment("2027-06-13")
LESSONS = [item("课程", f"2027-01-{d}T10:00") for d in (11, 13, 18, 20, 25, 27)] + [item("课程", f"2027-02-{d:02d}T10:00") for d in (1, 8, 15, 22)]
ITEMS = [*LESSONS, item("截止", "2027-01-17T23:59", 0), item("截止", "2027-02-19T17:00", 0)]


class Term(Live):
    def at(self, clock, items=ITEMS, updated=UPDATED, coverage=COVERAGE, starts=()):
        return days.term(moment(clock), items, updated, coverage, starts)

    def test_every_phase(self):
        for clock, want in (("2026-12-27T12:00", "假期"), ("2027-01-05T12:00", "平时"), ("2027-01-10T23:59", "截止周"), ("2027-01-11", "开课周"), ("2027-01-17T23:58", "开课周"),
                            ("2027-01-18T09:00", "平时"), ("2027-02-12T16:59", "平时"), ("2027-02-12T17:00", "截止周"), ("2027-02-19T17:00", "截止周"), ("2027-02-19T17:01", "平时"),
                            ("2027-02-23T12:00", "假期"), ("2027-06-06T01:00", "平时")):
            self.assertEqual(self.at(clock), want, clock)

    def test_which_comes_first(self):
        self.assertEqual(self.at("2027-01-12", [*LESSONS, item("截止", "2027-01-13", 24)]), "开课周")
        self.assertEqual(self.at("2026-12-28", [*LESSONS, item("截止", "2026-12-30")]), "截止周")
        self.assertEqual(self.at("2026-12-28", [*LESSONS, dict(kind="截止", title="没日期", at=None, until=None, timed=False)]), "假期")

    def test_never_guesses_without_data(self):
        self.assertEqual(self.at("2026-12-28", [], None, None), "平时")
        self.assertEqual(self.at("2026-12-28", coverage=None), "平时")
        self.assertEqual(self.at("2026-12-28", [item("截止", "2027-03-01")]), "平时")  # 一节课都没有，说不上放假

    def test_break_inside_term_and_clock_change(self):
        spring = [item("课程", "2027-03-15T10:00"), item("课程", "2027-04-26T10:00")]
        self.assertEqual(self.at("2027-03-28T12:00", spring, moment("2027-03-10")), "假期")
        self.assertEqual(self.at("2027-04-25T23:59", spring, moment("2027-03-10")), "平时")
        self.assertEqual(self.at("2027-04-26T00:00", spring, moment("2027-03-10")), "开课周")
        self.assertEqual(self.at("2027-05-02T23:59", spring, moment("2027-03-10")), "开课周")

    def season(self, clock, items, updated):
        return days.Season(self.home).phase(moment(clock), items, moment(updated), COVERAGE)

    def test_still_knows_after_the_schedule_is_refreshed(self):
        later = [r for r in ITEMS if r["at"] > moment("2027-01-12T12:00")]
        self.assertEqual(self.at("2027-01-12T13:00", later, moment("2027-01-12T12:00")), "截止周")  # 只看新日程就认不出
        self.season("2027-01-10T12:00", ITEMS, "2026-12-25")
        for clock in ("2027-01-12T13:00", "2027-01-16T13:00"):
            self.assertEqual(self.season(clock, later, "2027-01-12T12:00"), "开课周")
        self.assertEqual(self.season("2027-01-18T13:00", later, "2027-01-12T12:00"), "平时")

    def test_a_moved_first_day_is_forgotten(self):
        self.season("2027-01-05T12:00", ITEMS, "2026-12-25")
        moved = [r for r in LESSONS if r["at"] > moment("2027-01-17")]
        self.assertEqual(self.season("2027-01-06T12:00", moved, "2027-01-06"), "假期")
        self.assertEqual(self.season("2027-01-12T12:00", moved, "2027-01-06"), "平时")
        self.assertEqual(self.season("2027-01-19T12:00", moved, "2027-01-06"), "开课周")

    def test_months_away_is_not_a_break(self):
        self.season("2027-01-27T12:00", ITEMS, "2026-12-25")
        fresh = [item("课程", "2027-03-03T10:00"), item("课程", "2027-03-08T10:00")]
        for clock in ("2027-03-01T12:00", "2027-03-01T13:00", "2027-03-03T12:00"):
            self.assertEqual(self.season(clock, fresh, "2027-03-01"), "平时")

    def test_midterm_refresh_is_not_a_new_term(self):
        self.season("2027-01-10T12:00", ITEMS, "2026-12-25")
        self.season("2027-01-27T12:00", ITEMS, "2026-12-25")
        self.assertEqual(self.season("2027-02-01T12:00", [r for r in LESSONS if r["at"] > moment("2027-01-28")], "2027-01-28"), "平时")

    def test_broken_or_unwritable_file(self):
        for bad in ("{", "[]", '{"starts": 3, "last": "x", "checked": true}', '{"starts": [1, null, "2027-99-01"]}'):
            Path(self.home, "term.json").write_text(bad, encoding="utf-8")
            self.assertEqual(self.season("2027-01-12T12:00", ITEMS, "2026-12-25"), "开课周")
        Path(self.home, "term.json").unlink()
        with mock.patch("src.life.days.save_json", side_effect=OSError):
            self.assertEqual(self.season("2027-01-12T12:00", ITEMS, "2026-12-25"), "开课周")

    def test_room_looks_different_and_keeps_festive_things(self):
        lit = frozenset(("study", "studio", "lounge", "office", "annex"))
        looks = {(t, f): art.paint(lit, frozenset(), frozenset(), "day", t, f).png() for t in days.PHASES for f in (None, "xmas", "cny")}
        self.assertEqual(len(set(looks.values())), 12)


class InTheHut(Live):
    def agenda(self, at):
        row = lambda kind, t: dict(kind=kind, title="数据课" if kind == "课程" else "报告", start=t)
        self.keep("agenda.json", dict(updated="2026-12-25T20:34:00+00:00", coverage="2027-06-13", items=[row(k, t) for k, t in at]))

    def test_house_and_banner_follow(self):
        today = london(START)
        on = lambda n: (today + timedelta(n)).strftime("%Y-%m-%dT10:00:00")
        hut = self.live(mini=False)
        for rows, want in (([("课程", on(20))], "假期"), ([("课程", on(20)), ("截止", on(3))], "截止周"), ([("课程", on(1)), ("课程", on(20))], "平时")):
            self.agenda(rows)
            hut.agenda.check_at = 0
            hut.context(self.clock)
            hut.draw_banner(self.clock)
            self.assertEqual(hut.house.term, want)
            self.assertEqual((len(hut.house.backdrop(self.clock)), hut.house.backdrop(self.clock)[4]), (6, want))
            text = next(s for s in words(hut.root) if "LONDON" in s)
            self.assertEqual(want in text, want != "平时")

    def test_holiday_goes_to_the_terrace_and_deadlines_slow_parties(self):
        hut = self.live()
        social = hut.social
        waits = {}
        for t in ("平时", "截止周"):
            hut.house.term, social.delay = t, 100
            social.last = self.clock - 5
            social.tick(hut.house, self.clock, False, "日常", False, background=True)
            waits[t] = 100 - social.delay
        self.assertAlmostEqual(waits["截止周"], waits["平时"] * .6, 3)
        hut.house.cue, went = "day", {}
        who = hut.house.people["gpt"]
        for t in ("平时", "假期"):
            hut.house.term, who.turn, spots = t, 0, []
            for i in range(40):
                who.routine, who.path, who.cheer = "", [], 0
                who.leisure(self.clock + i * 200, True, hut.house)
                spots.append(who.spot)
            went[t] = sum(s in ("watch", "stretch") for s in spots)
        self.assertGreater(went["假期"], went["平时"])
