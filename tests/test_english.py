"""英文界面里不该漏出中文。主人自己写的内容除外。"""
import json
import os
import time
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

from src.ui import dock
from src.life import living
from src.ui import pocket
from src.usage import records
from src.team import team
from src.team import team_check
from src.team import team_ui
from src.activities import theatre
from src.i18n import translations
from src.residents.house import LEISURE
from src.residents.promises import VERBS, label
from src.residents.social import Scene
from tests.hut import Room, words
from src.i18n.translations import CJK, english, tr

NOW = time.time()


def windows(used, five=3600, week=86400, guess=False):
    return {"at": NOW, "windows": [dict(span=n, used=used, reset=NOW + left, guess=guess) for n, left in ((18000, five), (604800, week))]}


class English(Room):
    def clean(self, where, *roots, skip=()):
        """窗口里剩下的中文。skip 是模型写的中文这类本来就保留的。"""
        for root in roots:
            left = sorted({s for s in words(root) if CJK.search(s) and not any(x in s for x in skip)})
            self.assertFalse(left, where)

    def agenda(self):
        day = lambda n, h: (datetime.now() + timedelta(days=n)).strftime(f"%Y-%m-%dT{h:02}:00:00")
        rows = [dict(kind="课程", title="Astronomy", start=day(1, 10), end=day(1, 11)), dict(kind="截止", title="Report", start=day(9, 17)),
                dict(kind="学习", title="Moon phases"), dict(kind="日程", title="Trip", start=day(-1, 9), end=day(3, 9))]
        Path(self.home, "agenda.json").write_text(json.dumps(dict(updated=day(0, 1), coverage=day(9, 1)[:10], items=rows)), encoding="utf-8")

    def cottage(self, **settings):
        hut = self.open(language="en", **settings)
        hut.data = hut.records.view()
        hut.data["gemini"], hut.data["muse"] = hut.gemini_status(), hut.muse.sample((), NOW)
        return hut

    def paint(self, hut):
        hut.facts = hut.wharf_key = None
        hut.show()
        hut.draw_banner(time.time())

    def test_dashboard_in_every_state(self):
        self.agenda()
        for mini in (False, True):
            hut = self.cottage(mini=mini, tab="today")
            for state, doing in (("busy", ("run", "运行命令")), ("busy", ("help", "协调帮手")), ("waiting", ("ask", "等你确认")), ("idle", ("think", "思考")), ("offline", ("think", "思考"))):
                for who in ("claude", "gpt"):
                    d = hut.data[who]
                    d.update(state=state, doing=doing, since=NOW - 7500, helpers=[1, 2], limits=windows(55, guess=who == "claude"))
                    d["sessions"] = [dict(name="demo", state="idle" if state == "offline" else state, doing=doing, since=NOW - 90000, helpers=[1])]
                    hut.house.people[who].set(state, doing[0], NOW)
                for connection in ("已连接", "已断开", "未登录", "连接未知"):
                    hut.data["muse"].update(connection=connection, state=state, doing=("tool", "正在处理"), available=True, at=NOW - 86400, recent="任务完成")
                    self.paint(hut)
                    self.clean(f"{state} {connection} mini={mini}", hut.ui, hut.canvas)
            for one in (windows(100), windows(95, 9000, 500000), windows(5, -60, -60), windows(1, 17900, 604000), None):
                for who in ("claude", "gpt"):
                    hut.data[who]["limits"] = one
                self.paint(hut)
                self.clean(f"limits {one} mini={mini}", hut.ui, hut.canvas)
            hut.data["gpt"].update(popup=True, state="waiting", doing=("ask", "等你确认"))
            self.paint(hut)
            self.clean("popup", hut.ui, hut.canvas)
            hut.data["gpt"].update(popup=False, review="active", state="busy", doing=("think", "自动审核"))
            self.paint(hut)
            self.clean("review", hut.ui, hut.canvas)
            if mini:
                hut.fold()
                self.paint(hut)
                self.clean("bar", hut.root)
            else:
                for tab in ("today", "month", "list"):
                    hut.settings["tab"] = tab
                    self.paint(hut)
                    self.clean(tab, hut.root)

    def test_weather_banner_and_planner(self):
        self.agenda()
        hut = self.cottage(mini=False)
        hut.settings["weather"] = True
        t = NOW
        for code in (0, 1, 2, 3, 45, 71, 95, 51, 80, 61, 44):
            hut.wx.sample = dict(at=t, rise=t - 9000, down=t + 9000, temp=10.6, wind=19, code=code)
            self.paint(hut)
            self.clean(f"weather {code}", hut.canvas)
        play = theatre.PLAYS["mars"].name
        for news in (("剧场", f"今晚第 1 集 · 《{play}》"), ("剧场", f"今晚重温第 6 集 · 《{play}》"), ("周报", "Muse 写好了上周的小屋周报"), ("导览", "小屋里能玩什么，点这里看看"),
                     ("备份", "今天的存档没备份成功，点开看原因"), ("抽问", "有 3 张卡今天该复习了"), ("陪读", "Maths · 还剩 5 分钟"), ("便条", "Claude 留了张便条"), ("拼图", "一幅拼图拼完了，点开看看")):
            hut.nook_seen = (news[0], "#ffffff", print, news[1], False)
            self.paint(hut)
            self.clean(news[1], hut.canvas)
        hut.nook_seen = None
        hut.agenda.check_at, hut.agenda.minute = 0, None
        hut.open_journal()
        for section in ("学习任务", "课程日程", "待核对"):
            for private in (False, True):
                hut.section, hut.settings["private"], hut.journal_key = section, private, None
                hut.draw_journal(NOW)
                self.clean(section, hut.journal)
        hut.settings["weather"], hut.journal_key = False, None
        hut.draw_journal(NOW)
        self.clean("no weather", hut.journal)
        hut.journal.destroy()

    def test_team_window(self):
        hut = self.cottage(mini=False)
        hut.data["gpt"]["limits"] = windows(40)
        hut.open_team()
        desk = hut.team
        self.addCleanup(lambda: desk.top and desk.close())
        for page in (0, 1, 2, 3):
            desk.change(page=page)
            self.clean(f"page {page}", desk.top)
        desk.page = 0
        for kind in ("", "debate", "quiz"):
            desk.switch(kind)
            for gemini, required in ((False, False), (True, False), (True, True)):
                for query in ("", "moon") if not kind else ("",):
                    for text in ("Write a 300-word report", "x" * 401):
                        desk.editor = None
                        desk.draft = text
                        desk.change(gemini=gemini, required=required, query=query, page=0)
                        self.clean(f"{kind} {gemini} {required} {query}", desk.top)
        for t in (team.Ticket("Check the plan"), team.Ticket("Tea or coffee", return_ok=False, kind="debate", gemini=True, required=True), team.Ticket("Quiz", "claude", return_ok=False, kind="quiz", sources={"claude": "text"})):
            desk.ticket, desk.page, desk.message = t, 1, ""
            for step in t.route():
                desk.running, desk.step = True, step
                desk.message = "正在等待 " + team_ui.LABEL[t.who(step)] + " · " + team.STEPS[step] + "，可随时停止。"
                desk.draw()
                self.clean(f"{t.kind} {step}", desk.top, skip=("【",))
                for title, view in ((desk.badge, hut),):
                    self.assertIsNone(CJK.search(tr(view, title)), title)
            desk.running, desk.step = False, None

    def test_confirmation_names_services_calls_and_costs(self):
        """花钱和发送资料的确认框，英文版要说得和中文版一样全。"""
        hut = self.cottage(mini=False)
        hut.data["gpt"]["limits"] = {"windows": [dict(span=18000, used=100, reset=NOW + 900)]}
        hut.open_team()
        desk = hut.team
        self.addCleanup(lambda: desk.top and desk.close())
        with mock.patch.object(team_ui.messagebox, "askyesno", side_effect=[True, False]) as ask, mock.patch.object(desk, "background") as run:
            desk.ask(team.Ticket("Write a 300-word report", "claude", True, sources={"claude": "moon"}, names=["notes.pdf"], speech="en"))
        run.assert_not_called()
        for call in ask.call_args_list:
            self.assertIsNone(CJK.search("".join(call.args)), call.args)
        body = ask.call_args_list[0].args[1]
        for part in ("Claude × ", "Codex × ", "Muse × ", "requests at most", "300 words", "may charge separately", "1 source", "this task only"):
            self.assertIn(part, body)
        self.assertIn("paid credits", ask.call_args_list[1].args[1])
        self.clean("declined", desk.top)

    def test_chat_window_and_menus(self):
        hut = self.cottage(mini=False)
        hut.open_chat()
        for view in (None, "plans", "settings", "life", "claude", "gpt", "muse", "gemini"):
            for freq in ("日常", "关闭"):
                hut.settings["chat_freq"] = freq
                hut.book(view)
                self.clean(str(view), hut.chat_win)
        hut.chat_win.destroy()
        menu = hut.more_menu()
        self.addCleanup(menu.destroy)

        def labels(m):
            for i in range(m.index("end") + 1):
                if m.type(i) not in ("separator", "tearoff"):
                    yield m.entrycget(i, "label")
                if m.type(i) == "cascade":
                    yield from labels(m.nametowidget(m.entrycget(i, "menu")))
        self.assertEqual([s for s in labels(menu) if CJK.search(s) and "Language" not in s], [])

    def test_activities_and_labels(self):
        todo = [a + b for a in ("在", "去") for b in LEISURE.values()] + ["在" + s for s in VERBS.values()] + ["正在" + s for s in records.DOING.values() if not s.startswith("等")]
        todo += [label(k, range(n)) for k in VERBS for n in (2, 3, 4)] + ["正在" + s for s in team.STEPS.values()] + list(team.KINDS.values()) + list(team_ui.HINTS.values())
        todo += [p.name for p in theatre.PLAYS.values()] + [h[1] for h in dock.HEADS]
        for s in todo:
            self.assertIsNone(CJK.search(english(s)), s)

    def test_meetups_on_cards_and_banner(self):
        """聚会走到哪一步，横幅旁白和客串卡片都要有英文。对白和片子字幕在 test_story 里查。"""
        steps = [s for route in living.ROUTES.values() for s in route[2]]
        said = [f"Claude · {s}…" for s in steps] + [s + "。" for s in steps]
        said += ["离线客串 · " + s for s in (*steps, *VERBS.values(), *LEISURE.values(), "串门", "聊天", "招待客人", "等Claude", "等Codex")] + ["在等Muse"]
        for s in said:
            self.assertIsNone(CJK.search(english(s)), english(s))
        blank = dict(job=None, stage=3, intent="", phase="walk", plan=None, show=None, age=0)
        for kind in ("visit", "chat", "game", "photo", "movie"):
            for more in ({}, {"phase": "enter"}, {"plan": {"id": "x"}}, {"job": mock.Mock(note=""), "age": 2}, {"job": mock.Mock(note="显卡正忙"), "age": 2},
                         *({"show": mock.Mock(title=f"《{p.name}》第 3 集", replay=r)} for p in theatre.PLAYS.values() for r in (False, True))):
                scene = Scene.__new__(Scene)
                scene.__dict__.update(blank, kind=kind, cast=["claude", "gpt"], **more)
                self.assertIsNone(CJK.search(english(scene.caption)), english(scene.caption))
        self.assertIsNone(CJK.search(english("慢归慢，好歹飞起来了。")))

    def test_own_words_and_chinese_mode_stay(self):
        for s in ("明天要交论文", "复习量子力学笔记", "论文 v2 最终版"):
            self.assertEqual(english(s), s)
        hut = self.open(language="zh", mini=False)
        self.assertEqual(tr(hut, "在休息"), "在休息")
