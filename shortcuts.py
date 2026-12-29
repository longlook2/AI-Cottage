"""小屋内的快捷入口。只打开界面，不执行任务、切换设置或保存搜索词。"""
import tkinter as tk
from functools import partial

import dock

BG, SURFACE, ROW, ACTIVE = "#181827", "#24263a", "#202136", "#30454d"
CREAM, MUTED, MINT = "#fff3df", "#b9b9cf", "#85ebca"
GROUPS = ("全部", "生活", "学习", "工具")
COLOURS = (CREAM, "#ffb58e", MINT, "#bcafff")


def entries(a):
    """(分类、显示名称、搜索别名、打开方法)。失效的部件不列出来。"""
    def visit(tab):
        part = a.nook["resident"]
        a.nook_open(part)
        if part.win and part.win.alive():
            part.win.page(tab)

    if "resident" in a.nook:
        yield 1, "小屋主人", "换装 互动 单聊 avatar dress chat", partial(visit, "home")
        if a.house.resident:
            yield 1, "我的房间", "书桌 台灯 卧室 room", partial(visit, "room")
    for key, group, alias in (
        ("focus", 2, "专注 番茄钟 陪读 focus timer"), ("notes", 2, "便签 notes"),
        ("seat", 1, "沙发 群聊 sofa"), ("keep", 3, "存档 回退 backup restore"),
        ("shelf", 2, "书架 shelf"), ("quiz", 2, "抽问卡 quiz"),
        ("crafts", 1, "拼图 puzzle"), ("theatre", 1, "电影 story"), ("weekly", 3, "周报 weekly"),
        ("guide", 3, "帮助 guide")):
        if key in a.nook:
            part = a.nook[key]
            yield group, part.label, alias, partial(a.nook_open, part)
    if "resident" in a.nook:
        for tab, label, alias in (("cat", "陪猫咪玩", "摸猫 cat"), ("gifts", "伙伴礼物", "送礼 gifts"),
                                  ("friends", "好感度", "关系 friends"), ("invites", "伙伴邀约", "邀请 invites")):
            yield 1, label, alias, partial(visit, tab)
    yield 1, "小屋对话", "聚会 chat", a.open_chat
    yield 1, "河湾生活", "布置 家具 decor", a.open_studio
    yield 1, "奇遇图鉴", "事件 album", a.open_album
    yield 2, "码头手账", "日程 天气 agenda", a.open_journal
    yield 3, "小屋生活日志", "log", a.open_life
    yield 3, "团队", "协作 team", a.open_team


