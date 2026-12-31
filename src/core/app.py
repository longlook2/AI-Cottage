"""AI 小屋的窗口。大窗看全貌，小窗只占屏幕一角。没有网页，也没有后台服务。"""
import ctypes
import gc
import os
import sys
import time
import tkinter as tk
from src.i18n.translations import tr, face, language, pack, Menu, snug
from src.core import cottage
from src.ui import wharf
from src.ui import dock
from src.ui import doorbell
from src.usage import gemini_act
from src.usage import gemini_quota
from src.core import hearth
from src.core import keep
from src.core import nook
from src.ui import pocket
from src.art import lens
from src.life import pulse
from datetime import datetime, timedelta
from tkinter import font as tkfont
from types import SimpleNamespace

from src.team.muse import Muse
from src.residents import promises
from src.usage.approval import ApprovalState, Watch
from src.art.art import H, W
from src.residents.house import House, Sheet, View, LEISURE
from src.ui.wharf_ui import WharfUI, WEEKLY
from src.usage.records import CACHE, DOING, HERE, NEW, OUT, REPLIES, WHO, Records, load_save, log, save_json

BG, PANEL, LINE, INK, SOFT, LOW = "#161624", "#232437", "#393953", "#fff1da", "#c0bfd6", "#f0647a"
from src.residents.banter import NAMES as NAME
PEOPLE = tuple(NAME)
COLOR = {"claude": "#e07f58", "gpt": "#0a7d51", "muse": "#5b9dff", "gemini": "#a893f7"}  # 前两个颜色色弱的人也分得清
TRACK = {"claude": "#4d342c", "gpt": "#1f3b30", "gemini": "#3b3360"}
DOES = {"idle": "在休息", "waiting": "在等你回复", "offline": "睡着了"}
TIPS = {"claude": ("点小沙发，坐进客厅聊天", "点猫，它会醒来", "点拼图，看大家一起拼"),
        "gpt": ("「河湾生活」里能布置小屋", "「小屋对话」里看聊天记录", "点小人，看 TA 在做什么")}
WORDS = {"busy": "工作中", "idle": "空闲", "waiting": "等你回复", "offline": "未打开"}
TITLE = "AI Cottage · 小屋"


# ---------- 文字 ----------

def short(n):
    if n >= 1e8:
        return f"{n / 1e8:.2f} 亿"
    if n >= 1e4:
        return f"{n / 1e4:.{0 if n >= 1e6 else 1}f} 万"
    return str(round(n))


def clock(at):
    return time.strftime("%H:%M", time.localtime(at))


def day_clock(at):
    days = (datetime.fromtimestamp(at).date() - datetime.now().date()).days
    day = {-1: "昨天 ", 0: "", 1: "明天 "}.get(days)
    t = time.localtime(at)
    return (f"{t.tm_mon}月{t.tm_mday}日 " if day is None else day) + clock(at)


def lasting(since):
    m = max(0, int((time.time() - since) // 60))
    return "刚刚" if m < 1 else f"{m} 分钟" if m < 60 else f"{m // 60} 小时 {m % 60} 分" if m < 1440 else f"{m // 1440} 天"


def brief(at, hour=True):
    """窄卡片里的短日期：今天只写几点，别的日子写成 1/2。"""
    t = time.localtime(at)
    days = (datetime.fromtimestamp(at).date() - datetime.now().date()).days
    if days == 0:
        return clock(at)
    return ("明天" if days == 1 else f"{t.tm_mon}/{t.tm_mday}") + (" " + clock(at) if hour else "")


def quota_line(w, now):
    """额度条下面那行字，以及要不要写得醒目些。撑不到重置时，先说哪天用完。"""
    if w.get("unsure"):  # 桌面版的记录里没有重置时间。每周的填一次就能一直推
        return ("填一次重置时间 →" if w["span"] == 604800 else "重置时间未知"), False
    if w["reset"] and now > w["reset"]:
        return "已重置，等新数据", False
    tail, about = pace(w, now), "约 " if w.get("about") else ""
    if tail.endswith("用完") and tail != "已经用完":
        return f"{tail} · {about}{brief(w['reset'])} 重置", True
    return " · ".join(([about + day_clock(w["reset"]) + " 重置"] if w["reset"] else []) + ([tail] if tail else [])), False


def pace(w, now):
    """照现在的速度够不够用。"""
    if not w["reset"]:
        return "用了才开始计时"
    left, spent = (w["reset"] - now) / w["span"], 100 - w["used"]
    gone = 1 - left
    if w["used"] >= 100:
        return "已经用完"
    if gone >= 0.1 and w["used"] and spent / (w["used"] / gone) < left:
        day = brief(now + spent / (w["used"] / gone) * w["span"], hour=False)
        return f"约{day}用完" if day == "明天" else f"约 {day} 用完"
    return "够用到重置" if gone >= 0.1 else ""


# ---------- Windows 细节 ----------

user32 = ctypes.WinDLL("user32")
user32.FindWindowExW.restype = user32.GetForegroundWindow.restype = user32.MonitorFromPoint.restype = ctypes.c_void_p
user32.FindWindowExW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p]
for _name in ("GetWindowTextW", "ShowWindow", "SetForegroundWindow", "IsIconic"):
    getattr(user32, _name).argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int][:1]
user32.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]


