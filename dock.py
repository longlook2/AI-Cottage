"""悬浮条：小窗平时缩成一条，点一下展开，鼠标离开后收回。

无边框，可以拖动、贴边和半透明。展开后的内容在 pocket.py。
"""
import ctypes
import time
import tkinter as tk
from translations import tr, Menu
from ctypes import wintypes

import pocket
from house import View
from pocket import ACCENT, DIM, EDGE, GOLD, MINT, NIGHT, TEXT
from wharf import london

WIDTH, BAR, STRIP, HEAD = 320, 44, 26, 24
CAMERAS = {'claude': (7, 5, 34, 34), 'gpt': (121, 5, 34, 34), 'muse': (235, 9, 28, 30), 'gemini': (269, 17, 22, 22)}
SIDE = 298  # 右边两个小按钮从这里开始
FADES = (100, 85, 70, 55)
AWAY = 1200  # 鼠标离开这么多毫秒后收回

HEADS = [  # 展开后顶上的按钮，从右往左
    ('close', '关闭小屋', ("11000011", "11100111", "01111110", "00111100", "00111100", "01111110", "11100111", "11000011")),
    ('shrink', '最小化', ("00000000", "00000000", "00000000", "11111111", "11111111", "00000000", "00000000", "00000000")),
    ('fold', '收成悬浮条', ("00011000", "00111100", "01100110", "11000011", "00011000", "00111100", "01100110", "11000011")),
    ('toggle_pin', '固定展开', ("00111100", "00111100", "00111100", "01111110", "11111111", "00011000", "00011000", "00011000"))]
DOWN = ("00000000", "11000011", "11100111", "01111110", "00111100", "00011000", "00000000", "00000000")

user32 = ctypes.WinDLL('user32')
user32.GetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int]
user32.GetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ssize_t]
user32.SetWindowLongPtrW.restype = ctypes.c_ssize_t
user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
user32.MonitorFromPoint.argtypes = [wintypes.POINT, ctypes.c_ulong]
user32.GetForegroundWindow.restype = user32.FindWindowW.restype = user32.MonitorFromPoint.restype = ctypes.c_void_p
user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
user32.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
user32.IsWindowVisible.argtypes = [ctypes.c_void_p]
user32.GetClassNameW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]


class Monitor(ctypes.Structure):
    _fields_ = [('size', wintypes.DWORD), ('full', wintypes.RECT), ('work', wintypes.RECT), ('flags', wintypes.DWORD)]


def screen(x, y):
    """这一点所在的显示器：整块屏幕，和去掉任务栏的部分。"""
    m = Monitor(ctypes.sizeof(Monitor))
    user32.GetMonitorInfoW(user32.MonitorFromPoint(wintypes.POINT(int(x), int(y)), 2), ctypes.byref(m))
    return tuple((r.left, r.top, r.right, r.bottom) for r in (m.full, m.work))


def clamp(x, y, w, h, area):
    return [max(area[0], min(x, area[2] - w)), max(area[1], min(y, area[3] - h))]


def corner(x, y, w, h, area):
    """靠哪边就从哪边展开：(靠右, 靠下)。"""
    return x + w / 2 > (area[0] + area[2]) / 2, y + h / 2 > (area[1] + area[3]) / 2


def align(x, y, old, new, side):
    """大小变了，让靠边的那个角留在原处。"""
    return [x + (old[0] - new[0]) * side[0], y + (old[1] - new[1]) * side[1]]


def fullscreen(full):
    """最前面的程序是不是铺满了这块屏幕。普通的最大化窗口有标题栏，不算。"""
    h, r, name = user32.GetForegroundWindow(), wintypes.RECT(), ctypes.create_unicode_buffer(64)
    if not h or not user32.GetWindowRect(h, ctypes.byref(r)):
        return False
    user32.GetClassNameW(h, name, 64)
    return (name.value not in ('Progman', 'WorkerW', 'TkTopLevel') and user32.GetWindowLongPtrW(h, -16) & 0xC00000 != 0xC00000
            and r.left <= full[0] and r.top <= full[1] and r.right >= full[2] and r.bottom >= full[3])


