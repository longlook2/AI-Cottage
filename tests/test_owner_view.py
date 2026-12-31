"""头一次用新东西的主人会碰到的事：粘贴太长、隐藏标题、窗口叠在一起、小窗里点不准。"""
import re
import time
import tkinter as tk
import tkinter.font as tkfont
from types import SimpleNamespace
from unittest import mock

from src.ui import nook_ui
from tests.hut import Room, words
from tests.test_nook import Fake

TITLE = "DEMO9999 秘密课程的期末报告"


class Long(nook_ui.Sheet):
    title, H = "试一试", 300

    def paint(self):
        self.text(17, 60, self.message)
        self.entry("say", 17, 100, 300, limit=8)


class Typing(Room):
    def setUp(self):
        super().setUp()
        self.hut = self.open(mini=True)
        self.part = Fake(self.hut)
        self.win = self.part.show(lambda: Long(self.part))
        self.box = self.win.fields["say"]

    def test_long_paste_is_cut_and_says_so(self):
        self.box.insert(0, "你好")
        self.box.insert(1, "一二三四五六七八九")
        self.hut.root.update()
        self.assertEqual(self.box.get(), "你一二三四五六好")
        self.assertIn("最多 8 个字，后面的没放进去。", words(self.win.top))
        self.box.insert("end", "再")  # 满了，一个字也不再收
        self.hut.root.update()
        self.assertEqual(self.box.get(), "你一二三四五六好")
        self.box.delete(0, 3)
        self.hut.root.update()
        self.assertEqual(self.win.message, "")
        self.win.close()

    def test_paste_over_a_selection_and_keep_other_messages(self):
        self.box.insert(0, "旧的话")
        self.box.select_range(0, "end")
        self.box.delete("sel.first", "sel.last")  # 粘贴就是这两步，不去动主人真正的剪贴板
        self.box.insert("insert", "新的一句话长得放不下")
        self.hut.root.update()
        self.assertEqual(self.box.get(), "新的一句话长得放")
        self.win.say("先写点什么。")
        self.box.delete(0, "end")
        self.hut.root.update()
        self.assertEqual(self.win.message, "先写点什么。")
        self.win.close()


class Keys(Room):
    def test_tab_shows_where_you_are_and_enter_presses(self):
        hut = self.open(mini=True)
        part = hut.nook["notes"]
        part.open()
        w = part.win
        for word in ("Muse", "大家"):  # 没选中的和选中的按钮
            b = next(b for b in w.pool[:w.used] if b["text"] == word)
            self.assertGreaterEqual(int(str(b["highlightthickness"])), 1)
            self.assertNotEqual(str(b["highlightcolor"]), str(b["bg"]))
            self.assertEqual(str(b["highlightbackground"]), str(b["bg"]))  # 没走到这儿时看不出边
        b = next(b for b in w.pool[:w.used] if b["text"] == "Muse")
        self.assertTrue(b.bind("<Return>"))
        w.close()


class Photos(Room):
    def test_the_quote_under_a_photo_is_never_cut(self):
        hut = self.open(mini=True)
        part, said = hut.nook["crafts"], "学公园里的雕像，都站着不动别笑。"
        base = dict(cast=["claude", "gpt", "muse", "gemini"], title="学雕像", sky="day", weather="clear")
        part.photos = [dict(base, id=str(i), at=int(time.time()) - 60 * i, quote=["gemini", s]) for i, s in enumerate((said, "看镜头。"))]
        part.open()
        part.win.turn("photos")
        self.assertIn("Gemini：" + said, "".join(words(part.win.top)))
        self.assertIn("Gemini：看镜头。", list(words(part.win.top)))
        self.check_layout(hut, "相册", part.win.cv)
        part.win.close()


