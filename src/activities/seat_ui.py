"""坐进客厅的窗口：上面是说过的话，下面写一句，再下面是一起做的事。换装也在这里。"""
import time

from src.art import owner_art
from src.residents import reply
from src.residents.banter import COLORS, NAMES
from src.i18n.translations import tr
from src.ui.chat_ui import CARD, GOLD, MINT, SOFT, TEXT
from src.ui.nook_ui import WARN, Sheet
from src.activities.seat import LIMIT, THINGS

MINE = "#ffe2a8"
TOP, END = 82, 424


class Lounge(Sheet):
    title, W, H = "坐进客厅", 528, 600

    def __init__(self, part):
        self.closet, self.page, self.faces = False, 0, {}
        super().__init__(part)
        self.fields["say"].focus_set()

    def close(self):
        """关窗就是起身。说过的话都已经存了。"""
        super().close()
        self.part.leave()

    # ----- 按钮 -----

    def send(self):
        if not self.part.say(self.value("say")):
            return self.say("先写一句再说。")
        self.clear("say")
        self.page = 0
        self.say("")

    def play(self, kind):
        self.say(self.part.play(kind))

    def back(self):
        self.part.sit()
        self.say("")

    def change(self, closet):
        self.closet, self.message = closet, ""
        self.draw()

    def turn(self, step):
        self.page += step
        self.draw()

    # ----- 画 -----

    def paint(self):
        self.wardrobe() if self.closet else self.room()

    def head_line(self):
        """谁在陪、谁没来。"""
        part = self.part
        crew = "、".join(NAMES[w] for w in part.around())
        if not part.seated:
            return "你已经起身了，想回来随时坐下"
        if crew:
            return crew + " 陪你坐着"
        return "先自己坐会儿，看看河景"

    def room(self):
        now, part, a = time.time(), self.part, self.a
        self.head("和 " + NAMES[part.solo] + " 单聊" if part.solo else "坐进客厅")
        self.text(17, 56, self.head_line(), 13, MINT, width=214)
        self.text(self.W - 17, 56, part.absent(), 12, SOFT, anchor="e", width=274)
        self.button(self.W - 207, 14, 78, "换装", lambda: self.change(True))
        self.button(self.W - 121, 14, 104, "起身" if part.seated else "再坐一会儿", self.close if part.seated else self.back)
        self.rect(17, TOP - 8, self.W - 34, END - TOP + 16, CARD)
        pages = self.pages(now)
        self.page = max(0, min(self.page, len(pages) - 1))
        if not pages[0]:
            self.text(self.W / 2, 240, "想说什么都行", 16, GOLD, True, anchor="center")
            self.text(self.W / 2, 268, "这次只有你们两位。关窗后可回到群聊。" if part.solo else "叫名字就由那位来答，不叫就看谁先接话。", 13, SOFT, anchor="center")
        for draw in pages[self.page]:
            draw()
        waiting = part.pending and self.page == 0
        self.text(17, 446, "、".join(NAMES[w] for w in part.pending["cast"]) + " 在想怎么接…" if waiting else self.message or part.note or self.hint(), 12,
                  MINT if waiting else WARN if self.message else SOFT, width=self.W - (190 if len(pages) > 1 else 34))
        if len(pages) > 1:
            self.button(self.W - 163, 436, 70, "‹ 更早", lambda: self.turn(1), off=self.page + 1 >= len(pages), h=24)
            self.button(self.W - 87, 436, 70, "更新 ›", lambda: self.turn(-1), off=not self.page, h=24)
        self.entry("say", 17, 470, self.W - 126, limit=LIMIT, enter=self.send)
        self.button(self.W - 99, 470, 82, "说", self.send, h=32)
        self.text(17, 530, "一起做", 12, SOFT, width=48)
        busy = bool(a.house.scene)
        for i, (kind, name) in enumerate(THINGS):
            self.button(70 + i * 148, 515, 140, name, lambda k=kind: self.play(k), off=busy or not part.seated or bool(part.solo), h=30)
        self.text(17, 568, "关掉窗口也算起身。说过的话会留着，下次还能翻到。", 11, SOFT, width=self.W - 34)

    def hint(self):
        part = self.part
        if part.store.failed:
            return "刚才没存上，正在重试。"
        if self.a.house.quiet:
            return "话先记着，看完书再聊。"
        if part.owed() and not part.around():
            return "没人空着，话先记下了。他们来了会接。"
        if self.a.house.scene:
            return "他们正玩着，想说什么照样说。"
        return "回车就能说。十分钟没动静，大家会散。" if part.seated else ""

    def pages(self, now):
        """从最新的往前排，放满一页换一页。每项是一个画法。只排到正在看的后一页，聊得再多也不会越来越卡。"""
        rows, part = [], self.part
        talks = part.talks if not part.talk or any(t is part.talk for t in part.talks) else [*part.talks, part.talk]
        for t in talks[-20:]:
            if t["said"]:
                tag = " · 和 " + NAMES[t["solo"]] + " 单聊" if t.get("solo") else ""
                rows.append((None, reply.when(t["at"], now) + tag))
                rows += [(w, s if w == "owner" else tr(self.a, s)) for w, s, _ in t["said"]]
        out, page, y = [], [], END
        for who, s in reversed(rows):
            lines = self.lines(s, 360, 14) if who else ()
            h = max(30, len(lines) * 21 + 12) if who else 24
            if page and y - h < TOP:
                out.append(page)
                page, y = [], END
                if len(out) > self.page + 1:
                    return out
            y -= h
            page.append(lambda who=who, s=s, lines=lines, y=y: self.line(who, s, lines, y))
        return [*out, page]

    def face(self, who):
        """小头像，画一次就留着。"""
        a = self.a
        if who != "owner":
            return a.avatar(who)
        look = owner_art.look(a.settings.get("owner_look"))
        if self.faces.get("look") != look:
            import tkinter as tk
            self.faces = {"look": look, "pic": tk.PhotoImage(data=owner_art.person(look, "speak").png(), format="png")}
        return self.faces["pic"]

    def line(self, who, s, lines, y):
        px = self.a.px
        if who is None:
            return self.text(self.W / 2, y + 12, s, 11, SOFT, anchor="center")
        mine = who == "owner"
        self.cv.create_image(px(self.W - 40 if mine else 40), px(y + 15), image=self.face(who), tags="page")
        if mine:  # 自己的话靠右
            wide = max(self.a.font(14).measure(r) for r in lines) / self.a.scale
            x = self.W - 64 - wide
            self.rect(x - 8, y + 2, wide + 16, len(lines) * 21 + 6, "#4b3a49")
            for i, r in enumerate(lines):
                self.text(x, y + 15 + i * 21, r, 14, MINE, own=True)
        else:
            self.text(60, y + 15, NAMES[who], 11, COLORS[who], True)
            for i, r in enumerate(lines):
                self.text(106, y + 15 + i * 21, r, 14, TEXT, own=True)

    def wardrobe(self):
        look = dict(zip(owner_art.PARTS, owner_art.look(self.a.settings.get("owner_look"))))
        self.head("换装")
        self.button(self.W - 97, 14, 80, "好了", lambda: self.change(False))
        self.rect(17, 62, 170, 260, CARD)
        dress = tuple(look.values())
        self.image(102 - 60, 74, owner_art.person(dress, "stand"), 5)
        theme = self.a.house.layout[0]
        self.image(35, 340, owner_art.chair(theme, False), 3)
        self.image(35, 340 - 24, owner_art.person(dress, "sit"), 3)
        self.image(115, 340 - 18, owner_art.person(dress, "walk", "right", 1), 3)
        y = 74
        for part, options in owner_art.PARTS.items():
            self.text(206, y + 2, owner_art.NAMES[part], 13, GOLD, True)
            for i, v in enumerate(options):
                x, at = 206 + i % 3 * 102, y + 18 + i // 3 * 36
                self.button(x, at, 96, v, lambda p=part, v=v: self.part.dress(p, v), on=look[part] == v)
                color = {"hair": owner_art.HAIRS, "top": owner_art.TOPS}.get(part, {}).get(v)
                if color:
                    self.swatch(x, at, color)
            y += 28 + (len(options) + 2) // 3 * 36
        self.text(17, 560, "选了就换上，下次坐下还是这一身。", 12, SOFT)

    def swatch(self, x, y, color):
        """颜色按钮左边露出一小条真颜色。"""
        self.rect(x - 5, y, 5, 28, color)
