"""英文界面的小窗口、布置页和图鉴：不漏中文、不重叠、不出界、字放得下。台词、剧情和主人写的内容不算。日文在 test_japanese_windows.py。"""
import json
import time
import tkinter as tk
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

from src.life import cards
from src.activities import crafts
from src.art import crafts_art
from src.life import living
from src.life import morning
from src.activities import quiz_ui
from src.i18n import translations
from src.activities import weekly
from src.i18n import windows_en
from src.life import decor
from src.life.moments import TALES
from src.activities.plays import ORDER, PLAYS
from tests.hut import words
from tests.live import START, Live
from tests.test_study import NOTES, QUIZ, done, order
from src.i18n.translations import CJK, EN, english, pack, tr
from src.ui.wharf import moment

RARE = lambda name: (f"{name}   ·   {pack(c).words['稀有']}" for c in translations.LANGUAGES if c != "zh")
STORY = {s for t in TALES.values() for s in (t.name, t.intro, t.hint, *t.left, *t.right, "   ·   ".join(t.left[:2]), "   ·   ".join(t.right[:2]), *RARE(t.name))}
NAMES = "claude", "gpt", "muse", "gemini"


class Words(unittest.TestCase):
    def test_every_entry_is_english(self):
        for zh, en in windows_en.WORDS.items():
            self.assertTrue(en.strip(), zh)
            self.assertFalse(CJK.search(en.replace("问：", "").replace("答：", "")), zh)
        for _, en in windows_en.RULES:
            self.assertFalse(CJK.search(en), en)
        self.assertFalse(set(windows_en.WORDS) - set(EN))

    def every(self, *rows):
        for s in rows:
            self.assertFalse(CJK.search(english(s)), f"{s} -> {english(s)}")

    def test_sentences_put_together_in_code(self):
        self.every(*crafts.STAGES, *(p[0] for p in crafts_art.PICTURES), *(p[3] for p in crafts_art.PICTURES), *(s for p in PLAYS.values() for s in p[:3]))
        self.every(*(step for r in living.ROUTES.values() for step in (r if isinstance(r, (list, tuple)) else ()) if isinstance(step, str)))
        for pool in (weekly.ALL, weekly.FEW, weekly.MOST, weekly.PAIR, weekly.SEEN, weekly.LEAST, weekly.BYE):
            for s in pool:
                for pair in (" Codex 和我", " Claude 和 Codex "):
                    for who in ("我", " Gemini "):
                        self.every(weekly.tidy(s.format(n=5, m=2, k=3, day="周六", what="窝在沙发上聊天", pair=pair, w=who)))
        for key, pool in morning.WORDS.items():
            for s in pool:
                for what in ("1 节课", "2 节课和 1 件别的事", "3 件事"):
                    for first in ("下一节 10:00" if key == "rest" else "第一件 14:30", "09:00 开始"):
                        self.every(s.format(what=what, first=first, d=2, t=" 17:00", n=4, show="《慢船去火星》第 2 集", name="《窗边的猫》"))
        self.assertEqual(english("今天有 2 节课，第一节 10:00。有 3 张抽问卡该复习了。"), "Today: 2 classes, first at 10:00. 3 quiz cards to review today.")

    def test_quiz_summary(self):
        card = lambda q, wrong=1: dict(q=q, wrong=wrong)
        rows = [((n,), card(f"「Term {n}」讲的是什么？", wrong)) for n, wrong in enumerate((1, 2, 1, 1, 1))]
        for lost in range(6):
            for again in (0, 1):
                deck = [(k, {**c, "wrong": 1 + again}) for k, c in rows]
                first = {k: cards.FORGOT if n < lost else (cards.SOSO, cards.GOOD)[n % 2] for n, (k, _) in enumerate(deck)}
                self.every(quiz_ui.closing(first, deck, 3))

    def test_missing_sentences_show_whole_in_english(self):
        """新加的语言还没补全时，缺的句子整句用英文，不混着写。"""
        own = translations.Pack()
        own.rules = {"Ep {1}": "Aflevering {1}"}
        for s in ("Claude 在忙，便条先给他留着", "今天放过了：《慢船去火星》第 1 集", "还没有合照。他们拍了，就会贴在这里。"):
            self.assertEqual(own.translate(s), english(s))
        self.assertEqual(own.translate("第 2 集"), "Aflevering 2")

    def test_every_language_reads_as_itself(self):
        """星期、引号、数量和几句连写，五种语言都按自己的写法。"""
        wanted = dict(ko=("‘薄荷’: 잊었어요. 내일 다시 물을게요.", "새 책 2권: ‘Notes’, ‘Diary’", "마감 금요일 17:00: Essay"),
                      es=("Olvidaste «薄荷». Mañana vuelvo a preguntar.", "2 libros nuevos: «Notes», «Diary»", "Vence vie 17:00: Essay"),
                      fr=("«\u00a0薄荷\u00a0» oublié. Je redemanderai demain.", "2 nouveaux livres : «\u00a0Notes\u00a0», «\u00a0Diary\u00a0»", "À rendre ven. 17:00 : Essay"),
                      de=("„薄荷“ vergessen. Ich frage morgen.", "2 neue Bücher: „Notes“, „Diary“", "Fällig Fr 17:00: Essay"))
        for code, rows in wanted.items():
            for zh, said in zip(("「薄荷」忘了，明天我再拿出来问。", "新到 2 本：《Notes》《Diary》", "周五 17:00 截止：Essay"), rows):
                self.assertEqual(pack(code).translate(zh), said)

    def test_japanese_reads_as_japanese(self):
        """引号、星期、数量和几句连写都按日文来。"""
        for zh, ja in (("「薄荷」忘了，明天我再拿出来问。", "「薄荷」を忘れました。明日もう一度出します。"), ("新到 2 本：《Notes》《Diary》", "新着 2冊：「Notes」、「Diary」"),
                       ("周五 17:00 截止：Essay", "金曜 17:00 締切：Essay"), ("3 张便条", "メモ 3件"), ("今天有 2 节课，第一节 10:00。有 3 张抽问卡该复习了。", "今日：授業 2件、最初は 10:00。今日の復習カード 3枚。")):
            self.assertEqual(pack("ja").translate(zh), ja)

    def test_own_words_are_left_alone(self):
        for s in ("今天去图书馆", "共同写报告。明天交。", "在忙着吗", "《统计》笔记", "周五见！"):
            self.assertEqual(english(s), s)