class Hidden(Room):
    def test_reading_window_hides_schedule_titles(self):
        hut = self.open(mini=True, private=False)
        part, now = hut.nook["focus"], time.time()
        hut.agenda.items = [dict(title=TITLE, kind="任务", at=now + 3600, until=now + 7200, timed=True)]
        shown = lambda: "".join(words(part.win.top))
        with mock.patch.object(type(part), "subjects", lambda s: [TITLE]):
            part.open()
            part.win.choose(subject=TITLE)
            self.assertIn("DEMO9999", shown())
            hut.settings["private"] = True
            hut.open_journal()
            hut.journal_key = None
            hut.draw_journal(now)
            next(b for b in hut.journal.winfo_children()[0].winfo_children() if b["text"] == "显示标题").invoke()
            self.assertIn("DEMO9999", shown())
            next(b for b in hut.journal.winfo_children()[0].winfo_children() if b["text"] == "隐藏标题").invoke()
            self.assertNotIn("DEMO9999", shown())  # 开着的窗口也马上藏起来
            self.check_layout(hut, "隐藏标题", part.win.cv)
            part.start(25, TITLE)
            self.assertNotIn("DEMO9999", shown())
            self.assertIn("25:00", shown())
        part.stop()
        part.win.close()
        hut.journal.destroy()

    def test_bubble_in_the_room_goes_away_too(self):
        """小人刚把日程念出来，主人就点了「隐藏标题」。"""
        hut, now = self.open(mini=True, private=False), time.time()
        view = hut.views[0]
        view.say("claude", "下一项  " + TITLE, now + 6)
        hut.open_journal()
        next(b for b in hut.journal.winfo_children()[0].winfo_children() if b["text"] == "隐藏标题").invoke()
        self.assertIsNone(view.words)
        self.assertFalse(view.cv.find_withtag("say"))
        hut.journal.destroy()


class Fits(Room):
    def test_one_line_summary_of_an_order_is_not_cut(self):
        from src.team import team
        hut = self.open(mini=True)
        hut.open_team()
        d = hut.team
        t = d.ticket = team.Ticket("写一篇读书报告", lead="claude", gemini=True, required=True, saver=True)
        t.replies = {k: "好" for k in t.route()}
        row = dict(status="完成", model="Ember", at=time.time(), limit=2048, elapsed_ms=900, input=1, output=1, read=0, write=None)
        t.usage = [dict(row, step="plan", who="muse", cost=1580000, hold=None), dict(row, step="report", who="muse", cost=None, hold=120000)]
        d.change(page=1)
        line = next(w for w in d.body.winfo_children() if isinstance(w, tk.Label) and "费用没算准" in w["text"])
        self.assertLessEqual(tkfont.Font(font=line["font"]).measure(line["text"]), d.px(453))
        d.close()


