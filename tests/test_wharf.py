"""课表怎么影响小屋：全天日程不当成上课，没写下课时间的课不会一开始就消失。"""
import json
import os
import tempfile
import time
import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.residents import social
from src.ui import wharf
from src.ui import wharf_ui
from tests.hut import Room, words
from src.i18n.translations import CJK, LANGUAGES
from src.ui.wharf import Agenda, moment


class Schedule(unittest.TestCase):
    def at(self, now, *items):
        folder = tempfile.TemporaryDirectory(prefix="hut-test-")
        self.addCleanup(folder.cleanup)
        rows = [dict(zip(("kind", "title", "start", "end"), r), status="") for r in items]
        with open(os.path.join(folder.name, "agenda.json"), "w", encoding="utf-8") as f:
            json.dump({"updated": "2027-01-10T08:00:00+00:00", "coverage": "2027-02-10T00:00:00+00:00", "items": rows}, f)
        a = Agenda(folder.name)
        a.tick(moment(now))
        self.assertFalse(a.error)
        return a, moment(now)

    def cue(self, a, now):
        return a.cue(now, SimpleNamespace(current=lambda now: None))

    def test_whole_day_is_not_a_lesson(self):
        a, now = self.at("2027-01-20T10:00", ("日程", "阅读周", "2027-01-18", "2027-01-23"), ("学习", "写提纲", "2027-01-20", None))
        self.assertEqual(self.cue(a, now), "study")
        self.assertEqual(a.main["title"], "写提纲")  # 一连几天的事不挡住今天要做的
        a, now = self.at("2027-01-20T10:00", ("日程", "搬家", "2027-01-20", None))
        self.assertNotEqual(self.cue(a, now), "class")
        self.assertEqual(a.headline(now), ("今天 · 日程", "搬家"))
        a, now = self.at("2027-01-20T10:00", ("日程", "阅读周", "2027-01-18", "2027-01-23"))
        self.assertEqual(a.headline(now), ("进行中 · 到1月22日", "阅读周"))

    def test_whole_day_does_not_hide_the_next_lesson(self):
        a, now = self.at("2027-01-20T12:20", ("日程", "阅读周", "2027-01-18", "2027-01-23"),
                         ("课程", "决策分析", "2027-01-20T12:45:00+00:00", "2027-01-20T15:45:00+00:00"))
        self.assertEqual(self.cue(a, now), "soon")
        self.assertEqual(a.headline(now), ("25 分钟后 · 课程", "决策分析"))
        a, now = self.at("2027-01-19T23:30", ("日程", "搬家", "2027-01-20", None))
        self.assertNotEqual(self.cue(a, now), "soon")  # 半夜零点不是出门时间
        self.assertEqual(a.headline(now)[0], "日程 · 明天")

    def test_lesson_without_an_end_lasts_an_hour(self):
        row = ("课程", "辅导", "2027-01-20T10:00:00+00:00", None)
        a, now = self.at("2027-01-20T10:00", row)
        self.assertEqual(self.cue(a, now), "class")
        self.assertEqual(a.headline(now), ("进行中 · 10:00 开始", "辅导"))
        self.assertEqual(a.when(a.main, now), "今天 10:00")
        a, now = self.at("2027-01-20T10:59", row)
        self.assertEqual(self.cue(a, now), "class")
        a, now = self.at("2027-01-20T11:01", row)
        self.assertEqual((a.events, self.cue(a, now)), ([], "day"))

    def test_ordinary_lesson_and_deadline_stay_as_they_were(self):
        a, now = self.at("2027-01-20T13:00", ("课程", "决策分析", "2027-01-20T12:45:00+00:00", "2027-01-20T15:45:00+00:00"),
                         ("截止", "交作业", "2027-01-20T12:59:00+00:00", None))
        self.assertEqual(self.cue(a, now), "class")
        self.assertEqual(a.headline(now), ("进行中 · 15:45 结束", "决策分析"))
        self.assertEqual([r["title"] for r in a.other], ["交作业"])  # 过点没交的去“待核对”
        a, now = self.at("2027-01-20T10:00", ("日程", "跨年旅行", "2027-01-19T09:00:00+00:00", "2027-01-23T18:00:00+00:00"))
        self.assertNotEqual(self.cue(a, now), "class")  # 写了钟点但一连几天，也不算一节课


CAST = ("claude", "gpt", "muse", "gemini")


