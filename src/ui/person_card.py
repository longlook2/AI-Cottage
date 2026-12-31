"""点小人弹出的小卡片：现在在做什么，和最常用的四个按钮。其余的都在「更多」里。"""
import time
import tkinter as tk
from types import SimpleNamespace

from src.ui import dock
from src.i18n.translations import tr, language, snug
from src.ui import doorbell
from src.residents.banter import NAMES
from src.residents.house import LEISURE, View
from src.ui.pocket import ACCENT, DIM, EDGE, GOLD, MINT, SURFACE, TEXT

W, FACE = 272, (60, 60)
LOOK = 200  # 隔这么多毫秒看一眼：状态变了没有，主人是不是去点别处了
CALL, CALL_BACK = "#ff9886", "#442738"  # 等你的颜色，和小窗的卡片一样
WORD = {"busy": ("工作中", MINT), "waiting": ("在等你", CALL), "idle": ("空闲", GOLD), "offline": ("离线", DIM)}


class Card:
    def __init__(self, a, who, x, y):
        self.a, self.who, self.view, self.facts, self.timer, self.born = a, who, None, None, None, time.time()
        self.held = False
        t = self.top = tk.Toplevel(a.root, bg=EDGE[who])
        t.withdraw()
        t.title(NAMES[who])
        t.overrideredirect(True)
        t.transient(a.root)
        t.attributes("-topmost", bool(a.root.attributes("-topmost")))
        self.cv = tk.Canvas(t, bg=SURFACE[who], bd=0, highlightthickness=0)
        self.cv.pack(padx=1, pady=1)
        self.view = View(self.cv, a.house, a.zoom, a.sheet, a.font(12), follow=who, size=tuple(a.px(n) for n in FACE))
        self.view.cv.place(x=a.px(14), y=a.px(14))
        self.buttons = {key: self.button(key, fn) for key, fn in (
            ("open", self.open), ("solo", self.solo), ("play", self.play), ("more", self.more))}
        self.draw()
        t.update_idletasks()
        w, h = t.winfo_reqwidth(), t.winfo_reqheight()
        area, gap = dock.screen(x, y)[1], a.px(10)
        left = x + gap if x + gap + w <= area[2] else x - gap - w
        top = y + gap if y + gap + h <= area[3] else y - gap - h
        t.geometry("{}x{}+{}+{}".format(w, h, *dock.clamp(left, top, w, h, area)))
        t.bind("<Escape>", lambda e: self.close())
        a.views.append(self.view)
        self.view.draw(time.time())
        if a.root.state() != "withdrawn":
            t.deiconify()
            t.lift()
            t.focus_force()
            self.buttons["open"].focus_set()
        self.timer = t.after(LOOK, self.tick)

    def alive(self):
        return bool(self.top.winfo_exists())

    def close(self):
        if self.view in self.a.views:
            self.a.views.remove(self.view)
        if self.a.person_card is self:
            self.a.person_card, self.a.card_shut = None, (self.who, time.time() + .3)
        if self.alive():
            if self.timer:
                self.top.after_cancel(self.timer)
            self.top.destroy()

    def left(self):
        """主人去点别处了吗。焦点还在卡片的按钮之间走动不算。拿到过焦点才作数，免得刚弹出就收起。"""
        ours = doorbell.in_front()
        try:
            now = self.top.focus_get()
        except KeyError:  # 焦点在下拉框弹出的列表里，Tk 认不出它
            now = None
        # 无边框的卡片有键盘焦点时，Windows 眼里最前面的仍是小屋主窗口，所以只看是不是小屋自己。
        if ours is None or ours and now and now.winfo_toplevel() is self.top:
            self.held = self.held or bool(ours)
            return False
        return self.held or time.time() - self.born > 15

    def tick(self):
        if self.left():
            return self.close()
        self.timer = self.top.after(LOOK, self.tick)
        if self.a.data:
            self.draw()

    # ----- 画出来 -----

    def button(self, key, fn):
        a, tint, first = self.a, ACCENT[self.who], key == "open"
        b = tk.Button(self.cv, command=fn, font=a.font(13, first), bd=0, relief="flat", cursor="hand2", highlightthickness=max(1, a.px(1.5)))
        b.bind("<Return>", lambda e: b.invoke())
        for ev, on in (("<Enter>", True), ("<Leave>", False)):
            b.bind(ev, lambda e, on=on: b["state"] == "normal" and b.configure(bg=b.hot if on else b.cold))
        b.tint = tint
        return b

    def paint(self, key, text, cold, hot, ink, x, y, w, off=False):
        b, px = self.buttons[key], self.a.px
        b.cold, b.hot = cold, hot
        text = tr(self.a, text)
        font = snug(self.a, text, px(w-8), lambda n: self.a.font(n, key=="open"), 13)
        b.configure(text=text, font=font, bg=cold, fg=ink, activebackground=hot, activeforeground=ink, disabledforeground="#77758c",
                    highlightbackground=cold, highlightcolor=TEXT, state="disabled" if off else "normal", cursor="" if off else "hand2")
        b.place(x=px(x), y=px(y), width=px(w), height=px(32))

    def draw(self):
        a, who, px = self.a, self.who, self.a.px
        d, state = a.data[who], a.state(who)[0]
        calling = who in a.callers()
        meta = [a.lasting(d["since"])] if d["since"] and who not in a.preview else []
        meta += [f"{len(d['helpers'])} 个帮手"] if d["helpers"] else []
        meta += [f"对话 {a.short(d['size'])}"] if d["size"] else []
        spot = ""
        if calling and not a.settings.get("private"):
            spot = next((s["name"] for s in d.get("sessions", ()) if s["state"] == "waiting"), "")
        home = a.nook.get("resident")
        solo, play = bool(home and home.available(who, True)), state in ("idle", "offline")
        facts = state, calling, a.doing(who), tuple(meta), spot, solo, play, who in a.preview
        if facts == self.facts:
            return
        self.facts = facts
        cv, back, tint = self.cv, CALL_BACK if calling else SURFACE[who], ACCENT[who]
        word, color = ("预览", GOLD) if who in a.preview else WORD[state]
        if who == "gemini" and who not in a.preview and not d["work"]:  # 只知道它在不在前台时，不说它在工作
            word = {"busy": "前台", "idle": "后台"}.get(state, word)
        self.top.configure(bg=CALL if calling else EDGE[who])
        cv.configure(bg=back)
        cv.delete("all")

        def box(x, y, w, h, c):
            cv.create_rectangle(px(x), px(y), px(x + w), px(y + h), fill=c, width=0)

        def txt(x, y, s, size, c, bold=False, anchor="w", width=None):
            if s != spot:
                s = tr(a, s)
            f = a.font(size, bold)
            cv.create_text(px(x), px(y), text=a.fit(s, f, px(width)) if width else s, font=f, fill=c, anchor=anchor)
        box(0, 0, W, 3, CALL if calling else tint)
        box(12, 12, FACE[0] + 4, FACE[1] + 4, CALL if calling else EDGE[who])
        txt(88, 24, NAMES[who], 16, tint, True)
        txt(W - 14, 24, word, 12, color, True, "e")
        txt(88, 46, a.doing(who), 13, TEXT, width=W - 102)
        txt(88, 66, " · ".join(meta), 12, DIM, width=W - 102)
        y = 88
        if spot:
            box(12, y, W - 24, 26, "#5a3140")
            txt(22, y + 13, "会话", 12, CALL, True, width=68)
            txt(96, y + 13, spot, 12, TEXT, width=W - 118)
            y += 34
        cold, hot = "#33334c", "#4a4a6b"
        name = NAMES[who]
        if calling:
            self.paint("open", f"去 {name} 处理" if language(a)=="zh" else tr(a,"前往应用")+" "+name, CALL, "#ffb3a5", "#33141c", 12, y, W - 24)
        else:
            self.paint("open", f"打开 {name}" if language(a)=="zh" else tr(a,"打开应用")+" "+name, tint, TEXT, "#1b1626", 12, y, W - 24)
        y += 39
        third = (W - 24 - 12) / 3
        for i, (key, text, off) in enumerate((("solo", "单聊", not solo), ("play", "安排活动", not play), ("more", "更多 ›", False))):
            self.paint(key, text, cold, hot, TEXT, 12 + i * (third + 6), y, third, off)
        cv.configure(width=px(W), height=px(y + 32 + 12))
        if self.top.winfo_viewable():  # 会话名那行出现或消失时，卡片跟着变高变矮
            self.top.geometry(f"{px(W) + 2}x{px(y + 44) + 2}")

    # ----- 按钮 -----

    def below(self, key):
        """菜单从这个按钮下面展开。先记住位置再收卡片。"""
        b = self.buttons[key]
        at = SimpleNamespace(x_root=b.winfo_rootx(), y_root=b.winfo_rooty() + b.winfo_height())
        self.close()
        return at

    def open(self):
        self.close()
        self.a.visit(self.who)

    def solo(self):
        self.close()
        self.a.nook["resident"].act("solo", self.who)

    def play(self):
        self.a.play_menu(self.below("play"), self.who)

    def more(self):
        self.a.activity_menu(self.below("more"), self.who)