class Windows(Live):
    code, left = "en", staticmethod(CJK.search)  # left：这句里还有没有没翻的中文

    def start(self, *states, **kw):
        return self.live(*states, **{"language": self.code, **kw})

    def say(self, text):
        return pack(self.code).translate(text)

    def look(self, name, cv, skip=()):
        """这一页：没有中文、不重叠、按钮上的字放得下。"""
        with self.subTest(name):
            left = sorted({s for s in words(cv) if self.left(s) and s not in STORY and not any(x in s for x in skip)})
            self.assertEqual(left, [], name)
        self.fits(name, cv)

    def fits(self, name, cv):
        with mock.patch.object(cv, "winfo_children", lambda: [w for w in tk.Misc.winfo_children(cv) if w.place_info()]):
            with self.subTest(name + " 排版"):
                self.check_layout(self.hut, name, cv)
            with self.subTest(name + " 字宽"):
                self.check_fit(cv, name)

    def sized(self, part, name, skip=(), each=lambda win: None):
        for scale in (1, 1.25, 1.5):
            self.hut.scale = scale
            self.hut.fonts.clear()
            if part.win:
                part.win.close()
            win = self.sheet(part)
            each(win)
            self.look(f"{name} {scale}", win.cv, skip)
        self.hut.scale = 1
        self.hut.fonts.clear()
        part.win.close()

    def test_guide_and_backup(self):
        hut = self.start(mini=False)
        self.sized(hut.nook["guide"], "导览")
        self.sized(hut.nook["keep"], "备份")
        win = self.sheet(hut.nook["keep"])
        for message in ("打不开文件夹。", "已清理 2 份备份中的旧交接。", "清理未完成，请核对备份。"):
            win.say(message)
            self.look(message, win.cv)

    def test_notes(self):
        self.start("busy")
        n = self.hut.nook["notes"]
        self.sized(n, "空便条板")
        for i in range(7):
            m = n.post("Buy milk", ("all", *NAMES)[i % 5])
            for w in NAMES[:i % 3]:
                m["replies"].append([w, "Sure, will do.", self.clock])
        n.pin("muse", "今天有 2 节课，第一节 10:00。有 3 张抽问卡该复习了。", "morning")
        n.pin("claude", "采了一把薄荷，泡了第 2 壶茶。", "crafts")
        n.pin("gpt", "《窗边的猫》拼完了，挂在客厅墙上。", "crafts")
        self.sized(n, "便条板")
        w = self.sheet(n)
        for page in range(12):
            self.look(f"便条板 {page}", w.cv)
            w.turn(1)
        for state in ("idle", "waiting", "offline"):
            for who in NAMES:
                self.turn(who, state)
            w.draw()
            self.look(state, w.cv)

    def test_seat(self):
        hut = self.start(model=False)
        s = hut.nook["seat"]
        w = self.sheet(s)
        own = lambda: [x for t in s.talks for _, x, _ in t["said"]] + [x for _, x, _ in (s.talk or {}).get("said", ())]
        cv = w.cv
        self.run_for(20)
        with mock.patch.object(w, "wrap", w.wrap):
            said = lambda: tuple(filter(None, (x[:6] for x in own())))
            w.draw()
            self.look("客厅", cv, said())
            for miss in ("Claude 忙去了。", "Gemini 先回去了。", "Codex 没在这儿，先忙着呢。", "显卡正忙，这句是写好的回答。"):
                s.note = miss
                w.draw()
                self.look(miss, cv, said())
            w.change(True)
            self.look("换装", cv, said())
            w.change(False)
            for states in ("busy", "waiting", "offline"):
                for who in NAMES:
                    self.turn(who, states)
                self.run_for(3)
                w.draw()
                self.look("客厅 " + states, cv, said())
            s.leave(bye=True)
            self.run_for(12)
            self.look("起身", cv, said())

    def test_focus(self):
        d = datetime.fromtimestamp(START, timezone.utc)
        rows = [dict(kind="课程", title=t, start=(d + timedelta(days=i + 1)).isoformat()) for i, t in enumerate(("Statistics", "Astronomy"))]
        hut = self.start()
        f = hut.nook["focus"]
        for i in range(7):
            f.log.append(dict(start=START - i * 86400 - 7200, secs=i * 1500, plan=45, subject="x", done=True))
        self.sized(f, "陪读，没有日程")
        self.keep("agenda.json", dict(updated=d.isoformat(), coverage=(d + timedelta(days=30)).isoformat(), items=rows))
        hut.agenda.check_at = 0
        self.run_for(3)
        self.sized(f, "陪读")
        w = self.sheet(f)
        w.begin()
        self.run_for(100)
        self.look("陪读中", w.cv)
        w.stop()
        self.look("确定结束", w.cv)
        w.stop()
        self.look("提前结束", w.cv)
        w.begin(15, "Statistics")
        self.run_for(905)
        self.look("到点", w.cv)

    def test_shelf_and_quiz(self):
        hut = self.start(mini=False)
        part, quiz = hut.nook["shelf"], hut.nook["quiz"]
        self.sized(part, "空书架")
        self.sized(quiz, "空抽问")
        s = self.sheet(quiz)
        s.go("pick")
        self.look("没有书", s.cv)
        now = self.clock
        query = dict(gemini=True, query="mint", sources={"claude": "[S1] a"}, names=["slides.pdf"])
        orders = (done(order("Summary, 30 words", at=now, **query), search="https://example.org/a", draft="Draft", summary="Mint https://example.org/a"),
                  done(order("A or B", at=now, kind="debate"), judge="Both fine"), done(order("Three tips", at=now), draft="One", report="Two"))
        for t in orders:
            part.receive(t)
        plain = part.lib.own("Notes", "**Sunk cost**: money already spent\n**Mint**: a plant\n**Tide**: the sea moving", now)
        bare = part.lib.own("Diary", "Nothing here", now - 9e7)
        old = part.lib.own("Old", "Nothing here", now - 4e7)
        self.sized(part, "书架")
        w = self.sheet(part)
        for key in list(part.lib.books):
            w.pick(key)
            for tab in range(1 if part.lib.books[key]["kind"] == "own" else 4):
                w.show(tab)
                self.look(f"书 {key} {tab}", w.cv, ("篇幅", "查无", "超过", "缺") if tab != 9 else ())
        for message in ("放好了。可以拿去抽问。", "已删除《Notes》。", "已导出成品：a.md", "已导出成果验收：a.md", "读好了，119 字。未提取页 3。看一眼，再点「存进书架」。", "书名不能空着。"):
            w.message = message
            w.draw()
            self.look(message, w.cv, ("未提取页",))
        for name in map(self.say, ("改名", "放一本书")):
            next(b for b in w.pool[:w.used] if b["text"] == name).invoke()
            self.look(name, w.cv)
        with mock.patch("tkinter.messagebox.askyesno", return_value=False) as ask:
            w.ask("删掉《Notes》？", "删了找不回来。它的抽问卡和练习记录也一起删。\n要留一份的话，先点「导出 .md」。")
        self.assertFalse(self.left(" ".join(ask.call_args.args)))
        s = quiz.win
        s.go("home"), self.look("抽问首页", s.cv)
        s.go("pick"), self.look("选书", s.cv)
        quiz.open(book=bare["id"]), s.top.withdraw()
        self.look("拆不出", quiz.win.cv, ("问：", "答："))
        quiz.open(book=plain["id"])
        s = quiz.win
        s.top.withdraw()
        for grade in (cards.FORGOT, cards.SOSO, cards.GOOD, cards.FORGOT, cards.GOOD, cards.GOOD):
            if s.view != "card":
                break
            self.look("题面", s.cv)
            s.reveal()
            self.look("答案", s.cv)
            s.score(grade)
        self.assertEqual(s.view, "end")
        self.look("小结", s.cv)
        s.go("home"), self.look("练过以后", s.cv)
        s.go("pick"), self.look("练过的书", s.cv)

    def test_theatre(self):
        hut = self.start(mini=False, model=False)
        part = hut.nook["theatre"]
        titles = tuple(e.name for p in PLAYS.values() for e in p.eps)
        skip = (*titles, "：")
        self.sized(part, "剧场")
        win = self.sheet(part)
        for key in ORDER:
            win.look(key)
            self.look("剧目 " + key, win.cv, skip)
        self.assertEqual(part.start(cast=["claude", "gpt", "muse"]), "")
        self.run_for(3)
        win.look("mars"), self.look("正在放", win.cv, skip)
        self.until(lambda: not hut.house.scene, 200)
        self.run_for(2)
        win.draw(), self.look("放过了", win.cv, skip)
        for key in ORDER:
            part.at[key] = 6
            win.look(key), self.look("演完 " + key, win.cv, skip)

    def test_crafts(self):
        hut = self.start(mini=False)
        c = hut.nook["crafts"]
        for spot in ("puzzle", "mint", "photos"):
            self.sized(c, spot, each=lambda win: win.turn(spot))
        add = lambda i, kind, cast: dict(kind=kind, title="试一场", cast=cast, who=cast[0], at=int(self.clock) - 400000 + i * 9000, cut=False, origin="auto", model="", id=f"{i}", event=kind,
                                         said=[[k, "Look at the river."] for k in cast])
        for i in range(26):
            c.take(add(i, "puzzle", ["claude", "gpt"] if i % 2 else ["muse", "gemini", "gpt"]), False)
        for i in range(30, 39):
            c.take(add(i, "photo", list(NAMES)), False)
        self.assertTrue(c.finished())
        for spot in ("puzzle", "mint", "photos"):
            self.sized(c, spot + " 有内容", ("试一场", "："), each=lambda win: win.turn(spot))
        w = self.sheet(c)
        for spot in ("puzzle", "mint", "photos"):
            w.turn(spot)
            for b in [b for b in w.pool[:w.used] if b["state"] == "normal"][3:]:
                if b.place_info():
                    b.invoke()
                    self.look(f"{spot} {b['text']}", w.cv, ("试一场", "："))
                    w.turn(spot)

    def test_weekly(self):
        from tests.test_weekly import row
        self.clock = moment("2026-12-27T12:00")
        Path(self.home, "life_logs").mkdir(exist_ok=True)
        rows = {"2026-12-21": [row("2026-12-21T10:00", said=[["claude", "Look at the river tonight."], ["gpt", "The tea is ready."]])],
                "2026-12-26": [row("2026-12-26T10:00", "movie", ("muse", "gemini"), [["muse", "Two pieces left."], ["gemini", "Nice film."]], n=n) for n in range(3)]}
        for day, r in rows.items():
            self.keep(f"life_logs/{day}.json", r)
        hut = self.start(mini=False)
        part = hut.nook["weekly"]
        self.sized(part, "上一周", ("「",))
        self.clock = moment("2026-12-28T00:10")
        part.next = 0
        part.tick(self.clock)
        r = part.reports[-1]
        sunday = moment("2026-12-28T10:00")
        r["notes"] = [["剧场", "《慢船去火星》看到第 3 集", "短剧"], ["拼图", "拼了 2 场，第 1 幅到 11 / 120 块", "x"], ["拼图", "拼了 6 场，《窗边的猫》到 70 / 120 块", "x"], ["拼图", "拼完了《窗边的猫》", "x"], ["薄荷", "第 4 天，小苗", "x"], ["合照", "拍了 2 张，在相册里", "x"],
                      ["陪读", "陪你看了 1 小时 35 分钟", "x"], ["抽问", "练了 10 张卡，记得 8 张", "x"], ["书架", "新到 2 本：《Notes》《Diary》", "新到 2 本"], ["便条", "你贴了 3 张", "x"], ["薄荷", "采了 2 次泡茶，剪回去再长", "x"]]
        r["ahead"] = [[sunday, "课程", "Statistics", True], [sunday + 90000, "截止", "Essay", True], [sunday + 190000, "截止", "Report", False]]
        for r["usage"] in ({}, {"claude": [0, 1e8, 3, 4, 5, 6, 7], "gpt": [1] * 7}):
            self.sized(part, "周报", ("「",))
        win = self.sheet(part)
        with mock.patch.object(win, "copy") as copy:
            next(b for b in win.pool if b["text"] == self.say("复制")).invoke()
        self.assertFalse(self.left(copy.call_args[0][0]), copy.call_args[0][0])
        self.look("复制以后", win.cv, ("「",))
        hut.settings["private"] = True
        win.draw(), self.look("隐藏标题", win.cv, ("「",))

    def test_studio(self):
        hut = self.start(mini=False)
        for wide in (2560, 900):  # 大屏和小屏两种排法
            with mock.patch.object(tk.Misc, "winfo_screenwidth", lambda w: wide):
                hut.open_studio()
            page = hut.studio
            page.top.withdraw()
            cv = page.cv
            def seen(name):
                self.look(f"布置 {name} {page.z}", cv)
                for i in cv.find_all():
                    if cv.type(i) != "text":
                        continue
                    x0, y0, x1, y1 = cv.bbox(i)
                    for x, y, w, h, _ in page.actions:  # 按钮也是画出来的，字要么在里面要么在外面
                        inside = x <= x0 and x1 <= x + w and y <= y0 and y1 <= y + h
                        apart = x1 <= x + 1 or x + w <= x0 + 1 or y1 <= y + 3 or y + h <= y0 + 3
                        self.assertTrue(inside or apart, f"{name}：{cv.itemcget(i, 'text')} 压到按钮")
            for tab in (2, 1, 0):
                page.switch(tab)
                seen(tab)
            for piece in decor.PIECES:
                page.pick(piece)
                seen(piece)
            page.pick(piece)
            page.switch(2)
            for note in ("奇遇正在上演，等它结束再试。", "等四人都有空再聚，离线角色需要开启客串。", "已保存，大小窗都已换装", "有课或正在喝咖啡，稍后再试。"):
                page.note = note
                page.draw()
                self.look(note, cv)
            page.note = ""
            for kind in living.ROUTES:
                page.start(kind)
                for wait in (2, 6, 6, 6):
                    self.run_for(wait)
                    page.draw()
                    self.look(f"正在准备 {kind} {page.z}", cv)
                self.until(lambda: not hut.house.scene, 400)
                self.run_for(30)
            for tab in (2, 1):
                page.switch(tab)
                self.look(f"准备完成 {tab} {page.z}", cv)
            page.top.destroy()
            hut.studio = None

    def test_album(self):
        hut = self.start()
        hut.moments.key = None
        hut.open_album()
        hut.album.withdraw()
        page = lambda: hut.album.winfo_children()[0]
        self.look("图鉴", page())
        hut.moments.seen = dict.fromkeys(TALES, 3)
        hut.moments.log = [[k, 1, int(self.clock)] for k in list(TALES)[:6]]
        hut.draw_album()
        self.look("图鉴满了", page())
        for key in TALES:
            hut.selected = key
            hut.draw_album()
            self.look("故事 " + key, page())
        hut.selected = None
        hut.album_page = "最近记录"
        hut.draw_album()
        self.look("最近记录", page(), tuple(t.name for t in TALES.values()))


if __name__ == "__main__":
    unittest.main()
