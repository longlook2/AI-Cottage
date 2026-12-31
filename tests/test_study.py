"""书架和抽问：真窗口、临时文件夹、假回复。加密走这台电脑的真 DPAPI。"""
import time
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.life import cards
from src.activities import shelf
from src.activities import shelf_ui
from src.team import team_bridge as bridge
from src.team.team import Ticket
from tests.hut import Room, words

NOTES = """* **等待决策**：先等信息到位再定。见 S1 第 11–13 页。
  * 代价是可能错过窗口
* **沉没成本**：已经花掉、收不回来的钱
* **来源**：S1 第 3 页"""
QUIZ = "题1｜什么时候等更划算？\n答1｜信息还会更新的时候\n据1｜S1 第 12 页\n题2｜沉没成本该算吗？\n答2｜不该，收不回来"


def order(task="整理 ABC 复习卡，汇报 300 字内", at=1000.0, **kw):
    t = Ticket(task, **dict(dict(lead="claude", return_ok=False), **kw))
    t.usage = [dict(step=t.route()[0], who=t.who(t.route()[0]), status="完成", model="", at=at, limit=None, elapsed_ms=5,
                    input=1, output=1, read=0, write=0, cost=None, hold=None)]
    return t


def done(t, **replies):
    for step in t.route():
        t.accept(step, replies.get(step, "第一步的话"))
    return t


class Study(Room):
    def ready(self, mini=True, **kw):
        hut = self.open(mini=mini, **kw)
        hut.update()
        return hut, hut.nook["shelf"], hut.nook["quiz"]

    def fine(self, hut, name, sheet):
        """每一页都不出界、不重叠。暂时收起来的控件不算。"""
        sheet.top.withdraw()
        sheet.top.update_idletasks()
        cv = sheet.cv
        with mock.patch.object(cv, "winfo_children", lambda: [w for w in tk.Misc.winfo_children(cv) if w.place_info()]):
            self.check_layout(hut, name, cv)

    def press(self, sheet, word):
        next(b for b in sheet.pool[:sheet.used] if b["text"] == word).invoke()


