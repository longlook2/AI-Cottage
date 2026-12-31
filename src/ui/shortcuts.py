"""小屋内的快捷入口：找窗口、找人、安排活动、拨开关。不派团队任务，不保存搜索词。"""
import tkinter as tk
from collections import namedtuple
from functools import partial
from types import SimpleNamespace

from src.ui import dock
from src.residents.banter import NAMES
from src.residents.house import LEISURE
from src.ui.pocket import ACCENT, GOLD

BG, SURFACE, ROW, ACTIVE = "#181827", "#24263a", "#202136", "#30454d"
CREAM, MUTED, MINT = "#fff3df", "#b9b9cf", "#85ebca"
GROUPS = ("全部", "伙伴", "生活", "学习", "工具")
COLOURS = (CREAM, "#7fbcff", "#ffb58e", MINT, "#bcafff")
CALL, CALL_BACK, OFF = "#ff9886", "#442738", "#565873"
STATE = {"busy": MINT, "waiting": CALL, "idle": GOLD, "offline": MUTED}
WHO = {"claude": "", "gpt": "gpt chatgpt openai", "muse": "秘书 meta secretary", "gemini": "google 反重力 antigravity"}
DOING = {"brew": "coffee", "pet": "摸猫 cat", "stretch": "stretch", "water": "浇水 薄荷 plant", "feed": "fish", "vinyl": "音乐 music",
         "novel": "看书 read", "watch": "river", "stars": "星星 stars", "plan": "schedule"}
# who 是哪位伙伴，on 问开关现在开没开。
Entry = namedtuple("Entry", "group label alias go who on", defaults=(None, None))


def entries(a):
    """能找到的都在这里。失效的部件不列出来。"""
    calling = a.callers() if a.data else ()
    for who in sorted(NAMES, key=lambda w: w not in calling) if a.data else ():  # 在等你的排最前
        yield Entry(1, NAMES[who], WHO[who] + " 伙伴 小人", partial(meet, a, who), who)

    def visit(tab):
        part = a.nook["resident"]
        a.nook_open(part)
        if part.win and part.win.alive():
            part.win.page(tab)

    if "resident" in a.nook:
        yield Entry(2, "小屋主人", "换装 互动 单聊 avatar dress chat", partial(visit, "home"))
        if a.house.resident:
            yield Entry(2, "我的房间", "书桌 台灯 卧室 room", partial(visit, "room"))
    for key, group, alias in (
        ("focus", 3, "专注 番茄钟 陪读 focus timer"), ("notes", 3, "便签 notes"),
        ("seat", 2, "沙发 群聊 sofa"), ("keep", 4, "存档 回退 backup restore"),
        ("shelf", 3, "书架 shelf"), ("quiz", 3, "抽问卡 quiz"),
        ("crafts", 2, "拼图 puzzle"), ("theatre", 2, "电影 story"), ("weekly", 4, "周报 weekly"),
        ("guide", 4, "帮助 guide")):
        if key in a.nook:
            part = a.nook[key]
            yield Entry(group, part.label, alias, partial(a.nook_open, part))
    if "resident" in a.nook:
        for tab, label, alias in (("cat", "陪猫咪玩", "摸猫 cat"), ("gifts", "伙伴礼物", "送礼 gifts"),
                                  ("friends", "好感度", "关系 friends"), ("invites", "伙伴邀约", "邀请 invites")):
            yield Entry(2, label, alias, partial(visit, tab))
    yield Entry(2, "小屋对话", "聚会 chat", a.open_chat)
    yield Entry(2, "河湾生活", "布置 家具 decor", a.open_studio)
    yield Entry(2, "奇遇图鉴", "事件 album", a.open_album)
    yield Entry(3, "码头手账", "日程 天气 agenda", a.open_journal)
    yield Entry(4, "小屋生活日志", "log", a.open_life)
    yield Entry(4, "团队", "协作 team", a.open_team)
    for what in a.actions():
        yield Entry(1, LEISURE[what], "安排活动 " + DOING.get(what, ""), partial(a.invite, what))
    yield Entry(1, "Claude 和 Codex 碰杯", "安排活动 咖啡 cheers", a.pair)
    yield Entry(2, "来个随机事件", "奇遇 random", a.manual_moment)
    yield Entry(4, "额度和用量", "剩余 重置 quota usage", partial(usage, a))
    for name, label, alias in (("open_quota", "填 Claude 额度", "quota"), ("open_gemini", "Gemini 状态与额度", "反重力 antigravity agy quota usage"),
                               ("open_setup", "语言 / Language · Setup", "设置 城市 天气 settings city"),
                               ("replay", "重看引导", "教程 介绍 tour intro")):
        if hasattr(a, name):  # 有的版本没有这几样
            yield Entry(4, label, alias, getattr(a, name))
    s, mini = a.settings, a.settings["mini"]
    yield Entry(4, "打开大窗" if mini else "小窗", "切换 大小 mini full window", a.toggle_mini)
    yield Entry(4, "提示音", "设置 声音 静音 sound mute settings", a.toggle_sound, None, lambda: s["sound"])
    if mini:
        yield Entry(4, "固定展开，不自动收回", "设置 pin settings", a.toggle_pin, None, lambda: s["pin"])
    else:
        yield Entry(4, "大窗置顶", "设置 top settings", a.toggle_top, None, lambda: s["top"])


