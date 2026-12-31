"""工作台特写。像素全由动作、角色和帧号生成，不接触任务、文件名或窗口内容。"""
import math
import tkinter as tk

from src.art import art

WIDTH, HEIGHT = 112, 68
DARK, PAPER, PURPLE = "#141827", "#fff2d5", "#cf9eff"
MINT, AMBER, BLUE = "#6ae5af", "#ffbd74", "#83caff"
SCENERY = {  # 壁纸的天色、月亮和远山，跟着衣服走
    "claude": ("#9e5262", "#ffab72", "#5c3851"),
    "gpt": ("#296473", "#8ae2b3", "#1b3848"),
    "muse": ("#26559b", "#8ecbff", "#1a2f5c"),
    "gemini": ("#4d3f8c", "#c9b0ff", "#2b2358"),
}


def target(x, y):
    for who, (width, height) in art.DISPLAYS.items():
        if abs(x - art.LOOK[who]["desk"]) < width / 2 and 53-height <= y < 53:
            return who


def panel(who, kind, tick):
    """大图另画细节，所有坐标都按原始像素计算。"""
    p = art.Pixels(WIDTH, HEIGHT)
    r = p.rect
    color = art.BADGES[who][0]
    r(3, 4, 109, 64, "#130f20")
    r(0, 0, 110, 66, DARK)
    r(1, 1, 108, 64, color)
    r(2, 2, 106, 62, DARK)
    r(3, 3, 104, 6, "#33324c")
    for i, light in enumerate(("#fa8781", AMBER, MINT)):
        r(6+i*4, 5, 2, 2, light)
    r(20, 4, 23, 5, DARK)
    r(22, 6, 3, 1, color)
    r(27, 6, 11, 1, "#857e9a")
    r(97, 5, 7, 2, color)
    t = tick % 12
    if kind in ("run", "write"):
        editor(r, color, t, kind == "run")
    elif kind in ("read", "reply", "web"):
        page(r, color, t, kind)
    elif kind in ("off", "idle", "cat"):
        desktop(r, who, t, kind)
    elif kind == "help":
        for x, hue in ((19, AMBER), (78, MINT)):
            r(x-4, 23, 21, 26, "#2e324a")
            r(x, 26, 13, 11, hue)
            r(x+1, 29, 11, 8, art.SKIN)
            r(x+3, 32, 2, 2, DARK)
            r(x+8, 32, 2, 2, DARK)
            r(x, 38, 13, 8, hue)
        for x in range(38, 73, 4):
            r(x, 36, 2, 1, "#67778f")
        x = 37 + round(28 * (1 - math.cos(t*math.pi/6)) / 2)
        y = 32 - round(abs(math.sin(t*math.pi/6))*9)
        r(x, y, 9, 11, PAPER)
        for i in range(3):
            r(x+2, y+2+2*i, 5-i, 1, "#816f86")
    elif kind in ("wait", "done"):
        r(29, 18, 54, 37, "#080c19")
        r(27, 16, 54, 37, AMBER if kind == "wait" else MINT)
        r(28, 21, 52, 31, "#29293b")
        if kind == "wait":
            r(52, 25, 4, 10, AMBER)
            r(52, 37, 4, 3, AMBER)
            r(35, 44, 16, 5, "#666380")
            r(57, 44, 16, 5, PAPER if t < 6 else AMBER)
        else:
            for i in range(19):
                r(44+i, 40-abs(6-i), 3, 3, MINT)
            for i in range(5):
                r(33+i*9, 23+(3*i+t)%6, 1, 1, PAPER)
    elif kind == "think":
        for i in range(6):
            angle = i*math.pi/3
            dx, dy = math.cos(angle)*35, math.sin(angle)*22
            for j in range(1, 31):
                r(54+dx*j/31, 36+dy*j/31, 2, 1, color if i == t//2 else "#434562")
            r(round(51+dx), round(33+dy), 6, 6, color)
            r(round(51+dx)+1, round(33+dy)+1, 4, 4, PAPER if i == t//2 else DARK)
            r(53+dx*t/12, 35+dy*t/12, 2, 2, PAPER)
        r(50, 32, 8, 8, color)
        r(52, 34, 4, 4, PAPER)
    else:
        # 只能确认前台活动或工具运行时不猜测具体工作。
        for i in range(23):
            n = round(4+12*(1+math.sin((t+i)*math.pi/6))*(1-abs(i-11)/13))
            r(10+4*i, 37-n//2, 2, n, color if kind == "tool" else BLUE)
    return p


def editor(r, color, t, terminal):
    r(3, 10, 17, 53, "#22273c")
    for i in range(12):
        x = 5 + 2*(i%4 != 0)
        r(x, 13+i*4, 2, 2, (AMBER, BLUE, MINT, PURPLE)[i%4])
        r(x+4, 13+i*4, 6-i%3, 1, "#7d849c")
    split = 22 if terminal else 47
    for i, y in enumerate(range(12, split-1, 4)):
        r(23, y, 2, 1, "#66708b")
        x = 28+i%3*5
        current = not terminal and i == 8
        if current:
            r(26, y-1, 78, 4, "#24354a")
        for j in range(5):
            size = 4+(7*j+3*i)%10
            if current:
                size = min(size, max(0, 39+5*t-x))
            if size:
                r(x, y, size, 2, (PURPLE, BLUE, AMBER, color, "#c5d7e6")[(i+j)%5])
            x += size+2
        if current and t%4 < 3:
            r(40+5*t, y-1, 1, 4, PAPER)
    r(21, split, 86, 63-split, "#0a1420")
    for i, y in enumerate(range(split+2, 62, 4)):
        row = i+(t if terminal else 0)
        r(24, y, 2, 2, AMBER)
        r(29, y, 9+row*13%37, 1, MINT)
        if row%3 == 2:
            r(41+row*13%37, y, 7, 1, BLUE)
    for i in range(16):
        n = (i*5+t)%9
        r(85+i, 61-n, 1, n+1, "#509e90")


def page(r, color, t, kind):
    if kind == "web":
        r(4, 10, 102, 52, "#d1e0ea")
        r(4, 10, 102, 6, "#869ccc")
        r(14, 12, 69, 2, PAPER)
        r(7, 18, 18, 42, "#acc5d8")
        for i in range(6):
            r(10, 21+i*6, 9+i%3, 2, "#7083a4")
        for i in range(42):
            row = (i+t*2)%24
            if row < 20:
                r(28, 18+i, 20, 1, color if row < 15 else "#54738a")
                if row in (1, 2, 6, 10, 14, 18):
                    r(52, 18+i, 41-row%7, 1, "#58718b")
        x = 68+min(t,12-t)*3
        for j in range(6):
            r(x, 33+j, j+1, 1, DARK)
        r(x+3, 39, 2, 2, DARK)
        return
    r(16, 15, 47, 44, "#686582")
    r(18, 17, 42, 40, "#c6bbc5")
    x = 33 + (t//6)*4 if kind == "read" else 32
    r(x+2, 14, 56, 47, "#0a1221")
    r(x, 12, 56, 47, PAPER)
    r(x+5, 17, 27, 3, color)
    for i in range(8):
        n = 46-(i*7)%13
        y = 24+i*4
        if kind == "read" and i == t%8:
            r(x+4, y-1, n+2, 4, "#ffc86d")
        if kind == "reply":
            n = min(n, max(0, (t+1)*32-i*46))
            if 0 < n < 32:
                r(x+6+n, y-1, 1, 4, DARK)
        if n:
            r(x+5, y, n, 2, "#71627a")
    r(x+48, 12, 5, 8, "#d76761")
    r(x+48, 20, 2, 1, "#d76761")
    r(x+51, 20, 2, 1, "#d76761")

def desktop(r, who, t, kind):
    if kind == "off":
        # 熄屏时只留一弯月亮。
        for row in range(-9, 10):
            half = round(math.sqrt(85-row*row))
            r(54-half, 36+row, 2*half, 1, "#727699")
        for row in range(-8, 9):
            half = round(math.sqrt(68-row*row))
            r(58-half, 33+row, 2*half, 1, DARK)
        r(65, 33, 3, 1, "#8586a9")
        r(66, 32, 1, 3, "#8586a9")
        return
    sky, clouds, ridge = SCENERY[who]
    r(3, 10, 104, 31, sky)
    for i in range(13):
        r(6+7*i, 12+(i*11)%14, 1, 1, PAPER if i%3==t%3 else clouds)
    for i in range(-10, 11):
        half = round(math.sqrt(105-i*i))
        r(67-half, 30+i, 2*half, 1, PAPER if i < 4 else clouds)
    for x in range(4, 106):
        n = max(0, 21-abs(x-20)//2, 12-abs(x-45)//2, 18-abs(x-96)//2)
        r(x, 41-n, 1, n+1, ridge)
    for i in range(6):
        r(58+i+(i*3+t)%6, 43+i*3, 15-i*2, 1, clouds)
    r(3, 58, 104, 5, ridge)
    if kind == "cat":
        x = 5 + 8*t
        y = 53-t%2
        r(x, y, 10, 5, "#51374c")
        r(x+7, y-4, 6, 6, "#99644d")
        r(x+7, y-6, 1, 2, AMBER)
        r(x+12, y-6, 1, 2, AMBER)
        r(x+9, y-2, 1, 1, AMBER)
        r(x+12, y-2, 1, 1, AMBER)
        r(x-2, y-3, 2, 5, AMBER)
        r(x, y, 10, 1, AMBER)
        r(x+7, y-5, 6, 1, AMBER)
        for i in (0, 6):
            r(x+i+t%2, y+5, 2, 2, DARK)


def scaled(pic, step):
    """展开和收起的几帧按最近邻取样，只缩小原始像素图。"""
    if step == 6:
        return pic
    ratio = (25, 34, 49, 68, 86, 96)[step] / 100
    out = art.Pixels(round(WIDTH*ratio), round(HEIGHT*ratio))
    xs = [int(x*WIDTH/out.w) for x in range(out.w)]
    src = memoryview(pic.buf).cast("I")
    dst = memoryview(out.buf).cast("I")
    for y in range(out.h):
        start = int(y*HEIGHT/out.h)*WIDTH
        for x, offset in enumerate(xs):
            dst[y*out.w+x] = src[start+offset]
    return out


class Lens:
    """半秒停留后才显示。展开后由小屋原有的帧刷新，静止时没有后台计时器。"""

    def __init__(self, view):
        self.view, self.cv = view, view.cv
        self.timer = self.who = self.key = self.photo = self.item = None
        self.level = 0
        self.closing = False
        self.cv.bind("<Unmap>", self.reset, add="+")
        self.cv.bind("<Destroy>", self.reset, add="+")

    def reset(self, event=None):
        if self.timer is not None:
            self.cv.after_cancel(self.timer)
        if self.item is not None and self.cv.winfo_exists():
            self.cv.delete("lens")
        self.timer = self.who = self.key = self.photo = self.item = None
        self.level = 0
        self.closing = False

    def move(self, who):
        if who == self.who and not self.closing:
            return
        if who is None and self.item is not None and not self.quiet():
            if not self.closing:
                self.closing = True
                if self.timer is None:
                    self.animate()
            return
        self.reset()
        if who:
            self.who = who
            self.timer = self.cv.after(500, self.open)

    def quiet(self):
        return self.view.house.still or self.view.house.saving

    def open(self):
        self.timer = None
        if self.who is None or "screen-"+self.who not in self.view.items:
            self.reset()
            return
        z = self.view.zoom
        x = art.LOOK[self.who]["desk"]
        w, h = art.DISPLAYS[self.who]
        self.cv.create_rectangle((x-w//2-1)*z, (52-h)*z, (x+w//2)*z, 53*z,
                                 width=max(1, z//2), outline=art.BADGES[self.who][0], tags="lens")
        self.item = self.cv.create_image(0, 0, anchor="nw", tags="lens")
        self.animate()

    def animate(self):
        self.timer = None
        if self.quiet():
            self.level = 0 if self.closing else 6
        else:
            self.level += -1 if self.closing else 1
        if self.level <= 0:
            self.reset()
            return
        self.refresh()
        if self.level < 6:
            self.timer = self.cv.after(32, self.animate)

    def refresh(self):
        if self.item is None:
            return
        _, kind, frame, who = self.view.items["screen-"+self.who][1]
        key = ("lens", who, kind, frame, self.level)
        if self.key != key:
            z = self.view.zoom
            if self.level == 6:
                photo = self.view.image(key, lambda: panel(who, kind, frame))
            else:
                pic = scaled(panel(who, kind, frame), self.level)
                photo = tk.PhotoImage(master=self.cv, data=pic.png(), format="png")
                if z > 1:
                    photo = photo.zoom(z)
            self.key, self.photo = key, photo
            desk = art.LOOK[who]["desk"]
            side = art.DISPLAYS[who][0]//2 + 5
            x = (desk+side)*z if desk < art.W//2 else (desk-side)*z - photo.width()
            self.cv.coords(self.item, x, 43*z - photo.height()//2)
            self.cv.itemconfigure(self.item, image=photo)
        self.cv.tag_raise("lens")