class Books(Study):
    def test_repair_button_rechecks_and_updates_same_book(self):
        from src.team import team_ui
        hut,part,_=self.ready()
        hut.zero=False
        hut.open_team()
        desk=hut.team
        desk.top.withdraw()
        t=desk.ticket=done(order('汇报 30 字内'),report='原'*51)
        part.receive(t)
        desk.change(page=1,receipt_index='audit')
        name='一键返工 · Claude'
        self.assertIn(name,list(words(desk.top)))
        callbacks=[]
        with mock.patch.object(bridge,'inspect',return_value=({'claude':'已登录'},{})), \
             mock.patch.object(bridge,'send',return_value='[[1,"只保留概要"]]') as send, \
             mock.patch.object(team_ui.messagebox,'askyesno',return_value=True), \
             mock.patch.object(hut.root,'after',side_effect=lambda ms,fn:callbacks.append(fn)):
            next(w for w in desk.body.winfo_children() if isinstance(w,tk.Button) and w['text']==name).invoke()
            for _ in range(2):
                desk.worker.join(1)
                callbacks.pop(0)()
            send.assert_called_once()
        self.assertFalse(desk.running)
        self.assertEqual(desk.receipt_index,'audit')
        self.assertNotIn(name,list(words(desk.top)))
        self.assertIn('复制返工稿',list(words(desk.top)))
        self.assertIn('规则通过',desk.message)
        books=shelf.Library(self.home).books
        self.assertEqual(list(books),[shelf.ident(t)])
        b=books[shelf.ident(t)]
        self.assertIn('只保留概要',shelf.finished(b))
        self.assertIn('原'*51,shelf.steps(b))
        self.assertEqual(len(b['usage']),2)
        self.assertEqual(part.lib.list('只保留概要'),[b])
        part.lib.remove(b['id'])
        part.receive(t)
        self.assertNotIn(b['id'],part.lib.books)
        desk.close()

    def test_last_legacy_audit_is_added_in_memory_only(self):
        t=done(order(),report="甲"*400)
        lib=shelf.Library(self.home)
        book=shelf.bind(t)
        del book["audit"]
        lib.save(book)
        old=shelf.Library(self.home)
        old.shelve(t, time.time(), back=True)
        self.assertIn("超过 300",old.books[book["id"]]["audit"])
        self.assertNotIn("audit",shelf.Library(self.home).books[book["id"]])

    def test_last_order_is_collected_once_and_stays_deleted(self):
        t = done(order(), draft=NOTES, report="成品")
        bridge.Vault(self.home).save("last", t.data())
        hut, part, _ = self.ready()
        self.assertIsNone(part.lib)  # 还没到第一次计时，不读文件
        hut.nook_tick(time.time())
        self.assertEqual([b["title"] for b in part.lib.list()], ["整理 ABC 复习卡"])
        path = part.lib.folder / (shelf.ident(t) + ".bin")
        self.assertNotIn("等待决策".encode(), path.read_bytes())
        part.lib = None
        part.load(time.time())
        self.assertEqual(len(part.lib.books), 1)
        part.lib.rename(shelf.ident(t), "我的复习卡")
        part.lib.shelve(t, time.time())  # 重复收还是同一本，改过的名字不动
        self.assertEqual([b["title"] for b in part.lib.list()], ["我的复习卡"])
        part.lib.remove(shelf.ident(t))
        part.lib = None
        part.load(time.time())
        self.assertEqual((part.lib.books, path.exists()), ({}, False))

    def test_unfinished_or_broken_handoff_is_left_alone(self):
        hut, part, _ = self.ready()
        t = order()
        t.accept("plan", "分工")
        for data in (t.data(), {"task": "旧格式", "以后的字段": 1}, ["坏"]):
            bridge.Vault(self.home).save("last", data)
            part.lib = None
            hut.nook_tick(time.time())
            self.assertEqual(part.lib.books, {})

    def test_one_bad_book_does_not_empty_the_shelf(self):
        hut, part, _ = self.ready()
        lib = part.books()
        lib.shelve(done(order()), 1)
        (lib.folder / "aaaaaaaaaaaa.bin").write_bytes(b"junk")
        bridge.seal(lib.folder / "bbbbbbbbbbbb.bin", dict(id="bbbbbbbbbbbb", kind="", title="缺内容", at=1))
        (lib.folder / "shelf.bin").write_bytes(b"junk")
        again = shelf.Library(self.home)
        self.assertEqual((len(again.books), again.bad), (1, 2))
        part.lib = again
        part.open()
        self.assertIn("2 本打不开", " ".join(words(part.win.top)))
        self.fine(hut, "有坏书", part.win)

    def test_news_and_gold_spines(self):
        hut, part, _ = self.ready()
        now = time.time()
        hut.nook_tick(now)
        self.assertEqual(part.items(now), ())
        self.assertIsNone(part.news(now))
        keys = set()
        for i in range(8):
            part.lib.shelve(done(order(at=i)), now)
            keys.add(part.items(now)[0][1])
        self.assertEqual(max(keys), 6)
        name, _, make, x, y, room = part.items(now)[0]
        p = make()
        self.assertTrue(26 <= x and x + p.w <= 55 and 13 <= y and y + p.h <= 28)
        self.assertIn("《整理 ABC 复习卡》", part.news(now)[3])
        self.assertFalse(part.news(now)[4])
        hut.settings["private"] = True
        self.assertNotIn("ABC", part.news(now)[3])
        self.assertIsNone(part.news(now + 90000))
        part.news(now)[2]()
        part.win.close()
        self.assertIsNone(part.news(now))
        self.assertEqual(shelf.Library(self.home).fresh, [])

    def test_window_pages(self):
        hut, part, _ = self.ready()
        part.open()
        s = part.win
        self.fine(hut, "空书架", s)
        now = time.time()
        query = dict(gemini=True, query="mint", sources={"claude": "[S1 第 11 页] a"}, names=["讲义.pdf"])
        lit = done(order("文献小结，汇报 30 字内", at=now, **query), search="https://example.org/a", draft=NOTES,
                   summary="薄荷" * 40 + " https://example.org/a")
        part.receive(lit)
        self.assertEqual(s.book, shelf.ident(lit))  # 书架开着时直接翻到新书
        for i in range(17):
            part.lib.own(f"很长很长很长很长很长很长很长很长的书名 {i}", "正文" * 300, now - 90000 * i)
        s.draw()
        text = s.fields["body"].body.get("1.0", "end")
        self.assertLess(text.index("主笔稿"), text.index("Gemini · 汇报"))
        self.assertIn("· 等待决策：", text)  # 看的时候不带星号
        self.assertIn("**等待决策**", s.content)
        self.assertIn("超过 30", " ".join(words(s.top)))
        for tab, word in ((0, "成品"), (1, "每一步"), (2, "用量和费用")):
            self.press(s, word)
            self.fine(hut, word, s)
        self.assertIn("共调用 1 次", s.content)
        s.turn(1), s.turn(1), s.turn(1)
        self.assertEqual(s.page, 2)
        self.fine(hut, "最后一页", s)
        s.fields["find"].insert(0, "沉没")
        s.search()
        self.assertEqual([b["id"] for b in s.rows()], [shelf.ident(lit)])
        s.fields["find"].insert(0, "查无此词")
        s.search()
        self.fine(hut, "没搜到", s)
        s.pick(shelf.ident(lit))
        self.assertEqual(s.value("find"), "")
        self.press(s, "改名")
        self.fine(hut, "改名", s)
        s.clear("rename")
        s.renamed()
        self.assertIn("不能空着", s.message)
        s.fields["rename"].insert(0, "新名字")
        self.press(s, "改好了")
        self.assertEqual(shelf.Library(self.home).books[s.book]["title"], "新名字")
        self.press(s, "复制")
        self.assertEqual(s.top.clipboard_get(), s.content)

    def test_product_page_of_each_kind(self):
        plain = shelf.bind(done(order("三条提示", return_ok=True), review="有误\n回派：改", revise="修订稿", draft="初稿", report="成品\n附注：没有分歧"))
        self.assertEqual(shelf.product(plain), [("Muse · 汇报", "成品"), ("Claude · 修订稿", "修订稿"), ("Muse · 附注", "没有分歧")])
        debate = shelf.bind(done(order("甲还是乙", kind="debate"), judge="各有道理"))
        self.assertEqual(shelf.product(debate), [("Muse · 辩论总结", "各有道理")])
        self.assertIn("Codex · 反方开场", shelf.steps(debate))
        quiz = shelf.bind(done(order("看《讲义》出题", kind="quiz"), quiz=QUIZ, probe="追1｜对手抢先呢？\n疑2｜资料没写"))
        self.assertEqual(quiz["title"], "讲义 · 抽问题")
        for s in ("什么时候等更划算", "追问：对手抢先呢", "Codex 提醒：资料没写"):
            self.assertIn(s, shelf.finished(quiz))
        nodraft = shelf.bind(done(order("查资料", gemini=True, query="mint"), search="https://example.org/a", summary="https://example.org/a"))
        self.assertEqual([h for h, _ in shelf.product(nodraft)], ["Gemini · 汇报", "Claude · 检索结果"])
        for b in (plain, debate, quiz, nodraft):
            self.assertTrue(shelf.valid(b))
            self.assertIn(b["title"], shelf.markdown(b))

    def test_export_and_delete(self):
        hut, part, quiz = self.ready()
        part.receive(done(order("周报: 第 3 周/薄荷"), report=NOTES))
        part.open()
        s = part.win
        s.top.withdraw()
        docs = Path(self.home, "文档")
        docs.mkdir()
        with mock.patch.object(shelf_ui, "documents", return_value=docs), \
             mock.patch.object(shelf_ui.filedialog, "asksaveasfilename", return_value="") as where:
            self.press(s, "导出 .md")
            self.assertEqual(Path(where.call_args.kwargs["initialdir"]).name, "AI Cottage Exports")
            self.assertNotRegex(where.call_args.kwargs["initialfile"], r'[:/\\]')
            self.assertEqual(list(docs.iterdir()), [])  # 没导出就不留空文件夹
            where.return_value = str(docs / "一本.md")
            self.press(s, "导出 .md")
            self.assertIn("**等待决策**", (docs / "一本.md").read_text(encoding="utf-8"))
            where.return_value = str(docs / "没有这个文件夹" / "a.md")
            self.press(s, "导出 .md")
            self.assertIn("写不进", s.message)
        quiz.open(book=s.book)
        quiz.win.reveal()
        quiz.win.score(cards.GOOD)
        with mock.patch.object(s, "ask", return_value=False):
            self.press(s, "删除")
            self.assertEqual(len(part.lib.books), 1)
        with mock.patch.object(s, "ask", return_value=True):
            self.press(s, "删除")
        self.assertEqual((part.lib.books, quiz.deck.cards), ({}, {}))
        self.fine(hut, "删光", s)

    def test_own_book_from_text_and_file(self):
        hut, part, _ = self.ready()
        part.open()
        s = part.win
        self.press(s, "放一本书")
        self.fine(hut, "放一本书", s)
        self.press(s, "存进书架")
        self.assertIn("还没有内容", s.message)
        for code in ("utf-8", "utf-8-sig", "gb18030", "utf-16"):
            path = Path(self.home, code + "笔记.txt")
            path.write_bytes(("中文笔记\r\n" + NOTES).encode(code))
            self.assertIn("沉没成本", shelf.read_text(path))
        with mock.patch.object(shelf_ui.filedialog, "askopenfilename", return_value=str(path)):
            self.press(s, "选文件…")
        self.assertEqual(s.value("name"), "utf-16笔记")
        s.top.event_generate("<Escape>")
        s.back()
        self.press(s, "放一本书")
        self.assertIn("沉没成本", s.value("paste"))  # 退出来再进，粘贴的内容还在
        with mock.patch.object(s, "ask", return_value=False) as ask:
            s.close()
            ask.assert_called_once()
        self.assertTrue(s.alive())
        self.press(s, "存进书架")
        self.assertEqual(part.lib.books[s.book]["title"], "utf-16笔记")
        self.fine(hut, "自己的书", s)
        self.assertEqual(s.value("paste"), "")
        raw = Path(self.home, "坏.txt")
        raw.write_bytes(b"\x00\x81\xff\x00")
        with self.assertRaises(bridge.Stopped):
            shelf.read_text(raw)
        with self.assertRaises(bridge.Stopped):
            part.lib.own("长", "字" * 300001, 1)

    def test_pdf_is_read_in_the_background(self):
        from src.team import team_sources
        hut, part, _ = self.ready()
        part.open()
        s = part.win
        s.add()
        s.top.withdraw()
        rows = [("第 1 页", "第一页的话"), ("第 2 · OCR 页", NOTES)]
        with mock.patch.object(team_sources, "read_pdf", return_value=("讲义.pdf", rows, "未提取页 3")) as read, \
             mock.patch.object(shelf_ui.filedialog, "askopenfilename", return_value="C:/讲义.PDF"):
            s.fields["pages"].insert(0, "1-3")
            self.press(s, "选文件…")
            self.assertIn("停止读取", words(s.top))
            self.fine(hut, "读取中", s)
            part.job["work"].join(2)
            hut.nook_tick(time.time())
            self.assertEqual(read.call_args.args[1], "1-3")
            self.assertIn("【第 2 · OCR 页】", s.value("paste"))
            self.assertIn("未提取页 3", s.message)
            s.store()
            self.assertEqual(hut.nook["quiz"].pile(s.book)[1][1]["src"], "第 2 · OCR 页")
            names, got = shelf.handout(part.lib.books[s.book], "重点")
            self.assertIn("[S1 第 1 页]", got["claude"])
            s.add()
            self.press(s, "选文件…")  # 中途停下，结果作废
            self.press(s, "停止读取")
            hut.nook_tick(time.time())
            self.assertEqual(s.value("paste"), "")
            read.side_effect = bridge.Stopped("请检查页码范围。")
            self.press(s, "选文件…")
            part.job["work"].join(2)
            hut.nook_tick(time.time())
            self.assertIn("页码范围", s.message)

    def test_disk_trouble_is_told(self):
        hut, part, _ = self.ready()
        part.receive(done(order()))
        part.open()
        s = part.win
        s.top.withdraw()
        with mock.patch.object(bridge, "seal", side_effect=OSError("满了")), mock.patch.object(s, "ask", return_value=True):
            s.rename()
            self.press(s, "改好了")
            self.assertIn("没存上", s.message)
            s.back()
            self.press(s, "删除")
            self.assertIn("没删掉", s.message)
        self.assertEqual(len(shelf.Library(self.home).books), 1)


