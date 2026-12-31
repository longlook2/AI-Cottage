"""小屋里各种小窗口的底子：一块画布，内容整页重画，输入框和长文框一直留着，打到一半的字不会丢。"""
import re
import tkinter as tk
from src.i18n.translations import language, snug, tr

from src.ui.chat_ui import BG, CARD, GOLD, MINT, SOFT, TEXT

BUTTON, WARN = "#44364c", "#ffad9a"
EDGE = dict(highlightthickness=1, highlightbackground="#4d3f57", highlightcolor=MINT)  # 能打字的地方有条边，点进去变亮
# 折行时不拆开的词：英文、带重音的字母、韩文和数字
WORD = re.compile(r"[A-Za-z0-9\u00c0-\u024f\uac00-\ud7a3][A-Za-z0-9\u00c0-\u024f\uac00-\ud7a3.:%/'’-]*|.")


END = "，。、；：！？）」』”…,.;:!?)"  # 不放在行首的标点


def rows(s, f, room):
    """按宽度折行，照顾中文：逐字排，标点不放行首，英文单词和数字不拆开。f 是字体，room 是像素。"""
    out = []
    for para in str(s).split("\n"):
        row = ""
        for word in WORD.findall(para):
            for ch in [word] if f.measure(word) <= room else word:  # 一个词比整行还宽，只好拆
                if row and f.measure(row + ch) > room and ch not in END:
                    out.append(row.rstrip())
                    row = "" if ch == " " else ch
                elif ch in END and row[-1:] in END and f.measure(row) > room and "\u4e00" <= (last := row.rstrip(END)[-1:]) <= "\u9fff":
                    at = row.rindex(last)  # 行尾最多挂一个标点，再多就连前一个字一起挪下去
                    out.append(row[:at])
                    row = row[at:] + ch
                else:
                    row += ch
        out.append(row)
    return out