class Windows(Room):
    def pile(self, hut):
        tops = []
        for part in hut.nook.values():
            part.open()
            tops.append(part.win.top)
        hut.open_chat()
        hut.root.update_idletasks()
        seen = []
        for t in (*tops, hut.chat_win):
            w, h, x, y = map(int, re.fullmatch(r"(\d+)x(\d+)\+(-?\d+)\+(-?\d+)", t.geometry()).groups())
            self.assertTrue(x >= 0 and y >= 0 and x + w <= t.winfo_screenwidth() and y + h <= t.winfo_screenheight(), t.title())
            if len(seen) < 4:  # 一次开四个，每个的标题栏都还看得到
                for u, v, uw in seen:
                    self.assertTrue(y >= v + 30 or y + h < v or max(x - u, u + uw - x - w) >= 90, (t.title(), x, y, seen))
            self.assertNotIn((x, y), [s[:2] for s in seen])
            seen.append((x, y, w))

    def test_new_windows_leave_the_others_in_sight(self):
        self.pile(self.open(mini=True))

    def test_new_windows_leave_the_others_in_sight_beside_the_big_one(self):
        self.pile(self.open(mini=False))

    def test_small_window_things_are_easy_to_hit(self):
        hut = self.open(mini=True)
        view = hut.views[0]
        self.assertEqual(view.zoom, 1)
        for p in (*hut.house.people.values(), hut.house.cat):
            p.x, p.y = 60, 170
        hit = lambda x, y: view.hit(SimpleNamespace(x=x, y=y))
        for name, x, y, w, h, _ in hut.house.spots:
            for dx, dy in ((-2, h // 2), (w + 2, h // 2), (w // 2, -2 if y > 2 else 0), (w // 2, h + 2)):
                self.assertEqual(hit(x + dx, y + dy), name, (name, dx, dy))
        self.assertEqual(hit(140, 40), "brew")
        self.assertEqual(hit(212, 45), "sofa")
        self.assertEqual(hit(180, 14), "watch")


class Sayings(Room):
    def test_adventure_says_the_real_reason(self):
        hut = self.open(mini=True)
        hut.update()
        hut.house.quiet = True
        hut.manual_moment()
        self.assertEqual(hut.notice, "陪读中，到点了再来")
        hut.house.quiet, hut.house.guest = False, SimpleNamespace(leaving=False)
        hut.manual_moment()
        self.assertEqual(hut.notice, "你正坐在客厅，起身后再来")
        hut.house.guest = None

    def test_every_blocked_button_gives_the_same_true_reason(self):
        hut = self.open(mini=True)
        rest = lambda: {k: dict(state="idle") for k in ("claude", "gpt", "muse", "gemini")}
        ways = (lambda: hut.nook["seat"].play("coffee"), lambda: hut.nook["theatre"].start(), lambda: hut.nook["crafts"].gather("photo"))
        hut.data = rest()
        self.assertEqual(hut.chat_why(), "")
        cases = [("Codex 每周额度用完了，等重置后再聚。", lambda: setattr(hut, "zero", True)),
                 ("正在预览动作，等它结束再试。", lambda: setattr(hut, "preview", {"claude": ("busy", "write")})),
                 ("Claude 在等你处理请求，处理完再试。", lambda: hut.data["claude"].update(state="waiting"))]
        for text, make in cases:
            hut.zero, hut.preview, hut.data = False, {}, rest()
            make()
            self.assertTrue(hut.chat_blocked())
            for way in ways:
                self.assertEqual(way(), text)

    def test_everyone_busy_still_fits_on_one_line(self):
        hut = self.open(mini=True, cameos=False)
        for w, p in hut.house.people.items():
            p.state = "offline" if w == "gemini" else "busy"
        seat = hut.nook["seat"]
        seat.open()
        self.assertIn("Claude、Codex、Muse 在忙，Gemini 不在", list(words(seat.win.top)))
        self.check_layout(hut, "都在忙", seat.win.cv)
        seat.win.close()

    def test_no_card_page_stays_inside_its_box_at_100(self):
        self.no_card_page(96)

    def test_no_card_page_stays_inside_its_box_at_125(self):
        self.no_card_page(120)

    def test_no_card_page_stays_inside_its_box_at_150(self):
        self.no_card_page(144)

    def no_card_page(self, dpi):
        with mock.patch.object(tk.Tk, "winfo_fpixels", lambda s, n: dpi):
            hut = self.open(mini=True)
        shelf, quiz = hut.nook["shelf"], hut.nook["quiz"]
        b = shelf.books().own("主人自己取的一个名字，标点后面也要留着", "今天老师讲了很多。", 1)
        self.assertEqual(b["title"], "主人自己取的一个名字，标点后面也要留着")
        self.assertEqual(shelf.books().own("名" * 40, "字", 2)["title"], "名" * 40)
        quiz.open()
        w = quiz.win
        w.start("book", b["id"])
        self.assertEqual(w.view, "empty")
        edge = hut.px(543)
        for i in w.cv.find_all():
            if w.cv.type(i) == "text" and w.cv.itemcget(i, "text"):
                self.assertLessEqual(w.cv.bbox(i)[2], edge, w.cv.itemcget(i, "text"))
        self.assertNotIn("**", "".join(words(w.top)))
        w.close()
        shelf.close()