class Cards(unittest.TestCase):
    def test_line_format_survives_messy_replies(self):
        text = "好的：\n```\n**题1｜** 甲是什么？\n- 答1｜乙\n据1｜S1 第 12 页\n题2: 为什么？\n答 2：因为\n再说一句\n\n题3｜没有答案\n追1｜换一个呢？\n疑2｜资料没写\n```"
        got = cards.lines(text)
        self.assertEqual([(c["q"], c["a"], c["src"], c["ask"], c["doubt"]) for c in got],
                         [("甲是什么？", "乙", "S1 第 12 页", "换一个呢？", ""), ("为什么？", "因为\n再说一句", "", "", "资料没写")])
        self.assertEqual(cards.broken(text), 1)
        self.assertEqual(len(cards.lines("问：甲？\n答：乙\n问：丙？\n答：丁\nA. 不是答案")), 2)
        self.assertEqual(cards.lines("今天很好。\n问题：没有答案"), [])
        got = cards.split("**净现值**：折成今天的钱再减投入。\n问：为什么折现？\n答：今天的钱更值钱。\n还能生利息。\n**资本成本**：公司筹钱的代价。")
        self.assertEqual({c["q"]: c["a"] for c in got}["为什么折现？"], "今天的钱更值钱。\n还能生利息。")  # 下一个词条不算答案
        self.assertEqual(len(got), 3)
        self.assertIn("第二", cards.lines("问：两点？\n答：有两点：\n- **第一**：快\n- **第二**：省")[0]["a"])

    def test_terms_and_plain_notes(self):
        got = cards.split(NOTES)
        self.assertEqual([c["q"] for c in got], ["「等待决策」讲的是什么？", "「沉没成本」讲的是什么？"])
        self.assertIn("错过窗口", got[0]["a"])
        self.assertEqual(got[0]["src"], "S1 第 11–13 页")
        self.assertEqual(len(cards.split("- 机会成本：放弃的那个选项\n- 边际成本：多做一件的花费")), 2)
        self.assertEqual(cards.split("- 机会成本：放弃的那个选项"), [])
        self.assertEqual(cards.split("普通一句 **加粗** 的话：没有卡\n**结论**：都很好"), [])

    def test_one_endless_line_does_not_freeze(self):
        start = time.perf_counter()
        cards.split("*" * 20000 + "\n" + NOTES)
        self.assertLess(time.perf_counter() - start, 2)

    def test_schedule(self):
        c = dict(seen=0, wrong=0, stage=0, last="", due="", res="")
        day, gaps = "2026-12-27", []
        for _ in range(6):
            cards.rate(c, cards.GOOD, day)
            cards.rate(c, cards.GOOD, day)  # 同一天多点几次，不会跳级
            gaps.append(c["due"])
            day = c["due"]
        self.assertEqual(gaps, ["2026-12-28", "2026-12-31", "2027-01-07", "2027-01-21", "2027-02-20", "2027-03-22"])
        cards.rate(c, cards.SOSO, day)
        self.assertEqual((c["stage"], c["wrong"], c["due"]), (4, 0, "2027-03-23"))
        cards.rate(c, cards.FORGOT, day)
        self.assertEqual((c["stage"], c["wrong"], c["due"]), (0, 1, "2027-03-23"))


