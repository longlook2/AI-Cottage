"""小屋导览的窗口：上面是小屋，下面是清单，数字对得上。"""
import time
import tkinter as tk

from src.art import art
from src.ui.chat_ui import BG, CARD, GOLD, MINT, SOFT, TEXT
from src.art.crafts_art import paste
from src.ui.guide import DOT, ROOM, dots
from src.ui.nook_ui import Sheet

TOP, LIST, ROW, SIDE = 50, 416, 29, 7  # 图从哪儿画，清单从哪儿画，每行多高，一列几行
LIT = "#4a3b56"


class Map(Sheet):
    title, W, H = "小屋导览", 886, 640

    def __init__(self, part):
        self.page, self.on, self.photo, self.key = 0, None, None, None
        super().__init__(part)
        for key, step in (("<Up>", -1), ("<Down>", 1), ("<Left>", -SIDE), ("<Right>", SIDE)):
            self.top.bind(key, lambda e, step=step: self.move(step))
        self.top.bind("<Return>", lambda e: None if isinstance(e.widget, tk.Button) or self.on is None else self.go(self.on))
        self.cv.configure(takefocus=1)
        self.cv.focus_set()

    # ----- 画图 -----

    def room(self, now):
        """此刻的小屋。灯都打开，不然没人的房间里东西看不清。"""
        h = self.a.house
        _, sleep, seated, sky, term, fest = h.backdrop(now)
        extras = [e for e in h.extras if e[5] is not None]
        key = sleep, seated, sky, term, fest, h.layout, tuple(e[:2] for e in extras)
        if key != self.key:
            pic = art.paint(frozenset(art.ROOMS), sleep, seated, sky, term, fest, h.layout)
            for who, k in art.LOOK.items():
                width, height = art.DISPLAYS[who]
                paste(pic, art.monitor("off", 0, who), k["desk"] - width // 2, 53 - height)
            for _, _, make, x, y, _ in extras:
                paste(pic, make(), round(x), round(y))
            want = self.a.px(self.W - 34) / ROOM[0]
            self.zoom, up, down = max((int(want * d) / d, int(want * d), d) for d in (1, 2, 3, 4))
            photo = tk.PhotoImage(data=pic.png(), format="png").zoom(up)
            self.photo = photo.subsample(down) if down > 1 else photo
            self.key = key
        return self.photo

    def lift(self):
        super().lift()
        self.cv.focus_set()

    def paint(self):
        now, cv, px = time.time(), self.cv, self.a.px
        self.things = self.part.things()
        fresh = sum(t[0] not in self.part.seen for t in self.things)
        self.head("小屋导览", f"还有 {fresh} 样没看过" if fresh else "都看过了")
        photo = self.room(now)
        self.left = (px(self.W) - self.zoom * ROOM[0]) / 2
        cv.create_image(self.left, px(TOP), image=photo, anchor="nw", tags="page")
        placed = [(i, t[4]) for i, t in enumerate(self.things) if t[4]]
        for (i, box), at in zip(placed, dots([b for _, b in placed])):
            self.dot(i, box, at)
        size = SIDE * 2 if len(self.things) <= SIDE * 2 else SIDE * 2 - 2  # 要翻页就让出最下面一行
        pages = max(1, -(-len(self.things) // size))
        self.size, self.page = size, max(0, min(self.page, pages - 1))
        for n, i in enumerate(range(self.page * size, min(len(self.things), (self.page + 1) * size))):
            self.row(i, 17 + n // (size // 2) * 430, LIST + n % (size // 2) * ROW)
        if pages > 1:
            y = LIST + (SIDE - 1) * ROW + 3
            self.button(17, y, 70, "‹ 上一页", lambda: self.turn(-1), off=not self.page, h=24)
            self.button(self.W - 87, y, 70, "下一页 ›", lambda: self.turn(1), off=self.page + 1 >= pages, h=24)
            self.text(self.W / 2, y + 12, f"{self.page + 1} / {pages}", 12, SOFT, anchor="center")
        on, self.on = self.on, None
        if on is not None and on < len(self.things):
            self.light(on)

    def spot(self, x, y):
        return self.left + x * self.zoom, self.a.px(TOP) + y * self.zoom

    def dot(self, i, box, at):
        cv, px, tag = self.cv, self.a.px, f"dot{i}"
        x, y, w, h = box
        cv.create_rectangle(*self.spot(x - 1, y - 1), *self.spot(x + w + 1, y + h + 1), fill="", outline="", width=px(2), tags=("page", f"box{i}"))
        area = cv.create_rectangle(*self.spot(x, y), *self.spot(x + w, y + h), fill="", outline="", tags="page")
        a, b = self.spot(*at)
        r = DOT * self.zoom * .86
        cv.create_oval(a - r, b - r, a + r, b + r, fill=BG, outline=GOLD, width=max(1, px(1.5)), tags=("page", tag, f"ring{i}"))
        cv.create_text(a, b, text=str(i + 1), font=self.a.font(11, True), fill=GOLD, tags=("page", tag, f"num{i}"))
        for t in (area, tag):
            self.live(t, i)

    def row(self, i, x, y):
        name, _, title, words, _ = self.things[i]
        cv, px, tag = self.cv, self.a.px, f"row{i}"
        old = set(cv.find_all())
        cv.create_rectangle(px(x), px(y), px(x + 422), px(y + ROW - 3), fill=CARD, width=0, tags=("page", f"back{i}"))
        mid = y + (ROW - 3) / 2
        self.text(x + 18, mid, str(i + 1), 12, GOLD, True, anchor="center")
        new = name not in self.part.seen
        self.text(x + 36, mid, title, 13, TEXT, True, width=90 if words else 330)
        if words:
            self.text(x + 130, mid, words, 12, SOFT, width=242 if new else 284)
        if new:
            self.text(x + 414, mid, "没看过", 11, MINT, anchor="e")
        for item in set(cv.find_all()) - old:
            cv.addtag_withtag(tag, item)
        self.live(tag, i)

    # ----- 指到哪亮到哪 -----

    def live(self, tag, i):
        self.cv.tag_bind(tag, "<Button-1>", lambda e: self.go(i))
        self.cv.tag_bind(tag, "<Enter>", lambda e: self.point(i))
        self.cv.tag_bind(tag, "<Leave>", lambda e: self.light(None))

    def point(self, i):
        self.cv.configure(cursor="hand2")
        if i // self.size != self.page:  # 圆点在图上，那一行在另一页
            self.page, self.on = i // self.size, i
            return self.draw()
        self.light(i)

    def light(self, i):
        """图上的圆点、框和清单里那行一起亮。"""
        cv = self.cv
        for n, on in ((self.on, False), (i, True)):
            if n is not None:
                cv.itemconfigure(f"ring{n}", fill=GOLD if on else BG)
                cv.itemconfigure(f"num{n}", fill=BG if on else GOLD)
                cv.itemconfigure(f"box{n}", outline=GOLD if on else "")
                cv.itemconfigure(f"back{n}", fill=LIT if on else CARD)
        if i is None:
            cv.configure(cursor="")
        else:
            cv.tag_raise(f"dot{i}")
        self.on = i

    def move(self, step):
        """键盘上下左右挑，回车打开。"""
        i = 0 if self.on is None else max(0, min(self.on + step, len(self.things) - 1))
        self.point(i)

    def turn(self, step):
        self.page, self.on = self.page + step, None
        self.draw()

    def go(self, i):
        name, part, _, _, box = self.things[i]
        self.a.nook_open(part, name if box else "")
