"""第一次进屋，Muse 带着走一圈：看卡片、坐小沙发、布置、收成小窗、打开导览。
点了指着的东西就算做完这一步，也能按「下一步」，随时能跳过。没有动画，不读记录，也不发请求。"""
import time
import tkinter as tk

import dock
from art import H, W, ROOMS
from nook_ui import rows
from translations import tr

CARD, INK, SOFT, GOLD, MINT, DARK = "#2b2c45", "#fff1da", "#c0bfd6", "#ffd28d", "#91ead1", "#161624"
STEPS = "cards", "seat", "life", "mini", "guide"
PATIENCE = 600  # 卡片一直没人理，十分钟后小人照常过日子
WIDE = 372      # 一行字最多多宽
# 先说要点哪里，点过以后再说一句怎么用。卡片那步看主人开没开用量读取。
ASK = {
    "cards": "我是 Muse，这里的秘书，带你走一圈。这两张卡片写着 Claude 和 Codex 的状态、剩余额度和重置时间。点一下卡片。",
    "cards off": "我是 Muse，这里的秘书，带你走一圈。在用 Claude 或 Codex 的话，点「去设置打开」，卡片上就会写状态和额度。不用就按「下一步」。",
    "seat": "点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。",
    "life": "点「河湾生活」，给小屋换配色和摆设，也能看他们四个的关系。",
    "mini": "干活时点「小窗」，小屋会收成一条，放在屏幕角上。",
    "guide": "其他能玩的都在「更多」里。先看「小屋导览」，每样东西在哪、能干什么，都写在上面。",
}
DONE = {
    "cards": "哪边在等你，状态会变红，小人头上冒感叹号，任务栏也会闪。额度剩不到两成，横条变红。",
    "cards off": "以后想改，点「更多 → 语言 / Language · Setup」。",
    "seat": "你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。",
    "life": "点一种配色看效果，拖绿框能换摆设的位置。满意了点「保存并应用」。",
    "mini": "收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。",
    "guide": "图上的数字对着下面的清单，点一下就能打开。带路到这里，想再看就点「更多 → 重看引导」。",
}


def over(a, b):
    """两个 (x, y, 宽, 高) 叠在一起的面积。"""
    return max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])) * max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))


def gap(a, b):
    """两个框隔多远。"""
    return max(0, b[0] - a[0] - a[2], a[0] - b[0] - b[2]) + max(0, b[1] - a[1] - a[3], a[1] - b[1] - b[3])