def titlebar(window):
    """标题栏也用深色。"""
    try:
        hwnd, dwm = int(window.wm_frame(), 16), ctypes.WinDLL('dwmapi')
        for what, value in ((20, 1), (35, 0x1C171D), (36, 0xE4E9F3)):
            dwm.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), what, ctypes.byref(ctypes.c_int(value)), 4)
    except (OSError, ValueError):
        pass


def combos(window, px):
    """系统自带的滚动条和下拉框是亮白的，还不能改颜色，得换一套主题。换一次就行。"""
    from tkinter import ttk
    style, back, ink, soft, hot = ttk.Style(window), '#333650', '#fff1da', '#c0bfd6', '#51516f'
    if style.theme_use() == 'clam':
        return style
    style.theme_use('clam')
    style.configure('Vertical.TScrollbar', background=hot, lightcolor=hot, darkcolor=hot, arrowcolor=soft, relief='flat', arrowsize=px(13))
    style.map('Vertical.TScrollbar', background=[('active', '#6c6b8f')])
    style.configure('TCombobox', fieldbackground=back, background=back, foreground=ink, arrowcolor=soft, bordercolor=back,
                    lightcolor=back, darkcolor=back, arrowsize=px(13), padding=(px(6), px(2)))
    style.map('TCombobox', fieldbackground=[('disabled', '#161624'), ('readonly', back)], foreground=[('disabled', soft)],
              background=[('active', hot)], selectbackground=[('readonly', back)], selectforeground=[('readonly', ink)], bordercolor=[('focus', soft)])
    for what, color in (('background', back), ('foreground', ink), ('selectBackground', hot), ('selectForeground', ink)):
        window.option_add('*TCombobox*Listbox.' + what, color)
    return style


def bits(cv, x, y, rows, color, px, tag):
    for j, row in enumerate(rows):
        for i, v in enumerate(row):
            if v == '1':
                cv.create_rectangle(px(x + i), px(y + j), px(x + i + 1), px(y + j + 1), fill=color, width=0, tags=tag)


def waiting(a):
    who = [k for k in ('muse', 'gpt', 'claude') if a.data and a.data[k]['state'] == 'waiting']
    return '、'.join(pocket.NAMES[k] for k in who) + ' 在等你' if who else ''