class LongScene(Room):
    def test_every_line_is_shown(self):
        """一段对话最多十句，窗口里要都看得到。"""
        hut = self.open()
        hut.open_chat()
        hut.chat_win.withdraw()
        lines = [(k, f"第{i + 1}句话说完了。") for i, k in enumerate(CAST * 3)][:10]
        s = hut.house.scene = social.Scene(hut.house, "chat", CAST, "长谈", lines, time.time())
        s.phase, s.index = "say", 9
        hut.draw_chat()
        shown = "".join(words(hut.chat_win))
        for i in range(10):
            self.assertIn(f"第{i + 1}句话", shown)
        self.check_layout(hut, "十句现场")



class Importing(Room):
    """把 Notion 的日程放进来：复制说明、选文件、马上看到。全程不联网。"""
    def buttons(self, hut):
        return {b["text"]: b for b in hut.journal.winfo_children()[0].winfo_children()}

    def test_three_steps(self):
        hut = self.open(mini=False, monitor=False)
        hut.update()
        hut.draw_banner(time.time())
        self.assertIn("看看怎么导入   ›", list(words(hut.canvas)))
        hut.open_journal()
        said = list(words(hut.journal))
        for must in ("把 Notion 的日程放进来", "请 AI 整理", "选它做好的文件", "马上就能看到"):
            self.assertIn(must, said)
        now = time.time()  # 说明里写着现在几点，跨了一秒就对不上
        with patch("time.time", return_value=now), patch.object(tk.Tk, "clipboard_clear"), patch.object(tk.Tk, "clipboard_append") as copied:  # 不动电脑上真的剪贴板
            self.buttons(hut)["复制说明"].invoke()
            copied.assert_called_once_with(wharf.recipe("zh"))
        self.assertIn("已复制", self.buttons(hut))
        text = wharf.recipe("zh")
        good, bad = os.path.join(self.home, "from-ai.json"), os.path.join(self.home, "bad.json")
        with open(good, "w", encoding="utf-8") as f:
            f.write(text[text.index("{\n"):])
        with open(bad, "w", encoding="utf-8") as f:
            f.write("{")
        with patch.object(wharf_ui.filedialog, "askopenfilename", return_value="") as pick, patch.object(wharf_ui.messagebox, "askyesno", return_value=False) as ask:
            self.buttons(hut)["选择文件"].invoke()  # 没选
            self.assertTrue(hut.importing)
            pick.return_value = bad
            self.buttons(hut)["选择文件"].invoke()
            self.assertTrue(any("读不了" in w for w in words(hut.journal)))
            self.assertFalse(hut.agenda.items)
            pick.return_value = good
            self.buttons(hut)["选择文件"].invoke()
            ask.assert_not_called()  # 原来是空的，不用问
            self.assertEqual(len(hut.agenda.items), 4)
            self.assertFalse(hut.importing)
            self.assertIn("天文观测", list(words(hut.journal)))
            hut.notice_end = 0
            hut.draw_banner(time.time())
            self.assertIn("天文观测", list(words(hut.canvas)))
            self.assertIn("查看课表与任务   ›", list(words(hut.canvas)))
            hut.import_button.invoke()  # 以后更新，从右下角再来
            self.assertTrue(hut.importing)
            before = hut.agenda.mtime
            self.buttons(hut)["选择文件"].invoke()
            ask.assert_called_once()  # 已经有日程，换之前问一句。不同意就不动
            self.assertEqual(hut.agenda.mtime, before)
            self.buttons(hut)["课程日程"].invoke()
            self.assertFalse(hut.importing)

    def test_fits_in_every_language(self):
        hut = self.open(mini=False, monitor=False)
        hut.open_journal()
        for code in LANGUAGES:
            hut.settings["language"] = code
            for note in ("", "copied", "这个文件读不了，日程没有变。请让 AI 照说明重做一份。", "日程没存上，请检查磁盘空间和文件夹权限。"):
                hut.show_import(note=note)
                hut.root.update_idletasks()
                cv = hut.journal.winfo_children()[0]
                self.check_layout(hut, code + note, cv)
                cards = [cv.bbox(i) for i in cv.find_all() if cv.type(i) == "rectangle" and cv.bbox(i)[2] - cv.bbox(i)[0] > hut.px(300)]
                self.assertEqual(len(cards), 3)
                for i in cv.find_all():
                    if cv.type(i) == "text" and cards[0][1] < cv.bbox(i)[1] < cards[-1][3]:
                        self.assertTrue(any(c[1] <= cv.bbox(i)[1] and cv.bbox(i)[3] <= c[3] for c in cards), (code, cv.itemcget(i, "text")))
                if code not in ("zh", "ja"):
                    self.assertFalse([w for w in words(cv) if CJK.search(w)], code)


if __name__ == "__main__":
    unittest.main()