class Point(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class Flash(ctypes.Structure):
    _fields_ = [("size", ctypes.c_uint), ("hwnd", ctypes.c_void_p), ("flags", ctypes.c_uint),
                ("count", ctypes.c_uint), ("wait", ctypes.c_uint)]


class Memory(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [
        (n, ctypes.c_size_t) for n in ("peak", "ws", "a", "b", "c", "d", "page", "peakpage", "private")]


def memory():
    """小屋自己占了多少内存（字节）。"""
    k, m = ctypes.WinDLL("kernel32"), Memory()
    m.cb = ctypes.sizeof(m)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(m), m.cb)
    return m.private


def on_screen(x, y):
    user32.MonitorFromPoint.argtypes = [Point, ctypes.c_ulong]
    return bool(user32.MonitorFromPoint(Point(x, y), 0))


def wake_existing():
    """已经开着一个小屋，就把它叫到前面来。"""
    h, text = None, ctypes.create_unicode_buffer(64)
    while h := user32.FindWindowExW(None, h, "TkTopLevel", None):
        user32.GetWindowTextW(h, text, 64)
        if text.value.startswith(TITLE):
            if user32.IsIconic(h):
                user32.ShowWindow(h, 9)
            user32.SetForegroundWindow(h)
            return True
    return False


LOADING = "正在读取用量记录"


# ---------- 窗口 ----------

class App(dock.Dock, WharfUI, nook.Nook, doorbell.Doorbell):
    short, lasting = staticmethod(short), staticmethod(lasting)

    def __init__(self, home=cottage.PROFILE):
        self.pulse = pulse.Pulse()
        self.root = root = tk.Tk()
        root.withdraw()
        root.title(TITLE)
        root.configure(bg=BG)
        root.report_callback_exception = self.oops
        keep.morning(home)  # 赶在任何存档被改写之前留一份
        self.home = home
        s = load_save(os.path.join(home, "settings.json"))
        self.settings = {"mini": False, "top": False, "sound": False, "tab": "today",
                         "pin": False, "fade": 85, "captions": False, "gemini_quota": False, **(s if isinstance(s, dict) else {})}
        self.settings.update(cottage.preferences(s))
        self.monitor = self.settings["monitor"]
        self.records = Records(home=home, enabled=self.monitor)
        self.muse = Muse() if self.monitor else None
        wharf.set_city(self.settings["city"])
        for k in ("mini", "top", "sound", "pin", "captions", "gemini_quota"):  # 写坏成别的样子，窗口会打不开
            self.settings[k] = self.settings[k] is True
        if '--show-mini' in sys.argv[1:]:
            self.settings["mini"]=True
        if self.settings["fade"] not in dock.FADES:self.settings["fade"]=85
        self.folded=not self.settings["pin"]
        self.large_scale = self.scale = min(max(1.0, root.winfo_fpixels("1i") / 96),
                         (root.winfo_screenwidth() - 26) / 1326,
                         (root.winfo_screenheight() - 96 - H) / 416)
        self.fonts, self.ui, self.views, self.sheet = {}, None, [], Sheet()
        self.data = self.job = self.facts = self.tip = None
        self.preview, self.preview_end, self.waiting = {}, 0, {}
        self.gemini_quota = gemini_quota.Quota(self.settings["gemini_quota"])
        self.gemini_done = None  # 反重力版上次做完的时间，第一次读到时不庆祝
        self.last, self.due = time.time(), float("inf")
        self.loading, self.shown = None, False  # 旧记录读到百分之几；窗口露过面没有
        still = ctypes.c_int(1)
        user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(still), 0)
        self.house = House(still=not still.value)
        self.house.tell = lambda s: tr(self, s)
        from src.usage.muse_budget import Budget
        self.budget=Budget(home,self.settings["monthly_gbp"])
        self.team=None  # 仅在手动打开团队窗口时初始化
        self.tour=None
        self.setup_wharf()
        self.setup_nook()
        try:
            root.iconbitmap(default=os.path.join(HERE, "icon.ico"))
        except tk.TclError:
            pass
        if self.settings.pop("tour", None) is True:  # 只带一次路：先记下，中途关了也不再来
            from src.ui.tour import Tour
            self.save_settings()
            self.tour=Tour(self)
        self.build()
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<F1>", self.toolbar_toggle, add="+")
        root.bind("<Escape>", self.toolbar_close, add="+")
        root.bind("<Button>", self.toolbar_close, add="+")
        root.bind("<Control-k>", self.quick_open, add="+")
        root.bind("<Button>", self.click_away, add="+")
        root.bind("<FocusIn>", self.seen)
        for ev in ("<Enter>","<Leave>"):root.bind(ev,self.near)
        self.parked=False
        self.beat_timer=None
        root.bind("<Map>",self.restore_life,add="+")
        if '--start-minimized' in sys.argv[1:]:self.shrink()
        self.watch = self.poll_timer = self.muse_timer = None
        self.quota, self.gemini_part = SimpleNamespace(a=self, win=None), SimpleNamespace(a=self, win=None)
        self.watch_approvals()
        self.poll()
        self.beat()
        if self.monitor:self.poll_muse()
        self.wharf_poll()
        self.reveal()

    def reveal(self):
        """第一幅画面画好了才露面，不先亮出一扇空窗。"""
        self.shown = True
        if self.root.state() == "withdrawn":
            self.root.deiconify()
            self.root.update_idletasks()
        if not self.settings["mini"]:
            self.dark_title()
        if self.tour:
            self.tour.draw()

    def oops(self, *error):
        """pythonw 没有命令行窗口，出错就记到文件里。"""
        text = "".join(cottage.Later("traceback").format_exception(*error))
        last, at = getattr(self, "last_oops", ("", 0))
        if text != last or time.time() - at > 600:  # 动画每帧都可能报同一个错，不重复写
            self.last_oops = text, time.time()
            log(self.home, text)

    def heartbeat(self):
        """界面隔太久才动一下，就记下当时开着什么。"""
        def about():
            shape = "大窗" if not self.settings["mini"] else "悬浮条" if self.folded else "小窗"
            tops = [t.title().split(" · ")[0] for t in self.root.winfo_children() if isinstance(t, tk.Toplevel) and t.winfo_viewable()]
            doing = [s for s, on in (("在聚会", self.house.scene), ("在等本地模型", self.asking), ("在读记录", self.job),
                                     ("团队在忙", self.team and self.team.actor)) if on]
            return "开着：" + "、".join([shape, *tops]) + "。" + ("当时：" + "、".join(doing) + "。" if doing else "")
        if text := self.pulse.beat(self.root.state() == "iconic", about):
            log(self.home, text)

    def px(self, n):
        return round(n * self.scale)

    def font(self, size, bold=False, num=False):
        key = size, bold, num, face(self)
        if key not in self.fonts:
            family = "Bahnschrift" if num else face(self)
            self.fonts[key] = tkfont.Font(self.root, family=family, size=-self.px(size), weight="bold" if bold else "normal")
        return self.fonts[key]

    # ----- 搭窗口 -----

    toolbar = None

    def toolbar_toggle(self, event=None):
        if self.toolbar:
            self.toolbar.toggle()
            return "break"

    def toolbar_close(self, event=None):
        if self.toolbar:
            self.toolbar.close()

    def build(self):
        """大窗和小窗共用一个窗口，切换时把里面的东西换掉。"""
        self.toolbar_close()
        self.toolbar = None
        root, px, mini = self.root, self.px, self.settings["mini"]
        # The pixel room cannot shrink below 426×176, even on narrow desktops.
        scale = max(1.0, self.large_scale) if mini else self.large_scale
        if self.scale != scale:
            self.scale = scale
            self.fonts.clear()
        if self.person_card:
            self.person_card.close()
        self.badge_due = 0
        if self.quick:
            self.quick.close()
        self.building, bar, zoom = True, mini and self.folded, getattr(self, "zoom", None)
        for old in (self.ui, self.topbar):
            if old:
                old.destroy()
        self.views, self.facts, self.tip, self.topbar = [], None, None, None
        if bool(root.overrideredirect()) != mini:  # 小窗没有系统边框
            if self.tour:
                self.tour.clear()
                self.tour.shade.hide()
            root.withdraw()
            root.overrideredirect(mini)
        area = (root.winfo_screenwidth(), root.winfo_screenheight())
        if mini:
            self.zoom = max(1, int(self.scale))  # 像素图只能整数倍放大
            w, h = (px(dock.WIDTH), px(dock.BAR)) if bar else (max(px(pocket.WIDTH), W * self.zoom), px(pocket.HEIGHT - pocket.LINE))
            self.band = px(dock.STRIP if bar else pocket.LINE)
        else:
            self.zoom = max(1, min(round(3 * self.scale), (area[0] - px(48) - 20) // W,
                                   (area[1] - px(416) - 96) // H))
            w = max(px(1326), self.zoom * W + px(48))
            h = px(338) + H * self.zoom
            self.band = min(px(110),max(px(78),area[1]-h-96))
        if zoom != self.zoom:
            self.sheet.clear()
        h += self.band
        if mini and not bar:
            self.build_head(w)
        self.ui = ui = tk.Canvas(root, width=w, height=h, bg=BG, bd=0, highlightthickness=0)
        ui.pack(fill="both", expand=True)
        if mini:ui.configure(bg=pocket.NIGHT)
        self.build_banner(w)
        if bar:
            self.build_bar()
        elif mini:
            room = View(ui, self.house, self.zoom, self.sheet, self.font(12), captions=False)  # 字幕写在下面那行
            room.cv.place(x=w // 2, y=px(pocket.ROOM) // 2, anchor="center")
            self.room_clicks(room)
            for who in PEOPLE:
                left,top,vw,vh=pocket.CAMERAS[who]
                v = View(ui,self.house,self.zoom,self.sheet,self.font(12),follow=who,size=(px(vw),px(vh)))
                v.cv.place(x=px(left),y=px(top))
                v.cv.configure(cursor="hand2")
                v.cv.bind("<Button-1>",lambda e,k=who:self.touch(e,k))
                v.cv.bind("<Button-3>",lambda e,k=who:self.show_person(e,k))
                self.views.append(v)
            pocket.navigation(self)
            ui.bind("<Button-1>",lambda e:pocket.pick(self,e))
            ui.bind("<Motion>",lambda e:ui.configure(cursor="hand2" if pocket.target(self,e) else ""))
        else:
            v = View(ui, self.house, self.zoom, self.sheet, self.font(13))
            v.cv.place(x=w // 2, y=px(74)+self.band, anchor="n")
            for room, text in (("study", "Claude 书房"), ("studio","Codex 书房"), ("lounge", "河湾客厅"), ("office", "秘书室"), ("annex","Gemini 书房")):
                v.label(room, tr(self,text), self.scale)
            self.room_clicks(v)
            x, self.top_buttons = w - px(24), {}
            for text, action in (("小窗", self.toggle_mini), ("更多", self.more), ("切换语言", self.pick_language), ("河湾生活", self.open_studio), ("团队", self.open_team), ("码头手账", self.open_journal), ("小屋对话", self.open_chat)):
                b = self.button(text, action)
                b.place(x=x, y=px(24), anchor="ne")
                x -= b.winfo_reqwidth() + px(8)
                self.top_buttons[text] = b
                if text == "更多":
                    self.more_button = b
                elif text == "切换语言":
                    self.language_button = b
            for tag, action in (("setup", self.open_setup), ("quota", self.open_quota), ("gemini", self.open_gemini)):  # 卡片上能点的字
                ui.tag_bind(tag, "<Button-1>", lambda e, go=action: (ui.configure(cursor=""), go()))
                for event, cursor in (("<Enter>", "hand2"), ("<Leave>", "")):
                    ui.tag_bind(tag, event, lambda e, c=cursor: ui.configure(cursor=c))
            quick = self.button("快捷入口", self.quick_open)
            quick.on = True
            quick.configure(bg="#82e1c1", fg="#152434", activebackground="#aeffe2", activeforeground="#152434",
                            highlightbackground="#82e1c1", font=self.font(13, True))
            quick.place(x=x, y=px(24), anchor="ne")
            x -= quick.winfo_reqwidth() + px(8)
            self.top_buttons["快捷入口"] = quick
            from src.ui.tour import ToolbarHelp
            self.toolbar = ToolbarHelp(self)
            self.head = x - px(24)
            self.tabs = {}
            self.step = (w - px(48 + 332)) // 4
            self.usage_x = w - px(24 + 332)
            left, top = self.usage_x + px(16), px(74 + 14 + 12) + H * self.zoom + self.band
            for key, text in (("today", "今天"), ("month", "30 天"), ("list", "会话")):
                b = self.tabs[key] = self.button(text, lambda key=key: self.pick_tab(key))
                b.place(x=left, y=top)
                left += b.winfo_reqwidth() + px(6)
            b = self.button("明细", self.table)
            b.place(x=w - px(24 + 16), y=top, anchor="ne")
            for ev, fn in (("<Button-1>", self.touch), ("<Button-3>", self.show_person)):
                ui.bind(ev, lambda e, fn=fn: (who := self.card_at(e)) and fn(e, who))
            ui.bind("<Motion>", self.hover)
            ui.bind("<Leave>", lambda e: self.show_tip(None))
        root.attributes("-topmost", bool(mini and not self.covered or self.settings["top"] and not mini))
        if root.resizable()[0]:  # 每设一次 Windows 都会重建窗口，任务栏图标会闪
            root.resizable(False, False)
        self.fade()
        if mini:
            self.fit_window()
        else:
            self.place_big(w, h, area)
        root.update_idletasks()
        if mini:
            self.taskbar()
        if self.shown and root.state() == "withdrawn":  # 平时展开收回不走这里，免得抢走别的窗口的焦点
            root.deiconify()
            root.update_idletasks()
        self.building = False
        if self.shown:
            if not mini:
                self.dark_title()
            if self.tour:
                self.tour.draw()
        if self.data:
            self.show()
            self.beat(once=True)

    def place_big(self, w, h, area):
        place = self.settings.get("at_full")
        if not (isinstance(place, list) and len(place) == 2 and on_screen(place[0] + 60, place[1] + 15)):
            place = [(area[0] - w) // 2, max(0, (area[1] - h) // 2 - self.px(40))]
        if 0 <= place[0] < area[0] and 0 <= place[1] < area[1]:
            place = [max(0, min(place[0], area[0] - w - 18)), max(0, min(place[1], area[1] - h - 94))]
        self.root.geometry(f"{w}x{h}+{place[0]}+{place[1]}")

    def room_clicks(self, view):
        """整间小屋总是第一个画面，大窗小窗点法相同。"""
        view.display_word = self.ui_word
        view.cv.bind("<Button-1>", self.poke)
        view.cv.bind("<Button-3>", self.click_person)
        def point(e):
            who = view.hit(e)
            desk = lens.target(e.x/view.zoom, e.y/view.zoom)
            view.lens.move(desk)
            view.cv.configure(cursor="hand2" if who else "crosshair" if desk else "")
            view.name_spot(who, self.house.calling)
            view.name_room(e)
        view.cv.bind("<Motion>", point)
        view.cv.bind("<Leave>", lambda e: (view.lens.move(None), view.name_spot(None), view.name_room()))
        self.views.append(view)

    def dark_title(self, window=None):
        dock.titlebar(window or self.root)

    def button(self, text, action):
        b = tk.Button(self.ui, text=tr(self,text), command=action, font=self.font(13), bg=PANEL, fg=INK, activebackground=LINE,
                      activeforeground=INK, relief="flat", bd=0, padx=self.px(11), pady=self.px(3), cursor="hand2",
                      highlightthickness=1, highlightbackground=LINE, highlightcolor=INK)
        b.on = False
        b.bind("<Enter>", lambda e: b.on or b.configure(bg=LINE))
        b.bind("<Leave>", lambda e: b.on or b.configure(bg=PANEL))
        return b

    def dark_parts(self):
        return dock.combos(self.root, self.px)

    def scrollbar(self, parent, text):
        """给一块长文配上滚动条。一页放得下时和底色一样，看不出来。"""
        from tkinter import ttk
        style, back = self.dark_parts(), parent["bg"]
        name = f"On{back[1:]}.Vertical.TScrollbar"
        style.configure(name, troughcolor=back, bordercolor=back)
        style.map(name, **{k: [("disabled", back)] for k in ("lightcolor", "darkcolor", "arrowcolor")},
                  background=[("disabled", back), ("active", "#6c6b8f")])
        bar = ttk.Scrollbar(parent, command=text.yview, style=name)
        text.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        return bar

    @staticmethod
    def press(b, on):
        b.on = on
        b.configure(bg=INK if on else PANEL, fg=BG if on else INK)

    # ----- 按钮做的事 -----

    def keep_place(self):
        if self.settings["mini"]:
            self.settings["at_bar"], self.settings["bar_size"] = list(self.bar_at), [dock.WIDTH, dock.BAR]
        elif self.root.state() == "normal":
            self.settings["at_full"] = [self.root.winfo_x(), self.root.winfo_y()]

    def save_settings(self):
        try:
            save_json(os.path.join(self.home, "settings.json"), self.settings)
        except OSError:
            pass

    def toggle_mini(self):
        self.keep_place()
        self.settings["mini"] = not self.settings["mini"]
        self.folded, self.hovered = not self.settings["pin"], False
        self.save_settings()
        self.build()

    def toggle_top(self):
        self.settings["top"] = not self.settings["top"]
        self.root.attributes("-topmost", self.settings["top"])
        self.save_settings()

    def toggle_sound(self):
        self.settings["sound"] = not self.settings["sound"]
        self.save_settings()
        if self.settings["sound"]:
            self.ring()

    def pick_tab(self, key):
        self.settings["tab"] = key
        self.save_settings()
        self.show()

    def open_team(self):
        if self.team is None:
            from src.team.team_ui import Desk
            self.team=Desk(self)
        self.team.open()
        self.toured("team")

    def watch_approvals(self):
        on = self.settings["approval"] and (cottage.ROOT / "ApprovalWatch.exe").is_file()
        if on != bool(self.watch):
            if self.watch:
                self.watch.close()
            self.watch = Watch() if on else None
        self.approvals = ApprovalState()

    def switch_usage(self):
        """用量读取和审批提醒，设置里一改就生效，不用重开。"""
        on, watched = self.settings["monitor"], bool(self.watch)
        self.watch_approvals()
        if on == self.monitor and watched == bool(self.watch):
            return
        if on != self.monitor:
            if self.job:
                self.job.close()
            try:
                self.records.save()
            except OSError:
                pass
            self.monitor, self.job, self.muse = on, None, Muse() if on else None
            self.records = Records(home=self.home, enabled=on)
            self.waiting.clear()
        for timer in (self.poll_timer, self.muse_timer):
            if timer:
                self.root.after_cancel(timer)
        self.poll_timer = self.muse_timer = None
        self.update()
        self.poll()
        if on:
            self.poll_muse()

    def open_quota(self):
        """Claude 的额度本机没有记录，照官方页面填一次。"""
        from src.usage.quota_ui import Check
        if self.quota.win and self.quota.win.alive():
            return self.quota.win.lift()
        self.quota.win = Check(self.quota)

    def open_gemini(self):
        """Gemini 的动作和额度，默认都关着。"""
        from src.usage.gemini_ui import Options
        if self.gemini_part.win and self.gemini_part.win.alive():
            return self.gemini_part.win.lift()
        self.gemini_part.win = Options(self.gemini_part)

    def refresh_gemini(self):
        if self.data:
            self.read_gemini(time.time())
            self.facts = None
            self.show()

    def replay(self):
        """重看引导：先看介绍，再跟着走一圈。"""
        from src.ui.intro import Pages
        if self.tour:
            self.tour.stop()
        Pages(self.root, self.home, self.settings, self.guide_me)

    def guide_me(self):
        from src.ui.tour import Tour
        if self.tour:
            self.tour.stop()
        if self.settings["mini"]:
            self.toggle_mini()  # 要指给人看的都在大窗上
        self.tour = Tour(self)
        if self.data:
            self.direct()
            self.show()
        self.tour.draw()

    def open_setup(self):
        from src.ui.onboarding import Setup

        def changed():
            self.social.mode = self.settings["local_chat"]
            from src.usage.muse_budget import UNIT
            self.budget.cap = self.settings["monthly_gbp"] * UNIT
            self.switch_usage()
            self.move()
            self.build()

        Setup(self.root, self.home, self.settings, changed)

    def move(self):
        """换城市、开关天气：时间、窗景、节日马上跟着变，不用重开。"""
        if self.settings["city"] != wharf.CITY:
            wharf.set_city(self.settings["city"])
            self.wx = wharf.Weather(self.home)
            self.days_key = None
        if not self.settings["weather"]:
            self.wx.sample = None
        self.wharf_key = self.journal_key = None
        self.context(time.time())

    def pick_language(self):
        """顶栏的「切换语言」：点一种就换。"""
        from src.i18n.translations import LANGUAGES
        menu, b = Menu(self, self.root, tearoff=0, font=self.font(13), bg=PANEL, fg=INK, activebackground="#524059", activeforeground=INK), self.language_button
        now = language(self)
        for code, title in LANGUAGES.items():
            menu.add_command(label=("✓ " if code == now else "    ") + title, command=lambda code=code: self.speak(code))
        self.drop_menu("language", menu, b)

    def speak(self, code):
        if code != language(self):
            self.settings["language"] = code
            self.save_settings()
            self.wharf_key = self.journal_key = None
            self.build()

    quick = None

    def quick_open(self, event=None):
        self.toolbar_close()
        if self.person_card:
            self.person_card.close()
        if self.quick:
            self.quick.top.lift()
            self.quick.search.focus_set()
        else:
            from src.ui.shortcuts import Quick
            self.quick = Quick(self)
        self.toured("find")
        return "break"

    def ui_word(self, name):
        return tr(self, name)

    def more_menu(self):
        """顶栏放不下的都在这里。预览各种动作，20 秒后回到实际状态。"""
        look = dict(tearoff=0, font=self.font(13), bg=PANEL, fg=INK, activebackground="#524059", activeforeground=INK, selectcolor=INK)
        menu = Menu(self, self.root, **look)
        menu.add_command(label="语言 / Language · Setup", command=self.open_setup)
        menu.add_command(label="快捷入口", accelerator="Ctrl+K", command=self.quick_open)
        self.menu_state = top, sound = tk.BooleanVar(value=self.settings["top"]), tk.BooleanVar(value=self.settings["sound"])
        menu.add_checkbutton(label="大窗置顶", variable=top, command=self.toggle_top)
        menu.add_checkbutton(label="提示音", variable=sound, command=self.toggle_sound)
        menu.add_separator()
        self.nook_menu(menu,look)
        if self.toolbar:
            menu.add_command(label="顶栏说明", accelerator="F1", command=self.toolbar_toggle)
        menu.add_command(label="重看引导", command=self.replay)
        if self.monitor:
            menu.add_command(label="填 Claude 额度", command=self.open_quota)
        menu.add_command(label="Gemini 状态与额度", command=self.open_gemini)
        menu.add_separator()
        menu.add_command(label="奇遇图鉴", command=self.open_album)
        menu.add_command(label="来个随机事件",command=self.manual_moment)
        menu.add_command(label="小屋生活日志",command=self.open_life)
        menu.add_separator()
        activities = Menu(self, menu, **look)
        self.play_items(activities, None)
        menu.add_cascade(label="安排活动", menu=activities)
        previews = Menu(self, menu, **look)
        menu.add_cascade(label="预览", menu=previews)
        for who in PEOPLE:
            sub = Menu(self, previews, **look)
            acts = [("写文件", "busy", "write"), ("翻资料", "busy", "read"), ("运行命令", "busy", "run"), ("上网查资料", "busy", "web"),
                    ("思考", "busy", "think"), ("去沙发休息", "idle", ""), ("去睡觉", "offline", "")]
            acts[5:5] = [("带两个帮手", "busy", "help"), ("等你回复", "waiting", "ask")]
            if who == "gpt":
                acts.insert(7, ("等你确认", "waiting", "confirm"))
            if who=="gemini":
                acts=[("前台使用","busy","think"),("写文件","busy","write"),("运行命令","busy","run"),("等你回复","waiting","ask"),("去露台观星","idle","stars"),("桌面端未运行","offline","")]
            if who == "muse":
                acts = [("处理任务", "busy", "tool"), ("撰写回复", "busy", "reply"),
                        ("等你确认", "waiting", "ask"), ("整理便笺", "idle", ""), ("桌面端未运行", "offline", "")]
            for text, state, act in acts:
                sub.add_command(label=text, command=lambda who=who, s=state, a=act: self.act_out(who, s, a))
            previews.add_cascade(label=NAME[who]+" · 预览", menu=sub)
        menu.add_separator()
        menu.add_command(label="跟随实际状态", command=lambda: self.act_out(None, "", ""))
        return menu

    def drop_menu(self, name, menu, b):
        """在按钮下面弹出菜单。弹出来会一直等着，所以带路时先让 Muse 把话说好，让开菜单要占的地方。"""
        if self.tour:
            menu.update_idletasks()
            self.toured(name, (b.winfo_x(), b.winfo_y() + b.winfo_height(), menu.winfo_reqwidth(), menu.winfo_reqheight()))
            self.root.update_idletasks()
        menu.pop(b.winfo_rootx(), b.winfo_rooty() + b.winfo_height())
        self.pulse.rest()

    def more(self):
        self.drop_menu("more", self.more_menu(), self.more_button)

    def act_out(self, who, state, act):
        if who and self.data and self.data[who]["state"] == "waiting":
            return
        if who:
            if state=="idle" and self.data[who]["state"]=="busy":
                self.tell("正在工作，空闲后再来吧")
                return
            self.preview[who], self.preview_end = (state, act), time.time() + (32 if act in LEISURE else 20)
        else:
            self.preview, self.preview_end = {}, 0
        self.direct()
        if who and state=="idle":
            self.house.invite(act or ("memo" if who=="muse" else "sofa"),who)
        self.show()

    def poke(self, event):
        view = self.views[0]
        if self.tour and self.tour.knock(view.cv.canvasx(event.x) / view.zoom, view.cv.canvasy(event.y) / view.zoom):
            return
        who = view.hit(event)
        now = time.time()
        if self.house.resident and not self.house.resident.inside and (who is None or getattr(event, "state", 0) & 1):
            self.nook["resident"].walk(view.cv.canvasx(event.x) / view.zoom, view.cv.canvasy(event.y) / view.zoom)
        elif who=="dialogue" or (self.house.scene and who in self.house.scene.cast):
            self.open_chat()
        elif who=="surprise":
            self.open_album()
        elif who == "cat":
            self.house.heart, self.house.cat.awake = now + 3, now + 20
            if any(self.state(w)[0]=="idle" for w in PEOPLE):
                self.invite("pet")
        elif who=="studio":
            self.open_studio()
        elif who == "owner" and self.house.resident:
            self.nook_open(self.nook["resident"])
        elif part := self.nook_spot("seat" if who == "owner" else who):
            self.nook_open(part, who)
        elif who=="studio_book":
            self.invite("novel","gpt")
        elif who in LEISURE or who=="agenda":
            self.invite(who)
        elif who in PEOPLE:
            self.touch(event, who)

    def seen(self, event=None):
        for m in self.house.people.values():
            m.done = min(m.done, time.time() + 6)

    # ----- 循环 -----

    def restore_life(self,event):
        if event.widget is self.root and self.parked and self.root.state()=='normal':
            if self.beat_timer:self.root.after_cancel(self.beat_timer)
            self.beat_timer=self.root.after_idle(self.beat)

    def beat(self, once=False):
        """最小化时只推进模拟，恢复时沿用同一场景和计时器。"""
        now, wait, start = time.time(), 1000, time.perf_counter()
        try:
            if self.root.state() != "iconic" and self.data:
                if self.parked:
                    self.parked=False
                    self.facts=self.wharf_key=None
                    self.chat_signature=('restore',)
                    self.show()
                    self.draw_chat()
                if self.preview and now > self.preview_end:
                    self.act_out(None, "", "")
                self.social_tick(now)
                self.nook_model(now)
                self.tick_moments(now)
                if now >= getattr(self, "power_due", 0):
                    self.power_due = now + 15
                    self.house.saving = hearth.on_battery()
                wait = self.house.tick(now, min(1, now - self.last))
                self.animate(now)
                activities = tuple((m.routine,bool(m.path)) for m in self.house.people.values())
                if activities != getattr(self,"activities",None):
                    old = getattr(self,"activities",None)
                    self.activities = activities
                    self.show()
                    if not self.settings["mini"] and old and not self.house.scene and not self.preview and not self.settings.get('private') and not any(
                            p.state=="waiting" for p in self.house.people.values()):
                        for i,(w,m) in enumerate(self.house.people.items()):
                            if activities[i]==("plan",False) and old[i]!=activities[i] and self.agenda.main:
                                a,b = self.agenda.headline(now)
                                self.views[0].say(w, self.fit(tr(self,a)+"  "+b,self.font(13),self.px(335)),now+6)
                                break
                if self.give_way(now):
                    wait = 1000
                else:
                    for v in self.views:
                        v.draw(now)
            else:
                self.moments.last = now
                self.parked=True
                if not self.data or self.social.background=='暂停':
                    self.social.last=now
                    if self.house.scene:self.house.scene.fallback("后台已暂停")
                    self.nook_model(now)
                    wait=4000
                else:
                    if self.preview:
                        self.preview.clear()
                        self.direct()
                    self.social_tick(now,background=True)
                    self.nook_model(now)
                    self.house.tick(now,max(0,min(5,now-self.last)))
                    wait=1000 if self.house.scene else 4000
        finally:  # 就算这一帧出错，下一帧也照常来
            self.last = now
            if not once:
                # 电脑很忙时一帧可能比间隔还久。晚了多少就多让多少，别一帧接一帧排满，画面反而没空刷新。
                end = time.perf_counter()
                wait = max(wait, min(1000, int((end - min(start, self.due)) * 1000)))
                self.due = end + wait / 1000
                self.beat_timer=self.root.after(wait, self.beat)

    def poll(self):
        """读数据。一次只做十几毫秒，读很多旧记录时窗口也不卡。"""
        if not self.monitor:
            self.update()
            self.poll_timer = self.root.after(3000 if self.watch else 15000,self.poll)
            return
        self.job, wait = self.job or self.records.refresh(), 2000
        start = time.perf_counter()
        until = start + (0.012 if self.data else 0.15)  # 开窗前多读一会儿，旧记录不多就直接有数字
        try:
            while time.perf_counter() < until:
                next(self.job)
            wait = min(250, max(10, int((time.perf_counter() - start) * 1000)))  # 电脑忙时一小段也会拖长，同样让一让
            if self.data is None:
                self.loading = self.records.progress()
                self.update()  # 旧记录还多，先进屋再慢慢读
                wait = 10
            elif self.loading is not None and (p := self.records.progress()) is not None and p >= self.loading + 4:
                self.loading = p
                self.show()
        except StopIteration:
            self.job, late, self.loading = None, self.loading is not None, None
            self.update()
            if late:
                gc.collect()
        except Exception:
            self.job = None  # 这一轮作废，下一轮重新读
            raise
        finally:
            self.poll_timer = self.root.after(wait, self.poll)

    def read_muse(self, now):
        if not self.monitor:
            self.data["muse"] = dict(state="offline",doing=("","未启用"),since=0,helpers=[],size=0,
                sessions=[],limits=None,connection="未启用",recent="",at=0,replies=0,confirms=0,
                available=False,events=False,online=False,finished=0,notice=False)
            return False
        d = self.muse.sample(self.records.muse_pids, now)
        self.data["muse"] = d
        if d["state"] == "waiting" or (d["state"]=="busy" and self.preview.get("muse",("",))[0]=="idle"):
            self.preview.pop("muse", None)
        if d["notice"] and d["state"] == "idle":
            m = self.house.people["muse"]
            m.cheer, m.done = now + 3, now + 40
        return d["notice"]

    def poll_muse(self):
        # 短回复通常只有几秒，单独跟进两个小日志，无需重扫其他成员。
        try:
            if self.data:
                now, prev = time.time(), (self.data.get("muse"), self.data.get("gemini"))
                if self.read_muse(now) | self.read_gemini(now):
                    self.notify()
                if prev != (self.data["muse"], self.data["gemini"]):
                    self.direct()
                    self.show()
        finally:
            self.muse_timer = self.root.after(1600 if self.root.state()=='iconic' else 550, self.poll_muse)

    def read_gemini(self, now):
        """反重力版做完一件事，或者停下来问主人，才值得提醒。"""
        before = self.data.get("gemini") or {}
        d = self.data["gemini"] = self.gemini_status(now)
        if d["state"] == "waiting" or d["state"] == "busy" and self.preview.get("gemini", ("",))[0] == "idle":
            self.preview.pop("gemini", None)
        last, self.gemini_done = self.gemini_done, max(d["done"], self.gemini_done or 0)
        finished = last is not None and d["done"] > last and not d["work"]
        if finished:
            m = self.house.people["gemini"]
            m.cheer, m.done = now + 4, now + 60
        return finished or d["state"] == "waiting" and before.get("state") != "waiting"

    def gemini_status(self, now=None):
        # 只看进程、前台 PID，和反重力版自己报的动作种类。不访问账户、窗口文字或对话。
        now = now or time.time()
        ids = getattr(self.records,"gemini_pids",{})
        pid = ctypes.c_ulong()
        if ids:
            user32.GetWindowThreadProcessId(ctypes.c_void_p(user32.GetForegroundWindow()), ctypes.byref(pid))
        active=pid.value in ids
        apps=[(app,'前台使用中' if active and ids[pid.value]==app else '后台运行' if app in ids.values() else '未运行') for app in ('反重力','桌面版')]
        state='busy' if active else 'idle' if ids else 'offline'
        doing=('think' if active else '', '前台使用中' if active else '后台运行' if ids else '桌面端未运行')
        work,act,since,done=gemini_act.sample(now) if '反重力' in ids.values() else ("","",0,0)
        if work:
            state,doing=work,(act,DOING[act])
        elif active and 0<=now-done<4:  # 就算窗口还在前面，也先高兴一下再接着陪着
            state,doing='idle',('','刚做完')
        return dict(state=state,doing=doing,work=bool(work),done=done,
                    since=since,helpers=[],sessions=[],limits=self.gemini_quota.read(now,"反重力" in ids.values(),done) if self.monitor else None,
                    quota=self.gemini_quota.note,online=bool(ids),size=0,apps=apps)

    def update(self):
        """读完一轮，换上新数据。"""
        first, before, self.data = self.data is None, self.data, self.records.view()
        if self.loading is not None:  # 只读了一部分，数字还不准
            for who in WHO:
                self.data[who]["limits"] = None
        self.data["gemini"] = before and before["gemini"]
        calls = self.read_gemini(time.time())
        if getattr(self, "watch", None):
            self.approvals.overlay(self.data["gpt"], self.watch.sample(), time.time())
        alert = calls | (self.read_muse(time.time()) if hasattr(self, "muse") else False)
        for who in WHO:
            a, b = before and before[who]["state"], self.data[who]["state"]
            if b=="busy" and self.preview.get(who,("",))[0]=="idle":
                self.preview.pop(who,None)
            if b == "waiting":
                # 同一个请求只提醒一次。多个会话同时等待时也能识别新增的请求。
                new = self.data[who].get("alerts", set()) - (before[who].get("alerts", set()) if before else set())
                if who == "gpt" and a == b and (before[who].get("popup") or self.data[who].get("popup")):
                    # 窗口与日志的先后顺序不固定，切换来源不重复提醒。
                    if "确认" in before[who]["doing"][1] and "确认" in self.data[who]["doing"][1]:
                        old_ids = {x[1] for x in before[who]["alerts"] if x[0] == "window"}
                        new = {x for x in new if x[0] == "window" and old_ids and x[1] not in old_ids}
                alert |= bool(new) or (not first and a != b)
                self.preview.pop(who, None)
            elif a == "busy" and b == "idle":
                alert = True
        if alert:
            self.notify()
        self.direct()
        self.show()
        self.resets()
        if first:
            gc.collect()
            if self.beat_timer:  # 数据到了就马上画，不等开窗时排好的下一帧
                self.root.after_cancel(self.beat_timer)
                self.beat_timer = self.root.after_idle(self.beat)

    def resets(self):
        """额度重置的那一刻，让小人说一声。之前用掉一半以上才算值得提醒。"""
        now = time.time()
        for (who, span), (at, used) in list(self.waiting.items()):
            if now > at:
                del self.waiting[who, span]
                if used >= 50:
                    if self.settings["mini"] and self.folded:  # 悬浮条的镜头太小，写在下面那行
                        self.notice, self.notice_end = f"{NAME[who]} {self.label({'span': span})}额度重置了", now + 20
                        self.draw_banner(now)
                    else:
                        self.views[0].say(who, tr(self, f"{self.label({'span': span})}额度重置了"), now + 20)
                    self.notify()
        for who in (*WHO, "gemini"):
            for w in (self.data[who]["limits"] or {"windows": []})["windows"]:
                if w["reset"] and w["reset"] > now:
                    self.waiting[who, w["span"]] = w["reset"], w["used"]

    def state(self, who):
        d = self.data[who]
        if self.team and self.team.actor==who and d["state"]!="waiting":
            return "busy","write"
        return self.preview.get(who) or (d["state"], d["doing"][0])

    def doing(self, who):
        state, act = self.state(who)
        if self.team and self.team.actor==who and state!="waiting":
            return "团队 · "+self.team.badge.split(" · ")[-1]
        social=self.speaking_label(who)
        if social and who not in self.preview:
            return social
        m=self.house.people[who]
        if state=="idle" and m.routine:
            return ("去" if m.path else "在")+LEISURE[m.routine]
        if state=="offline" and m.held:
            return "离线客串 · "+LEISURE[m.held]
        if who=="gemini" and who not in self.preview and not self.data[who]["work"]:
            return "在休息" if state=="offline" else self.data[who]["doing"][1]
        if who == "muse":
            if who in self.preview:
                return {"tool": "正在处理", "reply": "正在回复", "ask": "等你确认"}.get(
                    act, "在待命" if state == "idle" else "桌面端未运行")
            return self.data[who]["doing"][1]
        if who == "gpt" and state == "waiting":
            if who in self.preview:
                return "在等你确认" if act == "confirm" else "在等你回复"
            label = self.data[who]["doing"][1]
            return ("的" if label.startswith("帮手") else "在") + label
        if state != "busy":
            return DOES[state]
        return "正在" + (DOING[act] if who in self.preview else self.data[who]["doing"][1])

    def direct(self):
        """把数据变成小人的动作。"""
        if self.tour:
            self.tour.pretend()
        self.house.calling = self.calling()
        self.mark_taskbar()
        self.house.monitor_steps = {}
        for who in PEOPLE:
            state, act = self.state(who)
            if self.team and self.team.actor == who and state == "busy":
                self.house.monitor_steps[who] = self.team.step
            elif who == "gemini" and who not in self.preview and state == "busy" and not self.data[who]["work"]:
                self.house.monitor_steps[who] = "foreground"
            helpers = (2 if act == "help" else 0) if who in self.preview else len(self.data[who]["helpers"])
            self.house.set(who, state, act, helpers, time.time())

    def notify(self):
        """有人做完了或在等回复：窗口不在前面时闪任务栏，开了提示音就响一声。"""
        hwnd = int(self.root.wm_frame(), 16)
        if user32.GetForegroundWindow() != hwnd:
            f = Flash(ctypes.sizeof(Flash), hwnd, 0x2 | 0xC, 4, 0)
            user32.FlashWindowEx(ctypes.byref(f))
        if self.settings["sound"]:
            self.ring()

    @staticmethod
    def ring():
        import winsound  # 开了提示音才加载
        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC | winsound.SND_NODEFAULT)

    # ----- 画文字和图表 -----

    def fit(self, text, font, width):
        if font.measure(text) <= width:
            return text
        if font.measure("…") > width:
            return ""
        lo, hi = 0, len(text)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if font.measure(text[:mid] + "…") <= width:
                lo = mid
            else:
                hi = mid - 1
        return text[:lo] + "…"

    def text(self, x, y, text, size=13, color=INK, bold=False, num=False, anchor="nw", width=None):
        text = tr(self,text)
        font = snug(self, text, width, lambda n: self.font(n, bold, num), size)
        self.ui.create_text(x, y, text=self.fit(text, font, width) if width else text, fill=color, font=font, anchor=anchor, tags="live")

    def box(self, x, y, w, h, color):
        if w > 0 and h > 0:
            self.ui.create_rectangle(x, y, x + w, y + h, fill=color, width=0, tags="live")

    def panel(self, x, y, w, h):
        n = self.px(4)  # 四角缺一小块，像素味的圆角
        self.box(x + n, y, w - 2 * n, h, PANEL)
        self.box(x, y + n, w, h - 2 * n, PANEL)

    def meter(self, who, w, x, y, width, h, now):
        """剩余额度条。竖线是“匀速用”该剩的位置：条比竖线长，就是用得省。"""
        px, left = self.px, 100 if w["reset"] and now > w["reset"] else max(0, 100 - w["used"])
        self.box(x, y, width, h, TRACK[who])
        self.box(x, y, round(width * left / 100), h, LOW if left < 20 else COLOR[who])
        if now < (w["reset"] or 0):
            at = x + round(width * (w["reset"] - now) / w["span"])
            self.box(at - px(2), y - px(2), px(6), h + px(4), PANEL)
            self.box(at, y - px(2), px(2), h + px(4), SOFT)

    @staticmethod
    def label(w):
        return "5 小时" if w["span"] == 18000 else "每周" if w["span"] == 604800 else \
            f"{round(w['span'] / 86400)} 天" if w["span"] >= 86400 else f"{round(w['span'] / 3600)} 小时"

    def show(self):
        """只有显示的内容变了才重画。"""
        if not self.data or self.root.state()=='iconic':
            return
        now, s = time.time(), self.settings
        facts = [self.data[w]["state"] + self.doing(w) + str(self.data[w]["limits"]) + str(len(self.data[w]["sessions"])) for w in WHO]
        facts += [(len(d["helpers"]), tuple((s["name"], s["state"], s["since"], len(s["helpers"]), s["doing"][1])
                                              for s in d["sessions"])) for d in self.data.values()]
        facts += [self.data["gemini"], self.doing("gemini"),self.data["muse"], tuple(sorted(self.preview.items())), self.data["gpt"].get("review"), self.data["gpt"].get("popup")]
        facts += [self.records.changed, int(now // 60), s["mini"], s["tab"], self.loading, bool(self.preview), self.doing("muse"),self.zero]
        facts.extend((self.budget.summary(),self.chat_signature,self.social.diary.version,self.team.badge if self.team else ""))
        if s['mini']:facts.append(self.agenda.headline(now,s.get('private',False)))
        if facts == self.facts:
            return
        self.facts = facts
        self.sums = {who: self.records.totals(who) for who in WHO}
        pending = [self.says(w) for w in PEOPLE if self.data[w]["state"] == "waiting"]
        self.root.title(TITLE + (" · " + "，".join(pending) if pending else "") + (" · " + tr(self, WEEKLY) if self.zero else ""))
        self.ui.delete("live")
        self.show_mini(now) if s["mini"] else self.show_full(now)

    def says(self, p):
        """标题里的一句：谁在做什么。外文的动作开头大写，名字后面加冒号才读得通。"""
        return NAME[p] + {"zh": " ", "ja": " ", "ko": " ", "fr": "\u00a0: "}.get(language(self), ": ") + tr(self, self.doing(p))

    def show_full(self, now):
        px, d = self.px, self.data
        order = sorted(PEOPLE, key=lambda p: self.state(p)[0] != "waiting")
        scene=self.house.scene
        title = tr(self, "河湾小屋") + "  /  " + ("  ·  ".join(self.says(p) for p in order if self.state(p)[0] == "waiting") or
            (tr(self, promises.label(scene.kind, scene.cast)) + "   ·   " + tr(self, scene.title) if scene else
             "   ".join(self.says(p) for p in order if self.state(p)[0] == "busy") or tr(self, wharf.CITY + "的日常")))
        size = 21 if self.font(21, True).measure(title) <= self.head - px(24) else 17
        self.text(px(24), px(14), title, size, bold=True, width=self.head - px(24))
        note = "这是预览，稍后回到实际状态" if self.preview else f"更新于 {wharf.london(now):%H:%M} · 小屋占用内存 {memory() / 1048576:.0f} MB"
        if not self.preview:
            gpt = d["gpt"]
            if gpt.get("popup"):
                note = "Codex 权限审批 · 请在原窗口确认或拒绝　" + note
            elif gpt.get("review") and gpt["state"] != "waiting":
                note = ("自动审核中" if gpt["review"] == "active" else "自动审核已结束") + " · " + note
        if d["muse"]["state"] == "waiting" and not self.preview:
            note = "请回到 Muse 处理 · " + note
        lim = d["claude"]["limits"]
        if lim and lim["windows"] and lim["windows"][0]["guess"] and not self.preview:
            note += f" · Claude 额度按本机用量估算，{day_clock(lim['at'])} 核对过"
        if self.team and self.team.badge and not self.zero and not any(d[k]["state"]=="waiting" for k in PEOPLE):note="团队协作 · "+self.team.badge
        self.text(px(24), px(46), note, 13, SOFT, width=self.head - px(24))
        y, h = self.cards_top(), px(236)
        for i, who in enumerate(PEOPLE):
            self.card(who, px(24) + i * self.step, y, self.step - px(14), h, now)
        self.usage(self.usage_x, y, px(332), h)

    def latest_muse(self, d):
        if not self.monitor:
            return "未启用"
        if not d["available"]:
            return "任务记录暂不可用"
        if d["at"]:  # 和上一行说的是同一件事，就只报时间
            return day_clock(d["at"]) + ("  更新" if d["recent"] == d["doing"][1] else "  " + d["recent"])
        return "本次启动暂无记录" if d["state"] != "offline" else "云端状态未知"

    def last_meeting(self, who):
        """桌面端状态已经写在卡片右上角，这里说说小屋里的事。"""
        e = next((e for e in self.social.history if who in e["cast"] and not e.get("cut")), None)
        return e["title"] + "  " + brief(e["at"], hour=False) if e else "还没聚过"

    def at_home(self):
        """Gemini 在小屋里做什么。开着哪个版本、在不在前台，卡片上另写。"""
        here = self.doing("gemini")
        if self.data["gemini"]["work"]:
            return here
        return here if here != self.data["gemini"]["doing"][1] else "在电脑前" if self.state("gemini")[0] == "busy" else "在休息"

    def secretary_card(self, x, y, w, d, state):
        px, accent = self.px, COLOR["muse"]
        focus = LOW if state == "waiting" else "#c3dfff"
        self.box(x, y + px(46), w, px(40), "#452b37" if state == "waiting" else "#26385a")
        self.box(x, y + px(46), px(3), px(40), focus)
        self.text(x + px(12), y + px(55), "秘书室", 15, focus, bold=True)
        self.text(x + w - px(10), y + px(57), "预览" if "muse" in self.preview else d["connection"], 13,
                  "#99d9b3" if d["online"] else SOFT, anchor="ne", width=w-px(78))
        for dy, left, right in ((88, "当前状态", self.doing("muse")), (109, "最近动态", self.latest_muse(d)),
                                (130,"今日估费",self.budget.today()),(151,"本月",self.budget.month())):
            self.text(x, y + px(dy), left, 13, SOFT)
            self.text(x+w, y + px(dy), right, 13, (LOW if self.budget.warning() else accent) if dy==151 else focus if dy==88 else INK, anchor="ne", width=w-px(64))
        self.box(x, y + px(176), w, px(1), LINE)
        for i, (label, key) in enumerate((("今日回复", "replies"), ("今日待确认", "confirms"))):
            pos = x + i * (w // 2)
            self.text(pos, y + px(185), label, 12, SOFT)
            value = str(d[key]) if d["available"] and (not i or d["events"]) else "–"
            self.text(pos, y + px(203), value, 16, accent, True, True)

    def card(self, who, x, y, w, h, now):
        px, d = self.px, self.data[who]
        self.panel(x, y, w, h)
        x, w = x + px(16), w - px(32)
        self.box(x-px(10),y, w+px(20),px(3),pocket.ACCENT[who])
        self.box(x, y + px(18), px(11), px(11), COLOR[who])
        self.text(x + px(19), y + px(13), NAME[who], 15, bold=True)
        state = self.state(who)[0]
        label = self.status_label(who, d, state)
        if d["since"] and who not in self.preview:
            label += " · " + lasting(d["since"])
        self.text(x + w, y + px(15), label, 13, LOW if state == "waiting" else SOFT, anchor="ne", width=w - px(78))
        if who=="gemini" and not d["limits"]:
            accent=COLOR[who]
            self.box(x,y+px(46),w,px(40),"#372f58")
            self.box(x,y+px(46),px(3),px(40),accent)
            self.text(x+px(12),y+px(55),"额度",15,accent,True,width=px(86))
            room=x+w-px(18)-self.ui.bbox(self.ui.find_all()[-1])[2]
            ask=d["quota"] in (gemini_quota.OFF,gemini_quota.MISSING,gemini_quota.SIGNED_OUT)
            self.text(x+w-px(10),y+px(57),tr(self,d["quota"])+(" →" if ask else ""),13,pocket.ACCENT[who] if ask else SOFT,anchor="ne",width=room)
            if ask:self.ui.addtag_withtag("gemini",self.ui.find_all()[-1])
            here=self.at_home()
            for dy,(left,right) in zip((88,109,130,151),(*d["apps"],("小屋里",here),("上次聚会",self.last_meeting(who)))):
                self.text(x,y+px(dy),left,13,SOFT)
                self.text(x+w,y+px(dy),right,13,INK,anchor="ne",width=w-px(64))
            return self.gemini_foot(x,y,w)
        if who == "muse":
            return self.secretary_card(x, y, w, d, state)
        at, lim = y + px(46), d["limits"]
        if not self.monitor and who not in self.preview:
            return self.welcome_card(who, x, y, w)
        for one in (lim or {"windows": []})["windows"][:2]:
            past = one["reset"] and now > one["reset"]
            self.text(x, at + px(3), self.label(one), 13, width=px(65))
            self.text(x + w, at - px(3), f"{'约 ' if one.get('guess') else ''}{100 if past else max(0, 100 - round(one['used']))}%", 20, num=True, anchor="ne")
            self.text(x + px(70), at + px(4), "剩余", 12, SOFT)
            self.meter(who, one, x, at + px(26), w, px(8), now)
            tail, urgent = quota_line(one, now)
            fill = one.get("unsure") and one["span"] == 604800
            self.text(x, at + px(39), tail, 12, pocket.ACCENT[who] if fill else INK if urgent else SOFT, width=w)
            if fill:
                self.ui.addtag_withtag("quota", self.ui.find_all()[-1])
            at += px(64)
        if who == "gemini":
            if len(lim["windows"]) < 2:  # 免费档只有每周额度，空出来的地方说说小屋里的事
                for dy, left, right in ((8, "小屋里", self.at_home()), (30, "上次聚会", self.last_meeting(who))):
                    self.text(x, at + px(dy), left, 13, SOFT)
                    self.text(x + w, at + px(dy), right, 13, INK, anchor="ne", width=w - px(64))
            return self.gemini_foot(x, y, w)
        if not lim:
            busy = self.loading is not None
            self.text(x, at, LOADING if busy else "还没有额度数据", 13, SOFT, width=w - px(40) if busy else w)
            if busy:
                self.text(x + w, at, f"{self.loading}%", 13, num=True, anchor="ne")
                self.box(x, at + px(26), w, px(8), TRACK[who])
                self.box(x, at + px(26), round(w * self.loading / 100), px(8), COLOR[who])
            elif who == "claude":
                self.text(x, at + px(22), "照官方用量页填一次就有", 12, SOFT, width=w)
                self.text(x, at + px(46), "去填写 →", 13, pocket.ACCENT[who], width=w)
                self.ui.addtag_withtag("quota", self.ui.find_all()[-1])
            elif who == "gpt":
                self.text(x, at + px(22), "在 Codex 里跑一次任务后会出现" if d["installed"] else "这台电脑上没有找到 Codex", 12, SOFT)
        self.box(x, y + px(176), w, px(1), LINE)
        t = self.sums[who]
        for i, (name, key) in enumerate((("今日用量", "today"), ("近 7 天", "week"), ("本月", "month"))):
            self.text(x + round(w * i / 3), y + px(185), name, 12, SOFT)
            self.text(x + round(w * i / 3), y + px(203), "…" if self.loading is not None else short(t[key]) if t[key] else "–", 15)

    def gemini_foot(self, x, y, w):
        px = self.px
        self.box(x, y + px(176), w, px(1), LINE)
        for i, (name, count) in enumerate((("共同记忆", len(self.social.memory.books["gemini"])),
                                           ("待赴约", sum("gemini" in p["cast"] for p in self.social.plans.waiting())))):
            self.text(x + i * (w // 2), y + px(185), name, 12, SOFT, width=w // 2 - px(6))
            self.text(x + i * (w // 2), y + px(203), str(count), 16, COLOR["gemini"], True, True)

    def welcome_card(self, who, x, y, w):
        """没开用量读取时没有数字可写，就写小屋里能玩什么。"""
        px = self.px
        self.text(x, y + px(46), "可以先试试", 13, pocket.ACCENT[who], bold=True, width=w)
        for i, tip in enumerate(TIPS[who]):
            self.box(x, y + px(78 + 24 * i), px(4), px(4), pocket.ACCENT[who])
            self.text(x + px(12), y + px(71 + 24 * i), tip, 13, width=w - px(12))
        self.box(x, y + px(176), w, px(1), LINE)
        self.text(x, y + px(185), "用量读取未开启", 12, SOFT, width=w)
        self.text(x, y + px(203), "去设置打开 →", 13, pocket.ACCENT[who], width=w)
        self.ui.addtag_withtag("setup", self.ui.find_all()[-1])

    def usage(self, x, y, w, h):
        px, tab = self.px, self.settings["tab"]
        self.panel(x, y, w, h)
        for key, b in self.tabs.items():
            self.press(b, key == tab)
        x, w = x + px(16), w - px(32)
        self.bars = None
        if tab == "list":
            return self.sessions(x, y + px(54), w)
        t = self.sums
        rows = [t[who]["hours" if tab == "today" else "size"] for who in WHO]
        n, top, high = len(rows[0]), y + px(66), px(96)
        most = max(1, *(a + b for a, b in zip(*rows)))
        for part in (0, 0.5):
            self.box(x, top + round(high * part), w, 1, LINE)
        self.text(x, top - px(2), LOADING if self.loading is not None else short(most) if most > 1 else "还没有用量", 11, SOFT, anchor="sw")
        slot, gap = w / n, px(2)
        for i in range(n):
            left, base = x + round(i * slot), top + high
            width = round((i + 1) * slot) - round(i * slot) - gap
            for who, value in zip(WHO, (rows[0][i], rows[1][i])):
                if value:
                    tall = max(px(2), round(high * value / most))
                    self.box(left, base - tall, width, tall, COLOR[who])
                    base -= tall + gap
        self.box(x, top + high, w, 1, SOFT)
        first = t["claude"]["first"]
        day = lambda i: (lambda q: f"{q.month}/{q.day}")(first + timedelta(days=i))
        marks = [(i / 24, f"{i} 点") for i in (0, 6, 12, 18)] if tab == "today" else [(i / 30, day(i)) for i in (0, 10, 20)] + [(1, day(29))]
        for at, text in marks:
            self.text(x + round(w * at), top + high + px(4), text, 11, SOFT, anchor="nw" if at < 1 else "ne")
        for i, who in enumerate(WHO):
            self.box(x + i * px(66), y + px(193), px(9), px(9), COLOR[who])
            self.text(x + i * px(66) + px(14), y + px(188), NAME[who], 12, SOFT)
        self.text(x, y + px(208), self.summary(tab, rows, t, day) if self.monitor or most > 1 else "用量读取未开启", 12, SOFT, width=w)
        self.bars = x, top, w, high, n, tab, rows, day

    @staticmethod
    def summary(tab, rows, t, day):
        both = [a + b for a, b in zip(*rows)]
        if not any(both):
            return "今天还没有用过" if tab == "today" else "最近 30 天没有记录"
        i = both.index(max(both))
        if tab == "today":
            return f"最忙 {i} 点 · 回复 Claude {t['claude']['days'][-1][REPLIES]} 次，Codex {t['gpt']['days'][-1][REPLIES]} 次"
        return f"最忙 {day(i)} · 用过 {sum(1 for v in both if v)} 天 · 共 {short(sum(both))}"

    def status_label(self, who, d, state):
        if who=="gemini":
            return "预览" if who in self.preview else WORDS[state] if d["work"] else d["doing"][1]
        if who == "muse":
            if d is self.data[who] and who in self.preview:
                return "预览"
            return {"busy": "工作中", "waiting": d["doing"][1], "offline": "未运行" if self.monitor else "未启用"}.get(
                state, "待命" if d["doing"][1] == "在待命" else "待核实")
        label = WORDS[state] if self.monitor or state != "offline" else "未启用"
        count = len(d["helpers"])
        if who in self.preview and d is self.data[who]:
            count = 2 if self.preview[who][1] == "help" else 0
            if self.preview[who][1] == "confirm":
                label = "等你确认"
        elif who == "gpt" and state == "waiting":
            label = d["doing"][1]
        elif who == "gpt" and d.get("review") == "active":
            label = "自动审核中"
        return label + (f" · {count} 名帮手" if count else "")

    def sessions(self, x, y, w):
        px, every = self.px, [(who, s) for who in PEOPLE for s in self.data[who]["sessions"]]
        every.sort(key=lambda pair: ({"waiting": 0, "busy": 1, "idle": 2}[pair[1]["state"]], -pair[1]["since"]))
        if not every:
            self.text(x, y, "现在没有会话" if self.monitor else "用量读取未开启", 13, SOFT)
        for i, (who, s) in enumerate(every[:7]):
            at = y + i * px(25)
            self.box(x, at + px(5), px(9), px(9), COLOR[who])
            tail = self.status_label(who, s, s["state"]) + " · " + lasting(s["since"])
            self.text(x + w, at, tail, 12, LOW if s["state"] == "waiting" else INK if s["state"] != "idle" else SOFT, anchor="ne")
            self.text(x + px(16), at - px(1), s["name"], 13, width=w - px(28) - self.font(12).measure(tr(self, tail)))

    def show_mini(self, now):
        self.bar_cards(now) if self.folded else pocket.cards(self,now,short)

    # ----- 图表上的数字 -----

    def cards_top(self):
        return self.px(74 + 14) + H * self.zoom + self.band

    def card_at(self, event):
        """大窗下面那排卡片，点到了谁的。"""
        if {"setup", "quota", "gemini"}.intersection(self.ui.gettags("current")):
            return
        i, x = divmod(event.x - self.px(24), self.step)
        if 0 <= i < len(PEOPLE) and x < self.step - self.px(14) and 0 <= event.y - self.cards_top() < self.px(236):
            return PEOPLE[i]

    def hover(self, event):
        self.ui.configure(cursor="hand2" if self.card_at(event) else "")
        bars = getattr(self, "bars", None)
        if bars and bars[0] <= event.x < bars[0] + bars[2] and bars[1] <= event.y <= bars[1] + bars[3] + self.px(18):
            i = int((event.x - bars[0]) / bars[2] * bars[4])
            self.show_tip(min(i, bars[4] - 1))
        else:
            self.show_tip(None)

    def show_tip(self, i):
        if i == self.tip:
            return
        self.tip = i
        self.ui.delete("tip")
        if i is None:
            return
        px, (x, top, w, high, n, tab, rows, day) = self.px, self.bars
        text = f"{tr(self, f'{i} 点') if tab == 'today' else day(i)}\nClaude {tr(self, short(rows[0][i]))}\nCodex {tr(self, short(rows[1][i]))}"
        middle = x + (i + 0.5) * w / n
        self.ui.create_rectangle(middle - 1, top, middle, top + high, fill=SOFT, width=0, tags="tip")
        side = "ne" if middle > x + w / 2 else "nw"
        item = self.ui.create_text(middle + px(-12 if side == "ne" else 12), top + px(8), text=text, anchor=side, fill=BG, font=self.font(12), tags="tip")
        a, b, c, d = self.ui.bbox(item)
        self.ui.create_rectangle(a - px(7), b - px(5), c + px(7), d + px(5), fill=INK, width=0, tags="tip")
        self.ui.tag_raise(item)

    def table(self):
        """30 天明细表，关掉就释放。"""
        from tkinter import ttk
        style = self.dark_parts()
        top = tk.Toplevel(self.root, bg=BG)
        top.title(tr(self, "最近 30 天明细"))
        style.configure("Room.Treeview", rowheight=self.px(24), font=self.font(12), background=PANEL, fieldbackground=PANEL, foreground=INK, borderwidth=0)
        style.layout("Room.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # 不要外面那圈白框
        style.configure("Room.Treeview.Heading", font=self.font(12), background=LINE, foreground=INK, relief="flat")
        style.map("Room.Treeview", background=[("selected", LINE)], foreground=[("selected", INK)])
        style.map("Room.Treeview.Heading", background=[("active", LINE)])
        heads = ("日期", "AI", "新输入", "输出", "缓存", "合计", "回复次数")
        t = ttk.Treeview(top, columns=heads, show="headings", height=16, style="Room.Treeview")
        for name in heads:
            side = "w" if name in ("日期", "AI") else "e"
            said = tr(self, name)
            t.heading(name, text=said[:1].upper() + said[1:], anchor=side)
            t.column(name, width=self.px(104), anchor=side)
        sums = self.sums
        for i in range(29, -1, -1):
            for who in WHO:
                v = sums[who]["days"][i]
                if v[REPLIES]:
                    day = sums[who]["first"] + timedelta(days=i)
                    t.insert("", "end", values=(day.isoformat(), NAME[who], *(tr(self, short(n)) for n in (v[NEW], v[OUT], v[CACHE], v[NEW] + v[OUT] + v[CACHE])), v[REPLIES]))
        self.scrollbar(top, t)
        t.pack(fill="both", expand=True)
        if not t.get_children():
            tk.Label(t, text=tr(self, "最近 30 天没有记录" if self.monitor else "用量读取未开启"), bg=PANEL, fg=SOFT, font=self.font(14)).place(relx=.5, rely=.45, anchor="center")
        tk.Label(top, text=tr(self, "缓存是反复读取的上下文，所以合计会很大。Claude 的数已经算上帮手。"), bg=BG, fg=SOFT, font=self.font(12), pady=self.px(8)).pack()
        top.update_idletasks()
        self.dark_title(top)

    def close(self):
        home = self.nook.get("resident")
        if home and not home.save_desk():
            home.win.page("room" if self.house.resident else "home")
            home.win.lift()
            home.win.say("书桌便签还没存上，请稍后再关闭小屋")
            return
        if self.team:self.team.stop(closing=True)
        self.close_nook()
        if self.house.scene:
            self.social.end(self.house,time.time(),self.settings['chat_freq'],True)
        if self.social.dislikes.failed:
            self.social.dislikes.save()
        if self.watch:self.watch.close()
        self.keep_place()
        self.save_settings()
        try:
            self.records.save()
        except OSError:
            pass
        self.root.destroy()


def main():
    lock = ctypes.WinDLL("kernel32", use_last_error=True)
    lock.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    lock.CreateMutexW.restype = ctypes.c_void_p
    mutex = lock.CreateMutexW(None, 0, "Local\\AI-Cottage-Public-Window")
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() == 183:
        # 第一个小屋可能还在初始化，找不到它也不能再开一个写同一份历史记录。
        for _ in range(20):
            if wake_existing():
                break
            time.sleep(0.1)
        return
    try:
        ctypes.WinDLL("shcore").SetProcessDpiAwareness(1)
    except OSError:
        pass
    try:
        cottage.bring_saves()
    except OSError as e:
        from tkinter import messagebox
        ask = tk.Tk()
        ask.withdraw()
        go = messagebox.askokcancel("AI Cottage", f"旧版存档没能复制过来，原件没有动。\n要先空着打开吗？以后就不会再自动搬了。\n\n"
                                    f"Your old saves could not be copied. They are unchanged.\nStart with an empty cottage?\n\n{e}", default="cancel")
        ask.destroy()
        if not go:
            return
    os.makedirs(cottage.PROFILE, exist_ok=True)
    try:
        gemini_act.refresh()
    except (OSError, ValueError):
        pass  # 主人打开窗口时会看到是开是关
    configure = "--configure" in sys.argv
    if configure or not cottage.asked(load_save(os.path.join(cottage.PROFILE, "settings.json"))):
        from src.ui.onboarding import welcome  # 平时用不到，不加载
        if not welcome(cottage.PROFILE, configure):
            return
    App().root.mainloop()


if __name__ == "__main__":
    sys.exit(main())
