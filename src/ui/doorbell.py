"""有人在等主人：点他就把对应的程序叫到前面，任务栏图标上挂一个小角标。

只看进程名和窗口编号，不读窗口里的字，也不替主人点任何按钮。允许还是拒绝，都回原窗口决定。
"""
import ctypes
import os
import time
import uuid
from ctypes import wintypes

from src.art.art import Pixels
from src.residents.banter import NAMES
from src.usage.records import ProcessEntry

EXES = {"claude": ("claude.exe",), "gpt": ("chatgpt.exe", "codex.exe"), "muse": ("muse.root.exe",), "gemini": ("antigravity.exe", "antigravity ide.exe", "gemini.exe")}
# 窗口关了或程序没开时，照开始菜单里的图标打开它。
MENU = {"claude": "Claude_pzs8sxrjxfjjc!Claude", "gpt": "OpenAI.Codex_2p2nqsd0c76g0!App",
        "muse": "Facebook.Muse_8xx8rvfyw5nnt!App", "gemini": "com.google.antigravity"}
SPARE = {"gemini": "com.google.gemini.windows"}  # 没装反重力版就开桌面版
ORDER = ("muse", "gpt", "claude", "gemini")  # 几个人同时在等，和悬浮条、秘书栏用同一个先后
AGAIN = 30  # 角标挂着时隔这么多秒再挂一次，资源管理器重启后也能回来

user32, kernel32 = ctypes.WinDLL("user32"), ctypes.WinDLL("kernel32")
SEEN = ctypes.WINFUNCTYPE(wintypes.BOOL, ctypes.c_void_p, ctypes.c_void_p)
for _name, _back, _takes in (
        ("EnumWindows", wintypes.BOOL, (SEEN, ctypes.c_void_p)), ("GetForegroundWindow", ctypes.c_void_p, ()),
        ("IsWindowVisible", wintypes.BOOL, (ctypes.c_void_p,)), ("IsIconic", wintypes.BOOL, (ctypes.c_void_p,)),
        ("GetWindow", ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_uint)), ("GetWindowTextLengthW", ctypes.c_int, (ctypes.c_void_p,)),
        ("GetWindowLongPtrW", ctypes.c_ssize_t, (ctypes.c_void_p, ctypes.c_int)),
        ("GetWindowThreadProcessId", wintypes.DWORD, (ctypes.c_void_p, ctypes.c_void_p)),
        ("ShowWindowAsync", wintypes.BOOL, (ctypes.c_void_p, ctypes.c_int)), ("SetForegroundWindow", wintypes.BOOL, (ctypes.c_void_p,)),
        ("CreateIconFromResourceEx", ctypes.c_void_p, (ctypes.c_char_p, wintypes.DWORD, wintypes.BOOL, wintypes.DWORD,
                                                       ctypes.c_int, ctypes.c_int, wintypes.UINT))):
    # 各文件各拿一份 user32，在这里定类型不影响别处。
    getattr(user32, _name).restype, getattr(user32, _name).argtypes = _back, _takes
kernel32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
kernel32.Process32FirstW.argtypes = kernel32.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
kernel32.CloseHandle.argtypes = [ctypes.c_void_p]


# ---------- 找窗口 ----------

def processes():
    """进程编号 -> (上级编号, 程序名)。"""
    out, entry = {}, ProcessEntry()
    entry.dwSize = ctypes.sizeof(entry)
    snap = kernel32.CreateToolhelp32Snapshot(2, 0)
    if snap in (None, ctypes.c_void_p(-1).value):
        return out
    more = kernel32.Process32FirstW(snap, ctypes.byref(entry))
    while more:
        out[entry.pid] = entry.parent, entry.exe.lower()
        more = kernel32.Process32NextW(snap, ctypes.byref(entry))
    kernel32.CloseHandle(snap)
    return out


def windows():
    """任务栏里看得到的窗口，从前到后：[(窗口编号, 进程编号)]。别的虚拟桌面上的排在后面。"""
    near, far, pid, hidden = [], [], wintypes.DWORD(), ctypes.c_int()
    try:
        cloaked = ctypes.WinDLL("dwmapi").DwmGetWindowAttribute
    except OSError:
        cloaked = None

    def each(h, _):
        if user32.IsWindowVisible(h) and not user32.GetWindow(h, 4) and user32.GetWindowTextLengthW(h) \
                and not user32.GetWindowLongPtrW(h, -20) & 0x80:
            user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
            hidden.value = 0
            if cloaked:
                cloaked(ctypes.c_void_p(h), 14, ctypes.byref(hidden), 4)
            (far if hidden.value else near).append((h, pid.value))
        return True
    user32.EnumWindows(SEEN(each), None)
    return near + far


def pick(who, procs, wins, pid=0, handles=()):
    """选哪个窗口：先是已经认出的授权窗口，再从会话的进程一级级往上找，最后按程序名找。"""
    have = {h for h, _ in wins}
    for h in handles:
        if h in have:
            return h
    seen = set()
    while pid in procs and pid not in seen and procs[pid][1] != "explorer.exe":
        for h, owner in wins:
            if owner == pid:
                return h
        seen.add(pid)
        pid = procs[pid][0]
    return next((h for h, owner in wins if procs.get(owner, (0, ""))[1] in EXES[who]), None)


def in_front():
    """最前面的是不是小屋自己。正在切换、没有最前面的窗口时返回 None。"""
    h, pid = user32.GetForegroundWindow(), wintypes.DWORD()
    if not h:
        return None
    user32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    return pid.value == os.getpid()


