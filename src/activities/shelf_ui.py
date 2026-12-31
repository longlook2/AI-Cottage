"""书架窗口：左边书单，右边内容。放书、改名、导出、删除都在这里。"""
import ctypes
import os
import re
import time
from pathlib import Path
from tkinter import filedialog

from src.team import team_usage as usage
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.ui.nook_ui import WARN, Sheet
from src.activities.shelf import KIND, acceptance, finished, markdown, read_text, reminder, steps
from src.team.team_bridge import Stopped
from src.i18n.translations import date, language, tr
from src.ui.wharf import london

ROWS, PICKED = 8, "#4b3a59"
TINT = {"": "#ffb48f", "research": "#c8b4ff", "debate": "#ffada6", "quiz": MINT, "own": GOLD}


def documents():
    """「文档」可能被挪到别的盘，问 Windows。"""
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0 and buf.value:
        return Path(buf.value)
    return Path.home() / "Documents"


def filename(title):
    s = re.sub(r'[\\/:*?"<>|\x00-\x1f]', " ", title).strip(" .")
    return ("书 " + s if re.fullmatch(r"(?i)con|prn|aux|nul|com\d|lpt\d", s) else s)[:60] or "成果"


def pretty(text):
    """把 Markdown 记号换成好读的样子：[(文字, 是否加粗)…]。复制和导出仍是原文。"""
    out = []
    for line in text.split("\n"):
        line = re.sub(r"^(\s*)[*+-]\s+", r"\1· ", line)
        head = re.match(r"\s*#{1,6}\s+(.*)$", line)
        if head:
            out.append((head[1].replace("**", "") + "\n", True))
            continue
        for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", line)):
            if part:
                out.append((part, i % 2 == 1))
        out.append(("\n", False))
    return out


def slim(body):
    """一屏放得下就不留滚动条。"""
    bar = next(w for w in body.master.winfo_children() if w is not body)
    bar.pack(side="right", fill="y", before=body)
    body.update_idletasks()
    if len(body.get("1.0", "end")) < 1500:  # 长文肯定要滚，不必逐行量
        high = body.count("1.0", "end-1c", "update", "ypixels")
        high = high[0] if isinstance(high, tuple) else high or 0
        if high + 2 * int(str(body["pady"])) <= int(body.master.place_info()["height"]):
            bar.pack_forget()