class Quick:
    def __init__(self, a):
        self.a = a
        px = a.px
        self.items = [(g, a.ui_word(name), (a.ui_word(name) + " " + name + " " + alias).casefold(), go)
                      for g, name, alias, go in entries(a)]
        t = self.top = tk.Toplevel(a.root, bg=BG)
        t.withdraw()
        t.transient(a.root)
        t.resizable(False, False)
        t.title(a.ui_word("快捷入口"))
        t.protocol("WM_DELETE_WINDOW", self.close)
        centre = (a.root.winfo_rootx() + a.root.winfo_width()//2, a.root.winfo_rooty() + a.root.winfo_height()//2)
        area = dock.screen(*centre)[1]
        self.rows = max(3, min(7, ((area[3]-area[1])-px(210)-60)//px(43)))
        self.width = min(px(472), area[2]-area[0]-32)
        self.query = tk.StringVar(t)
        self.group = self.index = self.start = 0
        self.cv = cv = tk.Canvas(t, bg=BG, width=self.width, height=px(175+43*self.rows), bd=0, highlightthickness=0)
        cv.pack()
        cv.create_text(px(18), px(22), text=t.title(), font=a.font(17, True), anchor="w", fill=CREAM)
        cv.create_text(self.width-px(18), px(22), text="Ctrl + K", font=a.font(12), anchor="e", fill=MUTED)
        self.search = tk.Entry(cv, textvariable=self.query, fg=CREAM, bg=SURFACE, insertbackground=MINT,
                               font=a.font(15), bd=0, highlightthickness=1, highlightbackground=MUTED, highlightcolor=MINT)
        self.search.place(x=px(18), y=px(45), width=self.width-px(36), height=px(36))
        self.tabs = []
        step = (self.width-px(30))//4
        for i, label in enumerate(GROUPS):
            b = tk.Button(cv, text=a.ui_word(label), font=a.font(13, True), cursor="hand2", bd=0,
                          activebackground=CREAM, activeforeground=BG, command=partial(self.filter, i))
            b.place(x=px(18)+i*step, y=px(93), width=step-px(6), height=px(29))
            self.tabs.append(b)
        for arrow, direction, x in (("‹", -1, 85), ("›", 1, 50)):
            b = tk.Button(cv, text=arrow, font=a.font(17, True), command=lambda d=direction: self.move(d*self.rows),
                          bg=SURFACE, fg=CREAM, activebackground=MINT, activeforeground=BG, bd=0, cursor="hand2")
            b.place(x=self.width-px(x), y=px(137+43*self.rows), width=px(31), height=px(27))
        self.trace = self.query.trace_add("write", lambda *_: self.filter(self.group))
        t.bind("<Escape>", self.close)
        t.bind("<Control-k>", self.close)
        t.bind("<Return>", self.choose)
        for event, step in (("<Up>", -1), ("<Down>", 1), ("<Prior>", -self.rows), ("<Next>", self.rows)):
            t.bind(event, lambda e, n=step: self.move(n))
        t.bind("<MouseWheel>", lambda e: self.move(1 if e.delta < 0 else -1))
        cv.bind("<Button-1>", self.click)
        cv.bind("<Motion>", self.hover)
        self.filter(0)
        t.update_idletasks()
        w,h=t.winfo_reqwidth(),t.winfo_reqheight()
        x,y=dock.clamp(centre[0]-w//2, centre[1]-h//2, w, h+px(40), area)
        t.geometry(f"+{x}+{y+px(30)}")
        a.dark_title(t)
        if a.root.state() != "withdrawn":
            t.deiconify()
            t.lift()
            self.search.focus_set()

    def filter(self, group):
        self.group = group
        for i,b in enumerate(self.tabs):
            b.configure(fg=BG if i==group else MUTED, bg=MINT if i==group else SURFACE)
        parts = self.query.get().casefold().split()
        self.matches = [v for v in self.items if (not group or group == v[0]) and all(p in v[2] for p in parts)]
        self.index = self.start = 0
        self.draw()
        self.search.focus_set()

    def move(self, step):
        if self.matches:
            self.index = (self.index+step) % len(self.matches)
            self.start = min(self.index, max(self.start, self.index-self.rows+1))
            self.draw()
        return "break"

    def draw(self):
        a,cv,px = self.a,self.cv,self.a.px
        cv.delete("results")
        def text(x, y, s, colour, size=13, anchor="w"):
            cv.create_text(x, y, text=s, fill=colour, font=a.font(size), anchor=anchor, tags="results")
        for j,(group,name,_,_) in enumerate(self.matches[self.start:self.start+self.rows]):
            y = px(134 + j*43)
            chosen = j+self.start == self.index
            cv.create_rectangle(px(18),y,self.width-px(18),y+px(39),width=0,fill=ACTIVE if chosen else ROW,tags="results")
            cv.create_rectangle(px(18),y+px(7),px(21),y+px(32),width=0,fill=COLOURS[group],tags="results")
            text(px(32),y+px(19),a.fit(name,a.font(14),self.width-px(202)),CREAM,14)
            text(self.width-px(36),y+px(19),a.ui_word(GROUPS[group])+"   ›",COLOURS[group],12,"e")
        if not self.matches:
            text(self.width//2,px(169),a.ui_word("没有匹配的入口"),MUTED,14,"center")
        y = px(151 + self.rows*43)
        text(px(18),y,a.ui_word("输入搜索")+"    ↑ ↓    Enter    Esc",MUTED,12)
        text(self.width-px(98),y,f"{self.index+1 if self.matches else 0} / {len(self.matches)}",MINT,12,"e")

    def at(self, e):
        px = self.a.px
        j, gap = divmod(e.y-px(134),px(43))
        if px(18)<=e.x<self.width-px(18) and gap<px(39) and 0<=j<self.rows and self.start+j<len(self.matches):
            return self.start+j

    def hover(self, e):
        i = self.at(e)
        self.cv.configure(cursor="hand2" if i is not None else "")
        if i is not None and i != self.index:
            self.index=i
            self.draw()

    def click(self, e):
        i = self.at(e)
        if i is not None:
            self.index=i
            self.choose()

    def choose(self, event=None):
        if self.matches:
            go = self.matches[self.index][3]
            self.close()
            go()
        return "break"

    def close(self, event=None):
        self.query.trace_remove("write", self.trace)
        self.a.quick = None
        self.top.destroy()
        return "break"
