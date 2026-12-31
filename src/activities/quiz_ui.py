"""抽问窗口：先想，再看答案，然后自己打分。空格和 1、2、3 都能用。"""
import time
import tkinter as tk

from src.life import cards
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.ui.nook_ui import WARN, Sheet
from src.activities.quiz import ROUND
from src.activities.shelf import KIND
from src.activities.shelf_ui import slim
from src.i18n.translations import book_name, tr

ROWS = 7


def short(q):
    """小结里提到一张卡时用的短名。"""
    return q[:q.index("」") + 1] if q.startswith("「") and "」" in q else f"「{q[:14]}{'…' if len(q) > 14 else ''}」"


def closing(first, cards_, left):
    """Muse 的小结。本地拼，不调模型。first 是每张卡第一次的自评。"""
    lost = [c for (k, c) in cards_ if first.get(k) == cards.FORGOT]
    soso = sum(r == cards.SOSO for r in first.values())
    good = sum(r == cards.GOOD for r in first.values())
    if good == len(first):
        say = f"主人，这轮 {good} 张全记得。"
    else:
        say = f"主人，这轮练了 {len(first)} 张，{good} 张记得。"
    if lost:
        again = any(c["wrong"] > 1 for c in lost)
        say += "".join(short(c["q"]) for c in lost[:3]) + (f"等 {len(lost)} 张" if len(lost) > 3 else "") + ("又忘了" if again else "忘了") + "，明天我再拿出来问。"
    if soso:
        say += f"还有 {soso} 张模糊的，也放到明天。" if lost else f"{soso} 张还模糊，明天再问一次。"
    return say + (f"剩下 {left} 张，想练随时叫我。" if left else "")