class ShelfSheet(Sheet):
    title, W, H = "成果书架", 700, 610

    def __init__(self, part):
        self.lib, self.book, self.page, self.tab = part.books(), None, 0, 0
        self.adding = self.renaming = False
        self.new, self.drawn = set(), (None, "")
        super().__init__(part)
        self.top.bind("<Escape>", lambda e: self.back())
        self.cv.bind("<MouseWheel>", lambda e: self.turn(-1 if e.delta > 0 else 1) if e.x < self.a.px(250) else None)

    # ----- 去留 -----

    def back(self):
        if self.renaming or self.adding:
            self.renaming = self.adding = False
            self.part.halt()
            return self.say("")
        self.close()

    def close(self):
        if self.adding and self.value("paste") and not self.ask("这份还没存进书架，关掉就没了。要关吗？"):
            return
        self.part.halt()
        super().close()

    def arrived(self, key=None):
        """窗口打开，或开着的时候又来了一本。"""
        new = self.lib.seen()
        self.new |= set(new)
        if key or new and not (self.adding or self.renaming):
            self.pick(key or new[-1])
        else:
            self.draw()

    def rows(self):
        return self.lib.list(self.value("find"))

    def pick(self, key):
        if key not in self.lib.books:
            return self.say("这本书已经不在书架上了。")
        if self.book != key:
            self.tab = 0
        self.book, self.adding, self.renaming = key, False, False
        self.new.discard(key)
        order = [b["id"] for b in self.rows()]
        if key not in order:  # 正在搜索别的，先清掉搜索词
            self.clear("find")
            order = [b["id"] for b in self.rows()]
        self.page = order.index(key) // ROWS
        self.say("")

    def turn(self, step):
        last = max(0, (len(self.rows()) - 1) // ROWS)
        page = max(0, min(last, self.page + step))
        if page != self.page:
            self.page = page
            self.draw()

    # ----- 画 -----

    def paint(self):
        lib = self.lib
        self.head("成果书架", f"{len(lib.books)} 本" + (f"，另有 {lib.bad} 本打不开" if lib.bad else ""))
        self.text(17, 67, "搜全文", 12, SOFT, width=47)
        find = self.entry("find", 66, 52, 181, 30, 40)
        if not getattr(find, "hooked", False):
            find.hooked = True
            find.bind("<KeyRelease>", lambda e: self.search())
        rows = self.rows()
        self.page = min(self.page, max(0, (len(rows) - 1) // ROWS))
        for i, b in enumerate(rows[self.page * ROWS:self.page * ROWS + ROWS]):
            y, on = 94 + 51 * i, b["id"] == self.book and not self.adding
            self.rect(17, y, 230, 46, PICKED if on else CARD)
            self.rect(17, y, 3, 46, TINT[b["kind"]])
            self.text(29, y + 15, b["title"], 13, TEXT if on else "#eadfe9", on, width=208, own=True)
            self.text(29, y + 34, f"{KIND[b['kind']]} · {self.when(b)}", 11, SOFT)
            if b["id"] in self.new:
                self.text(239, y + 34, "新", 11, GOLD, True, anchor="e")
            self.click(17, y, 230, 46, lambda k=b["id"]: self.pick(k))
        if not rows:
            self.wrap(29, 118, "没有找到。换个词试试。" if lib.books else "书架还空着。", 200, 13, SOFT)
        if len(rows) > ROWS:
            self.button(17, 506, 52, "‹", lambda: self.turn(-1), off=not self.page)
            self.text(132, 520, f"{self.page + 1} / {(len(rows) - 1) // ROWS + 1}", 12, SOFT, anchor="center")
            self.button(195, 506, 52, "›", lambda: self.turn(1), off=(self.page + 1) * ROWS >= len(rows))
        self.button(17, 543, 230, "放一本书", self.add, on=self.adding, h=32)
        if self.adding:
            self.paint_add()
        elif self.book in lib.books:
            self.paint_book(lib.books[self.book])
        else:
            y = self.wrap(279, 150, "团队协作每做完一单，会自动收进这里：最终成品、每一步原文、用量和费用都在。", 380, 14, TEXT)
            self.wrap(279, y + 10, "也可以点「放一本书」，把笔记或课件放进来，拿去抽问。", 380, 13, SOFT)
        self.text(17, 594, self.message or "只加密存在这台电脑的当前账户里。换电脑前请先导出。", 12, GOLD if self.message else SOFT, width=666)

    def when(self, b):
        t, year = london(b["at"]), london(time.time()).year
        if language(self.a) == "zh":
            return f"{t.month}月{t.day}日" if t.year == year else f"{t.year}年{t.month}月{t.day}日"
        return date(self.a, t.month, t.day) + ("" if t.year == year else f" {t.year}")

    def paint_book(self, b):
        own = b["kind"] == "own"
        if self.renaming:
            self.entry("rename", 262, 52, 281, 30, 40, enter=self.renamed)
            self.button(551, 53, 62, "改好了", self.renamed, on=True)
            self.button(621, 53, 62, "取消", self.back)
        else:
            self.text(262, 67, b["title"], 16, TEXT, True, width=421, own=True)
        t, cost = london(b["at"]), "" if own else usage.fee(b["usage"]) if b["usage"] else "没有用量记录"
        self.text(262, 95, f"{KIND[b['kind']]} · {t.strftime('%Y-%m-%d %H:%M')}" + (f" · {len(b['text'])} 字" if own else f" · {len(b['replies'])} 步 · {cost}"),
                  12, SOFT, width=421)
        tabs = ("正文",) if own else ("成品", "每一步", "用量和费用", "成果验收")
        for i, s in enumerate(tabs):
            self.button(262 + 96 * i, 110, 90, s, lambda i=i: self.show(i), on=self.tab == i)
        y = 147
        if not self.tab and b.get("check"):
            y = self.wrap(262, y + 9, self.reminders(b["check"]), 421, 12, WARN, limit=3) - 7
        key = b["id"], self.tab, len(b.get("check", ()))
        if self.drawn[0] == key:  # 长书只在换页时排一次，搜索打字才不卡
            self.box("body", 262, y, 421, 526 - y, self.drawn[1], readonly=True)
        else:
            say = lambda s: tr(self.a, s)
            self.content = (lambda b: finished(b, say), lambda b: steps(b, say), lambda b: "\n".join(map(say, usage.details(b["usage"]).split("\n"))), lambda b: acceptance(b, language(self.a)))[self.tab](b)
            self.fill_body(key, y)
        self.button(262, 545, 62, "复制", self.copied)
        self.button(332, 545, 84, "导出 .md", self.export)
        self.button(424, 545, 62, "改名", self.rename)
        self.button(494, 545, 110, "拿去抽问", self.practise, on=True)
        self.button(621, 545, 62, "删除", self.remove)

    def fill_body(self, key, y):
        rows = pretty(self.content)
        shown = "".join(s for s, _ in rows).rstrip("\n")
        self.drawn = key, shown
        body = self.box("body", 262, y, 421, 526 - y, shown, readonly=True)
        body.yview_moveto(0)
        body.tag_configure("bold", font=self.a.font(13, True), foreground="#ffe6c4")
        body.tag_configure("head", foreground=GOLD, font=self.a.font(13, True))
        at, spans = 0, []
        for s, b in rows:
            if b:
                spans += [f"1.0+{at}c", f"1.0+{at + len(s)}c"]
            at += len(s)
        if spans:
            body.tag_add("bold", *spans[:2000])
        for i, s in enumerate(shown.split("\n")[:4000], 1):
            if re.fullmatch(r"【.{1,60}】", s) or self.tab == 1 and re.match(r"(?:Claude|Codex|Muse|Gemini) · .{2,40}$", s):
                body.tag_add("head", f"{i}.0", f"{i}.end")
        slim(body)

    def paint_add(self):
        self.text(262, 67, "放一本书", 16, TEXT, True)
        self.text(262, 93, "粘贴文字，或选 .txt、.md、.pdf。不派单，不联网。", 12, SOFT)
        self.text(262, 123, "书名", 12, SOFT)
        self.entry("name", 297, 108, 386, 30, 40)
        self.box("paste", 262, 146, 421, 338, "")
        busy = bool(self.part.job)
        self.button(262, 492, 96, "停止读取" if busy else "选文件…", self.stop if busy else self.choose)
        self.text(370, 506, "PDF 页码", 12, SOFT)
        self.entry("pages", 426, 491, 70, 30, 11)
        self.text(505, 506, "如 2-8，空着读全部，最多 80 页", 11, SOFT, width=178)
        self.button(262, 545, 200, "存进书架", self.store, on=True, off=busy, h=30)
        self.button(470, 545, 96, "取消", self.back, h=30)

    # ----- 看书 -----

    def reminders(self, rows):
        code = language(self.a)
        return "提醒：" + "；".join(rows) + "。" if code == "zh" else reminder(code, "\n".join(rows)).replace("\n", " / ")

    def search(self):
        self.page = 0
        self.draw()

    def show(self, tab):
        self.tab = tab
        self.say("")

    def copied(self):
        self.copy(self.content)
        self.say("已复制这一页。")

    def export(self):
        b = self.lib.books[self.book]
        folder = documents() / "AI Cottage Exports"
        made = not folder.exists()
        try:
            folder.mkdir(parents=True, exist_ok=True)
        except OSError:
            made = False
        path = filedialog.asksaveasfilename(parent=self.top, title=tr(self.a, "导出这本书"), initialdir=str(folder), initialfile=filename(b["title"]) + ".md",
                                            defaultextension=".md", filetypes=[("Markdown", "*.md")])
        if not path:
            if made:  # 没导出就不留一个空文件夹
                try:
                    folder.rmdir()
                except OSError:
                    pass
            return self.say("没有导出。")
        try:
            say = lambda s: tr(self.a, s)
            text = f"# {say('成果验收')}\n\n" + acceptance(b, language(self.a)) if self.tab == 3 else markdown(b, self.tab == 1, say, language(self.a))
            Path(path).write_text(text, encoding="utf-8")
        except OSError:
            return self.say("写不进那个位置，换个文件夹再试。")
        name = {1:'每一步原文',3:'成果验收'}.get(self.tab,'成品')
        self.say(f"已导出{name}：{os.path.basename(path)}")

    def rename(self):
        self.renaming = True
        self.say("")
        e = self.fields["rename"]
        e.delete(0, "end")
        e.insert(0, self.lib.books[self.book]["title"][:40])
        e.select_range(0, "end")
        e.focus_set()

    def renamed(self):
        name = self.value("rename")
        if not name:
            return self.say("书名不能空着。")
        try:
            self.lib.rename(self.book, name)
        except (OSError, Stopped):
            return self.say("没存上，请检查文件夹权限。")
        self.renaming = False
        self.pick(self.book)

    def practise(self):
        quiz = self.a.nook.get("quiz")
        if not quiz:
            return self.say("抽问暂时打不开。")
        self.a.nook_try("quiz open", lambda: quiz.open(book=self.book))

    def remove(self):
        b, quiz = self.lib.books[self.book], self.a.nook.get("quiz")
        if not self.ask(f"删掉《{b['title']}》？", "删了找不回来。它的抽问卡和练习记录也一起删。\n要留一份的话，先点「导出 .md」。"):
            return
        order = [x["id"] for x in self.rows()]
        try:
            self.lib.remove(self.book)
        except (OSError, Stopped):
            return self.say("没删掉，请检查文件夹权限。")
        if quiz:
            self.a.nook_try("quiz forget", lambda: quiz.forget(b["id"]))
        i = order.index(b["id"]) if b["id"] in order else 0
        order = [k for k in order if k in self.lib.books]
        self.book = order[min(i, len(order) - 1)] if order else None
        self.tab = 0
        self.say(f"已删除《{b['title'][:20]}》。")

    # ----- 放书 -----

    def add(self):
        self.adding, self.renaming = True, False
        self.say("")
        self.fields["paste"].body.focus_set()

    def fill(self, name, text, note=""):
        """先放进输入框给主人看一眼，点了「存进书架」才算数。"""
        if not self.alive() or not self.adding:
            return
        body = self.fields["paste"].body
        body.delete("1.0", "end")
        body.insert("1.0", text)
        if not self.value("name"):
            self.fields["name"].insert(0, Path(name).stem[:40])
        self.say(f"读好了，{len(text)} 字。" + (note + "。" if note else "") + "看一眼，再点「存进书架」。")

    def choose(self):
        path = filedialog.askopenfilename(parent=self.top, title=tr(self.a, "选一份文件"), filetypes=[(tr(self.a, "笔记和课件"), "*.txt *.md *.pdf"), (tr(self.a, "所有文件"), "*.*")])
        if not path:
            return
        if self.value("paste") and not self.ask("框里已经有内容，换成这个文件吗？"):
            return
        if path.lower().endswith(".pdf"):
            self.part.read(path, self.value("pages"), self.read)
            return self.say("正在这台电脑上读 PDF，扫描页会慢一点…")
        try:
            self.fill(os.path.basename(path), read_text(path))
        except Stopped as e:
            self.say(str(e))
        except OSError:
            self.say("打不开这个文件。")

    def read(self, result, error):
        if not self.alive():
            return
        if error:
            return self.say(error)
        self.fill(*result)

    def stop(self):
        self.part.halt()
        self.say("已停止读取。")

    def store(self):
        try:
            b = self.lib.own(self.value("name"), self.value("paste"), time.time())
        except Stopped as e:
            return self.say(str(e))
        except OSError:
            return self.say("没存上，请检查磁盘空间和文件夹权限。")
        self.clear("name")
        self.clear("paste")
        self.clear("pages")
        self.pick(b["id"])
        self.say("放好了。可以拿去抽问。")
