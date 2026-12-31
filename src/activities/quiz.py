"""考前抽问：把书拆成问答卡，自己练，记住常错的。"""
import time
from pathlib import Path

from src.art import art
from src.life import cards
from src.ui import pocket
from src.ui.chat_ui import MINT
from src.core.nook import Part
from src.activities.shelf import KIND, about, source
from src.ui.wharf import london

ROUND = 20           # 一轮最多这么多张，多了会累
SAY = 1800           # 每天提一次，挂半小时就收
HOURS = range(8, 23)  # 伦敦时间，夜里不提


def box(up):
    """Codex 书架上的小卡片盒。有该复习的，就从盒里露出一张卡。"""
    p = art.Pixels(9, 12)
    if up:
        p.rect(2, 0, 6, 8, "#5b4632")
        p.rect(3, 1, 4, 7, "#fff6dc")
        p.rect(4, 2, 2, 1, "#e0705f")
        p.rect(4, 4, 2, 1, "#8b9fb0")
    else:
        p.rect(3, 4, 5, 3, "#d9cfb4")
    p.rect(0, 5, 9, 7, "#3c2a35")
    p.rect(1, 6, 7, 5, "#d97a55")
    p.rect(1, 6, 7, 1, "#f2a578")
    p.rect(3, 8, 3, 2, "#ffe9b8")
    return p


class Quiz(Part):
    key, label = "quiz", "考前抽问"
    spots = (("quiz", 83, 12, 29, 17, "考前抽问"),)

    def __init__(self, app):
        super().__init__(app)
        self.deck, self.since, self.cut, self.count = None, 0, {}, (None, 0)

    def load(self):
        if self.deck is None:
            self.deck = cards.Deck(Path(self.a.home) / "team_private" / "books")
        return self.deck

    def tick(self, now):
        self.load()

    def due(self, now):
        """今天该复习几张。只在记录变了或跨天时重算。"""
        if self.deck is None:
            return 0
        mark = cards.day(now), self.deck.version
        if self.count[0] != mark:
            self.count = mark, len(self.deck.due(mark[0]))
        return self.count[1]

    def items(self, now):
        up = bool(self.due(now))
        return [("quiz", up, lambda: box(up), 103, 16, "studio")]

    def news(self, now):
        """每天最多提一次。没用过抽问就没有到日子的卡，自然不提。"""
        n = self.due(now)
        if not n or self.win or london(now).hour not in HOURS or self.a.root.state() == "iconic" or pocket.reminder(self.a, now):
            return None
        today = cards.day(now)
        if self.deck.told != today:
            self.deck.told, self.since = today, now
            self.save()
        if now - self.since > SAY:
            return None
        return "抽问", MINT, self.open, f"有 {n} 张卡今天该复习了", False

    def save(self):
        """存不上不耽误练，窗口里会说。"""
        try:
            self.deck.save()
            return True
        except Exception:
            return False

    # ----- 卡片从哪来 -----

    def shelf(self):
        part = self.a.nook.get("shelf")
        return part.books().books if part else {}

    def pile(self, book):
        """一本书的全部卡：[(编号, 卡)…]。练过的用记录里那张，没练过的现拆。"""
        deck, b = self.load(), self.shelf().get(book)
        if b and book not in self.cut:
            self.cut[book] = cards.split(source(b))
        got = {}
        for c in self.cut.get(book, ()) if b else ():
            k = cards.mark(book, c["q"])
            got[k] = deck.cards.get(k) or deck.blank(book, b["title"], c)
        for k, c in deck.cards.items():
            if c["book"] == book:
                got.setdefault(k, c)
        return list(got.items())

    def sources(self):
        """能抽问的书 [(编号, 书名, 类型)…]。只出了题、还没上架的那单也算。"""
        rows = [(b["id"], b["title"], KIND[b["kind"]]) for b in sorted(self.shelf().values(), key=lambda b: -b["at"])]
        have = {r[0] for r in rows}
        loose = {c["book"]: c["title"] for c in self.load().cards.values() if c["book"] not in have}
        return [(k, t, "抽问题") for k, t in loose.items()] + rows

    def pick(self, mode, book=None, now=None):
        """凑一轮。返回 [(编号, 卡)…]。"""
        deck, today = self.load(), cards.day(now or time.time())
        if mode == "due":
            keys = deck.due(today)
        elif mode == "weak":
            keys = deck.weak()
        else:
            rows = self.pile(book)
            # 到日子的先来，然后是没练过的，最近刚记住的排最后
            rows.sort(key=lambda r: (0, r[1]["due"]) if r[1]["seen"] and r[1]["due"] <= today else (2, r[1]["due"]) if r[1]["seen"] else (1, ""))
            return rows[:ROUND], len(rows)
        return [(k, deck.cards[k]) for k in keys[:ROUND]], len(keys)

    def rate(self, key, card, result, now=None):
        now = now or time.time()
        cards.rate(card, result, cards.day(now))
        self.deck.cards[key] = card
        self.deck.log.append([round(now), card["book"], result])
        return self.save()

    # ----- 别的部件会用 -----

    def receive(self, ticket):
        """团队出好的题先存下来，追问没等到也能练。"""
        from src.activities.shelf import ident
        deck, book = self.load(), ident(ticket)
        if ticket.repairs and book in self.a.nook["shelf"].books().deleted:
            return
        r = ticket.replies
        deck.add(book, about(ticket), cards.lines(ticket.product() + "\n\n" + r.get("probe", "")), cards.day(time.time()))
        self.cut.pop(book, None)
        deck.save()

    def forget(self, book):
        """书删了，卡也跟着删。"""
        self.load().forget(book)
        self.cut.pop(book, None)
        self.save()
        if self.win and self.win.alive():
            self.win.drop(book)

    def recent(self, since):
        """周报用：这段时间练了几张、记得几张、忘了几张。"""
        rows = [r[2] for r in self.load().log if r[0] >= since]
        return len(rows), rows.count(cards.GOOD), rows.count(cards.FORGOT)

    def order(self, book=None):
        """去团队窗口出题。只选好类型和书，派不派由主人在确认框里定。"""
        self.a.open_team()
        return self.a.team.prepare("quiz", book)

    def open(self, spot="", book=None):
        from src.activities.quiz_ui import QuizSheet
        self.load()
        win = self.show(lambda: QuizSheet(self))
        if book:
            win.start("book", book)