class QuizSheet(Sheet):
    title, W, H = "考前抽问", 560, 560

    def ask_for(self, c):
        """题面。只有小屋自己拼的「某某」讲的是什么？跟着界面语言走，别的原样。"""
        return tr(self.a, c["q"]) if c["q"].endswith("」讲的是什么？") else c["q"]

    def __init__(self, part):
        self.view, self.page = "home", 0
        self.line, self.at, self.shown, self.first, self.round, self.left, self.now = [], 0, False, {}, [], 0, None
        super().__init__(part)
        for keys, fn in ((("<space>", "<Return>"), self.reveal), (("1", "<KP_1>"), lambda: self.score(cards.GOOD)),
                         (("2", "<KP_2>"), lambda: self.score(cards.SOSO)), (("3", "<KP_3>"), lambda: self.score(cards.FORGOT))):
            for k in keys:
                self.top.bind(k, lambda e, fn=fn: self.key(e, fn))
        self.top.bind("<Escape>", lambda e: self.close() if self.view == "home" else self.go("home"))
        self.message = part.deck.error
        self.draw()
        self.top.focus_set()

    def key(self, event, fn):
        """用 Tab 走到按钮上时，空格和回车只按那个按钮，不再同时翻卡。"""
        if not (isinstance(event.widget, tk.Button) and event.keysym in ("space", "Return")):
            fn()

    def calm(self):
        """换了一页，按钮的意思也变了。焦点收回窗口，免得接着按空格就替你打了分。别的窗口在用时不抢。"""
        if str(self.top.tk.call("focus")).startswith(str(self.top)):
            self.top.focus_set()

    def go(self, view, message=""):
        self.view = view
        self.say(message)
        self.calm()

    # ----- 一轮 -----

    def start(self, mode, book=None):
        rows, total = self.part.pick(mode, book)
        self.mode, self.book = mode, book
        if not rows:
            return self.go("empty" if mode == "book" else "home")
        self.round, self.left = rows, total - len(rows)
        self.line, self.at, self.first = list(rows), 0, {}
        self.shown = False
        self.go("card")
        self.top.focus_set()

    def reveal(self):
        if self.view == "card" and not self.shown:
            self.shown = True
            self.draw()
            self.calm()

    def score(self, result):
        if self.view != "card" or not self.shown:
            return
        key, card = self.line[self.at]
        again = key in self.first
        ok = self.part.rate(key, card, result)
        self.first.setdefault(key, result)
        if result == cards.FORGOT and not again:  # 忘了的这一轮末尾再来一次，只加一次
            self.line.append((key, card))
        self.at += 1
        self.shown = False
        self.view = "card" if self.at < len(self.line) else "end"
        self.say("" if ok else "这次的记录没存上，请检查磁盘空间。")
        self.calm()

    def drop(self, book):
        """书删了。正练着它的卡就停下，不然一打分又存回来。"""
        if any(c["book"] == book for _, c in self.line):
            self.line, self.round, self.first, self.left = [], [], {}, 0
            return self.go("home", "这本书删了，这一轮先停。")
        self.draw()

    def quit(self):
        """中途停下。已经打过分的都存好了。"""
        self.go("end" if self.first else "home")

    # ----- 画 -----

    def paint(self):
        getattr(self, "paint_" + self.view)()

    def foot(self, hint):
        self.text(17, 540, self.message or hint, 12, GOLD if self.message else SOFT, width=526)

    def paint_home(self):
        part, deck, now = self.part, self.part.deck, time.time()
        today, due, weak = cards.day(now), part.due(now), len(deck.weak())
        self.head("考前抽问", f"练过 {sum(bool(c['seen']) for c in deck.cards.values())} 张")
        coming = sorted(c["due"] for c in deck.cards.values() if c["due"] > today)
        if due:
            first = f"{due} 张到日子了。" + (f"一轮先练 {ROUND} 张。" if due > ROUND else "")
        elif coming:
            _, m, d = coming[0].split("-")
            first = f"今天没有到日子的。下一批是 {int(m)}月{int(d)}日，{coming.count(coming[0])} 张。"
        else:
            first = "练过的卡会隔 1、3、7、14、30 天再来问一次。"
        rows = (("今天该复习", first, "开始", lambda: self.start("due"), not due),
                ("挑一本书", "把书里的「词：解释」和问答拆成卡，马上能练。免费。", "去挑", lambda: self.go("pick"), False),
                ("只练常错", f"{weak} 张忘过，还没连着记住三次。" if weak else "还没有常错的卡。", "开始", lambda: self.start("weak"), not weak))
        for i, (name, note, word, fn, off) in enumerate(rows):
            y = 60 + 92 * i
            self.rect(17, y, 526, 80, CARD)
            self.rect(17, y, 4, 80, (MINT, GOLD, WARN)[i])
            self.text(38, y + 27, name, 16, TEXT, True)
            self.text(38, y + 54, note, 13, SOFT, width=376)
            self.button(431, y + 23, 96, word, fn, on=not off and i == 0, off=off, h=34)
        self.rect(17, 350, 526, 122, CARD)
        self.text(38, 377, "想要更难的题", 15, TEXT, True)
        self.wrap(38, 404, "请 Claude 看着书出题，Codex 再逐题追问。最多 2 次请求，会用套餐额度，每次都先问你，你同意才开始。", 376, 13, SOFT)
        self.button(431, 394, 96, "去出题", lambda: self.order(), h=34)
        self.foot("卡片和记录只加密存在这台电脑上。")

    def paint_pick(self):
        rows = self.part.sources()
        self.head("挑一本书", f"{len(rows)} 本")
        if not rows:
            y = self.wrap(38, 110, "书架还空着。团队做完一单会自动上架，也可以自己放一份笔记或课件。", 470, 14)
            self.button(38, y + 10, 130, "去书架放一本", self.shelf, on=True, h=32)
        self.page = min(self.page, max(0, (len(rows) - 1) // ROWS))
        for i, (key, title, kind) in enumerate(rows[self.page * ROWS:self.page * ROWS + ROWS]):
            y, pile = 54 + 60 * i, self.part.pile(key)
            done = sum(bool(c["seen"]) for _, c in pile)
            self.rect(17, y, 526, 54, CARD)
            self.text(31, y + 18, title, 14, TEXT, True, width=290, own=True)
            self.text(31, y + 39, f"{kind} · " + (f"{len(pile)} 张卡" + (f"，练过 {done} 张" if done else "") if pile else "没拆出现成的卡"), 12, SOFT, width=290)
            if kind != KIND["quiz"]:
                self.button(332, y + 12, 112, "请 Claude 出题", lambda k=key: self.order(k), h=30)
            self.button(454, y + 12, 76, "练习", lambda k=key: self.start("book", k), on=bool(pile), off=not pile, h=30)
        self.button(17, 490, 90, "‹ 回首页", lambda: self.go("home"))
        if len(rows) > ROWS:
            last = (len(rows) - 1) // ROWS
            self.button(371, 490, 52, "‹", lambda: self.turn(-1), off=not self.page)
            self.text(457, 504, f"{self.page + 1} / {last + 1}", 12, SOFT, anchor="center")
            self.button(491, 490, 52, "›", lambda: self.turn(1), off=self.page == last)
        self.foot("「请 Claude 出题」会用团队额度，另外确认。其余都免费。")

    def turn(self, step):
        self.page += step
        self.draw()

    def paint_empty(self):
        b = self.part.shelf().get(self.book)
        self.head("考前抽问")
        self.rect(17, 60, 526, 246, CARD)
        self.text(38, 92, book_name(self.a, b["title"]) if b else "《这本书》", 15, GOLD, True, width=480, own=bool(b))
        y = self.wrap(38, 124, "没有拆出现成的卡。", 480, 15, TEXT, True)
        y = self.wrap(38, y + 8, "免费拆卡只认两种写法。一种是加粗的词后面跟着解释，另一种是先写「问：」、下一行写「答：」。这本书里没有。", 480, 13, SOFT)
        y = self.wrap(38, y + 6, "可以请 Claude 看着这本书出题，Codex 再追问。最多 2 次请求，会用套餐额度，先确认再开始。", 480, 13, SOFT)
        self.button(38, 260, 210, "请 Claude 出题、Codex 追问", lambda: self.order(self.book), on=True, h=32)
        self.button(258, 260, 90, "换一本", lambda: self.go("pick"), h=32)
        self.button(17, 490, 90, "‹ 回首页", lambda: self.go("home"))
        self.foot("")

    def paint_card(self):
        key, c = self.line[self.at]
        again = key in self.first
        self.head("考前抽问", f"第 {self.at + 1} 张，共 {len(self.line)} 张")
        self.rect(17, 50, 526, 4, CARD)
        self.rect(17, 50, 526 * self.at / len(self.line), 4, MINT)
        note = "再来一次" if again else f"忘过 {c['wrong']} 次" if c["wrong"] else "" if c["seen"] else "新卡"
        self.text(17, 76, book_name(self.a, c["title"]) + (" · " + tr(self.a, note) if note else ""), 12, WARN if again or c["wrong"] else SOFT, width=526, own=True)
        q = self.ask_for(c)
        size = 19 if len(q) <= 60 else 15
        y = self.wrap(17, 112, q, 526, size, TEXT, True, limit=7, gap=9, own=True)
        if not self.shown:
            self.wrap(17, y + 14, "先在心里答一遍。", 500, 13, SOFT)
            self.button(17, 432, 526, "看答案（空格）", self.reveal, on=True, h=42)
        else:
            top = max(y + 2, 170)
            heads = [tr(self.a, h) for h in ("出处", "Codex 追问", "Codex 提醒")]
            more = zip(heads, (c["src"], c["ask"], c["doubt"]))
            content = c["a"] + "".join(f"\n\n{h}　{s}" for h, s in more if s)
            body = self.box("answer", 17, top, 526, 418 - top, content, readonly=True, size=15)
            for h, color in zip(heads, (GOLD, MINT, WARN)):
                body.tag_configure(h, foreground=color, font=self.a.font(13, True))
                if at := body.search("\n" + h + "　", "1.0", "end"):
                    body.tag_add(h, f"{at} +1c", f"{at} +{1 + len(h)}c")
            slim(body)
            today = cards.day(time.time())
            for i, word in enumerate((cards.GOOD, cards.SOSO, cards.FORGOT)):
                self.button(17 + 179 * i, 432, 168, f"{i + 1}  {tr(self.a, word)}", lambda w=word: self.score(w), on=i == 0, h=42)
                trial = dict(c)
                cards.rate(trial, word, today)
                days = cards.DAYS[trial["stage"] - 1] if word == cards.GOOD else 1
                hint = "这轮末尾再来一次" if word == cards.FORGOT and not again else "明天再问" if days == 1 else f"{days} 天后再问"
                self.text(101 + 179 * i, 487, hint, 12, SOFT, anchor="center")
        self.button(453, 526, 90, "先到这里", self.quit)
        self.text(17, 540, self.message or ("空格看答案。" if not self.shown else "按 1、2、3 自评。"), 12, GOLD if self.message else SOFT, width=420)

    def paint_end(self):
        done = [(k, c) for k, c in self.round if k in self.first]
        self.head("这一轮练完了")
        self.rect(17, 60, 526, 132, CARD)
        self.cv.create_image(self.a.px(36), self.a.px(80), image=self.a.avatar("muse"), anchor="nw", tags="page")
        self.text(92, 86, "Muse", 14, "#c8b4ff", True)
        left = self.left + len(self.round) - len(done)
        self.wrap(92, 116, closing(self.first, done, left), 430, 15, TEXT, limit=4)
        n = [sum(r == w for r in self.first.values()) for w in (cards.GOOD, cards.SOSO, cards.FORGOT)]
        for i, (w, c) in enumerate(((cards.GOOD, MINT), (cards.SOSO, GOLD), (cards.FORGOT, WARN))):
            self.rect(17 + 179 * i, 206, 168, 72, CARD)
            self.text(101 + 179 * i, 229, str(n[i]), 22, c, True, anchor="center")
            self.text(101 + 179 * i, 259, w, 12, SOFT, anchor="center")
        lost = [r for r in done if self.first[r[0]] != cards.GOOD]
        for i, (k, c) in enumerate(lost[:6]):
            self.text(17, 308 + 27 * i, self.first[k], 12, WARN if self.first[k] == cards.FORGOT else GOLD, True, width=36)
            self.text(56, 308 + 27 * i, self.ask_for(c), 13, TEXT, width=487, own=True)
        if len(lost) > 6:
            self.text(56, 470, f"还有 {len(lost) - 6} 张", 12, SOFT)
        self.button(17, 484, 168, "回首页", lambda: self.go("home"), h=36)
        self.button(196, 484, 168, "再练没记住的", lambda: self.repeat(lost), off=not lost, on=bool(lost), h=36)
        self.button(375, 484, 168, "再来一轮", lambda: self.start(self.mode, self.book), off=not left, h=36)
        self.foot("")

    def repeat(self, rows):
        self.round, self.line, self.left, self.at, self.first, self.shown = rows, list(rows), 0, 0, {}, False
        self.go("card")

    # ----- 去别处 -----

    def order(self, book=None):
        why = self.part.order(book)
        if why:
            self.say(why)

    def shelf(self):
        part = self.a.nook.get("shelf")
        if part:
            self.a.nook_open(part)