class Tour:
    def __init__(self, app):
        self.a, self.left, self.done, self.small = app, list(STEPS), False, False
        self.rings, self.card, self.bound, self.late, self.since = [], None, None, None, time.time()
        self.usage = app.monitor  # 开始时开没开，中途打开了也不换说法
        self.moved = app.root.bind("<Configure>", self.follow, add="+")

    @property
    def step(self):
        return self.left[0]

    def holding(self, now):
        """带路时先不聚会，也不出奇遇。人走开太久就不等了。"""
        return 0 <= now - self.since < PATIENCE

    # ----- 走到哪了 -----

    def did(self, name):
        """主人点了哪样东西。正好是指着的那样，就算做完。"""
        if name == self.step and not self.done:
            self.done, self.since = True, time.time()
            self.draw()

    def next(self):
        self.left.pop(0)
        self.done, self.since = False, time.time()
        self.draw() if self.left else self.stop()

    def stop(self):
        self.clear()
        self.a.tour = None
        self.a.root.unbind("<Configure>", self.moved)
        if self.late:
            self.a.root.after_cancel(self.late)

    def clear(self):
        for part in (*self.rings, self.card):
            if part and part.winfo_exists():
                part.destroy()
        self.rings, self.card = [], None

    def touch(self, event):
        """卡片本身点了没有别的反应，这里替它记一下。"""
        if self.step == "cards" and self.usage and not self.small:
            x, y, w, h = self.target()
            if x <= event.x < x + w and y <= event.y < y + h:
                self.did("cards")

    # ----- 指着哪里 -----

    def row(self):
        """大窗下面那排卡片从哪儿开始。"""
        a = self.a
        return a.px(88) + H * a.zoom + a.band

    def room(self):
        """整间小屋在大窗里的位置。"""
        a = self.a
        return int(a.ui["width"]) // 2 - W * a.zoom // 2, a.px(74) + a.band, W * a.zoom, H * a.zoom

    def target(self):
        """要指的地方，大窗画布上的 (x, y, 宽, 高)。"""
        a, px, name = self.a, self.a.px, self.step
        if name == "seat":
            _, x, y, w, h, _ = a.nook["seat"].spots[0]
            left, top, _, _ = self.room()
            return left + x * a.zoom, top + y * a.zoom, w * a.zoom, h * a.zoom
        if name == "cards":
            if self.usage:
                return px(24), self.row(), 2 * a.step - px(14), px(236)
            wide = max(a.font(12).measure(tr(a, "用量读取未开启")), a.font(13).measure(tr(a, "去设置打开 →")))
            return px(40), self.row() + px(184), min(wide, a.step - px(46)), px(38)
        b = a.top_buttons[{"life": "河湾生活", "mini": "小窗", "guide": "更多"}[name]]
        at, w = b.place_info(), b.winfo_reqwidth()
        return int(at["x"]) - w, int(at["y"]), w, b.winfo_reqheight()

    def ring(self, box):
        """四条细边围一圈，中间空着，照样点得到。"""
        ui, px, thick = self.a.ui, self.a.px, max(2, self.a.px(3))
        x, y, w, h = box[0] - px(4), box[1] - px(4), box[2] + 2 * px(4), box[3] + 2 * px(4)
        for left, top, wide, tall in ((x, y, w, thick), (x, y + h - thick, w, thick), (x, y, thick, h), (x + w - thick, y, thick, h)):
            edge = tk.Frame(ui, bg=GOLD)
            edge.place(x=left, y=top, width=wide, height=tall)
            edge.lift()
            self.rings.append(edge)
        return x, y, w, h

    # ----- 卡片 -----

    def words(self):
        key = "mini" if self.small else self.step
        if key == "cards" and not self.usage:
            key = "cards off"
        return tr(self.a, (DONE if self.done or self.small else ASK)[key])

    def draw(self):
        """换语言、进出小窗都会重搭窗口，这里跟着重画。"""
        self.clear()
        a, small = self.a, self.a.settings["mini"]
        if self.small and not small:  # 从小窗回来，这一步就看过了
            self.small, self.since = False, time.time()
            if self.step == "mini":
                self.done = False
            self.left.remove("mini")
        elif small and not self.small:
            self.small, self.since = True, time.time()
            if "mini" not in self.left:
                self.left.insert(0, "mini")
        if not small:
            self.box = self.target()
            if not self.done:
                self.box = self.ring(self.box)
            if a.ui is not self.bound:
                self.bound = a.ui
                a.ui.bind("<Button-1>", self.touch, add="+")
        self.write()
        self.place()
        if a.root.state() == "normal":  # 测试里不露面
            self.card.deiconify()
            self.card.lift()

    def write(self):
        a, px = self.a, self.a.px
        t = self.card = tk.Toplevel(a.root, bg=GOLD)
        t.withdraw()
        t.overrideredirect(True)
        t.transient(a.root)  # 跟着小屋一起最小化，也总在小屋上面
        t.bind("<Escape>", lambda e: self.stop())
        if self.small:
            t.attributes("-topmost", True)
        card = tk.Frame(t, bg=CARD, padx=px(14), pady=px(12))
        card.pack(padx=max(1, px(2)), pady=max(1, px(2)))
        self.face = a.avatar("muse").zoom(max(1, round(2 * a.scale)))
        tk.Label(card, image=self.face, bg=CARD).grid(row=0, column=0, rowspan=2, padx=(0, px(12)), sticky="n")
        tk.Label(card, text="\n".join(rows(self.words(), a.font(14), px(WIDE))), bg=CARD, fg=INK, font=a.font(14), justify="left").grid(row=0, column=1, sticky="w")
        foot = tk.Frame(card, bg=CARD)
        foot.grid(row=1, column=1, sticky="ew", pady=(px(10), 0))
        for i, name in enumerate(STEPS):  # 走到第几步
            on = name == ("mini" if self.small else self.step)
            tk.Frame(foot, bg=GOLD if on else MINT if name not in self.left else "#565873", width=px(16 if on else 7), height=px(7)).pack(side="left", padx=(0, px(5)))
        tk.Label(foot, text=f"{STEPS.index('mini' if self.small else self.step) + 1} / {len(STEPS)}", bg=CARD, fg=SOFT, font=a.font(12)).pack(side="left", padx=(px(3), px(16)))
        keys = ([("回大窗", a.toggle_mini, True)] if self.small else
                [("知道了", self.next, True)] if self.step == "guide" and self.done else
                [("打开导览", self.guide, True), ("知道了", self.next, False)] if self.step == "guide" else [("下一步", self.next, True)])
        for text, action, on in keys:
            self.button(foot, text, action, on).pack(side="right", padx=(px(8), 0))
        if not (self.step == "guide" and not self.small):
            self.button(foot, "跳过引导", self.stop, None).pack(side="right", padx=(px(8), 0))
        t.update_idletasks()

    def button(self, parent, text, action, on):
        """on 是最想让人点的那个，None 是不起眼的。"""
        a = self.a
        return tk.Button(parent, text=tr(a, text), command=action, font=a.font(13, on is not None), bg=MINT if on else "#44465f" if on is not None else CARD,
                         fg=DARK if on else INK if on is not None else SOFT, activebackground=GOLD, activeforeground=DARK, relief="flat", bd=0,
                         padx=a.px(12), pady=a.px(4), cursor="hand2", highlightthickness=0)

    def guide(self):
        self.a.nook_open(self.a.nook["guide"])

    # ----- 放在哪里 -----

    def follow(self, event):
        """窗口挪了或变了大小。等它停稳再跟过去，不然量到的还是旧位置。"""
        if event.widget is self.a.root and not self.late:
            self.late = self.a.root.after(60, self.settle)

    def settle(self):
        self.late = None
        if self.a.tour is self and self.card and self.card.winfo_exists():
            self.place()

    def place(self):
        a, t = self.a, self.card
        w, h = t.winfo_reqwidth(), t.winfo_reqheight()
        if self.small:
            x, y = self.beside(w, h)
        else:
            x, y = self.near(w, h)
            x, y = x + a.ui.winfo_rootx(), y + a.ui.winfo_rooty()
            x, y = dock.clamp(x, y, w, h, dock.screen(x + w // 2, y + h // 2)[1])
        t.geometry(f"+{x}+{y}")

    def beside(self, w, h):
        """小窗贴着屏幕哪边，就放到它的另一侧。"""
        a, space = self.a, self.a.px(10)
        wide, tall = a.shape()
        (x, y), area = a.at, dock.screen(a.at[0] + wide // 2, a.at[1] + tall // 2)[1]
        right, low = dock.corner(x, y, wide, tall, area)
        x = x + wide - w if right else x
        y = y - h - space if low else y + tall + space
        return dock.clamp(x, y, w, h, area)

    def near(self, w, h):
        """不压住指着的东西，尽量不挡小屋，尤其不挡客厅，也躲开刚打开的窗口。剩下的里挑最近的。"""
        a, px = self.a, self.a.px
        x, y, wide, tall = self.box
        room, z, r = self.room(), a.zoom, ROOMS["lounge"]
        lounge = room[0] + r["x"] * z, room[1] + 26 * z, r["w"] * z, 84 * z
        others = []
        for top in a.root.winfo_children():
            if isinstance(top, tk.Toplevel) and top is not self.card and top.winfo_viewable():
                others.append((top.winfo_rootx() - a.ui.winfo_rootx(), top.winfo_rooty() - a.ui.winfo_rooty(), top.winfo_width(), top.winfo_height()))
        right, bottom, space = int(a.ui["width"]) - px(16) - w, int(a.ui["height"]) - px(10) - h, px(10)
        best = None
        for left in (x, x + wide - w, x + wide + space, x - w - space, px(16), right):
            for top in (y, y + tall + space, y - h - space, y + tall - h, self.row(), bottom):
                box = max(px(16), min(left, right)), max(px(8), min(top, bottom)), w, h
                cost = (over(box, self.box) * (.2 if not self.done else 0) + over(box, room) * .02 + over(box, lounge) * .06
                        + sum(over(box, o) for o in others) * .05 + gap(box, self.box))
                if best is None or cost < best[0]:
                    best = cost, box
        return best[1][:2]