class Sheet:
    """子类写 title、W、H 和 paint()。坐标都是 100% 缩放时的像素。"""
    title, W, H = "", 528, 560

    def __init__(self, part):
        self.part, self.a, self.message = part, part.a, ""
        self.pool, self.used, self.fields, self.kept, self.pictures = [], 0, {}, set(), []
        a, px = self.a, self.a.px
        t = self.top = tk.Toplevel(a.root, bg=BG)
        t.withdraw()
        t.title(tr(self.a,self.title))
        t.transient(a.root)
        t.resizable(False, False)
        t.bind("<Escape>", lambda e: self.close())
        t.protocol("WM_DELETE_WINDOW", self.close)
        self.cv = tk.Canvas(t, width=px(self.W), height=px(self.H), bg=BG, bd=0, highlightthickness=0)
        self.cv.pack()
        self.draw()
        t.update_idletasks()
        w, h = t.winfo_reqwidth(), t.winfo_reqheight()
        left = a.root.winfo_rootx()
        x = left - w - 12 if left - w - 12 >= 8 else left + a.root.winfo_width() + 12  # 左边放不下就放右边
        x = max(8, min(x, t.winfo_screenwidth() - w - 20))
        y = max(8, min(a.root.winfo_rooty() + 20, t.winfo_screenheight() - h - 92))
        t.geometry("+{}+{}".format(*a.apart(t, x, y, w, h)))
        if a.root.state() != "withdrawn":
            t.deiconify()
        a.dark_title(t)

    def alive(self):
        return bool(self.top.winfo_exists())

    def lift(self):
        self.top.deiconify()
        self.top.lift()
        self.draw()

    def close(self):
        self.part.win = None
        self.top.destroy()

    # ----- 画一页 -----

    def draw(self):
        if not self.alive():
            return
        self.cv.delete("page")
        self.used, self.kept, self.pictures = 0, set(), []
        self.paint()
        for b in self.pool[self.used:]:
            b.place_forget()
        for name, w in self.fields.items():
            if name not in self.kept:
                w.place_forget()

    def paint(self):
        raise NotImplementedError

    def head(self, text, note=""):
        self.text(17, 27, text, 19, GOLD, True)
        if note:
            self.text(self.W - 17, 28, note, 12, SOFT, anchor="e", width=self.W - 46 - self.wide(text, 19, True))

    def say(self, message):
        self.message = message
        self.draw()

    def wide(self, s, size, b=False):
        """这几个字换成界面语言后有多宽。"""
        return self.a.font(size, b).measure(tr(self.a, s)) / self.a.scale

    def text(self, x, y, s, size=13, c=TEXT, b=False, anchor="w", width=None, own=False):
        """一行字，换成界面语言。给了 width 就先缩字号，再截短加「…」。own 是主人写的、台词这类，原样显示。"""
        a = self.a
        s = s if own else tr(a, s)
        f = snug(a, s, None if own else width and a.px(width), lambda n: a.font(n, b), size)
        self.cv.create_text(a.px(x), a.px(y), text=a.fit(s, f, a.px(width)) if width else s, font=f, fill=c, anchor=anchor, tags="page")

    def lines(self, s, width, size=13, b=False):
        return rows(s, self.a.font(size, b), self.a.px(width))

    def wrap(self, x, y, s, width, size=13, c=TEXT, b=False, limit=None, gap=7, own=False):
        """自动折行，y 是第一行的中线。返回下一行的 y。超过 limit 行就截短，外文先缩一点字号。own 同上。"""
        s = s if own else tr(self.a, s)
        rows, least = self.lines(s, width, size, b), size - (0 if own or language(self.a) == "zh" else 2)
        while limit and len(rows) > limit and size > least:
            size -= 1
            rows = self.lines(s, width, size, b)
        if limit and len(rows) > limit:
            rows = [*rows[:limit - 1], rows[limit - 1][:-1] + "…"]
        for row in rows:
            self.text(x, y, row, size, c, b, own=True)
            y += size + gap
        return y

    def rect(self, x, y, w, h, c):
        px = self.a.px
        self.cv.create_rectangle(px(x), px(y), px(x + w), px(y + h), fill=c, width=0, tags="page")

    def image(self, x, y, pixels, z=2, anchor="nw"):
        """贴一张像素画，z 是放大倍数。"""
        z = max(1, round(z * self.a.scale))
        pic = tk.PhotoImage(data=pixels.png(), format="png")
        pic = pic.zoom(z) if z > 1 else pic
        self.pictures.append(pic)
        self.cv.create_image(self.a.px(x), self.a.px(y), image=pic, anchor=anchor, tags="page")

    def button(self, x, y, w, s, fn, on=False, off=False, h=28, own=False):
        """on 是选中的样子，off 是暂时不能点。按钮反复用，重画时不闪。"""
        px, s = self.a.px, s if own else tr(self.a, s)
        if self.used == len(self.pool):
            b = tk.Button(self.cv, activebackground=GOLD, activeforeground=BG, bd=0, relief="flat", highlightthickness=max(1, px(1.5)))
            b.bind("<Return>", lambda e: e.widget.invoke())
            self.pool.append(b)
        b = self.pool[self.used]
        self.used += 1
        bg = MINT if on and not off else BUTTON
        b.configure(text=s, command=fn, font=snug(self.a, s, None if own else px(w - 6), lambda n: self.a.font(n, True), 12), bg=bg, fg=BG if on else TEXT, highlightbackground=bg,
                    highlightcolor="#fffaf0" if on else GOLD,  # 用 Tab 走到哪个按钮，哪个就有一圈边
                    disabledforeground="#b8aec5", state="disabled" if off else "normal", cursor="" if off else "hand2")
        b.place(x=px(x), y=px(y), width=px(w), height=px(h))
        return b

    def click(self, x, y, w, h, fn):
        """画布上的一块地方点了有反应。"""
        px = self.a.px
        r = self.cv.create_rectangle(px(x), px(y), px(x + w), px(y + h), fill="", outline="", tags="page")
        self.cv.tag_bind(r, "<Button-1>", lambda e: fn())
        self.cv.tag_bind(r, "<Enter>", lambda e: self.cv.configure(cursor="hand2"))
        self.cv.tag_bind(r, "<Leave>", lambda e: self.cv.configure(cursor=""))

    # ----- 常驻的输入框 -----

    def entry(self, name, x, y, w, h=32, limit=80, enter=None, first=""):
        """单行输入。第一次画时新建，以后只挪位置。取字用 self.value(name)。太长就截到上限，并说一声。"""
        px, e = self.a.px, self.fields.get(name)
        if e is None:
            check = self.top.register(lambda new, piece, at: self.fits(name, limit, new, piece, int(at)))
            e = self.fields[name] = tk.Entry(self.cv, font=self.a.font(14), bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", bd=0,
                                             selectbackground="#5a4a68", disabledbackground=BG, validate="key", validatecommand=(check, "%P", "%S", "%i"), **EDGE)
            e.insert(0, first[:limit])
            if enter:
                e.bind("<Return>", lambda _: enter())
        self.kept.add(name)
        e.place(x=px(x), y=px(y), width=px(w), height=px(h))
        return e

    def fits(self, name, limit, new, piece, at):
        """还放得下吗。放不下就只留放得下的那一截。"""
        full = f"最多 {limit} 个字，后面的没放进去。"
        if len(new) <= limit:
            if self.message == full:
                self.top.after_idle(self.say, "")
            return True

        def cut():
            if self.alive():
                self.fields[name].insert(at, piece[:limit - len(new) + len(piece)])
                self.say(full)
        self.top.after_idle(cut)  # 检查的时候不能改字，等它检查完
        return False

    def box(self, name, x, y, w, h, content=None, readonly=False, size=13):
        """多行文字，带滚动条。readonly 时 content 变了才换；能写的只在新建时放进去。"""
        px, holder = self.a.px, self.fields.get(name)
        if holder is None:
            holder = self.fields[name] = tk.Frame(self.cv, bg=CARD)
            t = holder.body = tk.Text(holder, font=self.a.font(size), bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", bd=0, wrap="char",
                                      padx=px(10), pady=px(8), spacing1=px(2), spacing2=px(3), spacing3=px(3), selectbackground="#5a4a68", undo=not readonly,
                                      **({"highlightthickness": 0} if readonly else EDGE))
            self.a.scrollbar(holder, t)
            t.pack(fill="both", expand=True)
            holder.content = None
        t = holder.body
        if content is not None and content != holder.content and (readonly or holder.content is None):
            t.configure(state="normal")
            t.delete("1.0", "end")
            t.insert("1.0", content)
            holder.content = content
        if readonly:
            t.configure(state="disabled")
        self.kept.add(name)
        holder.place(x=px(x), y=px(y), width=px(w), height=px(h))
        return t

    def value(self, name):
        w = self.fields.get(name)
        return "" if w is None else w.get().strip() if isinstance(w, tk.Entry) else w.body.get("1.0", "end-1c").strip()

    def clear(self, name):
        w = self.fields.get(name)
        if isinstance(w, tk.Entry):
            w.delete(0, "end")
        elif w is not None:
            w.body.delete("1.0", "end")

    def copy(self, text):
        self.top.clipboard_clear()
        self.top.clipboard_append(text)

    def ask(self, question, detail=""):
        """要主人点头的事，默认选「否」。"""
        from tkinter import messagebox
        return messagebox.askyesno(tr(self.a, self.title), tr(self.a, question) + ("\n\n" + "\n".join(tr(self.a, s) for s in detail.split("\n")) if detail else ""), parent=self.top, default="no")