def front(hwnd):
    if user32.IsIconic(hwnd):
        user32.ShowWindowAsync(hwnd, 9)
    return bool(user32.SetForegroundWindow(hwnd))


def launch(who):
    try:
        os.startfile("shell:AppsFolder\\" + MENU[who])
    except OSError:
        if who not in SPARE:
            raise
        os.startfile("shell:AppsFolder\\" + SPARE[who])


# ---------- 任务栏角标 ----------

DIGITS = {1: ("010", "110", "010", "010", "111"), 2: ("110", "001", "010", "100", "111"), 3: ("110", "001", "010", "001", "110"),
          4: ("101", "101", "111", "001", "001")}
RIM, FILL, INK = "#40202a", "#ffa08c", "#33141c"


def badge(n, size=16):
    """等你的人数：深边橙底的圆点，和小屋里等你的颜色一样。"""
    p, r = Pixels(size, size), size / 2
    for y in range(size):
        for x in range(size):
            d = ((x + .5 - r) ** 2 + (y + .5 - r) ** 2) ** .5
            if d <= r:
                p.rect(x, y, 1, 1, RIM if d > r - max(1, size / 14) else FILL)
    z = max(1, round(size * .55 / 5))
    left, top = (size - 3 * z) // 2, (size - 5 * z) // 2
    for y, row in enumerate(DIGITS[min(4, n)]):
        for x, on in enumerate(row):
            if on == "1":
                p.rect(left + x * z, top + y * z, z, z, INK)
    return p


icons = {}


def icon(n):
    size = max(16, user32.GetSystemMetrics(49))
    if (n, size) not in icons:
        raw = badge(n, size).png()
        icons[n, size] = user32.CreateIconFromResourceEx(raw, len(raw), True, 0x30000, size, size, 0)
    return icons[n, size]


def guid(text):
    return (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID(text).bytes_le)


def overlay(hwnd, n, text=""):
    """在任务栏图标上挂数字，n 是 0 就摘掉。每次现取现还，不占着接口。"""
    ole, face = ctypes.WinDLL("ole32"), ctypes.c_void_p()
    initialised = ole.CoInitializeEx(None, 2) in (0, 1)
    try:
        return _overlay(ole, face, hwnd, n, text)
    finally:
        if initialised:
            ole.CoUninitialize()


def _overlay(ole, face, hwnd, n, text):
    if ole.CoCreateInstance(guid("56FDF344-FD6D-11d0-958A-006097C9A090"), None, 1,
                            guid("ea1afb91-9e28-4b86-90e9-9e9f8a5eefaf"), ctypes.byref(face)) or not face:
        return False
    table = ctypes.cast(ctypes.cast(face, ctypes.POINTER(ctypes.c_void_p))[0], ctypes.POINTER(ctypes.c_void_p))
    call = lambda i, *types: ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *types)(table[i])
    try:
        return call(3)(face) == 0 and call(18, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p)(
            face, hwnd, icon(n) if n else None, text or None) == 0
    finally:
        call(2)(face)


# ---------- 小屋这边 ----------

class Doorbell:
    badged, badge_due = (None, ()), 0

    def callers(self):
        """真的在等主人的人。动作预览不算。"""
        return tuple(k for k in ORDER if self.data and self.data[k]["state"] == "waiting")

    def calling(self):
        """要标出来的人：真的在等的，加上引导演习时假装在等的。"""
        return self.callers() or (("gpt",) if self.tour and self.tour.acting else ())

    def mark_taskbar(self, now=None):
        """有人等就挂角标，处理完自己摘掉。没有变化就不去动它。"""
        now, who = now or time.time(), self.calling()
        state = int(self.root.wm_frame(), 16), who
        if state == self.badged and not (who and now >= self.badge_due) or not who and not self.badged[1]:
            return
        # 图标刚换过时任务栏可能还没准备好，两秒后补挂一次。
        self.badged, self.badge_due = state, now + (AGAIN if state == self.badged and self.badge_due else 2)
        try:
            overlay(state[0], len(who), "、".join(NAMES[k] for k in who) + " 在等你" if who else "")
        except (OSError, ValueError):
            pass  # 任务栏不配合时，标题、卡片和闪烁提醒都还在

    def visit(self, who):
        """去找 who：窗口开着就叫到前面，没开就照开始菜单的图标打开。"""
        name, pid, handles, desktop = NAMES[who], 0, (), True
        if self.data and who in self.callers():
            s = next((s for s in self.data[who].get("sessions", ()) if s["state"] == "waiting"), {})
            pid, desktop = s.get("pid", 0), s.get("desktop", True)
            handles = tuple(self.approvals.windows) if who == "gpt" else ()
        try:
            wins = windows()
            if not desktop:  # 命令行里的会话，只认它自己的终端，不拿桌面程序充数
                hwnd = pick(who, {k: v for k, v in processes().items() if v[1] not in EXES[who] or k == pid}, wins, pid)
                if not hwnd:
                    return self.tell(f"{name} 在终端窗口里等你，请切过去处理")
            else:
                hwnd = pick(who, processes(), wins, pid, handles)
            if hwnd:
                if not front(hwnd):
                    self.tell(f"{name} 的窗口没能叫到前面，请从任务栏点它")
                return
            launch(who)
            self.tell(f"正在打开 {name}")
        except OSError:
            self.tell(f"没能打开 {name}，请从开始菜单打开")
