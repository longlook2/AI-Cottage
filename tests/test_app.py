"""整个小屋在临时文件夹里开一次：窗口不显示，不读真实记录，不启动模型。"""
import json
import os
import time
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.core import app
from src.ui import dock
from src.core import hearth
from src.ui import pocket
from src.residents import promises
from tests.hut import Room, words
from src.i18n.translations import LANGUAGES

ROOT = Path(app.__file__).resolve().parents[2]


class Source(unittest.TestCase):
    def test_every_file_compiles(self):
        for p in [*(ROOT/"src").rglob("*.py"), *ROOT.glob("*.py"), *ROOT.glob("*.pyw")]:
            with self.subTest(p.name):
                compile(p.read_text(encoding="utf-8-sig"), p.name, "exec")


class Hut(Room):
    def test_compact_screen_layout(self):
        with mock.patch.object(tk.Tk, "winfo_screenwidth", return_value=1024), mock.patch.object(tk.Tk, "winfo_screenheight", return_value=768):
            hut = self.open(mini=True, language="de")
            hut.update()
            self.check_layout(hut, "compact", hut.ui)
            hut.toggle_mini()
            self.assertLessEqual(int(hut.ui["width"]), 1024)
            hut.toggle_mini()
            self.check_layout(hut, "compact again", hut.ui)

    def test_system_motion_preference(self):
        def disable(action, arg, out, flags):
            if action == 0x1042:
                out._obj.value = 0
            return 1
        with mock.patch.object(app.user32, "SystemParametersInfoW", disable):
            self.assertTrue(self.open(mini=True).house.still)

    def test_desk_keepsakes_rest_on_battery(self):
        """四件摆件插电时会动。用电池或关掉系统动画就停在原样。"""
        hut = self.open(mini=False)
        view, start = hut.views[0], 1798300000.0
        def frames():
            seen = set()
            for i in range(32):
                view.draw(start + i / 2)
                seen |= {(w, view.items["keep-" + w][1][2]) for w in hut.house.people}
            return seen
        hut.house.still = hut.house.saving = False
        moving = frames()
        for w in hut.house.people:
            self.assertGreater(sum(who == w for who, _ in moving), 1, w)
        for name in ("saving", "still"):
            hut.house.still = hut.house.saving = False
            setattr(hut.house, name, True)
            self.assertEqual(frames(), {(w, 0) for w in hut.house.people}, name)

    def test_workbench_hover_and_cancel(self):
        from src.art import lens
        hut = self.open(mini=False)
        hut.update()
        h, view = hut.house, hut.views[0]
        h.still = True
        hut.preview.update(gpt=("busy", "run"), claude=("waiting", "ask"))
        hut.direct()
        now = time.time()
        view.draw(now)
        glass = view.lens
        self.assertEqual(lens.target(88, 45), "gpt")
        self.assertIsNone(lens.target(88, 60))
        self.assertIsNone(lens.target(209, 45))
        with mock.patch.object(view.cv, "after", return_value="dwell") as start, \
             mock.patch.object(view.cv, "after_cancel") as cancel:
            glass.move("gpt")
            glass.move("gpt")
            start.assert_called_once_with(500, glass.open)
            self.assertFalse(view.cv.find_withtag("lens"))
            glass.move(None)
            cancel.assert_called_once_with("dwell")
            for who in h.people:
                glass.move(who)
                glass.open()
                left, top, right, bottom = view.cv.bbox("lens")
                self.assertTrue(0 <= left < right <= view.size[0])
                self.assertTrue(0 <= top < bottom <= view.size[1])
                self.assertEqual(glass.key[1], who)
            glass.move("gpt")
            glass.open()
            self.assertEqual(glass.key[2], "run")
            hut.preview["gpt"] = ("busy", "private text")
            hut.direct()
            view.draw(now + 1)
            self.assertEqual(glass.key[2], "active")
            self.assertNotIn("private text", str(glass.key))
            glass.move(None)
            self.assertFalse(view.cv.find_withtag("lens"))
            self.assertIsNone(glass.timer)

    def test_workbench_animation_and_static_frames(self):
        from src.art import lens, art
        from src.residents import house
        for who in art.LOOK:
            for kind in set(house.SCREENS.values()) | set(house.TEAM_SCREENS.values()) | {"done","idle","cat","off"}:
                with self.subTest(who=who, kind=kind):
                    frames = [lens.panel(who, kind, i) for i in (0, 5, 11)]
                    self.assertTrue(all((p.w,p.h) == (112,68) for p in frames))
                    self.assertEqual(len({p.png() for p in frames}) == 1, kind=="off")
        hut = self.open(mini=True)
        hut.update()
        view = hut.views[0]
        self.assertTrue(all(v.lens is None for v in hut.views[1:]))
        view.draw(time.time())
        glass = view.lens
        hut.house.still = hut.house.saving = False
        with mock.patch.object(view.cv, "after", return_value="dwell"), \
             mock.patch.object(view.cv, "after_cancel"):
            glass.move("muse")
            glass.open()
            self.assertTrue(view.cv.find_withtag("lens"))
            glass.move(None)
            glass.reset()
            self.assertIsNone(glass.timer)
            self.assertFalse(view.cv.find_withtag("lens"))

    def test_mixed_scale_cache(self):
        from src.art import art
        from src.residents import house
        hut = self.open(mini=True)
        cache = house.Sheet()
        make = lambda: art.badge("muse", "idle")
        a = cache.picture(("badge", "muse", "idle"), make, 1)
        b = cache.picture(("badge", "muse", "idle"), make, 3)
        self.assertEqual((a.width(), b.width()), (11, 33))
        self.assertEqual(len(cache.drawn), 1)
        self.assertEqual(cache.area, a.area + b.area)
        cache.clear()
        self.assertEqual(cache.area, 0)
        self.assertEqual(cache.bytes, sum(map(len, cache.drawn.values())))

    def test_identity_badges(self):
        from src.art import art
        hut = self.open(mini=False)
        hut.update()
        h = hut.house
        view = hut.views[0]
        now = time.time()
        self.assertEqual(len({art.badge(w, "idle").png() for w in art.LOOK}), 4)
        h.still = True
        for w, m in h.people.items():
            m.state, m.spot, m.path = "busy", "desk", []
            m.x, m.y, m.act = art.LOOK[w]["desk"], 91, "think"
        view.draw(now)
        for w in art.LOOK:
            item = view.items["badge-" + w]
            self.assertEqual(item[4].width(), 11 * view.zoom)
            self.assertGreaterEqual(item[3], 53 * view.zoom)
            self.assertLess(item[2] + item[4].width(), view.items["bubble-" + w][2])
            self.assertGreaterEqual(view.items["bubble-" + w][3], 63 * view.zoom)
        m = h.people["gpt"]
        m.state, m.spot = "waiting", "wait"
        view.draw(now)
        before = view.items["badge-gpt"][2:4]
        m.x += 7
        view.draw(now + 1)
        self.assertEqual(view.items["badge-gpt"][2:4], [before[0]+7*view.zoom, before[1]])
        m.state, m.spot = "offline", "bed"
        view.draw(now + 2)
        self.assertEqual(view.items["badge-gpt"][1], ("badge", "gpt", "sleep"))

    def test_live_monitors(self):
        hut = self.open(mini=False)
        hut.update()
        view = app.View(hut.ui, hut.house, 2, None, hut.font(13))
        hut.preview.update(gpt=("busy", "run"), claude=("busy", "reply"),
                           muse=("waiting", "ask"), gemini=("idle", ""))
        hut.direct()
        view.draw(time.time())
        def kind(who):
            return view.items["screen-" + who][1][1]
        self.assertEqual([kind(w) for w in ("gpt", "claude", "muse")], ["run", "reply", "wait"])
        self.assertFalse(any(k.startswith("work-") for k in view.items))
        hut.preview.update(gpt=("busy", "private text"), claude=("offline", ""))
        hut.direct()
        view.draw(time.time())
        self.assertEqual(kind("gpt"), "active")
        self.assertEqual(kind("claude"), "off")
        self.assertNotIn("private text", words(view.cv))
        hut.data["gpt"]["state"] = "idle"
        with mock.patch.object(hut, "team", SimpleNamespace(actor="gpt", step="draft")):
            hut.direct()
            view.draw(time.time())
            self.assertEqual(kind("gpt"), "reply")
            hut.team.step = "search"
            hut.direct()
            small = app.View(hut.ui, hut.house, 1, None, hut.font(12))
            small.draw(time.time())
            self.assertEqual(small.items["screen-gpt"][1][1], "web")
        hut.preview["gpt"] = ("idle", "")
        hut.direct()
        now = time.time()
        view.draw(now)
        self.assertEqual(kind("gpt"), "done")
        hut.house.still = True
        view.draw(now + 5)
        self.assertEqual(kind("gpt"), "idle")

    def test_monitor_art_and_steps(self):
        from src.art import art
        from src.residents import house
        from src.team import team
        self.assertFalse(set(team.STEPS) - set(house.TEAM_SCREENS))
        self.assertTrue(art.DISPLAYS["claude"] == art.DISPLAYS["gpt"] == art.DISPLAYS["gemini"])
        for who, size in art.DISPLAYS.items():
            for kind in set(house.SCREENS.values()) | {"idle", "active", "done", "cat"}:
                frames = [art.monitor(kind, i, who) for i in range(12)]
                self.assertTrue(all((f.w, f.h) == size for f in frames))
                self.assertGreater(len({bytes(f.buf) for f in frames}), 1)

    def check_window(self, mini, *expected):
        hut = self.open(mini=mini)
        hut.update()  # 和平时读完一轮记录后走同一条路
        hut.draw_banner(time.time())
        text = " ".join(words(hut.root))
        for word in ("Claude", "Codex", *expected):
            self.assertIn(word, text)
        self.assertEqual("伦敦" in text, not mini)  # 小窗不放时间窗景，地方留给小屋
        self.assertEqual([v.follow for v in hut.views], [None, *hearth.NAMES] if mini else [None])
        for v in hut.views:
            v.draw(time.time())

    def test_studio_edits_persist_only_on_save(self):
        from src.life import decor
        hut = self.open(mini=True)
        hut.update()
        hut.open_studio()
        panel = hut.studio
        panel.top.withdraw()
        def slot(i):
            x,y = decor.SLOTS[i]
            return SimpleNamespace(x=panel.left+x*panel.z, y=panel.map_y+(y-7)*panel.z)
        panel.pick('tank')
        panel.press(slot(0))
        panel.release(slot(0))
        self.assertEqual(panel.draft[1], 'tank')
        panel.press(slot(0))
        panel.release(slot(2))
        self.assertEqual(panel.draft[3], 'tank')
        panel.back()
        self.assertEqual(panel.draft[1], 'tank')
        self.assertEqual(hut.house.layout, decor.DEFAULT)
        panel.apply()
        saved = json.loads(Path(self.home,'decor.json').read_text(encoding='utf8'))
        self.assertEqual(tuple(saved), hut.house.layout)
        panel.change(decor.DEFAULT)
        for z in (1,2):
            panel.z=z
            panel.w=720 if z==1 else 900
            panel.h=292+176*z
            panel.cv.configure(width=panel.w,height=panel.h)
            for tab in range(3):
                panel.switch(tab)
                self.check_layout(hut, '生活页'+str(tab),panel.cv)
        panel.close()
        self.assertIsNone(hut.studio)
        self.assertEqual(hut.house.layout[1], 'tank')

    def test_team_window_does_not_start_on_open_and_remembers_handoff(self):
        from src.team import team_bridge
        from src.team import team_ui
        hut = self.open(mini=True)
        hut.update()
        self.assertIsNone(hut.team)
        with mock.patch.object(team_bridge, "inspect") as inspect, mock.patch.object(team_bridge, "send") as send, \
             mock.patch.object(team_ui.messagebox, "askyesno", return_value=False) as confirm:
            hut.open_team()
            d = hut.team
            d.top.withdraw()
            d.editor.insert("1.0", "拟定明天的学习计划")
            d.change(page=2)
            d.change(page=0)
            self.assertIn("学习计划", d.editor.get("1.0", "end"))
            d.start()
            inspect.assert_not_called()
            send.assert_not_called()
            d.close()
            hut.open_team()
            self.assertFalse(d.running)
            hut.zero = False
            inspect.side_effect = lambda vault, roles: ({k: "已登录" for k in roles}, {})
            send.side_effect = ["给两人分工", "先整理课表", "检查遗漏", "计划完成"]
            confirm.return_value = True
            hut.root.update_idletasks()
            callbacks = []
            with mock.patch.object(hut.root, "after", side_effect=lambda delay, fn: callbacks.append(fn)):
                d.start()
                for _ in range(8):
                    if not callbacks:break
                    d.worker.join(1)
                    callbacks.pop(0)()
                    if d.actor:
                        self.assertIn("团队", hut.doing(d.actor))
                        for v in hut.views:v.draw(time.time())
            self.assertFalse(d.running)
            self.assertEqual(send.call_count, 4)
            d.close()
            other = team_ui.Desk(hut)
            self.assertFalse(other.running)
            self.assertEqual(other.ticket.replies["report"], "计划完成")
            self.assertNotIn("计划完成".encode(), other.vault.file("last").read_bytes())
            self.assertFalse(Path(self.home,"error.log").exists())

    def test_reference_desk_is_local_and_resets_on_close(self):
        from src.team import team_bridge
        hut=self.open(mini=True)
        hut.update()
        with mock.patch.object(team_bridge,'send') as send:
            hut.open_team()
            d=hut.team
            d.top.withdraw()
            d.editor.insert('1.0','核对研究')
            d.change(page=3)
            d.fields['keywords'].set('mint')
            d.set_query()
            self.assertIn('关闭文献检索',list(words(d.top)))
            d.change(page=0)
            self.assertEqual(d.editor.get('1.0','end-1c'),'核对研究')
            self.assertIn('最多 3 次请求',' '.join(words(d.top)))
            self.assertIn('四人协作',list(words(d.top)))
            d.change(required=True)
            self.assertIn('最多 4 次请求',' '.join(words(d.top)))
            d.change(page=2)
            self.assertIn('Notion · 仅勾选 Read content',list(words(d.top)))
            d.close()
            self.assertFalse(d.query)
            send.assert_not_called()

    def test_four_member_flow_and_receipt_in_team_window(self):
        from src.team import team_bridge
        from src.team import team_ui
        hut=self.open(mini=True)
        hut.update()
        hut.zero=False
        with mock.patch.object(team_bridge,'inspect',return_value=({k:'已登录' for k in team_bridge.LABEL},{})), \
             mock.patch.object(team_bridge,'send',side_effect=['分工','建议','初稿','回派：简化','改稿','汇报']) as send, \
             mock.patch.object(team_ui.messagebox,'askyesno',return_value=True):
            hut.open_team()
            d=hut.team
            d.top.withdraw()
            self.assertIn('智能省额度',list(words(d.top)))
            self.assertIn('最多 4 次请求',' '.join(words(d.top)))
            d.editor.insert('1.0','窗边薄荷，请回派修改一次')
            d.top.update()
            self.assertIn('最多 5 次请求',' '.join(words(d.top)))
            self.assertIn('强制参与',list(words(d.top)))
            d.change(gemini=True,required=True)
            self.assertIn('最多 6 次请求',' '.join(words(d.top)))
            callbacks=[]
            with mock.patch.object(hut.root,'after',side_effect=lambda ms,fn:callbacks.append(fn)):
                d.start()
                for _ in range(8):
                    if not callbacks:break
                    d.worker.join(1)
                    callbacks.pop(0)()
                    if d.actor:self.assertIn('进行中',' '.join(words(d.top)))
            self.assertEqual(send.call_count,6)
            self.assertIn('修订 · 完成',list(words(d.top)))
            d.show_receipt(0)
            self.assertIn('复制用量',list(words(d.top)))
            d.show_receipt(None)
            d.close()
            self.assertEqual(len(team_ui.Desk(hut).ticket.usage),6)

    def test_small_window_draws(self):
        self.check_window(True, "动态")

    def test_big_window_draws(self):
        self.check_window(False)

    def test_room_is_drawn_as_soon_as_records_are_read(self):
        hut = self.open(mini=True)
        hut.beat_timer = hut.root.after(60000, lambda: None)  # 开窗时还没有数据，下一帧排在几秒后
        with mock.patch.object(hut, "beat") as beat:
            hut.update()
            hut.root.update_idletasks()
            beat.assert_called_once()
            hut.update()  # 之后按原来的节奏走
            hut.root.update_idletasks()
            beat.assert_called_once()

    def test_big_window_keeps_everything_in_reach(self):
        hut = self.open(mini=False)
        hut.update()
        row = [b for b in hut.ui.winfo_children() if isinstance(b, tk.Button) and int(b.place_info()["y"]) == hut.px(24)]
        row.sort(key=lambda b: int(b.place_info()["x"]))
        self.assertEqual([b["text"] for b in row], ["快捷入口", "小屋对话", "码头手账", "团队", "河湾生活", "切换语言", "更多", "小窗"])
        left = int(row[0].place_info()["x"]) - row[0].winfo_reqwidth()
        for i in hut.ui.find_withtag("live"):  # 标题再长也不能伸到按钮下面
            if hut.ui.type(i) == "text" and hut.ui.bbox(i)[1] < hut.px(60):
                self.assertLess(hut.ui.bbox(i)[2], left)
        menu = hut.more_menu()
        def items(m):
            for i in range(m.index("end") + 1):
                if m.type(i) != "separator":
                    yield m.entrycget(i, "label")
                if m.type(i) == "cascade":
                    yield from items(m.nametowidget(m.entrycget(i, "menu")))
        self.assertLess(menu.index("end"), 23)
        names = list(items(menu))
        self.assertIn("安排活动", names)
        self.assertIn("预览", names)
        for name in ("大窗置顶", "提示音", "奇遇图鉴", "来个随机事件", "小屋生活日志", "Claude 和 Codex 碰杯", "跟随实际状态",
                     *(app.LEISURE[a] for a in hut.actions()), *(n + " · 预览" for n in hearth.NAMES.values())):
            self.assertIn(name, names)
        with mock.patch.object(hut, "ring") as ring:
            menu.invoke("提示音")
            ring.assert_called_once()
        menu.invoke("大窗置顶")
        self.assertTrue(hut.settings["top"] and hut.settings["sound"] and hut.root.attributes("-topmost"))
        again = hut.more_menu()  # 再打开时勾着，再点一次就关
        self.assertEqual([v.get() for v in hut.menu_state], [True, True])
        again.invoke("大窗置顶")
        self.assertFalse(hut.settings["top"] or hut.root.attributes("-topmost"))

    def test_room_names_step_aside_when_text_outgrows_the_room(self):
        shown = lambda v: {v.cv.itemcget(i, "text") for i in v.cv.find_withtag("label") if v.cv.type(i) == "text" and v.cv.itemcget(i, "state") != "hidden"}
        hut = self.open(mini=False)

        def room(zoom, scale):
            v = app.View(hut.ui, hut.house, zoom, None, hut.font(13))
            for k in ("study", "studio", "lounge", "office", "annex"):
                v.label(k, k, scale)
            return v
        self.assertEqual(len(shown(room(3, 1))), 5)  # 100% 时和原来一样
        v = room(2, 1.4)  # 1080p 屏幕上 150% 缩放
        self.assertEqual(shown(v), set())
        at = lambda x, y: SimpleNamespace(x=x * v.zoom, y=y * v.zoom)
        for spot, name in ((at(30, 80), {"study"}), (at(200, 60), {"lounge"}), (at(200, 10), set()), (at(340, 60), {"office"}), (None, set())):
            v.name_room(spot)
            self.assertEqual(shown(v), name)

    def test_chat_window_and_every_memory_book_draw(self):
        hut = self.open(mini=True)
        hut.open_chat()
        hut.chat_win.withdraw()
        for who in hearth.NAMES:
            hut.book(who)

    def test_nothing_overlaps_in_the_small_window(self):
        hut = self.open(mini=True)
        hut.update()
        now = time.time()

        def limits(used, five, week, guess):
            return {"at": now, "windows": [dict(span=18000, used=used, reset=five, guess=guess), dict(span=604800, used=used, reset=week, guess=guess)]}

        def check(name):
            hut.facts = hut.wharf_key = None
            hut.show()
            hut.draw_banner(time.time())
            self.check_layout(hut, name, hut.ui)
            self.check_layout(hut, name, hut.canvas)

        check("没有额度")
        for state in ("busy", "idle", "waiting", "offline"):
            for used, five, week, guess in ((0, now + 60, now + 6 * 86400, True), (95, now + 86400, now + 86400, True), (50, None, now - 5, False)):
                for who in hearth.NAMES:
                    hut.data[who]["state"] = hut.house.people[who].state = state
                for who in ("claude", "gpt"):
                    hut.data[who]["limits"] = limits(used, five, week, guess)
                    hut.data[who]["helpers"] = ["甲", "乙"]
                check(f"{state} 用了 {used}")
        hut.zero = True
        check("交接")
        self.assertIn("请暂停并交接", " ".join(words(hut.canvas)))
        hut.zero = False
        hut.tell("他们正在聚会，稍后再碰杯吧")
        check("临时消息")
        self.assertIn("稍后再碰杯", " ".join(words(hut.canvas)))

    def test_small_window_reminds_before_a_promise(self):
        hut = self.open(mini=True)
        hut.update()
        now, names, plans = time.time(), tuple(hearth.NAMES), hut.social.plans
        line = lambda: " ".join(words(hut.canvas))

        def promise(kind, cast, minutes):
            return dict(id=f"{kind}{len(cast)}{minutes}", at=int(now) - 60, kind=kind, cast=list(cast), due=int(now + minutes * 60),
                        ask="", yes="", third="", fourth="", extra="", done=0, cancelled=0)

        for minutes, expected in ((29, "29 分钟后"), (1.5, "2 分钟后"), (.5, "马上开始"), (-5, "等他们有空"), (31, ""), (-31, "")):
            plans.items = [promise("puzzle", names[:2], minutes)]
            self.assertIn(expected, pocket.reminder(hut, now))
            self.assertEqual(bool(expected), bool(pocket.reminder(hut, now)), minutes)
        hut.folded = True  # 悬浮条要多占一行，临近了才提醒
        for minutes, expected in ((29, ""), (10.5, ""), (10, "10 分钟后"), (3, "3 分钟后"), (-5, "等他们有空"), (-31, "")):
            plans.items = [promise("puzzle", names[:2], minutes)]
            text = pocket.reminder(hut, now)
            self.assertIn(expected, text)
            self.assertEqual(bool(expected), bool(text), minutes)
        hut.folded = False
        for kind in promises.VERBS:  # 最长的写法也放得下
            for size in (2, 3, 4):
                for minutes in (29, -5):
                    plans.items = [promise(kind, names[-size:], minutes)]
                    text = pocket.reminder(hut, now)
                    self.assertEqual(hut.fit(text, hut.font(12), hut.px(334)), text)
        plans.items = [promise("movie", names[:2], 20), promise("puzzle", names[:3], 5), promise("game", names, 300)]
        hut.draw_banner(now)
        self.assertIn("一起拼图", line())  # 几件一起时先说最近的
        self.check_layout(hut, "约定提醒", hut.canvas)
        with mock.patch.object(hut, "open_plans") as plan_page:
            hut.wharf_key = None
            hut.draw_banner(now)
            hut.banner_click(SimpleNamespace(x=200, y=10))
            plan_page.assert_called_once()
        plans.items[1]["cancelled"] = plans.items[0]["done"] = int(now)
        hut.draw_banner(now)  # 取消或兑现后马上换回动态
        self.assertNotIn("约定", line())
        plans.items = [promise("puzzle", names[:2], -5)]
        hut.settings["chat_freq"] = "关闭"
        self.assertIn("手动赴约", pocket.reminder(hut, now))
        hut.settings["private"] = True
        self.assertEqual(pocket.reminder(hut, now), "")
        hut.settings["private"] = False
        hut.zero = True
        hut.draw_banner(now)
        self.assertIn("请暂停并交接", line())  # 额度用完更要紧

    def test_small_window_clicks(self):
        hut = self.open(mini=True)
        hut.update()
        at = lambda x, y: pocket.target(hut, SimpleNamespace(x=x * hut.scale, y=y * hut.scale))
        self.assertEqual([at(30, 230), at(300, 280), at(30, 310), at(200, 360), at(300, 360)], ["claude", "gpt", "muse", "journal", "gemini"])
        self.assertIsNone(at(213, 240))
        with mock.patch.object(hut, "open_life") as life, mock.patch.object(hut, "open_chat") as chat:
            hut.wharf_key = None
            hut.draw_banner(time.time())
            hut.banner_click(SimpleNamespace(x=200, y=10))
            life.assert_called_once()
            s, cast = hut.social, ("gpt", "muse", "gemini")
            s.mode = "关闭"
            self.assertEqual(s.begin(hut.house, time.time(), "movie", cast), "")
            hut.sync_chat(time.time(), None)
            self.check_layout(hut, "聚会字幕", hut.canvas)
            hut.banner_click(SimpleNamespace(x=200, y=10))
            m = hut.house.people["gpt"]
            hut.poke(SimpleNamespace(x=m.x * hut.zoom, y=(m.y - 5) * hut.zoom))  # 点小屋里正在聚会的人
            self.assertEqual(chat.call_count, 2)
        for v in hut.views:
            v.draw(time.time())
        hut.house.scene = None

    def test_words_on_the_bar_stay_before_the_next_camera(self):
        hut = self.open(mini=True, pin=False)
        hut.update()
        for code in LANGUAGES:
            hut.settings["language"] = code
            hut.fonts.clear()
            for windows in ([], [dict(name="5 小时", span=18000, used=0, reset=time.time() + 9e3, guess=True), dict(name="每周", span=604800, used=100, reset=time.time() + 2e5)]):
                with self.subTest(code, windows=len(windows)):
                    for k in ("claude", "gpt", "gemini"):
                        hut.data[k]["limits"] = dict(windows=windows if k != "gemini" else windows[:1])
                    hut.ui.delete("live")
                    hut.bar_cards(time.time())
                    ends = [hut.px(x - 2) for x in (121, 235)]
                    for i in hut.ui.find_withtag("live"):
                        if hut.ui.type(i) == "text":
                            x0, _, x1, _ = hut.ui.bbox(i)
                            self.assertFalse([e for e in ends if x0 < e < x1], hut.ui.itemcget(i, "text"))
                            self.assertFalse(hut.ui.itemcget(i, "text").endswith("…"), hut.ui.itemcget(i, "text"))

    def test_details_say_when_there_is_nothing(self):
        hut = self.open()
        hut.update()
        for on, said in ((True, "最近 30 天没有记录"), (False, "用量读取未开启")):
            hut.monitor = on
            hut.table()
            top = next(w for w in hut.root.winfo_children() if isinstance(w, tk.Toplevel))
            top.withdraw()
            self.assertIn(said, " ".join(w.cget("text") for t in top.winfo_children() for w in (t, *t.winfo_children()) if isinstance(w, tk.Label)))
            top.destroy()

    def test_gemini_is_equal_to_claude_and_codex(self):
        """三间书房一样宽，小窗里的卡片和镜头一样大，互不压住。"""
        from src.art import art
        wide = {who: art.ROOMS[art.LOOK[who]["room"]]["w"] for who in art.LOOK}
        self.assertTrue(wide["claude"] == wide["gpt"] == wide["gemini"])
        for sizes in (pocket.CARDS, pocket.CAMERAS):
            self.assertEqual(len({box[2:] for box in sizes.values()}), 1)
        upper = sorted((r["x"], r["x"] + r["w"]) for r in art.ROOMS.values() if not r.get("lower"))
        self.assertTrue(all(a[1] < b[0] for a, b in zip(upper, upper[1:])))
        for who, k in art.LOOK.items():
            r = art.ROOMS[k["room"]]
            self.assertTrue(r["x"] < k["desk"] - 17 and k["desk"] + 17 < r["x"] + r["w"], who)

    def test_antigravity_counts_as_gemini(self):
        """反重力版和桌面版，开着哪个都算在线。切到前台就去工位，两个的状态分开写。"""
        hut = self.open(mini=False)
        hut.update()
        front = [0]

        def pid(_, out):
            out._obj.value = front[0]
        with mock.patch.object(app, "user32", SimpleNamespace(GetForegroundWindow=lambda: 1, GetWindowThreadProcessId=pid)):
            for ids, top, state, apps in (({}, 5, "offline", ["未运行", "未运行"]), ({5: "反重力", 6: "反重力"}, 9, "idle", ["后台运行", "未运行"]),
                                          ({5: "反重力", 7: "桌面版"}, 5, "busy", ["前台使用中", "后台运行"]), ({7: "桌面版"}, 7, "busy", ["未运行", "前台使用中"])):
                hut.records.gemini_pids, front[0] = ids, top
                d = hut.gemini_status()
                self.assertEqual((d["state"], [w for _, w in d["apps"]]), (state, apps))
                self.assertEqual(d["online"], bool(ids))
                hut.data["gemini"] = d
                hut.direct()
                self.assertIn(hut.at_home(), ("在电脑前",) if state == "busy" else ("在休息",) if state == "offline" else ("在休息", *("去" + v for v in app.LEISURE.values()), *("在" + v for v in app.LEISURE.values())))

    def test_bar_opens_and_folds_back(self):
        hut = self.open(mini=True, pin=False)
        hut.update()
        self.assertTrue(hut.folded)
        self.assertEqual([v.follow for v in hut.views], ["claude", "gpt", "muse", "gemini"])
        self.assertTrue(hut.views[0].size == hut.views[1].size == hut.views[3].size)  # Claude、Codex 和 Gemini 一样大
        bar, place = hut.shape(), list(hut.bar_at)
        self.assertLess(bar[0] * bar[1] * 8, hut.px(pocket.WIDTH) * hut.px(pocket.HEIGHT))
        hut.unfold()
        self.assertEqual([v.follow for v in hut.views], [None, *hearth.NAMES])
        with mock.patch.object(hut, "inside", lambda: True):
            hut.look_away()
        self.assertFalse(hut.folded)  # 鼠标还在里面就不收
        with mock.patch.object(hut, "inside", lambda: False):
            hut.settings["pin"] = True
            hut.look_away()
            self.assertFalse(hut.folded)  # 固定了也不收
            hut.settings["pin"] = False
            hut.look_away()
        self.assertTrue(hut.folded)
        self.assertEqual((hut.shape(), hut.bar_at), (bar, place))  # 收回后还在原处
        hut.keep_place()
        self.assertEqual(hut.settings["at_bar"], place)
        hut.toggle_mini()
        self.assertEqual([v.follow for v in hut.views], [None])
        self.assertFalse(hut.root.overrideredirect())
        hut.toggle_mini()
        self.assertTrue(hut.folded and hut.root.overrideredirect())
        frame = hut.root.wm_frame()
        hut.unfold()
        hut.fold()
        self.assertEqual(hut.root.wm_frame(), frame)  # 展开收回时窗口不重建，任务栏图标才不会闪

    def test_bar_fits_and_only_speaks_up_when_it_matters(self):
        hut = self.open(mini=True, pin=False)
        hut.update()
        now = time.time()

        def look():
            hut.facts = hut.wharf_key = None
            hut.show()
            hut.draw_banner(time.time())
            self.check_layout(hut, "悬浮条", hut.ui)
            self.check_layout(hut, "悬浮条提醒", hut.canvas)
            return " ".join(words(hut.ui))

        self.assertIn("暂无额度", look())
        for used, guess in ((0, True), (95, True), (100, False), (100, True)):
            for reset in (now + 60, now + 6 * 86400):
                for who in ("claude", "gpt", "gemini"):
                    hut.data[who]["limits"] = {"at": now, "windows": [dict(span=n, used=used, reset=reset, guess=guess) for n in (18000, 604800)]}
                self.assertIn("起" if used == 100 else f"{100 - used}%", look())
        self.assertFalse(hut.loud)
        quiet = hut.shape()
        hut.settings["fade"] = 70
        hut.fade()
        self.assertAlmostEqual(hut.root.attributes("-alpha"), .7, 1)
        hut.data["claude"]["state"] = "waiting"
        self.assertIn("Claude 在等你", look())
        self.assertTrue(hut.loud)
        self.assertGreater(hut.shape()[1], quiet[1])
        self.assertEqual(hut.root.attributes("-alpha"), 1)  # 有事时完全显示
        hut.data["claude"]["state"] = "idle"
        look()
        self.assertEqual(hut.shape(), quiet)
        s = hut.social
        s.mode = "关闭"
        self.assertEqual(s.begin(hut.house, now, "movie", ("gpt", "muse")), "")
        look()
        self.assertFalse(hut.loud)  # 聚会台词要在菜单里打开才显示
        hut.settings["captions"] = True
        look()
        self.assertTrue(hut.loud)
        hut.house.scene = None

    def test_two_rows_and_the_old_corner(self):
        """两行、四个头像一样大。以前贴着右下角的，换成两行后还贴着那个角。"""
        self.assertEqual({box[2:] for box in dock.CAMERAS.values()}, {(34, 34)})
        self.assertEqual({box[1] for box in dock.CAMERAS.values()}, {5, 47})
        first = self.open(mini=True, pin=False)
        area, px = dock.screen(0, 0)[1], first.px
        old = [px(n) for n in dock.OLD_BAR]
        hut = self.open(mini=True, pin=False, at_bar=[area[2] - old[0], area[3] - old[1]])
        hut.locate()
        self.assertEqual(hut.bar_at, [area[2] - px(dock.WIDTH), area[3] - px(dock.BAR)])
        hut.keep_place()
        hut.save_settings()
        saved = json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8"))
        again = self.open(**saved)
        again.locate()
        self.assertEqual(again.bar_at, hut.bar_at)

    def test_buttons_above_the_small_window(self):
        hut = self.open(mini=True)
        for hut.settings["pin"] in (True, False):
            for hut.over in (None, 0, 1, 2, 3):
                hut.draw_head()
                self.check_layout(hut, "顶栏", hut.topbar)
                text, icons = (hut.topbar.bbox(i) for i in (hut.topbar.find_withtag("all")[0], "icon"))
                self.assertLess(text[2], icons[0])
        for name, _, _ in dock.HEADS:
            self.assertTrue(callable(getattr(hut, name)))

    def test_bar_drag_snaps_and_a_plain_click_opens(self):
        hut = self.open(mini=True, pin=False)
        hut.update()
        cv = SimpleNamespace(bind=lambda name, fn: hands.__setitem__(name, fn))
        hands, clicks = {}, []
        hut.grip(cv, clicks.append)
        at = lambda x, y: SimpleNamespace(x_root=x, y_root=y)
        area = dock.screen(*hut.at)[1]

        def pull(x, y):
            start = list(hut.at)
            hands["<Button-1>"](at(*start))
            hands["<B1-Motion>"](at(x, y))
            hands["<ButtonRelease-1>"](at(x, y))

        pull(hut.at[0] + 1, hut.at[1] + 1)  # 手抖一下还是点击
        self.assertEqual(len(clicks), 1)
        pull(area[0] + 9, area[1] + 9)
        self.assertEqual((len(clicks), hut.bar_at), (1, [area[0], area[1]]))
        hut.unfold()
        self.assertEqual(hut.at, [area[0], area[1]])  # 从左上角展开
        hut.fold()
        w, h = hut.shape()
        pull(area[2] - w - 5, area[3] - h - 5)
        hut.unfold()
        w, h = hut.shape()
        self.assertEqual(hut.at, [area[2] - w, area[3] - h])  # 贴着右下角就往左上展开
        saved = json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["at_bar"], hut.bar_at)

    def test_odd_settings_still_open_and_close(self):
        hut = self.open(mini="x", pin=[], sound={}, top=None, captions=3)
        self.assertEqual([hut.settings[k] for k in ("mini", "pin", "sound", "top", "captions")], [False] * 5)

    def test_bar_gives_way_to_full_screen(self):
        hut = self.open(mini=True, pin=False)
        for full in (True, False):
            hut.looked = 0
            with mock.patch.object(dock, "fullscreen", lambda area: full):
                self.assertEqual(hut.give_way(time.time()), full)
            self.assertEqual(bool(hut.root.attributes("-topmost")), not full)

    def test_nothing_overlaps_in_the_chat_window(self):
        hut = self.open(mini=True)
        s, h, now = hut.social, hut.house, time.time()
        s.mode = "关闭"
        hut.open_chat()
        hut.chat_win.withdraw()
        self.check_layout(hut, "还没有对白")
        everyone = ("claude", "gpt", "muse", "gemini")
        for kind, cast in (("movie", everyone), ("game", everyone[:3]), ("chat", everyone[:2])):
            title, said = promises.activity("movie" if kind == "chat" else kind, cast)
            entry = dict(at=int(now), kind=kind, title=title, cast=list(cast), said=[list(x) for x in said], cut=False, topic="看电影", model="4B")
            s.history.insert(0, entry)
            s.memory.remember(entry)
        for pair in (None, everyone[:1], everyone[:2], everyone[:3], everyone):
            for index in (1, 2, 3):
                hut.chat_pair, hut.chat_idx = pair, index
                hut.draw_chat()
                self.check_layout(hut, f"选了 {pair}，回看 {index}")
        for view in (*hearth.NAMES, "settings", "life", "plans"):
            hut.book(view)
            self.check_layout(hut, view)
        hut.book(None)
        self.assertEqual(s.begin(h, now, "chat", everyone), "")
        h.scene.index = len(h.scene.lines) - 1
        for index in (0, 1):  # 看现场、聚会中翻回看
            hut.chat_idx = index
            hut.draw_chat()
            self.check_layout(hut, f"聚会中 {index}")
        self.assertIn("看现场", " ".join(words(hut.chat_win)))
        h.scene = None

    def test_settings_page_changes_and_saves(self):
        hut = self.open(mini=True)
        hut.open_chat()
        hut.chat_win.withdraw()

        def press(label, nth=0):
            cv = hut.chat_win.winfo_children()[0]
            [b for b in cv.winfo_children() if b["text"] == label][nth].invoke()

        press("聚会设置  ›")
        for label, nth in (("偶尔", 0), ("关", 0), ("1.7B", 0), ("轻量", 0)):
            press(label, nth)
        saved = json.loads(Path(self.home, "settings.json").read_text(encoding="utf-8"))
        self.assertEqual([saved[k] for k in ("chat_freq", "cameos", "local_chat", "background_life")], ["偶尔", False, "1.7B", "轻量"])
        self.assertEqual((hut.social.mode, hut.social.background, hut.book_view), ("1.7B", "轻量", "settings"))

    def test_heading_puts_a_colon_after_the_name(self):
        """外文里「Codex Waiting for you」不成句子，名字后面要有冒号。中日韩照旧空一格。"""
        hut = self.open()
        hut.update()
        for code, want in (("zh", "河湾小屋  /  Codex 在等你回复"), ("en", "AI Cottage  /  Codex: Waiting for you"),
                           ("fr", "AI Cottage  /  Codex\u00a0: Vous attend"), ("ja", "AI Cottage  /  Codex 返信待ち")):
            with self.subTest(code):
                hut.settings["language"] = code
                hut.fonts.clear()
                hut.preview = {"gpt": ("waiting", "ask")}
                hut.ui.delete("live")
                hut.show_full(time.time())
                self.assertIn(want, list(words(hut.root)))

    def test_runs_out_tomorrow_reads_naturally(self):
        now = time.mktime((2026, 11, 17, 12, 0, 0, 0, 0, -1))
        with mock.patch("src.core.app.brief", lambda at, hour=True: "明天"):
            line = app.pace(dict(reset=now + 3 * 86400, used=80, span=7 * 86400), now)
        self.assertEqual(line, "约明天用完")
        hut = self.open()
        hut.settings["language"] = "en"
        self.assertEqual(app.tr(hut, line), "Out ~tmrw")
        with mock.patch("src.core.app.brief", lambda at, hour=True: "11/19"):
            self.assertEqual(app.pace(dict(reset=now + 3 * 86400, used=80, span=7 * 86400), now), "约 11/19 用完")

    def test_quota_line_fits_the_card(self):
        hut, now = self.open(mini=False), time.time()
        room = hut.step - hut.px(14 + 32)
        for span in (18000, 604800):
            for gone in (.12, .5, .9):
                for used in (0, 5, 55, 95, 100):
                    text, urgent = app.quota_line(dict(span=span, used=used, reset=now + span * (1 - gone)), now)
                    self.assertLessEqual(hut.font(12).measure(text), room, text)
                    self.assertEqual(urgent, text.startswith("约"))
        self.assertTrue(app.quota_line(dict(span=604800, used=55, reset=now + 5 * 86400), now)[1])

    def test_a_gathering_is_saved_and_remembered(self):
        hut = self.open(mini=True)
        s, h, now = hut.social, hut.house, time.time()
        s.mode = "关闭"
        self.assertEqual(s.begin(h, now, "chat", ("gpt", "muse", "claude")), "")
        self.assertIsNone(h.scene.job)
        h.scene.index = len(h.scene.lines) - 1
        s.end(h, now + 60, "日常")
        self.assertIsNone(h.scene)
        kept = json.loads(Path(self.home, "social.json").read_text(encoding="utf-8"))
        self.assertEqual((len(kept), len(kept[0]["said"]), kept[0]["cut"]), (1, 6, False))
        for who in ("gpt", "muse", "claude"):
            self.assertIn("我说「", hearth.Memory(self.home).books[who][0]["note"])

    def test_background_follows_the_chosen_model(self):
        hut, jobs = self.open(mini=True), []
        s, h, now = hut.social, hut.house, time.time()

        def job(root, cast, script, mode, background=False):
            jobs.append((mode, background))
            return SimpleNamespace(done=False, started=time.monotonic(), background=background, cancel=lambda: None)

        def begin(at, background=True):
            h.scene = None
            self.assertEqual(s.begin(h, at, "game", ("gpt", "muse"), background=background), "")

        s.mode, s.background = "智能", "节能"
        with mock.patch.object(hearth, "available", lambda root: ["4B", "1.7B"]), mock.patch.object(hearth, "Job", job):
            begin(now)
            begin(now + 60)  # 十分钟内不再启动模型
            self.assertEqual((jobs, h.scene.reason), ([("智能", True)], "后台节能间隔"))
            begin(now + 700)
            s.background = "轻量"
            begin(now + 9000)
            self.assertEqual(jobs, [("智能", True)] * 2)
            begin(now + 9000, background=False)
            self.assertEqual(jobs[-1], ("智能", False))
        h.scene = None

    def test_menu_choices_arrive_late(self):
        """Windows 先收起菜单，过一会儿才送来选了哪项。菜单要是马上销毁，点什么都没反应。"""
        def choose(label):
            """弹出来后选这一项，照 Windows 的样子晚一步才执行。"""
            def popup(menu, x, y, entry=""):
                at = next(i for i in range(menu.index("end") + 1) if menu.type(i) != "separator" and menu.entrycget(i, "label").strip() == label)
                menu.after(30, menu.invoke, at)
            return mock.patch.object(tk.Menu, "tk_popup", popup)

        def settle(hut):
            until = time.time() + .3
            while time.time() < until:
                hut.root.update()
                time.sleep(.01)
        at = SimpleNamespace(x_root=9, y_root=9, x=9, y=9)
        hut = self.open(mini=False, monitor=False)
        hut.update()
        for mini, label, name, show in ((False, "English", "speak", lambda h, e: h.pick_language()),
                                        (False, "小屋生活日志", "open_life", lambda h, e: h.more()),
                                        (False, "奇遇图鉴与频率", "open_album", lambda h, e: h.activity_menu(e, "claude")),
                                        (False, "Claude 和 Codex 碰杯", "pair", lambda h, e: h.play_menu(e, "gpt")),
                                        (True, "打开大窗", "toggle_mini", lambda h, e: h.dock_menu(e))):
            if hut.settings["mini"] != mini:
                hut.toggle_mini()
            with self.subTest(label), choose(label), mock.patch.object(hut, name) as done:
                show(hut, at)
                settle(hut)
                done.assert_called_once()


if __name__ == "__main__":
    unittest.main()