class Practice(Study):
    def test_a_round_with_keys(self):
        hut, books, quiz = self.ready()
        b = books.books().own("笔记", NOTES, 1)
        books.open()
        books.win.pick(b["id"])
        self.press(books.win, "拿去抽问")
        s = quiz.win
        self.fine(hut, "题面", s)
        self.assertNotIn("answer", s.kept)
        s.score(cards.GOOD)  # 没看答案不能打分
        self.assertEqual(s.first, {})
        s.top.deiconify = lambda: None
        s.reveal()
        self.fine(hut, "答案", s)
        self.assertIn("错过窗口", s.value("answer"))
        for bind in ("<Key-space>", "1", "2", "3", "<KP_1>", "<Return>"):
            self.assertTrue(s.top.bind(bind), bind)
        s.score(cards.FORGOT)
        for b in s.pool[:s.used]:  # Tab 走得到每个按钮；停在按钮上按空格，只按按钮不翻卡
            self.assertNotEqual(str(b["takefocus"]), "0")
            s.key(SimpleNamespace(widget=b, keysym="space"), lambda: self.fail("又按按钮又翻卡"))
        pressed = []
        s.key(SimpleNamespace(widget=s.top, keysym="space"), lambda: pressed.append(1))
        s.key(SimpleNamespace(widget=s.pool[0], keysym="1"), lambda: pressed.append(2))
        self.assertEqual(pressed, [1, 2])
        s.reveal(), s.score(cards.GOOD)
        self.assertEqual((s.view, len(s.line)), ("card", 3))  # 忘了的末尾再来
        self.assertIn("再来一次", " ".join(words(s.top)))
        s.reveal(), s.score(cards.FORGOT)
        self.assertEqual(s.view, "end")  # 只加一次，不会没完没了
        said = " ".join(words(s.top))
        self.assertIn("练了 2 张，1 张记得", said)
        self.assertIn("「等待决策」又忘了", said)
        self.fine(hut, "小结", s)
        self.assertEqual(quiz.recent(0), (3, 1, 2))
        deck = cards.Deck(quiz.deck.path.parent)
        self.assertEqual(len(deck.cards), 2)
        self.assertNotIn("沉没成本".encode(), deck.path.read_bytes())
        self.assertEqual(len(deck.weak()), 1)
        self.press(s, "再练没记住的")
        self.assertEqual(len(s.line), 1)
        s.quit()
        for view in ("home", "pick", "empty"):
            s.go(view)
            self.fine(hut, view, s)
        s.start("weak")
        self.assertEqual(s.view, "card")

    def test_deleting_the_book_ends_its_round(self):
        """正练着就把书删了：这一轮停下，打分不会把删掉的卡又存回来。"""
        hut, books, quiz = self.ready()
        b = books.books().own("笔记", NOTES, 1)
        books.open()
        books.win.pick(b["id"])
        quiz.open(book=b["id"])
        quiz.win.reveal()
        with mock.patch.object(books.win, "ask", return_value=True):
            books.win.remove()
        quiz.win.score(cards.GOOD)
        self.assertEqual((quiz.win.view, quiz.deck.cards, quiz.sources()), ("home", {}, []))
        self.assertIn("书删了", " ".join(words(quiz.win.top)))

    def test_empty_shelf_and_book_without_cards(self):
        hut, books, quiz = self.ready()
        quiz.open()
        s = quiz.win
        self.fine(hut, "首页", s)
        s.go("pick")
        self.fine(hut, "没有书", s)
        b = books.books().own("课堂随笔", "今天老师讲了很多。", 1)
        for i in range(9):
            books.lib.own(f"另一本名字特别特别特别特别特别长的书 {i}", NOTES, 2 + i)
        s.draw()
        self.fine(hut, "书单", s)
        s.turn(1)
        self.fine(hut, "书单第二页", s)
        quiz.open(book=b["id"])
        self.assertIn("没有拆出现成的卡", " ".join(words(s.top)))
        self.fine(hut, "拆不出", s)

    def test_long_cards_fit(self):
        hut, books, quiz = self.ready()
        b = books.books().own("长", "问：" + "很长的问题" * 60 + "\n答：" + "很长的答案" * 300, 1)
        quiz.open(book=b["id"])
        self.fine(hut, "长题", quiz.win)
        quiz.win.reveal()
        self.fine(hut, "长答案", quiz.win)

    def test_reminds_once_a_day_and_only_after_first_use(self):
        hut, books, quiz = self.ready()
        noon = 1798372800  # 2026-12-28 12:00 伦敦
        books.books().own("笔记", NOTES, 1)
        hut.nook_tick(noon)
        self.assertIsNone(quiz.news(noon))
        self.assertEqual(quiz.items(noon)[0][1], False)
        for i, (k, c) in enumerate(quiz.pile(next(iter(books.lib.books)))):
            quiz.rate(k, c, cards.GOOD, noon - 86400)
        with mock.patch.object(hut.root, "state", return_value="normal"):
            self.assertEqual(quiz.items(noon)[0][1], True)
            say = quiz.news(noon)
            self.assertIn("2 张卡", say[3])
            self.assertFalse(say[4])
            self.assertTrue(quiz.news(noon + 60))
            self.assertIsNone(quiz.news(noon + 3600))
            quiz.deck = None  # 重开小屋，同一天不再提
            quiz.load()
            self.assertIsNone(quiz.news(noon + 3700))
            self.assertIsNone(quiz.news(noon + 86400 - 11 * 3600))  # 凌晨一点不吵
            self.assertTrue(quiz.news(noon + 86400))
        for up in (True, False):
            self.assertIn(b"PNG", __import__("src.activities.quiz", fromlist=["box"]).box(up).png()[:8])

    def test_broken_records_start_over_and_keep_the_old_file(self):
        folder = Path(self.home, "team_private", "books")
        folder.mkdir(parents=True)
        (folder / "quiz.bin").write_bytes(b"junk")
        hut, _, quiz = self.ready()
        quiz.open()
        self.assertIn("打不开", quiz.win.message)
        self.assertEqual((folder / "quiz-打不开.bin").read_bytes(), b"junk")
        bridge.seal(folder / "quiz.bin", dict(v=1, cards={"a": {"q": 1}, "b": None}, log=[1, [1, "x", "记得"]], told="2026-12-27"))
        self.assertEqual(cards.Deck(folder).cards, {})


