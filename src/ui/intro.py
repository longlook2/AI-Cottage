"""进屋前的介绍：这里是做什么的、怎么看额度、住着谁、能玩什么、能帮什么忙，最后一页选城市和开关。
画面都用小屋自己的画，关掉就释放。重看时没有最后一页，看完由 Muse 带路。"""
import ctypes
import os
import time
import tkinter as tk
import tkinter.font as fonts
from functools import partial
from tkinter import ttk

from src.art import art
from src.core import cottage
from src.life import moments
from src.residents import motion
from src.art import owner_art
from src.usage import records
from src.activities import theatre
from src.ui import wharf
from src.residents.house import House, View
from src.ui.nook_ui import rows
from src.ui.onboarding import BG, CARD, FG, GOLD, MINT, Setup
from src.art.river import ferry, harbour, train
from src.i18n.translations import LANGUAGES

SOFT, RED, LINE = "#c0bfd6", "#ff9d8c", "#3a3d59"
W, H, BAND, EDGE = 760, 612, 234, 36  # 100% 缩放时的窗口、上面那幅画和左右留白
GAP, PANE = 12, (W - 2 * EDGE - 3 * 12) / 4  # 四位并排时一格多宽
INKS = {"claude": "#ffab7d", "gpt": "#6fdcb4", "muse": "#7fbcff", "gemini": "#c2aaff"}
HOME = [  # 特点
    (("动作跟着真实状态", "They act out what is really going on"),
     ("启用状态后，小人会跟着工作。鼠标停在电脑上半秒，看像素动画特写。",
      "Enable activity to see them work. Hover over a monitor for half a second to see a pixel close-up.")),
    (("有性格，会记事", "They have characters and memories"),
     ("他们会串门、看电影、约下次再聚，也记得一起做过什么。",
      "They visit each other, watch films, make plans, and remember what they did together.")),
    (("存档都在你的电脑里", "Your saves stay on your PC"),
     ("不用注册账号，没有广告，也不收集数据。收起来只是屏幕角上的一条。",
      "No account, no ads, no tracking. Folded up, it is a small bar in the corner of your screen.")),
]
CARDS = [
    (("状态", "Status"), ("右上角写着工作中、等你回复还是空闲，以及过了多久。", "The corner says working, waiting for you or idle, and for how long.")),
    (("额度", "Quota"), ("5 小时和每周各一条：还剩多少，几点重置，够不够用到那时。",
                       "One bar for 5 hours, one for the week: what is left, when it resets, and whether it will last.")),
    (("提醒", "Alerts"), ("哪边在等你，任务栏图标就挂上数字。点他本人，直接去那个程序。",
                        "When one is waiting, the taskbar icon shows a number. Click the resident to go to that app.")),
]
PEOPLE = {
    "claude": (("主笔", "Writer"), ("细心温柔。你在用 Claude 时，它就在书房里忙。", "Careful and kind. While you use Claude, this one is busy in the study.")),
    "gpt": (("复核", "Reviewer"), ("话少，爱讲冷笑话。你的 Codex 在做什么，它就在做什么。", "Few words, dry jokes. Does whatever your Codex is doing.")),
    "muse": (("秘书", "Secretary"), ("管日程、分工和汇报。爱画画，喜欢给人起外号。", "Looks after the calendar, the work plan and the reports. Draws, and hands out nicknames.")),
    "gemini": (("按需帮忙", "On request"), ("好奇，爱看星星。你在用 Gemini 时，它就在书房里琢磨。", "Curious, loves the stars. While you use Gemini, this one is thinking in the study.")),
}
PLAY = [
    (("坐进客厅", "Sit in the lounge"), ("点小沙发坐下，说句话，他们会回你。发型和衣服也能换。",
                                             "Click the small sofa and say something. They answer. You can change your hair and clothes too.")),
    (("看连载", "Watch a series"), ("{series} 部像素连载，一晚放一集。", "{series} pixel series, one episode a night.")),
    (("一起拼、一起种", "Puzzles and mint"), ("拼图慢慢拼，薄荷每天浇，合照收进相册。",
                                                  "Finish a puzzle bit by bit, water the mint every day, keep photos in an album.")),
    (("贴便条", "Leave a note"), ("在板上写一句，看到的小人会走过去回。", "Write on the board. Whoever sees it walks over and replies.")),
    (("碰上奇遇", "Small surprises"), ("{tales} 个小故事会自己冒出来，每个有两种结局。", "{tales} little stories turn up on their own, each with two endings.")),
    (("布置小屋", "Decorate"), ("换配色，换摆设，窗外有 {cities} 座城市可以选。", "Change colours and furniture, and pick from {cities} cities outside the window.")),
]
WORK = [
    (("四人协作", "Team tasks"), ("交代一件事，Muse 分工，Claude 和 Codex 写和查。每一单都要你确认才开始。",
                                       "Describe a job. Muse plans it, Claude and Codex write and check. Nothing starts until you confirm.")),
    (("陪读", "Focus timer"), ("选 15、25 或 45 分钟，他们各自看书，到点提醒你。", "Pick 15, 25 or 45 minutes. They read too, and tell you when time is up.")),
    (("书架和抽问", "Books and quizzes"), ("存下写好的成果，能搜全文，考前拿来抽问。", "Keep finished work, search all of it, and quiz yourself before an exam.")),
    (("日程和天气", "Calendar and weather"), ("横幅写着时间、天气和下一件事。早上 Muse 贴一张早报。",
                                                 "The banner shows the time, the weather and what is next. In the morning Muse pins up a short brief.")),
    (("周报", "Weekly report"), ("周日晚上，Muse 写好你这周做了什么。", "On Sunday evening Muse writes up your week.")),
    (("自动备份", "Backups"), ("存档每天自动打包，也能随时备份。", "Saves are packed up every day, and you can back up any time.")),
]


