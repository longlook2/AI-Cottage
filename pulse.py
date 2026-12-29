"""界面卡住过就在 error.log 留一行，以后有据可查。平时只记一个数，不开线程，也不自己排队。"""
import ctypes
import time
import tkinter as tk

LONG, EVERY = 5, 3600  # 两次心跳隔这么多秒算卡住；一小时最多写一行
kernel32 = ctypes.WinDLL("kernel32")
slowest = ["", 0.0]  # 这次心跳以来跑得最久的一步


def awake():
    """电脑醒着的秒数。time.monotonic 在 Windows 上把睡眠也算进去，分不出是卡住还是合上了盖子。"""
    n = ctypes.c_ulonglong()
    kernel32.QueryUnbiasedInterruptTime(ctypes.byref(n))
    return n.value / 1e7


def name(fn):
    """after 会把函数包一层，拆开才看得到是谁。"""
    code = getattr(fn, "__code__", None)
    if code and code.co_name == "callit" and "func" in code.co_freevars:
        fn = fn.__closure__[code.co_freevars.index("func")].cell_contents
    return getattr(fn, "__qualname__", type(fn).__name__)


class Timed(tk.CallWrapper):
    """界面里每个回调都经过这里，顺手记下哪一步最久。"""

    def __call__(self, *args):
        t = time.perf_counter()
        try:
            return super().__call__(*args)
        finally:
            spent = time.perf_counter() - t
            if spent > slowest[1]:
                slowest[:] = name(self.func), spent


class Pulse:
    def __init__(self):
        self.last, self.wrote = None, -EVERY
        tk.CallWrapper = Timed

    def rest(self):
        """右键菜单开着时界面本来就停着，不算。"""
        self.last = None

    def beat(self, parked, about):
        """每次心跳调用一次。parked 是最小化，那时心跳本来就慢。卡过就返回要写的那行字。"""
        now, cpu, text = awake(), time.process_time(), ""
        if self.last and not parked and not self.last[2]:
            gap = now - self.last[0]
            if gap > LONG and now - self.wrote >= EVERY:
                self.wrote = now
                step = f"最久的一步是 {slowest[0]}，{slowest[1]:.1f} 秒" if slowest[1] >= .5 else "小屋自己没有哪一步超过半秒"
                text = f"界面停了 {gap:.1f} 秒，其间处理器用了 {cpu - self.last[1]:.1f} 秒。{step}。{about()}"
        self.last = now, cpu, parked
        slowest[:] = "", 0.0
        return text
