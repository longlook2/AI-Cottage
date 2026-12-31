"""第一次进屋，Muse 带着走一圈：先按顺序点一遍顶栏，再在小窗里试固定和收起，最后演习有人在等、坐小沙发。
周围压成灰色，只有要点的地方亮着。前五个入口还要跟着亮框真的用一遍。按「下一步」会收起刚打开的窗口。随时能跳过。不读记录，不发请求，也不派单。"""
import time
import tkinter as tk

from src.life import decor
from src.ui import dock
from src.ui import wharf
from src.art.art import H, W, ROOMS
from src.residents.banter import NAMES as PEOPLE
from src.ui.nook_ui import rows
from src.i18n.translations import tr

CARD, INK, SOFT, GOLD, MINT, DARK = "#2b2c45", "#fff1da", "#c0bfd6", "#ffd28d", "#91ead1", "#161624"
STEPS = "find", "chat", "journal", "team", "life", "language", "more", "mini", "pin", "fold", "call", "seat"
SMALL = "mini", "pin", "fold"  # 这几步在小窗里走
BUTTONS = {"find": "快捷入口", "chat": "小屋对话", "journal": "码头手账", "team": "团队", "life": "河湾生活", "language": "切换语言", "more": "更多", "mini": "小窗"}
NAMES = {**BUTTONS, "pin": "固定展开", "fold": "收成悬浮条", "call": "有人等你", "seat": "小沙发"}
PATIENCE = 600  # 卡片一直没人理，十分钟后小人照常过日子
PLAYING = "waiting", "ask"  # 演习时 Codex 摆的样子，和菜单里的动作预览一样
WIDE = 372      # 一行字最多多宽
CALLER = 88, 82, 34, 48  # Codex 等人时站在书房门口，连感叹号一起圈住。小屋图上的坐标
HELLO = "我是 Muse，先带你认识这排按钮。"
CLICK = "点一下亮框里的按钮"
AFTER = "看完点「下一步」，我来收起窗口"
AWAY = "收好了。点一下这一条就展开，鼠标离开再收回。点「大窗」回来，我接着带你看。"  # 小窗讲过了，又收起来
F1 = "忘了哪个按钮是做什么的，按 F1 就能查。"
# 先说要点哪里。顶栏的按钮用 TOOLS 里那句。
ASK = {
    "pin": "鼠标离开，小窗会自己收回。点亮框里的图钉，它就一直开着。",
    "fold": "要腾地方时，点亮框里的双箭头，收成悬浮条。",
    "call": "来演习一次：Codex 假装在等你，头上冒了感叹号。点他一下。",
    "seat": "点这张小沙发，坐进客厅。可以和大家说话，也能叫他们一起喝咖啡、拼图。",
}
DONE = {
    "mini": "收好了，它靠在屏幕角上。点一下这一条，把它展开。",
    "pin": "固定好了。再点一次图钉，就恢复自动收回。",
    "fold": "又收好了。这一条上能看到谁在忙、额度还剩多少。点「下一步」回大窗。",
    "call": "就是这样。真有人等你时，点一下就打开他的程序，要不要批准由你决定。任务栏图标上的数字，是有几个人在等。",
    "call off": "就是这样。真有人等你时，点一下就打开他的程序。想用的话，先在「更多 → 语言 / Language · Setup」里打开状态读取和审批提醒。",
    "seat": "你坐下了。在刚打开的窗口里写一句，他们会回你。关掉窗口就是起身。",
}
# 点开以后讲里面怎么用。左边是窗口上真有的字。
INSIDE = {
    "find": (("输入搜索", "打几个字，按回车就打开。"), ("分类", "按伙伴、生活、学习、工具分开看。"),
             ("开关", "提示音这类设置，点一下就切换。"), ("Ctrl+K", "在小屋里随时按，都能叫出它。")),
    "chat": (("谁来", "选两到四位伙伴，或者随机。"), ("做什么", "点一个活动就开始，上面会出现他们的对话。"),
             ("上一段", "翻看以前的聊天。"), ("约定", "约好时间，到点他们自己去。")),
    "journal": (("导入日程", "三步放进 Notion 里的课和任务，不要密钥。"), ("学习任务", "作业、截止日期和复习。旁边是课程日程。"),
                ("隐藏标题", "旁边有人时点它，只显示时间。")),
    "team": (("接口设置", "第一次用，先在这里接好账号或密钥。"), ("新任务", "写清要做什么，再选主笔。"),
             ("开启本次协作", "点它还会再问一次，写明次数和可能的费用。不确认就不发送。")),
    "life": (("布置小屋", "点配色看效果，拖绿框换摆设的位置。"), ("保存并应用", "满意了点它，才会真的换上。"), ("伙伴关系", "看他们四个处得怎么样。")),
    "language": (("七种语言", "点一种，按钮和窗口马上换。"), ("故事和对白", "也跟着换。你写的字不动。")),
    "more": (("语言 / Language · Setup", "换城市，开关天气、用量读取和审批提醒。"), ("Gemini 状态与额度", "看它在反重力版里做什么、还剩多少额度。两项默认关着。"),
             ("小屋里的东西", "便条板、成果书架和存档备份都在这里。"),
             ("安排活动", "叫他们冲咖啡、看书或者看河。"), ("重看引导", "想再走一圈，就点它。")),
}