class Team(Study):
    """从房间一路走到书架，全用假回复。"""

    def run_order(self, hut, replies, start=None):
        from src.team import team_ui
        callbacks = []
        hut.zero = False
        with mock.patch.object(bridge, "inspect", side_effect=lambda v, roles: ({k: "已登录" for k in roles}, {})), \
             mock.patch.object(bridge, "send", side_effect=replies) as send, \
             mock.patch.object(team_ui.messagebox, "askyesno", return_value=True) as confirm, \
             mock.patch.object(hut.root, "after", side_effect=lambda ms, fn: callbacks.append(fn)):
            hut.team.start()
            for _ in range(12):
                if not callbacks:
                    break
                hut.team.worker.join(2)
                callbacks.pop(0)()
            self.assertFalse(hut.team.running)
            self.sent = send.call_args_list
            return confirm

    def test_quiz_order_from_book_to_cards(self):
        from src.team import team_ui
        hut, books, quiz = self.ready()
        source = books.books().shelve(done(order(), draft=NOTES, report="成品"), 1)
        quiz.open(book=source["id"])
        with mock.patch.object(bridge, "send") as send, mock.patch.object(bridge, "inspect") as inspect, \
             mock.patch.object(team_ui.messagebox, "askyesno") as confirm:
            quiz.win.go("pick")
            self.press(quiz.win, "请 Claude 出题")
            d = hut.team
            d.top.withdraw()
            self.assertEqual((d.kind, d.book), ("quiz", source["id"]))
            self.assertIn("看《整理 ABC 复习卡》出题", d.editor.get("1.0", "end"))
            text = " ".join(words(d.top))
            self.assertIn("最多 2 次请求", text)
            for m in (send, inspect, confirm):  # 走到这里还没派单
                m.assert_not_called()
        self.run_order(hut, [QUIZ, "追1｜对手抢先呢？"])
        self.assertEqual([c.args[0] for c in self.sent], ["claude", "gpt"])
        self.assertIn("沉没成本", self.sent[0].args[1])
        self.assertIn("题1｜", self.sent[1].args[1])
        self.assertIn("题出好了", d.message)
        self.assertEqual([b["title"] for b in books.lib.list()][0], "整理 ABC 复习卡 · 抽问题")
        self.assertEqual(len(quiz.deck.cards), 2)
        self.assertEqual(quiz.due(time.time()), 2)  # 刚出的题今天就能练
        key = shelf.ident(d.ticket)
        self.assertEqual([k for k, _ in quiz.pile(key)], list(quiz.deck.cards))  # 书里拆的和收到的是同一批
        next(b for b in d.body.winfo_children() if isinstance(b, tk.Button) and b["text"] == "去抽问").invoke()
        self.assertEqual(quiz.win.view, "card")
        quiz.win.reveal()
        self.assertIn("对手抢先", quiz.win.value("answer"))

    def test_debate_order_lands_on_the_shelf(self):
        hut, books, _ = self.ready()
        hut.open_team()
        d = hut.team
        d.top.withdraw()
        for b in [b for b in d.body.winfo_children() if isinstance(b, tk.Button) and b["text"] == "辩论夜"]:
            b.invoke()
        text = " ".join(words(d.top))
        for s in ("最多 5 次请求", "反方是 Codex", "补证据", "两边先各自开场"):
            self.assertIn(s, text)
        self.assertNotIn("智能省额度", text)
        d.change(gemini=True, required=True)
        self.assertIn("最多 6 次请求", " ".join(words(d.top)))
        d.editor.insert("1.0", "论文该不该换题，总结 300 字以内")
        d.top.update()
        self.assertIn("总结限 300 字", " ".join(words(d.top)))
        self.run_order(hut, ["正方", "反方", "证据", "正驳", "反驳", "双方各有一条站得住。"])
        self.assertEqual([c.args[0] for c in self.sent], ["claude", "gpt", "gemini", "claude", "gpt", "muse"])
        self.assertIn("成品限 300 字", self.sent[-1].args[1])
        self.assertIn("复制本单总结", list(words(d.top)))
        self.assertIn("总结 · 完成", list(words(d.top)))
        book = books.lib.list()[0]
        self.assertEqual((book["kind"], book["title"]), ("debate", "论文该不该换题"))
        d.close()
        self.assertEqual(d.kind, "")
        hut.open_team()
        d.top.withdraw()
        self.assertIn("复制本单总结", list(words(d.top)))

    def test_reminder_is_shown_again_after_reopening(self):
        hut, books, _ = self.ready()
        hut.open_team()
        d = hut.team
        d.top.withdraw()
        d.editor.insert("1.0", "薄荷提示，汇报 20 字以内")
        self.run_order(hut, ["分工", "初稿", "通过", "薄荷" * 20])
        self.assertEqual(len(self.sent), 4)
        self.assertIn("汇报 40 字，超过 20", d.footer["text"])
        d.close()
        hut.open_team()
        d.top.withdraw()
        self.assertIn("汇报 40 字，超过 20", d.footer["text"])
        self.assertEqual(books.lib.list()[0]["check"], ["汇报 40 字，超过 20"])
        def press_team(label):
            next(b for b in d.body.winfo_children() if isinstance(b, tk.Button) and b["text"] == label).invoke()
        press_team("成果验收")
        with mock.patch.object(d, "copy") as copy:
            press_team("复制修订要求")
            self.assertIn("汇报 40 字，超过 20", copy.call_args.args[0])
        press_team("用量与费用")
        self.assertIn("复制用量", list(words(d.top)))
        press_team("流程与回复")
        press_team("打开书架")
        self.press(books.win, "成果验收")
        self.assertIn("需修改", books.win.content)
        self.fine(hut, "验收清单", books.win)
        self.assertEqual(len(self.sent), 4)

    def test_switching_kinds_keeps_what_was_typed(self):
        hut, books, _ = self.ready()
        books.books().own("甲", NOTES, 1)
        other = books.lib.own("乙", NOTES, 2)
        hut.open_team()
        d = hut.team
        d.top.withdraw()
        d.switch("quiz")
        self.assertIn("《乙》", d.draft)  # 默认挑最新的一本
        d.switch("quiz", next(k for k in books.lib.books if k != other["id"]))
        self.assertIn("《甲》", d.draft)
        d.switch("")
        self.assertEqual(d.draft, "")
        d.editor.insert("1.0", "我自己写的")
        d.switch("debate")
        d.switch("quiz")
        self.assertEqual(d.draft.strip(), "我自己写的")
        d.draft, d.editor = "", None
        d.switch("quiz")
        d.swap([("讲义.pdf", [("第 1 页", "薄荷")], "")])  # 选了资料，题目里写的书名要跟着换
        self.assertIn("《讲义》", d.draft)
        self.assertIn("[S1 第 1 页]", d.proposal(d.draft, True).sources["claude"])
        d.swap([])
        self.assertNotIn("《讲义》", d.draft)
        d.fields["keywords"].set("mint")
        d.change(page=3)
        d.set_query()  # 加入文献检索就回到普通任务
        self.assertEqual((d.kind, d.query), ("", "mint"))
        d.switch("debate")
        self.assertEqual((d.query, d.gemini), ("", False))
        d.running = True
        self.assertIn("团队正在忙", d.prepare("quiz"))
        d.running = False
        books.lib.books.clear()
        d.switch("quiz")
        with mock.patch.object(bridge, "inspect") as inspect:
            d.draft = "出题"
            d.editor = None
            d.start()
            inspect.assert_not_called()
        self.assertIn("先挑一本书", d.message)


if __name__ == "__main__":
    unittest.main()