def meet(a, who):
    """找人：在等你的直接带你去，其余弹出他的小卡片。"""
    if who in a.callers():
        return a.visit(who)
    root = a.root
    a.show_person(SimpleNamespace(x_root=root.winfo_rootx() + root.winfo_width() // 2, y_root=root.winfo_rooty() + root.winfo_height() // 3), who)


def usage(a):
    """额度和用量在大窗下面那排卡片上最全。"""
    if a.settings["mini"]:
        a.toggle_mini()
    a.pick_tab("today")
    a.tell("额度和用量在下面这排卡片上")


class Quick:
    def __init__(self, a):
        self.a = a
        px = a.px
        self.items = [(e, a.ui_word(e.label), (a.ui_word(e.label) + " " + e.label).casefold(), e.alias.casefold()) for e in entries(a)]
        self.faces, self.seen, self.timer = {}, None, None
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
        step = (self.width-px(30))//len(GROUPS)
        for i, label in enumerate(GROUPS):
            word, size = a.ui_word(label), 13
            while size > 9 and a.font(size, True).measure(word) > step-px(12):
                size -= 1
            b = tk.Button(cv, text=word, font=a.font(size, True), cursor="hand2", bd=0,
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
        self.timer = t.after(1000, self.tick)

    def filter(self, group):
        self.group = group
        for i,b in enumerate(self.tabs):
            b.configure(fg=BG if i==group else MUTED, bg=MINT if i==group else SURFACE)
        parts = self.query.get().casefold().split()
        found = [v for v in self.items if (not group or group == v[0].group) and all(p in v[2] or p in v[3] for p in parts)]
        self.matches = sorted(found, key=lambda v: not all(p in v[2] for p in parts))  # 名字对上的排在别名前面
        self.index = self.start = 0
        self.draw()
        self.search.focus_set()
        if parts and self.matches and self.matches[0][0].label == LEISURE["brew"]:
            self.a.toured("搜咖啡")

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
        self.seen = self.facts()
        for j,(e,name,_,_) in enumerate(self.matches[self.start:self.start+self.rows]):
            y = px(134 + j*43)
            chosen, tint, left, right = j+self.start == self.index, COLOURS[e.group], px(32), self.width-px(36)
            calling = e.who and e.who in a.callers()
            if e.who:
                tint = CALL if calling else ACCENT[e.who]
            cv.create_rectangle(px(18),y,self.width-px(18),y+px(39),width=0,fill=ACTIVE if chosen else CALL_BACK if calling else ROW,tags="results")
            cv.create_rectangle(px(18),y+px(7),px(21),y+px(32),width=0,fill=tint,tags="results")
            if e.who:
                cv.create_image(px(28),y+px(39),image=self.face(e.who),anchor="sw",tags="results")
                left = px(74)
            text(left,y+px(19),a.fit(name,a.font(14),self.width-px(170)-left),CREAM,14)
            if e.on:
                self.switch(right-px(34),y+px(10),e.on())
            elif e.who:
                state = a.state(e.who)[0]
                word = a.ui_word("在等你" if calling else a.doing(e.who))
                text(right,y+px(19),a.fit(word,a.font(12),px(150))+"   ›",STATE[state],12,"e")
            else:
                text(right,y+px(19),a.ui_word(GROUPS[e.group])+"   ›",tint,12,"e")
        if not self.matches:
            text(self.width//2,px(169),a.ui_word("没有匹配的入口"),MUTED,14,"center")
        y = px(151 + self.rows*43)
        text(px(18),y,a.ui_word("输入搜索")+"    ↑ ↓    Enter    Esc",MUTED,12)
        text(self.width-px(98),y,f"{self.index+1 if self.matches else 0} / {len(self.matches)}",MINT,12,"e")

    def face(self, who):
        """伙伴的头像，只取头和肩膀。"""
        if who not in self.faces:
            zoom = max(1, round(2*self.a.scale))
            small = tk.PhotoImage(master=self.top)
            small.tk.call(small, "copy", self.a.avatar(who), "-from", 3, 4, 21, 22, "-zoom", zoom)
            self.faces[who] = small
        return self.faces[who]

    def switch(self, x, y, on):
        """画一个拨钮：亮着就是开。"""
        cv, px = self.cv, self.a.px
        for a, b, w, h in ((0, 2, 34, 15), (2, 0, 30, 19)):
            cv.create_rectangle(x+px(a),y+px(b),x+px(a+w),y+px(b+h),width=0,fill=MINT if on else OFF,tags="results")
        left = 18 if on else 3
        cv.create_rectangle(x+px(left),y+px(3),x+px(left+13),y+px(16),width=0,fill=BG if on else CREAM,tags="results")

    def facts(self):
        a = self.a
        return a.data and [(a.state(w)[0], a.doing(w)) for w in NAMES], a.data and tuple(a.callers())

    def tick(self):
        """开着的时候，伙伴的状态变了就跟着变。"""
        if self.facts() != self.seen:
            self.draw()
        self.timer = self.top.after(1000, self.tick)

    def row(self):
        """第一条结果在画布上的 (x, y, 宽, 高)。"""
        px = self.a.px
        return px(18), px(134), self.width-px(36), px(39)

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
            e = self.matches[self.index][0]
            if e.on:  # 拨开关不关窗，看得见变了没有
                e.go()
                self.draw()
            else:
                tour = self.a.tour
                self.a.toured(e.label)
                self.close()
                e.go()
                if tour and tour is self.a.tour and e.label == LEISURE["brew"]:
                    tour.draw()  # 这才知道是谁去的
        return "break"

    def close(self, event=None):
        self.query.trace_remove("write", self.trace)
        if self.timer:
            self.top.after_cancel(self.timer)
        self.a.quick = None
        self.top.destroy()
        return "break"