# 每个入口都真的用一遍：叫人冲咖啡、听一段聊天、看示例日程、排一次分工、换一次摆设。
# 除了那段聊天，别的都不留下：示例、试选和布置，走到下一步就撤回。
PRACTICE = {
    "find": ("搜咖啡", "冲咖啡"),
    "chat": ("四人一起", "闲聊", "听他们聊", "角色记忆"),
    "journal": ("课程日程", "学习任务", "导入日程"),
    "team": ("示例任务", "Claude", "标准"),
    "life": ("配色", "换摆件", "伙伴关系"),
}


TIPS = {
    "搜咖啡": "在搜索框里打「咖啡」。",
    "冲咖啡": "按回车，或者点亮框里这一行。",
    "四人一起": "把四位伙伴都叫上。",
    "闲聊": "再挑件事做，他们马上聊起来。",
    "听他们聊": "他们往沙发走了，对话会一句句出现，大约半分钟。",
    "角色记忆": "翻开记忆，刚才那段就记在里面。",
    "课程日程": "打开课表，看看上课时间。",
    "学习任务": "切到任务，查看作业和截止日期。",
    "导入日程": "打开导入说明就好，不用选择文件。",
    "新任务": "回到任务页。这次不派单，不收费。",
    "示例任务": "点一下任务框，我替你写一句示例。不派单，不收费。",
    "Claude": "试选 Claude 当主笔，看分工变化。练习结束后恢复原选择。",
    "标准": "换成标准模式，下面的请求次数会跟着变。",
    "布置小屋": "打开布置页，准备试一款配色。",
    "配色": "点亮框预览新配色，不用保存。",
    "换摆件": "按住左边的绿框，拖到右边的绿框再松开。",
    "伙伴关系": "看看四位伙伴最近相处得怎么样。",
}
NO_CHAT = "翻开记忆，看看伙伴记住了哪些对话。"     # 现在凑不齐人，没聊成
CUT = "这段没聊完，不会记下来。聊完的会留在这里。"
WAIT = "聊完就能往下走"
BREWING = "{x} 去冲咖啡了，看看屋里。"
NOBODY = "现在没人有空冲咖啡，闲下来再叫他们。"
PLAN = "看亮框：谁做什么、最多请求几次，派单前都会写明。这句示例会自动清掉。"
SAMPLE = "把下周的复习排成三天计划，每天不超过两小时。"
ROWS = "示例 · 天文观测", "示例 · 小组讨论", "示例 · 提交报告", "示例 · 复习月相"


TOOLS = {
    "快捷入口": "搜伙伴、活动或设置，按回车打开。",
    "小屋对话": "看伙伴聊天、翻阅往事和约定。",
    "码头手账": "查看已导入的课程日程和学习任务。",
    "团队": "安排协作任务。打开面板不会派单，确认后可能收费。",
    "河湾生活": "换配色、摆家具，看看伙伴之间的关系。",
    "切换语言": "切换界面语言，支持七种语言。",
    "更多": "找设置、备份、活动和新手引导。",
    "小窗": "缩到桌角看状态，点「大窗」返回。",
}


def table(a, parent, lines):
    """左边是名字，右边是一句说明，一行深一行浅。自己折行，标点不落单。"""
    px = a.px
    box = tk.Frame(parent, bg=DARK)
    box.columnconfigure(1, weight=1)
    for i, (name, detail) in enumerate(lines):
        bg = DARK if i % 2 == 0 else "#212135"
        tk.Label(box, text="\n".join(rows(tr(a, name), a.font(13, True), px(150))), font=a.font(13, True), anchor="w", justify="left", bg=bg, fg=MINT,
                 padx=px(10), pady=px(5)).grid(row=i, column=0, sticky="nsew")
        tk.Label(box, text="\n".join(rows(tr(a, detail), a.font(13), px(326))), font=a.font(13), anchor="w", justify="left",
                 bg=bg, fg=INK, padx=px(9), pady=px(5)).grid(row=i, column=1, sticky="nsew")
    return box


