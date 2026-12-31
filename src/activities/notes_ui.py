"""便条板的窗口：上面写，下面看便条和回复。"""
import time

from src.residents import reply
from src.residents.banter import COLORS, NAMES
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.ui.nook_ui import WARN, Sheet
from src.i18n.translations import tr
from src.activities.notes import CORK, LIMIT

PLACES = (("all", "大家"), *NAMES.items())
TOP, END = 172, 556  # 便条从哪儿画到哪儿


class Board(Sheet):
    title, W, H = "便条板", 528, 604

    def __init__(self, part):
        self.to, self.page, self.sure = "all", 0, None
        super().__init__(part)
        self.fields["note"].focus_set()

    def send(self):
        n = self.part.post(self.value("note"), self.to)
        if not n:
            return self.say("先写点什么，再贴上去。")
        self.clear("note")
        self.page, self.sure = 0, None
        self.say("没存上，过一会儿再试一次。" if self.part.store.failed else "")

    def pick(self, to):
        self.to = to
        self.draw()

    def turn(self, step):
        self.page, self.sure = self.page + step, None
        self.draw()

    def tear(self, n):
        """撕掉就没了，要点两下。"""
        if self.sure is not n:
            self.sure = n
            return self.draw()
        self.sure = None
        self.part.tear(n)

    def words(self, n):
        """小人贴的跟着界面语言走，主人写的原样。"""
        return n["text"] if n["by"] == "owner" else tr(self.a, n["text"])

    def height(self, n, now):
        rows = len(self.lines(self.words(n), self.W - 130, 14)) * 21 + 34
        for who, s, _ in n["replies"]:
            rows += len(self.lines(tr(self.a, s), self.W - 150, 13)) * 20 + 4
        return rows + (22 if self.part.status(n, now) else 0) + 8

    def pages(self, now):
        """每页能放下几张就放几张，新的在前。"""
        out, y = [[]], TOP
        for n in reversed(self.part.notes):
            h = self.height(n, now)
            if out[-1] and y + h > END:
                out.append([])
                y = TOP
            out[-1].append((n, y, h))
            y += h + 8
        return out

    def paint(self):
        now, part = time.time(), self.part
        if self.a.root.state() != "iconic":
            part.read()
        self.head("便条板", f"{len(part.notes)} 张便条" if part.notes else "写一句，他们空了就来看")
        self.entry("note", 17, 52, self.W - 126, limit=LIMIT, enter=self.send)
        self.button(self.W - 99, 52, 82, "贴上去", self.send, h=32)
        self.text(17, 104, "写给", 12, SOFT, width=33)
        x = 52
        for key, name in PLACES:
            self.button(x, 90, 74, name, lambda k=key: self.pick(k), on=key == self.to)
            x += 80
        self.text(17, 138, self.message or ("小人会走到秘书室看便条，再回你一两句。" if not part.store.failed else "刚才没存上，正在重试。"), 12,
                  WARN if self.message or part.store.failed else SOFT, width=self.W - 34)
        pages = self.pages(now)
        self.page = max(0, min(self.page, len(pages) - 1))
        if not part.notes:
            self.text(self.W / 2, 320, "板上还空着", 16, GOLD, True, anchor="center")
            self.text(self.W / 2, 350, "随便写点什么，今天过得怎么样也行。", 13, SOFT, anchor="center")
        for n, y, h in pages[self.page]:
            self.card(n, y, h, now)
        if len(pages) > 1:
            self.button(17, 566, 70, "‹ 较新", lambda: self.turn(-1), off=not self.page)
            self.button(self.W - 87, 566, 70, "较早 ›", lambda: self.turn(1), off=self.page + 1 >= len(pages))
            self.text(self.W / 2, 580, f"{self.page + 1} / {len(pages)}", 12, SOFT, anchor="center")

    def card(self, n, y, h, now):
        mine = n["by"] == "owner"
        color = CORK if mine and n["to"] == "all" else COLORS[n["to"] if mine else n["by"]]
        self.rect(17, y, self.W - 34, h, CARD)
        self.rect(17, y, 4, h, color)
        who = "写给 " + dict(PLACES)[n["to"]] if mine else "Muse 的早报" if n["kind"] == "morning" else NAMES[n["by"]] + " 留的条"
        self.text(32, y + 16, who, 12, color, True)
        self.text(max(120 if mine else 142, 44 + self.wide(who, 12, True)), y + 16, reply.when(n["at"], now), 11, SOFT)
        sure = self.sure is n
        self.button(self.W - (110 if sure else 78), y + 6, 84 if sure else 52, "确定撕掉" if sure else "撕掉", lambda: self.tear(n), h=22)
        at = self.wrap(32, y + 42, self.words(n), self.W - 130, 14, TEXT, own=True) + 2
        for w, s, _ in n["replies"]:
            self.text(32, at, NAMES[w], 12, COLORS[w], True)
            at = self.wrap(88, at, s, self.W - 150, 13, TEXT) + 4
        status = self.part.status(n, now)
        if status:
            self.text(32, at, status, 12, MINT, width=self.W - 90)