class Dock:
    folded = covered = hovered = loud = building = False
    topbar = drag = fold_timer = bar_at = at = None
    looked = 0

    # ----- 大小和位置 -----

    def shape(self):
        px = self.px
        if self.folded:
            return px(WIDTH), px(BAR) + (self.band if self.loud else 0)
        return int(self.ui['width']), int(self.ui['height']) + px(HEAD)

    def locate(self):
        """悬浮条记住自己的位置，展开的小窗从它那一角长出来。"""
        px, (w, h) = self.px, self.shape()
        bar = px(WIDTH), px(BAR)
        if self.bar_at is None:
            main = screen(0, 0)[1]
            self.bar_at = [main[2] - bar[0] - px(24), main[3] - bar[1] - px(24)]
            for key, size in (('at_mini', (px(pocket.WIDTH), px(pocket.HEIGHT + 30))), ('at_bar', bar)):  # 旧版只记了小窗的位置
                old = self.settings.get(key)
                if isinstance(old, list) and len(old) == 2 and all(isinstance(n, int) for n in old):
                    side = corner(*old, *size, screen(old[0] + 60, old[1] + 15)[1])
                    self.bar_at = align(*old, size, bar, side)
        x, y = self.bar_at
        area = screen(x + bar[0] // 2, y + bar[1] // 2)[1]
        self.bar_at = clamp(x, y, *bar, area)
        self.at = clamp(*(self.bar_at if self.folded else align(*self.bar_at, bar, (w, h), corner(*self.bar_at, *bar, area))), w, h, area)
        return w, h, *self.at

    def fit_window(self):
        w, h, x, y = self.locate()
        self.root.geometry(f'{w}x{h}+{x}+{y}')

    def taskbar(self):
        """无边框窗口默认不在任务栏里，补上图标和最小化。"""
        hwnd = int(self.root.wm_frame(), 16)
        for index, drop, add in ((-20, 0x80, 0x40000), (-16, 0, 0xA0000)):
            now = user32.GetWindowLongPtrW(hwnd, index)
            if now & ~drop | add != now:
                user32.SetWindowLongPtrW(hwnd, index, now & ~drop | add)
        try:
            dwm = ctypes.WinDLL('dwmapi')
            for what, value in ((33, 2), (34, 0x5A4144)):  # 圆角和细边
                dwm.DwmSetWindowAttribute(ctypes.c_void_p(hwnd), what, ctypes.byref(ctypes.c_int(value)), 4)
        except OSError:
            pass

    def shrink(self):
        if self.settings['mini']:
            user32.ShowWindow(int(self.root.wm_frame(), 16), 6)
        else:
            self.root.iconify()

    # ----- 展开和收回 -----

    def fold(self, event=None):
        self.turn(True)

    def unfold(self, event=None):
        self.turn(False)

    def turn(self, folded):
        if self.fold_timer:
            self.root.after_cancel(self.fold_timer)
            self.fold_timer = None
        if self.settings['mini'] and self.folded != folded:
            self.folded = folded
            self.build()

    def toggle_pin(self):
        self.settings['pin'] = not self.settings['pin']
        self.save_settings()
        if self.settings['mini']:
            self.unfold() if self.settings['pin'] else self.draw_head()

    def fade(self):
        """平时半透明，鼠标移上来、有事提醒或展开时完全显示。"""
        see = self.settings['mini'] and self.folded and not self.hovered and not self.loud
        self.root.attributes('-alpha', self.settings['fade'] / 100 if see else 1)

    def inside(self):
        x, y = self.root.winfo_pointerxy()
        left, top = self.root.winfo_rootx(), self.root.winfo_rooty()
        return left <= x < left + self.root.winfo_width() and top <= y < top + self.root.winfo_height()

    def near(self, event=None):
        if self.settings['mini']:
            if not self.hovered:
                self.hovered = True
                self.fade()
            if self.fold_timer:
                self.root.after_cancel(self.fold_timer)
            self.fold_timer = self.root.after(AWAY if not self.folded else 200, self.look_away)

    def look_away(self):
        """在窗口里的小控件之间移动也会触发离开，所以过一会儿再看鼠标到底在哪。"""
        self.fold_timer = None
        menu = user32.FindWindowW('#32768', None)
        if self.inside() or self.drag or self.person_card or self.quick or menu and user32.IsWindowVisible(menu):
            self.fold_timer = self.root.after(400, self.look_away)
            return
        self.hovered = False
        if self.folded or self.settings['pin']:
            self.fade()
        else:
            self.fold()

    def strip(self, loud):
        """有要紧的事，悬浮条下面才多出一行字。"""
        if self.folded and loud != self.loud:
            self.loud = loud
            if not self.building:
                self.fit_window()
                self.fade()

    def give_way(self, now):
        """别的程序全屏时，小窗让到后面，也不画动画。"""
        if not self.settings['mini']:
            self.covered = False
        elif self.at and now >= self.looked:
            self.looked = now + 2
            covered = fullscreen(screen(self.at[0] + 20, self.at[1] + 20)[0])
            if covered != self.covered:
                self.covered = covered
                self.root.attributes('-topmost', not covered)
                if covered:
                    self.root.lower()
        return self.covered

    # ----- 拖动 -----

    def grip(self, widget, click):
        """按住能拖走，没拖动就当作点击。"""
        def down(e):
            self.drag = [e.x_root, e.y_root, *self.at, False]

        def move(e):
            d = self.drag
            if d and (d[4] or max(abs(e.x_root - d[0]), abs(e.y_root - d[1])) > self.px(4)):
                d[4] = True
                self.at = [d[2] + e.x_root - d[0], d[3] + e.y_root - d[1]]
                self.root.geometry(f'+{self.at[0]}+{self.at[1]}')

        def up(e):
            d, self.drag = self.drag, None
            if d and d[4]:
                self.drop()
            elif d:
                click(e)
        for name, fn in (('<Button-1>', down), ('<B1-Motion>', move), ('<ButtonRelease-1>', up)):
            widget.bind(name, fn)

    def drop(self):
        """放手时靠近屏幕边就贴上去，并记住位置。"""
        (w, h), (x, y), near = self.shape(), self.at, self.px(14)
        area, bar = screen(x + w // 2, y + h // 2)[1], (self.px(WIDTH), self.px(BAR))
        x, y = clamp(x, y, w, h, area)
        x = area[0] if x - area[0] < near else area[2] - w if area[2] - w - x < near else x
        y = area[1] if y - area[1] < near else area[3] - h if area[3] - h - y < near else y
        self.bar_at = [x, y] if self.folded else align(x, y, (w, h), bar, corner(x, y, w, h, area))
        self.fit_window()
        self.keep_place()
        self.save_settings()

    # ----- 画出来 -----

    def build_bar(self):
        ui, px = self.ui, self.px
        ui.configure(cursor='hand2')
        self.grip(ui, lambda e: self.shrink() if e.x >= px(SIDE) and e.y >= px(BAR // 2) else self.unfold())
        ui.bind('<Button-3>', self.dock_menu)
        for who, (x, y, w, h) in CAMERAS.items():
            v = View(ui, self.house, self.zoom, self.sheet, self.font(12), follow=who, size=(px(w), px(h)))
            v.cv.place(x=px(x), y=px(y))
            v.cv.configure(cursor='hand2')
            self.grip(v.cv, lambda e, k=who: self.visit(k) if k in self.callers() else self.unfold())
            v.cv.bind('<Button-3>', self.dock_menu)
            self.views.append(v)
        self.grip(self.canvas, self.banner_click)
        self.canvas.bind('<Button-3>', self.dock_menu)

    def bar_cards(self, now):
        px, ui = self.px, self.ui
        scene = self.house.scene
        speaker = scene.speaking[0] if scene and scene.speaking else None

        def box(x, y, w, h, color):
            self.box(px(x), px(y), px(x + w) - px(x), px(y + h) - px(y), color)
        for k, (x, y, w, h) in CAMERAS.items():
            state = self.state(k)[0]
            box(x - 2, y - 2, w + 4, h + 4, '#ff9886' if state == 'waiting' else ACCENT[k] if speaker == k else MINT if state == 'busy' else EDGE[k])
        for k in ('claude', 'gpt'):
            x = CAMERAS[k][0] + 43
            limits = (self.data[k].get('limits') or {}).get('windows', [])[:2]
            if not limits:
                self.text(px(x), px(14), pocket.NAMES[k], 12, ACCENT[k], True, anchor='w')
                self.text(px(x), px(31), '暂无额度', 11, DIM, anchor='w', width=px(66))
            for one, y in zip(limits, (14, 31)):
                rem, at = pocket.remaining(one, now), one.get('reset')
                self.text(px(x), px(y), '周' if one['span'] > 86400 else f"{one['span'] // 3600}时", 11, DIM, anchor='w', width=px(24))
                if rem or not at:
                    self.text(px(x + 64), px(y), ('≈' if one.get('guess') else '') + f'{rem}%', 13, '#ff8597' if rem < 20 else ACCENT[k], True, True, 'e')
                else:  # 用完了，什么时候恢复更有用
                    t = london(at)
                    self.text(px(x + 64), px(y), t.strftime('%H:%M' if t.date() == london(now).date() else '%m/%d') + '起', 11, GOLD, True, anchor='e')
        for x in (115, 228, 295):
            box(x, 9, 1, 26, '#34324a')
        bits(ui, SIDE + 6, 8, DOWN, TEXT, px, 'live')
        box(SIDE + 6, 32, 8, 2, DIM)

    def build_head(self, w):
        self.topbar = cv = tk.Canvas(self.root, width=w, height=self.px(HEAD), bg=NIGHT, bd=0, highlightthickness=0)
        cv.pack(side='top')
        self.over = None

        def which(e):
            i = int((w - e.x) // self.px(28))
            return i if 0 <= i < len(HEADS) else None

        def hover(e):
            i = which(e) if e else None
            if i != self.over:
                self.over = i
                self.draw_head()
        self.grip(cv, lambda e: which(e) is not None and getattr(self, HEADS[which(e)][0])())
        cv.bind('<Motion>', hover)
        cv.bind('<Leave>', lambda e: hover(None))
        cv.bind('<Button-3>', self.dock_menu)
        self.draw_head()

    def draw_head(self):
        cv, px = self.topbar, self.px
        if not cv:
            return
        cv.delete('all')
        pinned, w = self.settings['pin'], int(cv['width']) / self.scale
        hint = 'AI 小屋' if self.over is None else '已固定，点一下恢复自动收回' if self.over == 3 and pinned else HEADS[self.over][1]
        cv.create_text(px(10), px(HEAD / 2), text=tr(self, hint), font=self.font(12, self.over is None), fill=GOLD if self.over is None else TEXT, anchor='w')
        for i, (_, _, rows) in enumerate(HEADS):
            x = w - 28 * (i + 1)
            if i == self.over:
                cv.create_rectangle(px(x), 0, px(x + 28), px(HEAD), fill='#7a3342' if not i else '#3a3850', width=0)
            bits(cv, x + 10, 8, rows, MINT if i == 3 and pinned else TEXT if i == self.over else DIM, px, 'icon')

    def dock_menu(self, event):
        menu = Menu(self, self.root, tearoff=0, font=self.font(13), bg='#29283d', fg=TEXT, activebackground='#524069', activeforeground=TEXT,
                       selectcolor=MINT)
        s = self.settings

        def put(key, value):
            s[key] = value
            self.save_settings()
            self.wharf_key = None
            self.draw_banner(time.time())
            self.fade()
        menu.add_command(label="语言 / Language · Setup", command=self.open_setup)
        self.menu_state = pin, talk, level = tk.BooleanVar(value=s['pin']), tk.BooleanVar(value=s['captions']), tk.IntVar(value=s['fade'])
        menu.add_command(label='展开小窗' if self.folded else '收成悬浮条', command=self.unfold if self.folded else self.fold)
        menu.add_command(label='打开大窗', command=self.toggle_mini)
        menu.add_separator()
        for label, fn in (('聊天', self.open_chat), ('手账', self.open_journal), ('团队', self.open_team)):
            menu.add_command(label=label, command=fn)
        self.nook_menu(menu, dict(tearoff=0, font=self.font(13), bg='#29283d', fg=TEXT, activebackground='#524069', activeforeground=TEXT))
        menu.add_separator()
        menu.add_checkbutton(label='固定展开，不自动收回', variable=pin, command=self.toggle_pin)
        menu.add_checkbutton(label='悬浮条也显示聚会台词', variable=talk, command=lambda: put('captions', talk.get()))
        sub = Menu(self, menu, tearoff=0, font=self.font(13), bg='#29283d', fg=TEXT, activebackground='#524069', activeforeground=TEXT, selectcolor=MINT)
        for n in FADES:
            sub.add_radiobutton(label='不透明' if n == 100 else f'{n}%', variable=level, value=n, command=lambda: put('fade', level.get()))
        menu.add_cascade(label='悬浮条透明度', menu=sub)
        menu.add_separator()
        menu.add_command(label='最小化', command=self.shrink)
        menu.add_command(label='关闭小屋', command=self.close)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
            menu.destroy()
            self.pulse.rest()