class ToolbarHelp:
    """悬停或键盘焦点看一项，F1 查看整排。窗口重建时取消计时。"""
    def __init__(self, a):
        self.a = a
        self.timer = self.tip = self.panel = None
        for key in TOOLS:
            b = a.top_buttons[key]
            for event in ("<Enter>", "<FocusIn>"):
                b.bind(event, lambda e, k=key: self.schedule(k), add="+")
            for event in ("<Leave>", "<FocusOut>", "<ButtonPress>", "<KeyPress>"):
                b.bind(event, self.hide, add="+")

    def hide(self, event=None):
        if self.timer:
            self.a.root.after_cancel(self.timer)
            self.timer = None
        if self.tip:
            self.tip.destroy()
            self.tip = None

    def close(self, event=None):
        self.hide()
        if self.panel:
            self.panel.destroy()
            self.panel = None

    def schedule(self, key):
        self.hide()
        if not self.panel and not self.a.tour:  # 带路的卡片已经在讲了
            self.timer = self.a.root.after(400, self.show, key)

    def show(self, key):
        self.hide()
        a, px = self.a, self.a.px
        b = a.top_buttons[key]
        if self.panel or not b.winfo_exists():
            return
        t = self.tip = tk.Frame(a.ui, bg=DARK, highlightbackground=MINT, highlightthickness=1)
        tk.Label(t, text=tr(a, TOOLS[key]), fg=INK, bg=DARK, font=a.font(13), wraplength=px(326),
                 justify="left").pack(side="left", padx=px(10), pady=px(7))
        tk.Label(t, text="F1", fg=MINT, bg=DARK, font=a.font(12, True)).pack(side="left", padx=(0, px(9)))
        t.update_idletasks()
        right = int(b.place_info()["x"])
        x = right - (b.winfo_reqwidth() + t.winfo_reqwidth()) // 2
        t.place(x=max(px(8), min(x, int(a.ui["width"]) - t.winfo_reqwidth() - px(8))),
                y=int(b.place_info()["y"]) + b.winfo_reqheight() + px(7))
        t.lift()

    def toggle(self):
        if self.panel:
            self.close()
            return
        self.hide()
        a, px = self.a, self.a.px
        t = self.panel = tk.Frame(a.ui, bg=CARD, padx=px(10), pady=px(10),
                                  highlightbackground=MINT, highlightthickness=1)
        head = tk.Frame(t, bg=CARD)
        head.pack(fill="x", pady=(0, px(8)))
        tk.Label(head, text=tr(a, "顶栏说明") + "   ·   F1", bg=CARD, fg=GOLD,
                 font=a.font(15, True)).pack(side="left")
        tk.Button(head, text="Esc  ×", command=self.close, relief="flat", bd=0, bg=DARK,
                  fg=INK, cursor="hand2", font=a.font(13)).pack(side="right")
        table(a, t, TOOLS.items()).pack(fill="x")  # 与顶栏同序，只是说明，不调用任何入口
        t.place(x=int(a.ui["width"]) - px(24), y=px(68), anchor="ne")
        t.lift()


SHADE, HOLE, DIM = "#33333f", "#010203", .66  # 灰布的颜色、挖空用的颜色、有多浓


class Shade:
    """带路时盖在小屋上的灰布，只留要点的地方。洞是真的，点得到下面的按钮。
    用到才开窗口，收起就关掉：大窗小窗互换时 Windows 会换一个主窗口，旧的灰布认不得它，会掉到后面去。"""
    def __init__(self, tour, inner=False):
        self.inner = inner
        self.tour, self.a, self.top, self.box, self.timer, self.thick = tour, tour.a, None, None, None, 0

    @property
    def on(self):
        return bool(self.top)

    def spread(self):
        t = self.top = tk.Toplevel(self.a.root, bg=SHADE)
        t.withdraw()
        t.overrideredirect(True)
        t.attributes("-alpha", 0, "-transparentcolor", HOLE)
        self.cv = tk.Canvas(t, bg=SHADE, bd=0, highlightthickness=0)
        self.cv.pack(fill="both", expand=True)
        self.hole = self.cv.create_rectangle(0, 0, 0, 0, fill=HOLE, width=0)
        if self.inner:
            self.border = self.cv.create_rectangle(0, 0, 0, 0, outline=GOLD, width=max(2, self.a.px(3)))
        self.cv.bind("<Button>", self.tour.nudge)
        t.bind("<Escape>", lambda e: self.tour.stop())

    def aim(self, box, small):
        """洞从上一处滑到这一处。第一次慢慢变灰。"""
        self.halt()
        if not self.top:
            self.spread()
        first, old, self.box = self.top.state() == "withdrawn", self.box, box
        if self.inner:
            self.dig(box)
        if self.a.root.state() != "normal":  # 测试里不露面，最小化时也不用
            return self.dig(box)
        self.top.attributes("-topmost", bool(small or self.a.settings["top"]))  # 大窗置顶时也要跟着，不然会把大窗拉下来
        self.fit()
        still = self.a.house.still
        if first:
            self.top.attributes("-alpha", DIM if still else 0)
            self.top.deiconify()
        if self.inner or still or not first and old == box:
            self.thick = .48 if self.inner else DIM
            self.top.attributes("-alpha", self.thick)
            return self.dig(box)
        self.slide(box if first else old, box, self.thick, 1)

    def slide(self, old, new, thick, n, of=9):
        """九小步，前快后慢。"""
        k = 1 - (1 - n / of) ** 3
        self.thick = thick + (DIM - thick) * k
        self.top.attributes("-alpha", self.thick)
        self.dig([a + (b - a) * k for a, b in zip(old, new)])
        self.timer = self.top.after(18, self.slide, old, new, thick, n + 1) if n < of else None

    def dig(self, box):
        x, y, w, h = map(round, box)
        self.cv.coords(self.hole, x, y, x + w, y + h)
        if self.inner:
            d = self.a.px(3)
            self.cv.coords(self.border, x-d, y-d, x+w+d, y+h+d)

    def fit(self):
        """正好盖住小屋里面，标题栏留着能拖。"""
        r = self.tour.child if self.inner else self.a.root
        self.top.geometry(f"{r.winfo_width()}x{r.winfo_height()}+{r.winfo_rootx()}+{r.winfo_rooty()}")

    def halt(self):
        if self.timer:
            self.top.after_cancel(self.timer)
            self.timer = None

    def hide(self):
        self.halt()
        if self.top:
            self.top.destroy()
        self.top, self.thick = None, 0