# ---------- 画 ----------

def stamp(page, p, x, y):
    """把一张小图贴上去，半透明的地方照样透。"""
    for j in range(p.h):
        for i in range(p.w):
            r, g, b, a = p.buf[(j * p.w + i) * 4:(j * p.w + i) * 4 + 4]
            if a and 0 <= x + i < page.w and 0 <= y + j < page.h:
                page.rect(x + i, y + j, 1, 1, "#%02x%02x%02x%02x" % (r, g, b, a))


def crop(p, x, y, w, h):
    out = art.Pixels(w, h)
    for j in range(h):
        at = ((y + j) * p.w + x) * 4
        out.buf[j * w * 4:(j + 1) * w * 4] = p.buf[at:at + w * 4]
    return out


def telescope(page, x, y):
    R = page.rect
    for i in range(12):
        R(x - i // 2, y + i, 2, 1, "#3a2a3c"), R(x + 1 + i // 2, y + i, 2, 1, "#3a2a3c")
    for i in range(9):
        R(x - 8 + i * 2, y - i // 2, 3, 5, "#2d3c66")
        R(x - 8 + i * 2, y - i // 2, 3, 1, "#5877ad")
    R(x - 10, y + 1, 3, 3, "#ffc97c"), R(x + 1, y - 2, 2, 5, "#ffc97c"), R(x + 10, y - 5, 2, 6, "#92d9f5")


def terrace(page, deck):
    """河边的木露台，从 deck 这一行铺到底。"""
    R, width, tall = page.rect, page.w, page.h - deck
    R(0, deck, width, tall, "#8a5746")
    for j in range(0, tall, 8):
        R(0, deck + j, width, 1, "#6d4340"), R(0, deck + j + 1, width, 1, "#a06a50")
        for i in range(j // 8 % 2 * 17 + 5, width, 34):
            R(i, deck + j, 1, 8, "#6d4340")
    for x in range(8, width, 38):  # 栏杆和灯
        R(x, deck - 9, 2, 10, "#3a2a3c"), R(x - 1, deck - 12, 4, 4, "#ffdf9a"), R(x - 3, deck - 14, 8, 8, "#ffd08030")
    R(0, deck - 6, width, 1, "#3a2a3c"), R(0, deck - 2, width, 1, "#3a2a3c")


class Riverside(View):
    """河对岸的天际线，火车和渡轮在走。people 时四位伙伴站在露台上。"""

    def __init__(self, parent, size, zoom, sky="night", people=True):
        super().__init__(parent, None, zoom, None, None, size=size)
        self.wide, self.high = -(-size[0] // zoom), -(-size[1] // zoom)
        self.sky, self.people = sky, people
        self.deck = self.high - 33 if people else self.high - 3
        self.bank = (self.deck + 4) * 4 // 5

    def back(self):
        page = art.Pixels(self.wide, self.high, "#141022")
        stamp(page, harbour(self.wide, self.deck + 4, self.sky, "clear"), 0, 0)
        return page

    def front(self):
        page = art.Pixels(self.wide, self.high)
        terrace(page, self.deck)
        if self.people:
            telescope(page, self.wide // 2 + 90, self.high - 27)
        return page

    def draw(self, now, still=False):
        t = 31 if still else now
        self.put("back", ("back", wharf.CITY, self.sky), self.back, 0, 0)
        self.put("train", "train", train, t * 13 % (self.wide + 95) - 50, self.bank - 12)
        n = int(t * 3) % 3
        self.put("ferry", ("ferry", n), lambda: ferry(n), self.wide + 15 - t * 6 % (self.wide + 54), self.bank - 3)
        if not self.people:
            return
        self.put("front", "front", self.front, 0, 0)
        beat, middle, feet = 0 if still else int(now * 8), self.wide // 2, self.high - 12
        for lane, (who, pose, face, tick, x) in enumerate((("claude", "wave", "down", beat % 8, -84), ("gpt", "book", "down", motion.flip(0 if still else now, 5), -40),
                                                          ("muse", "memo", "down", beat % 8, 4), ("gemini", "stand", "right", 0, 56))):
            life = motion.CALM if still else motion.life(now, lane, pose, face)
            self.put(who, (who, pose, face, tick, life), lambda w=who, p=pose, f=face, k=tick, v=life: art.person(w, p, f, k, False, v), middle + x - 12, feet - 33)
        sit = 0 if still else beat // 4 % 8
        self.put("cat", ("cat", sit), lambda: art.cat("sit", "right", sit), middle - 68, feet - 12)


class Portraits(View):
    """四间屋子并排，各站一位。Claude、Codex 和 Gemini 的一样大。"""

    def __init__(self, parent, size, zoom):
        super().__init__(parent, None, zoom, None, None, size=size)
        self.wide, self.high = -(-size[0] // zoom), -(-size[1] // zoom)

    def spots(self):
        for i, who in enumerate(PEOPLE):
            room = art.ROOMS[art.LOOK[who]["room"]]
            yield who, room, round((EDGE + (PANE + GAP) * i + PANE / 2) * self.size[0] / W / self.zoom - room["w"] / 2)

    def back(self):
        house = art.paint(frozenset(art.ROOMS), frozenset(), frozenset(), "night", "平时", None)
        page, top = art.Pixels(self.wide, self.high, "#151624"), 108 - self.high
        for who, room, x in self.spots():
            w, h = art.DISPLAYS[who]
            stamp(house, art.monitor("idle", 0, who), art.LOOK[who]["desk"] - w//2, 53 - h)
            page.rect(x - 2, 0, room["w"] + 4, self.high, "#2c2438")
            stamp(page, crop(house, room["x"], max(0, top), room["w"], self.high), x, max(0, -top))
        return page

    def draw(self, now, still=False):
        self.put("back", "back", self.back, 0, 0)
        for lane, (who, room, x) in enumerate(self.spots()):
            self.put("badge-" + who, ("badge", who), lambda w=who: art.badge(w, "idle"),
                     x + room["w"]/2 - 20, self.high - 47)
            pose = "speak" if not still and int(now / 2.4) % 4 == lane else "stand"  # 轮流说话
            tick, life = 0 if still else int(now * 8) % 8, motion.CALM if still else motion.life(now, lane, "stand", "down")
            self.put(who, (who, pose, tick if pose == "speak" else 0, life), lambda w=who, p=pose, k=tick, v=life: art.person(w, p, "down", k, False, v),
                     x + room["w"] / 2 - 12, self.high - 42)


class Rooms(View):
    """真的小屋，只取一段。kind 决定谁在忙、谁在玩。"""

    def __init__(self, parent, size, zoom, kind, still):
        house = House(still)
        super().__init__(parent, house, zoom, None, None, size=size, captions=False)
        self.kind, now = kind, time.time()
        for who, (state, act) in {"cards": {"claude": ("busy", "write"), "gpt": ("waiting", "ask")},
                                  "work": {"muse": ("busy", "write"), "gemini": ("busy", "read")}}.get(kind, {}).items():
            house.set(who, state, act, 0, now)
        house.cat.x, house.cat.y = (256, 104) if kind == "play" else (170, 104)
        self.want = {"cards": {"muse": "vinyl"}, "play": {"claude": "pet", "gpt": "vinyl", "muse": "water"}, "work": {"claude": "novel", "gpt": "brew"}}[kind]
        if kind == "play":
            look = owner_art.look(None)
            house.extras = (("seat", "seat", lambda: owner_art.chair(house.layout[0], False), 146, 67, "lounge"),
                            ("owner", "owner", lambda: owner_art.person(look, "sit"), 146, 57, "lounge"))
        for who, want in self.want.items():
            house.people[who].order = want
        house.tick(now, 0)
        self.last = now
        left, low = {"cards": (0, 124), "play": (90, 108), "work": (art.W, 108)}[kind]
        self.cv.xview_moveto(min(max(0, left), art.W - size[0] / zoom) / art.W)
        self.cv.yview_moveto(max(0, low - size[1] / zoom) / art.H)

    def draw(self, now, still=False):
        house, dt = self.house, min(.2, max(0, now - self.last))
        self.last = now
        for who, want in self.want.items():  # 一直做这件事，不走开
            m = house.people[who]
            if m.routine == want:
                m.until = now + 60
        house.tick(now, dt)
        super().draw(now)


# ---------- 窗口 ----------

class Pages(Setup):
    """guide 是重看时最后那个按钮要做的事。不给就是第一次打开，最后一页要选城市和开关。"""

    def __init__(self, root, home, settings, guide=None):
        self.guide, self.view, self.timer = guide, None, None
        self.count = 5 if guide else 6
        still = ctypes.c_int(1)
        ctypes.WinDLL("user32").SystemParametersInfoW(0x1042, 0, ctypes.byref(still), 0)
        self.still = not still.value
        self.at = 0 if guide or not settings else self.count - 1  # 老用户升上来，直接到要选的那一页，想看再往回翻
        super().__init__(root, home, settings, guide)
        self.win.title("AI Cottage · 小屋")
        self.win.bind("<Right>", lambda e: self.turn(1))
        self.win.bind("<Left>", lambda e: self.turn(-1))
        self.win.bind("<Escape>", lambda e: self.skip() if self.at < self.count - 1 else self.close())
        self.win.bind("<Destroy>", self.gone)

    # ----- 翻页 -----

    def turn(self, step):
        if isinstance(self.win.focus_get(), ttk.Combobox):  # 正在选城市
            return
        to = min(max(0, self.at + step), self.count - 1)
        if to != self.at:
            self.at = to
            self.draw()

    def go(self):
        """最右边那个按钮：下一页，或者进屋。"""
        if self.at < self.count - 1:
            self.turn(1)
        elif self.guide:
            guide = self.guide
            self.win.destroy()
            guide()
        else:
            self.finish()

    def skip(self):
        """第一次打开时跳到要选的那一页，隐私开关不能替人决定。"""
        if self.guide:
            self.close()
        else:
            self.turn(self.count)

    def gone(self, event):
        if event.widget is self.win and self.timer:
            self.win.after_cancel(self.timer)
            self.timer = None

    # ----- 画一页 -----

    def face(self, size, bold=False):
        key = self.family(), size, bold
        if key not in self.fonts:
            self.fonts[key] = fonts.Font(self.win, family=key[0], size=-self.px(size), weight="bold" if bold else "normal")
        return self.fonts[key]

    def text(self, x, y, s, size=14, color=FG, bold=False, width=None, limit=1, anchor="nw", gap=6):
        """写字，按宽度折行，最多占 limit 行的高度，放不下先缩字号。返回下一行的 y。"""
        room, least, high = self.px(width) if width else None, max(9, size - 4), limit * (size + gap)
        while True:
            font = self.face(size, bold)
            lines = rows(s, font, room) if width else [s]
            if size <= least or len(lines) * (size + gap) <= high and not (width and max(map(font.measure, lines)) > room):
                break
            size -= 1
        for line in lines:
            self.cv.create_text(self.px(x), self.px(y), text=line, font=font, fill=color, anchor=anchor)
            y += size + gap
        return y

    def box(self, x, y, w, h, color):
        px, n = self.px, max(2, self.px(3))
        a, b, c, d = px(x), px(y), px(x + w), px(y + h)
        self.cv.create_rectangle(a + n, b, c - n, d, fill=color, width=0)
        self.cv.create_rectangle(a, b + n, c, d - n, fill=color, width=0)

    def bar(self, x, y, w, h, part, color):
        px = self.px
        self.cv.create_rectangle(px(x), px(y), px(x + w), px(y + h), fill="#151624", width=0)
        self.cv.create_rectangle(px(x), px(y), px(x + w * part), px(y + h), fill=color, width=0)

    def button(self, x, y, s, fn, look="", anchor="nw", size=13):
        """look：main 是最想让人点的，quiet 不起眼，on 是选中。"""
        px = self.px
        bg, fg = {"main": (MINT, BG), "quiet": (BG, SOFT), "on": (GOLD, BG)}.get(look, (CARD, FG))
        b = tk.Button(self.cv, text=s, command=fn, font=self.face(size, look != "quiet"), bg=bg, fg=fg, activebackground=GOLD, activeforeground=BG,
                      relief="flat", bd=0, padx=px(12), pady=px(4), cursor="hand2", highlightthickness=0)
        b.place(x=px(x), y=px(y), anchor=anchor)
        return b

    def draw(self):
        if getattr(self, "watched", None):
            self.monitor.trace_remove("write", self.watched)
            self.watched = None
        self.fonts = getattr(self, "fonts", {})
        for child in self.win.winfo_children():
            child.destroy()
        px, tr = self.px, self.tr
        self.cv = cv = tk.Canvas(self.win, width=px(W), height=px(H), bg=BG, bd=0, highlightthickness=0)
        cv.pack()
        name = ("home", "cards", "people", "play", "work", "choose")[self.at]
        self.picture(name)
        getattr(self, "page_" + name)()
        cv.create_rectangle(px(28), px(H - 58), px(W - 28), px(H - 58) + 1, fill=LINE, width=0)
        for i in range(self.count):  # 第几页
            x = EDGE + sum(22 if j == self.at else 12 for j in range(i))
            cv.create_rectangle(px(x), px(H - 34), px(x + (16 if i == self.at else 7)), px(H - 27), fill=GOLD if i == self.at else "#565873", width=0)
        self.text(EDGE + 12 * self.count + 20, H - 39, f"{self.at + 1} / {self.count}", 12, SOFT)
        last = self.at == self.count - 1
        main = self.button(W - 28, H - 46, (tr("带我走一圈", "Show me around") if self.guide else tr("进入小屋", "Enter the cottage")) if last else tr("下一步", "Next"), self.go, "main", "ne", 14)
        self.win.update_idletasks()
        x = W - 38 - main.winfo_reqwidth() / self.scale
        if self.at:
            back = self.button(x, H - 46, tr("上一步", "Back"), partial(self.turn, -1), anchor="ne", size=14)
            back.update_idletasks()
            x -= 10 + back.winfo_reqwidth() / self.scale
        if not last or self.guide:
            self.button(x, H - 46, tr("关上", "Close") if self.guide else tr("跳过介绍", "Skip intro"), self.skip, "quiet", "ne", 14)
        self.win.focus_set()

    def picture(self, name):
        if self.timer:
            self.win.after_cancel(self.timer)
            self.timer = None
        zoom = max(2, round((2 if name == "cards" else 3) * self.scale))  # 看状态那页要看得到四间屋
        size = self.px(W), self.px(dict(choose=150, cards=BAND - 20).get(name, BAND))  # 看状态那页字多，画矮一点
        self.view = (Riverside(self.cv, size, zoom) if name == "home" else Portraits(self.cv, size, zoom) if name == "people" else
                     Riverside(self.cv, size, zoom, "dusk", False) if name == "choose" else Rooms(self.cv, size, zoom, name, self.still))
        self.view.cv.place(x=0, y=0)
        self.animate()

    def animate(self):
        self.view.draw(time.time(), self.still)
        if not self.still:
            self.timer = self.win.after(120, self.animate)

    def title(self, y, zh, en):
        return self.text(EDGE, y, self.tr(zh, en), 24, FG, True, width=W - 2 * EDGE)

    # ----- 六页 -----

    def page_home(self):
        tr, y = self.tr, BAND + 14
        if not self.guide:
            wide = (W - 2 * EDGE - 6 * 6) / 7
            for i, (code, name) in enumerate(LANGUAGES.items()):
                b = self.button(EDGE + i * (wide + 6), y, name, partial(self.switch, code), "on" if self.lang.get() == code else "", size=12)
                b.configure(padx=0)
                b.place_configure(width=self.px(wide), height=self.px(26))
            y += 40
        else:
            y += 8
        y = self.title(y, "欢迎来到 AI 小屋", "Welcome to AI Cottage") + 6
        y = self.text(EDGE, y, tr("不用切窗口，就能看到 Claude、Codex 和 Gemini 在忙、在等你，还是空着，额度还剩多少。屋里还住着四个像素小人，陪你干活。",
                                "See at a glance whether Claude, Codex and Gemini are busy, waiting for you or free, and how much quota is left. Four pixel residents live here and keep you company."),
                      15, GOLD, width=W - 2 * EDGE, limit=3)
        self.columns(HOME, H - 58 - 12 - 134, 134)

    def columns(self, items, y, h):
        wide = (W - 2 * EDGE - 2 * GAP) / 3
        for i, (name, about) in enumerate(items):
            x = EDGE + i * (wide + GAP)
            self.box(x, y, wide, h, CARD)
            at = self.text(x + 14, y + 12, self.tr(*name), 14, MINT, True, width=wide - 28, limit=2)
            self.text(x + 14, at + 4, self.tr(*about), 13, width=wide - 28, limit=4 if at > y + 40 else 5, gap=5)

    def page_cards(self):
        tr, y = self.tr, self.title(BAND - 6, "一眼看状态和额度", "Status and quota at a glance") + 6
        y = self.text(EDGE, y, tr("打开用量读取后，每家一张卡片。数字来自这台电脑上的记录，不用登录。",
                                "Turn on usage reading and each gets a card. The numbers come from records on this PC, so there is nothing to sign in to."), 14, SOFT, width=W - 2 * EDGE, limit=2) + 8
        wide, low = (W - 2 * EDGE - 2 * GAP) / 3, y
        for i, ((who, state, passed, color, bars), (name, about)) in enumerate(zip((
                ("claude", "工作中", "12 分钟", SOFT, (.62, .81)), ("gpt", "等你回复", "1 分钟", RED, (.35, .14)), ("gemini", "工作中", "3 分钟", SOFT, (.72,))), CARDS)):
            x = EDGE + i * (wide + GAP)
            self.sample(x, y, wide, 122, who, self.name(state) + " · " + self.name(passed), color, bars)
            at = self.text(x + 2, y + 129, tr(*name), 14, MINT, True, width=wide - 4)
            low = max(low, self.text(x + 2, at, tr(*about), 12, width=wide - 4, limit=3, gap=4))
        self.text(EDGE, max(low + 5, H - 58 - 52), tr("装了 Claude 桌面版，额度会自动核对。没装就照官方用量页填一次。中间由小屋估算，写成「约」。",
                                  "With the Claude desktop app, quota is checked for you. Without it, copy the numbers from its usage page once. The cottage estimates in between."), 12, SOFT, width=W - 2 * EDGE, limit=2)

    def sample(self, x, y, w, h, who, state, color, bars):
        """示例卡。Gemini 只有每周额度，空出来的一行说清楚要另外打开。"""
        self.box(x, y, w, h, CARD)
        self.cv.create_rectangle(self.px(x), self.px(y), self.px(x + w), self.px(y + 3), fill=INKS[who], width=0)
        self.text(x + 12, y + 10, {"claude": "Claude", "gpt": "Codex", "gemini": "Gemini"}[who], 14, INKS[who], True)
        self.text(x + w - 12, y + 12, self.tr("示例", "Example"), 10, SOFT, anchor="ne")
        self.text(x + 12, y + 31, state, 12, color, width=w - 24)
        for i, (part, name) in enumerate(zip(bars, ("5 小时", "每周") if len(bars) > 1 else ("每周",))):
            at, low = y + 53 + i * 33, part < .2
            self.text(x + 12, at + 1, self.name(name), 12, width=w - 76)
            self.text(x + w - 12, at - 2, f"{part:.0%}", 15, RED if low else FG, True, anchor="ne")
            self.bar(x + 12, at + 19, w - 24, 7, part, RED if low else INKS[who])
        if who == "gemini":
            self.text(x + 12, y + 85, self.tr("动作和额度要在「更多」里另外打开", "Turn on its activity and quota in More"), 12, GOLD, width=w - 24, limit=2, gap=3)

    def page_people(self):
        tr = self.tr
        y = self.title(BAND + 14, "四位住户", "Meet the four residents") + 3
        y = self.text(EDGE, y, tr("金色文字是「团队协作」中的默认分工。团队协作默认关闭，每次派单都需你确认，可能消耗额度或产生费用。",
                                 "Gold labels show the default roles for team tasks. Team mode is off by default. Each task needs your approval and may cost money."),
                      13, GOLD, width=W - 2 * EDGE, limit=2, gap=4) + 9
        for i, (who, (role, about)) in enumerate(PEOPLE.items()):
            x = EDGE + (PANE + GAP) * i
            name = {"claude": "Claude", "gpt": "Codex", "muse": "Muse", "gemini": "Gemini"}[who]
            self.box(x, y, PANE, 156, CARD)
            self.text(x + 12, y + 12, name, 16, INKS[who], True)
            at = self.text(x + 12, y + 36, tr(*role), 12, GOLD, True, width=PANE - 24)
            self.text(x + 12, at + 2, tr(*about), 13, width=PANE - 24, limit=5, gap=5)
        self.text(EDGE, y + 170, tr("他们是小屋里的虚构角色，平时说内置台词，不花额度。有 NVIDIA 显卡的话，可以装本地模型，让他们现想现说。",
                                  "They are made-up characters and normally speak built-in lines, at no cost. With an NVIDIA graphics card you can add a local model so they answer you in their own words."),
                  13, SOFT, width=W - 2 * EDGE, limit=2)

    def grid(self, items, y, h=92):
        wide = (W - 2 * EDGE - 2 * GAP) / 3
        counts = dict(series=len(theatre.PLAYS), tales=len(moments.TALES), cities=len(cottage.CITIES) - 1)
        for i, (name, about) in enumerate(items):
            x, top = EDGE + i % 3 * (wide + GAP), y + i // 3 * (h + 10)
            self.box(x, top, wide, h, CARD)
            at = self.text(x + 14, top + 10, self.tr(*name), 14, MINT, True, width=wide - 28)
            self.text(x + 14, at + 1, self.tr(*about, **counts), 12, width=wide - 28, limit=3, gap=5)
        return y + 2 * (h + 10)

    def page_play(self):
        self.things("闲下来，和他们一起玩", "Things to do together", PLAY,
                    ("你也住在这里：有自己的房间，能处好感、互送礼物，还能睡觉、吃饭、洗澡。",
                     "You live here too: a room of your own, friendship levels, gifts, and sleeping, eating and bathing."), GOLD)

    def things(self, zh, en, items, note, color):
        y = self.grid(items, self.title(BAND + 16, zh, en) + 8)
        self.text(EDGE, y + 6, self.tr(*note), 13, color, width=W - 2 * EDGE, limit=2)

    def page_work(self):
        self.things("干活时，也帮得上忙", "Help while you work", WORK,
                    ("团队协作用你自己的账号和额度，可能产生费用，小屋会先写明再问你。其他功能不花钱。",
                     "Team tasks use your own accounts and quota and may cost money. You see what is sent before you confirm. Everything else is free."), SOFT)

    def page_choose(self):
        tr, px = self.tr, self.px
        y = self.title(150 + 16, "选好就进屋", "Choose, then step inside") + 8
        row = tk.Frame(self.cv, bg=BG)
        row.place(x=px(EDGE), y=px(y))
        self.pick_from(row, tr("城市与时区", "City and time zone"), self.city, {self.name(c): c for c in cottage.CITIES}, 16)
        self.city_box.bind("<<ComboboxSelected>>", self.move, add="+")
        self.text(EDGE, y + 38, tr("窗景、时间和节日跟着城市走，随时能改。", "The view, clock and holidays follow your city. Change it any time."), 13, SOFT, width=W - 2 * EDGE)
        self.text(EDGE, y + 68, tr("不需要账号。三项都可以关着，进屋后随时能改。",
                                 "No account needed. You can leave all three off and change them later."),
                  14, GOLD, width=W - 2 * EDGE - 160, limit=2, gap=4)
        self.button(W - EDGE, y + 63, tr("全部取消", "Clear all"), self.clear_options, anchor="ne")
        frame = tk.Frame(self.cv, bg=BG)
        frame.place(x=px(32), y=px(y + 104))
        for i, (s, var, on) in enumerate(self.switches()):
            self.check(frame, s, var, on, W - 110)
            if not i:
                self.found = tk.Label(frame, bg=BG, fg=MINT, justify="left", wraplength=px(W - 140), font=self.face(12))
                self.found.pack(anchor="w", padx=(px(22), 0))
                self.watched = var.trace_add("write", lambda *_: self.look())
        self.look()
        self.text(EDGE, H - 58 - 44, tr("以后在「更多 → 语言 / Language · Setup」里改。本地模型和 Muse 预算也在那里。",
                                      "Change these later in More → Language · Setup. Local dialogue and the Muse budget are there too."), 12, SOFT, width=W - 2 * EDGE, limit=2)

    def clear_options(self):
        for var in (self.monitor, self.approval, self.weather):
            var.set(False)

    def look(self):
        """勾了才去看这台电脑上有没有记录，并照实说。"""
        if not self.found.winfo_exists():
            return
        said = ""
        if self.monitor.get():
            have = [name for name, path in (("Claude", records.claude_home()), ("Codex", records.codex_home())) if os.path.isdir(path)]
            said = (self.tr("找到了 {names} 的文件夹，能否显示用量取决于里面的记录。", "Found folders for {names}. Usage depends on the available records.", names=self.tr("和", " and ").join(have)) if have else
                    self.tr("还没有找到 Claude 或 Codex 的文件夹。你仍然可以进屋。", "No Claude or Codex folders found. You can still enter."))
        self.found.configure(text=said)

    def move(self, event=None):
        """选了哪座城市，上面就画哪座。"""
        wharf.set_city(self.city)