def over(a, b):
    """两个 (x, y, 宽, 高) 叠在一起的面积。"""
    return max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])) * max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))


def gap(a, b):
    """两个框隔多远。"""
    return max(0, b[0] - a[0] - a[2], a[0] - b[0] - b[2]) + max(0, b[1] - a[1] - a[3], a[1] - b[1] - b[3])


class Tour:
    def __init__(self, app):
        self.a, self.left, self.done, self.small = app, list(STEPS), False, False
        self.rings, self.card, self.late, self.since, self.called = [], None, None, time.time(), False
        self.cover = None         # 刚弹出来的菜单占的地方
        self.past = []            # 按「下一步」走过的，能退回去
        self.shade, self.blink, self.had = Shade(self), None, set()
        self.focus = Shade(self, inner=True)
        self.child, self.tasks, self.round, self.typing = None, (), 0, None
        self.usage = app.monitor  # 开始时开没开，中途打开了也不换说法
        self.moved = app.root.bind("<Configure>", self.follow, add="+")
        app.root.bind_class("Toplevel", "<Map>", self.settle_soon)  # 又开了别的窗口，卡片让开

    @property
    def step(self):
        return self.left[0]

    @property
    def hold(self):
        """等着点小窗顶上的按钮，先别自己收回。"""
        return self.small and self.step in ("pin", "fold") and not self.done

    @property
    def paused(self):
        """小窗那几步讲过了，又收成了小窗：等回大窗再接着讲。"""
        return self.small and self.step not in SMALL

    def holding(self, now):
        """带路时先不聚会，也不出奇遇。人走开太久就不等了。"""
        return 0 <= now - self.since < PATIENCE

    # ----- 走到哪了 -----

    @property
    def task(self):
        return self.tasks[self.round] if self.round < len(self.tasks) else None

    @property
    def ready(self):
        return self.done and not self.task

    def begin_practice(self):
        a, name = self.a, self.step
        if name == "find":
            top = a.quick.top
            a.root.after_idle(self.keep_typing)  # 灰布和卡片刚出来，光标要留在搜索框里
        elif name == "chat":
            top = a.chat_win
            self.pair = a.chat_pair
            if a.preview:
                a.act_out(None, "", "")  # 冲咖啡是预览，收掉才能聚会
        elif name == "journal":
            top = a.journal
        elif name == "team":
            if a.team.running or a.team.worker:
                return  # 正在协作，不能切页
            top = a.team.top
            self.kept = a.team.lead, a.team.saver
        else:
            top = a.studio.top
            self.theme = next(k for k in decor.THEMES if k != a.studio.draft[0])
        self.child, self.tasks, self.round = top, self.lineup(name), 0
        self.bindings = [(event, top.bind(event, fn, add="+"))
                         for event, fn in (("<Configure>", self.follow), ("<Destroy>", self.closed))]

    def lineup(self, name):
        """这次练哪几样。眼下做不了的就不排，免得卡住。"""
        a, tasks = self.a, PRACTICE[name]
        if name == "chat":
            if a.house.scene:  # 正好在聊，直接听
                return tasks[2:]
            if a.chat_blocked() or len(a.social.candidates(a.house, a.settings["cameos"])) < len(PEOPLE):
                return tasks[0], tasks[3]
        elif name == "journal" and not a.agenda.updated:
            a.sample = wharf.sample([tr(a, s) for s in ROWS], time.time())
        elif name == "team":
            if a.team.kind:
                return ("新任务",) if a.team.page else ()  # 专项任务没有手选主笔
            if a.team.draft.strip():  # 主人写到一半的不动
                tasks = tasks[1:]
            if a.team.saver is False:
                tasks = tasks[:-1]
            if a.team.page:
                return "新任务", *tasks
        elif name == "life":
            if not a.studio.swap():
                tasks = tasks[0], tasks[2]
            if a.studio.tab:
                return "布置小屋", *tasks
        return tasks

    def fill(self, event=None, n=0):
        """替主人把示例一个字一个字写进任务框。"""
        box = self.a.team.editor
        self.typing = None
        if self.task != "示例任务" or not box or not box.winfo_exists():
            return
        text = tr(self.a, SAMPLE)
        box.delete("1.0", "end")
        box.insert("1.0", text[:n + 2])
        if n + 2 < len(text):
            self.typing = self.a.root.after(28, self.fill, None, n + 2)
        else:
            self.did("示例任务")

    def closed(self, event):
        if event.widget is self.child:
            finished = self.ready
            self.detach()
            self.done = finished  # 没做完就关窗，重新指向入口
            if self.a.tour is self and self.card and self.card.winfo_exists() and self.a.ui.winfo_exists() and not self.a.building:
                self.draw()

    def detach(self, keep=False):
        """结束练习。按跳过时保留窗口，撤回临时选择，解除跟随。"""
        self.focus.hide()
        if self.typing:
            self.a.root.after_cancel(self.typing)
            self.typing = None
        if not self.child:
            return
        if self.child.winfo_exists():
            for event, tag in self.bindings:
                self.child.unbind(event, tag)
        if self.step == "chat":
            self.a.chat_pair = self.pair
            if keep:
                self.a.draw_chat()
        elif self.step == "journal" and self.a.sample:
            self.a.sample = None
            if keep:
                self.a.draw_journal(time.time())
        elif self.step == "team":
            team = self.a.team
            if not (team.running or team.worker):
                if team.editor and team.editor.winfo_exists():  # 窗口正在关的话，关之前已经读过了
                    team.capture()
                team.lead, team.saver = self.kept
                if team.draft.strip() and tr(self.a, SAMPLE).startswith(team.draft.strip()):
                    team.draft = ""
                team.editor = None  # 不然收窗时又把示例读回来
                if keep and team.top:
                    team.draw()
        self.child, self.tasks, self.round = None, (), 0

    @property
    def label(self):
        return self.theme if self.task == "配色" else self.task

    @property
    def listening(self):
        return self.task == "听他们聊"

    @property
    def planned(self):
        """团队练完了，亮着分工那一块，「开启本次协作」还压在灰布下面。"""
        return self.step == "team" and self.ready and bool(self.child) and not self.a.team.kind

    def control(self):
        return self.child.lessons[self.task]

    def aim_task(self):
        a, px = self.a, self.a.px
        self.child.update_idletasks()
        if self.listening:
            box = px(17), px(53), px(494), px(315)  # 对话那一块
        elif self.task == "换摆件":
            z = a.studio.z
            (x, y), (u, v) = map(a.studio.middle, a.studio.swap())
            box = x - 11 * z, min(y, v) - 14 * z, u - x + 22 * z, abs(v - y) + 28 * z
            a.studio.cv.delete("hint")
            a.studio.cv.create_line(x + 12 * z, y, u - 12 * z, v, fill=GOLD, width=max(2, 2 * z), arrow="last",
                                    arrowshape=(7 * z, 8 * z, 4 * z), dash=(6, 5), tags="hint")
        elif self.step == "life":
            box = a.studio.targets[self.label]
        elif self.task == "冲咖啡":
            box = a.quick.row()
        elif self.planned:
            box = [a.team.px(n) for n in (30, 463, 484, 93)]
        else:
            b = a.quick.search if self.task == "搜咖啡" else a.team.editor.master if self.task == "示例任务" else self.control()
            box = b.winfo_x(), b.winfo_y(), b.winfo_width(), b.winfo_height()
            if self.task == "示例任务":
                a.team.editor.bind("<Button-1>", self.fill)
        self.focus.aim(box, False)

    def did(self, name, cover=None):
        """主人点了哪样东西。正好是指着的那样，就算做完。"""
        if self.task and name == self.label:
            if name == "闲聊" and not self.a.house.scene:  # 刚好有人忙起来，没聊成
                self.tasks = tuple(t for t in self.tasks if t != "听他们聊")
            self.round += 1
            self.since = time.time()
            if name == "搜咖啡":
                self.a.root.after_idle(self.keep_typing)
        elif name == "pin" and not self.a.settings["pin"]:
            self.done = self.done and self.step != "pin"  # 又点了一次，取消了固定
        elif name == self.step and not self.done:
            self.done, self.since, self.cover = True, time.time(), cover
            self.had = {str(w) for w in self.a.root.winfo_children()}  # 点开之前就有的窗口
            if name in PRACTICE:
                self.begin_practice()
            if name == "call":
                self.calm()
        else:
            return
        self.draw()

    def keep_typing(self):
        """换了卡片，光标还留在搜索框里，回车才有用。"""
        if self.a.quick and self.step == "find" and self.task:
            self.a.quick.search.focus_force()

    def enough(self):
        """不等他们聊完了。"""
        if self.a.house.scene:
            self.a.end_chat()  # 散场时会接着往下走
        if self.listening:
            self.did("听他们聊")

    def next(self):
        if not self.ready or self.paused:
            return
        self.detach()
        a, name, done = self.a, self.left.pop(0), self.done
        self.past.append(name)
        self.done, self.since, self.cover = False, time.time(), None
        if name == "call":
            self.calm()
        if done:
            self.shut(name)
        if not self.left:
            return self.stop()
        if self.small and self.step not in SMALL:
            a.toggle_mini()  # 重搭窗口时会跟着重画
        elif self.small and a.folded:
            a.unfold()
        else:
            self.draw()
        self.enter()

    def enter(self):
        """到了演习这一步，马上开演，不等下一次刷新。"""
        if self.left and self.step == "call" and not self.small:
            self.called = False
            if self.a.data:
                self.a.direct()
                self.a.show()

    @property
    def behind(self):
        """上一步还在大窗里，才退得回去。"""
        return bool(self.past) and not self.small and self.past[-1] not in ("pin", "fold")

    def back(self):
        if not self.behind:
            return
        self.detach()
        if self.done:
            self.shut(self.step)
        if self.step == "call":
            self.calm()
        self.left.insert(0, self.past.pop())
        self.done, self.since, self.cover = False, time.time(), None
        self.draw()
        self.enter()

    def shut(self, name):
        """收起这一步打开的窗口。团队正在干活就留着。"""
        a = self.a
        if name == "find" and a.quick:
            a.quick.close()
        elif name == "life" and a.studio:
            a.studio.close()
        elif name == "team" and a.team and a.team.top and not (a.team.running or a.team.worker):
            a.team.close()
        elif name in ("chat", "journal"):
            top = a.chat_win if name == "chat" else a.journal
            if top and top.winfo_exists():
                top.destroy()
        elif name == "more":  # 从菜单里打开了什么，照点右上角的叉那样关上
            for top in a.root.winfo_children():
                if isinstance(top, tk.Toplevel) and top not in (self.card, self.shade.top) and str(top) not in self.had and top.winfo_viewable():
                    close = top.protocol("WM_DELETE_WINDOW")
                    top.tk.eval(close) if close else top.destroy()

    def arrange(self):
        """大窗小窗随时会换。小窗那几步放到小窗里讲，回到大窗就算讲过了。"""
        a, small = self.a, bool(self.a.settings["mini"])
        if small:
            ahead = [s for s in SMALL if s in self.left]
            if self.step not in SMALL and ahead:
                if self.ready:
                    self.left.pop(0)
                self.detach()
                self.left, self.done = ahead + [s for s in self.left if s not in ahead], False
            if self.step == "mini":
                self.done = a.folded
                if not a.folded:  # 展开了，接着讲图钉
                    self.left.remove("mini")
            if self.step == "pin" and a.settings["pin"] or self.step == "fold" and a.folded:
                self.done = True
        elif self.step in ("pin", "fold") or self.step == "mini" and self.done:
            self.left, self.done = [s for s in self.left if s not in SMALL], False
        if small != self.small:
            self.small, self.since = small, time.time()

    def stop(self):
        self.detach(keep=True)
        self.clear()
        self.shade.hide()
        if self.blink:
            self.a.root.after_cancel(self.blink)
        self.a.tour = None
        self.calm()
        self.a.root.unbind("<Configure>", self.moved)
        self.a.root.unbind_class("Toplevel", "<Map>")
        if self.late:
            self.a.root.after_cancel(self.late)

    def clear(self):
        for part in (*self.rings, self.card):
            if part and part.winfo_exists():
                part.destroy()
        self.rings, self.card = [], None

    # ----- 演习有人在等 -----

    @property
    def acting(self):
        return bool(self.left and self.step == "call" and not self.done and self.a.preview.get("gpt") == PLAYING)

    def pretend(self):
        """有了数据才开演，只演一次。"""
        if self.step == "call" and not (self.done or self.called or self.a.settings["mini"]):
            self.called = True
            self.a.preview["gpt"], self.a.preview_end = PLAYING, time.time() + PATIENCE

    def calm(self):
        """演完了，Codex 回到真实状态。"""
        if self.called and self.a.preview.get("gpt") == PLAYING:
            self.a.act_out(None, "", "")
        self.called = True

    def answer(self, who):
        """点到了假装在等的 Codex。他要是真的在等，就照平时那样去找他。"""
        if who != "gpt" or self.step != "call" or self.done or self.small:
            return False
        played = self.acting and who not in self.a.callers()  # 演习放久了会自己停，这时点他也算学会
        self.did("call")
        return played

    def knock(self, x, y):
        """圈里哪儿都算点到他。x、y 是小屋图上的坐标。"""
        left, top, w, h = CALLER
        return left <= x < left + w and top <= y < top + h and self.answer("gpt")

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
        if name == "call":
            left, top, _, _ = self.room()
            return left + CALLER[0] * a.zoom, top + CALLER[1] * a.zoom, CALLER[2] * a.zoom, CALLER[3] * a.zoom
        b = a.top_buttons[BUTTONS[name]]
        at, w = b.place_info(), b.winfo_reqwidth()
        return int(at["x"]) - w, int(at["y"]), w, b.winfo_reqheight()

    def head(self):
        """小窗顶上的图钉或双箭头，顶栏画布上的 (x, y, 宽, 高)。"""
        a, px = self.a, self.a.px
        n = next(i for i, h in enumerate(dock.HEADS) if h[0] == ("toggle_pin" if self.step == "pin" else "fold"))
        x = int(a.topbar["width"]) - px(28) * (n + 1)
        return x + px(4), px(4), px(28) - 2 * px(4), px(dock.HEAD) - 2 * px(4)

    def ring(self, box, ui=None):
        """四条细边围一圈，中间空着，照样点得到。"""
        thick = max(2, self.a.px(2 if ui else 3))
        ui, px = ui or self.a.ui, self.a.px
        x, y, w, h = box[0] - px(4), box[1] - px(4), box[2] + 2 * px(4), box[3] + 2 * px(4)
        for left, top, wide, tall in ((x, y, w, thick), (x, y + h - thick, w, thick), (x, y, thick, h), (x + w - thick, y, thick, h)):
            edge = tk.Frame(ui, bg=GOLD)
            edge.place(x=left, y=top, width=wide, height=tall)
            edge.lift()
            self.rings.append(edge)
        return x, y, w, h

    # ----- 卡片 -----

    def words(self):
        """这一步要说的话：正文，再加一句要做什么。"""
        name, a = self.step, self.a
        if self.paused:
            said = AWAY, ""
        elif name == "pin" and a.folded and not self.done:  # 没点图钉先收起来了，得先展开
            said = DONE["mini"], ""
        elif self.task:
            tip = TIPS[self.task]
            if self.task == "角色记忆":
                tip = NO_CHAT if "听他们聊" not in self.tasks else CUT if a.social.history and a.social.history[0].get("cut") else tip
            return tr(a, tip), tr(a, WAIT if self.listening else CLICK) if self.task not in ("搜咖啡", "冲咖啡", "示例任务", "换摆件") else ""
        elif name == "find" and self.done:
            who = next((w for w, p in a.house.people.items() if "brew" in (p.order, p.routine)), None)
            return tr(a, BREWING).format(x=PEOPLE[who]) if who else tr(a, NOBODY), ""
        elif self.planned:
            return tr(a, PLAN), tr(a, AFTER)
        elif self.done:
            said = DONE.get("call off" if name == "call" and not self.usage else name, ""), AFTER if name in INSIDE and name not in ("language", "more") else F1 if name == "seat" else ""
        else:
            said = ASK.get(name) or TOOLS[BUTTONS[name]], CLICK if name in BUTTONS else ""
        return [tr(a, s) if s else "" for s in said]

    def draw(self):
        """换语言、进出小窗都会重搭窗口，这里跟着重画。"""
        self.clear()
        a = self.a
        self.arrange()
        if not self.left:
            return self.stop()
        lit = None  # 灰布上亮着的地方
        if not self.small:
            lit = self.box = self.target()
            if not self.done:
                lit = self.box = self.ring(self.box)
            elif self.step == "seat":  # 最后要和大家说话，整间都亮
                lit = None
            elif self.listening or self.step == "find" and self.ready:  # 看他们在屋里走动
                lit = self.box = self.room()
        elif self.hold and a.topbar and not a.folded:
            lit = self.ring(self.head(), a.topbar)
        if lit:
            self.shade.aim(lit, self.small)
        else:
            self.shade.hide()
        if self.task or self.planned:
            self.aim_task()
        else:
            self.focus.hide()
        self.write()
        self.place()
        if a.root.state() == "normal":  # 测试里不露面
            self.card.deiconify()
            self.stack()

    def stack(self):
        """灰布上面是刚打开的窗口，最上面是卡片。"""
        a = self.a
        a.root.update_idletasks()
        for top in (self.shade.top, self.card):
            if top:
                dock.follow(top, a.root)
        if self.shade.on:
            for path in map(str, a.root.tk.splitlist(a.root.tk.call("wm", "stackorder", a.root._w))):
                if path not in (a.root._w, self.shade.top._w, self.card._w):
                    a.root.tk.call("raise", path)
        if self.focus.on:
            dock.follow(self.focus.top, self.child)
            self.focus.top.lift()
        self.card.lift()

    def nudge(self, event=None, n=6):
        """点在灰的地方，亮框闪三下。已经点开了，就闪卡片的边。"""
        if self.blink:
            self.a.root.after_cancel(self.blink)
            self.blink = None
        if event:
            self.stack()  # 点一下灰布会把它提到前面，放回去
        if self.focus.on:
            self.focus.cv.itemconfigure(self.focus.border, outline=GOLD if n % 2 else INK)
        for part in self.rings or [self.card]:
            if part and part.winfo_exists():
                part.configure(bg=GOLD if n % 2 else INK)
        if n > 1:
            self.blink = self.a.root.after(90, self.nudge, None, n - 1)

    def write(self):
        a, px = self.a, self.a.px
        t = self.card = tk.Toplevel(a.root, bg=GOLD)
        t.withdraw()
        t.overrideredirect(True)
        t.bind("<Escape>", lambda e: self.stop())
        if self.small or a.settings["top"]:
            t.attributes("-topmost", True)
        card = tk.Frame(t, bg=CARD, padx=px(14), pady=px(12))
        card.pack(padx=max(1, px(2)), pady=max(1, px(2)))
        card.columnconfigure(1, weight=1)
        self.face = a.avatar("muse").zoom(max(1, round(2 * a.scale)))
        tk.Label(card, image=self.face, bg=CARD).grid(row=0, column=0, padx=(0, px(12)), sticky="n")
        side = tk.Frame(card, bg=CARD)
        side.grid(row=0, column=1, sticky="new")

        def line(text, size, color, bold=False, gap=0):
            tk.Label(side, text="\n".join(rows(text, a.font(size, bold), px(WIDE))), bg=CARD, fg=color, font=a.font(size, bold),
                     justify="left", bd=0, padx=0, pady=0).pack(anchor="w", pady=(px(gap), 0))
        body, hint = self.words()
        if self.step == STEPS[0] and not (self.done or self.small):
            line(tr(a, HELLO), 13, SOFT)
        title = tr(a, NAMES[self.step])
        if self.task:
            title += f"   {self.round + 1}/{len(self.tasks)}"
        line(title + ("  ✓" if self.ready else ""), 17, GOLD, True, 2)
        if self.task:
            line("›  " + tr(a, self.label), 16, MINT, True, 6)
        if body:
            line(body, 14, INK, gap=6)
        inside = INSIDE.get(self.step) if self.ready else None
        if hint and not inside:
            line(hint, 13, MINT, True, 8)
        if inside:
            table(a, side, inside).pack(fill="x", pady=(px(8), 0))
            if hint:
                line(hint, 12, SOFT, gap=8)
        foot = tk.Frame(card, bg=CARD)
        foot.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(px(12), 0))
        for name in STEPS:  # 走到第几步
            on = name == self.step
            tk.Frame(foot, bg=GOLD if on else MINT if name not in self.left else "#565873", width=px(14 if on else 5), height=px(6)).pack(side="left", padx=(0, px(4)))
        tk.Label(foot, text=f"{STEPS.index(self.step) + 1} / {len(STEPS)}", bg=CARD, fg=SOFT, font=a.font(12)).pack(side="left", padx=(px(3), px(16)))
        last = len(self.left) == 1
        keys = ([("回大窗", a.toggle_mini, True)] if self.paused else
                [("知道了", self.next, True), *([("打开导览", self.guide, False)] if self.done else [])] if last else
                [("下一步", self.next, True)])
        for text, action, on in keys:
            b = self.button(foot, text, action, on)
            if action == self.next and not self.ready:
                b.configure(state="disabled", bg="#414358", disabledforeground="#acafc3", cursor="arrow")
            b.pack(side="right", padx=(px(8), 0))
        if self.listening:
            self.button(foot, "不等了", self.enough, False).pack(side="right", padx=(px(8), 0))
        if self.behind:
            self.button(foot, "上一步", self.back, False).pack(side="right", padx=(px(8), 0))
        if self.paused or not last or not self.ready:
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
        if event.widget is self.child:
            if self.focus.on:
                self.focus.fit()
            self.settle_soon()
        elif event.widget is self.a.root:
            if self.shade.on:  # 灰布跟得紧，不露边
                self.shade.fit()
            self.settle_soon()

    def settle_soon(self, event=None):
        if not self.late:
            self.late = self.a.root.after(60, self.settle)

    def settle(self):
        self.late = None
        if self.a.tour is self and self.card and self.card.winfo_exists():
            self.place()

    def place(self):
        a, t = self.a, self.card
        w, h = t.winfo_reqwidth(), t.winfo_reqheight()
        if self.child:
            x, y = self.alongside(w, h)
        elif self.small:
            x, y = self.beside(w, h)
        else:
            x, y = self.near(w, h)
            x, y = x + a.ui.winfo_rootx(), y + a.ui.winfo_rooty()
            x, y = dock.clamp(x, y, w, h, dock.screen(x + w // 2, y + h // 2)[1])
        t.geometry(f"+{x}+{y}")

    def alongside(self, w, h):
        """贴着当前窗口，和操作位置齐平。屏幕窄时优先保住亮框。"""
        top, pad = self.child, self.a.px(14)
        x, y, wide, tall = top.winfo_rootx(), top.winfo_rooty(), top.winfo_width(), top.winfo_height()
        area = dock.screen(x + wide // 2, y + tall // 2)[1]
        dx, dy, bw, bh = self.focus.box if self.focus.on else (0, 0, wide, 1)
        aim = x + dx - pad, y + dy - pad, bw + 2*pad, bh + 2*pad
        level = y + (max(0, tall - h) if self.listening else max(0, min(tall - h, dy + bh // 2 - h // 2)))  # 听他们聊时放低，别挡着沙发
        candidates = [(x + wide + pad, level), (x - w - pad, level),
                      (x, y + tall + pad), (x, y - h - pad - self.a.px(32))]
        def cost(point):
            box = (*point, w, h)
            return over(box, aim), over(box, (x, y, wide, tall))
        return min((dock.clamp(i, j, w, h, area) for i, j in candidates), key=cost)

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
        others, key = [], []  # key 是更要紧的：顶栏那排按钮，窗口顶上和右下角的按钮
        if self.step in BUTTONS:
            left = a.top_buttons["快捷入口"]
            left = int(left.place_info()["x"]) - left.winfo_reqwidth()
            key.append((left, px(24), int(a.ui["width"]) - px(24) - left, a.top_buttons["快捷入口"].winfo_reqheight()))
        for top in a.root.winfo_children():
            if isinstance(top, tk.Toplevel) and top not in (self.card, self.shade.top) and top.winfo_viewable():
                others.append((top.winfo_rootx() - a.ui.winfo_rootx(), top.winfo_rooty() - a.ui.winfo_rooty(), top.winfo_width(), top.winfo_height()))
                x0, y0, w0, h0 = others[-1]
                key += (x0, y0, w0, px(64)), (x0 + w0 // 2, y0 + h0 - px(70), w0 - w0 // 2, px(70))
        if self.cover:
            others.append(self.cover)
        right, bottom, space = int(a.ui["width"]) - px(16) - w, int(a.ui["height"]) - px(10) - h, px(10)
        best = None
        across = [x, x + wide - w, x + wide + space, x - w - space, px(16), right]
        down = [y, y + tall + space, y - h - space, y + tall - h, self.row(), bottom]
        for o in others:  # 刚打开的窗口，四边都试试
            across += o[0] - w - space, o[0] + o[2] + space
            down += o[1], o[1] - h - space, o[1] + o[3] + space
        for left in across:
            for top in down:
                box = max(px(16), min(left, right)), max(px(8), min(top, bottom)), w, h
                cost = (over(box, self.box) * (.2 if not self.done else 0) + over(box, room) * .02 + over(box, lounge) * .06
                        + sum(over(box, o) for o in others) * .1 + sum(over(box, o) for o in key) * .5 + gap(box, self.box))
                if best is None or cost < best[0]:
                    best = cost, box
        return best[1][:2]
