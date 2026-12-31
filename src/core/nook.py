"""小屋里的东西：便条板、书架、扶手椅、拼图……每样是一个部件，在这里统一登记、计时和点击。"""
import importlib
import time
import tkinter as tk
from src.i18n.translations import tr, Menu

from src.core import hearth
from src.usage.records import log

# Keep stable activity keys separate from import paths. Order determines menu and message priority.
PARTS = (
    ("guide", "src.ui.guide.Guide"),
    ("notes", "src.activities.notes.Notes"),
    ("seat", "src.activities.seat.Seat"),
    ("resident", "src.residents.resident.Resident"),
    ("focus", "src.activities.focus.Focus"),
    ("shelf", "src.activities.shelf.Shelf"),
    ("quiz", "src.activities.quiz.Quiz"),
    ("theatre", "src.activities.theatre.Theatre"),
    ("crafts", "src.activities.crafts.Crafts"),
    ("weekly", "src.activities.weekly.Weekly"),
    ("keep", "src.core.keep.Keeper"),
)
LATE = 90  # 排队超过这么多秒，问的那边早不等了，不再启动模型


class Part:
    """一样东西。子类只写自己用得到的几个方法，出错只影响自己。"""
    key = ""     # app.nook 里的名字
    label = ""   # 菜单里的名字
    spots = ()   # 房间里能点的地方：(名, x, y, 宽, 高, 鼠标停上去的字)，房间坐标
    late = False  # 横幅里最后才轮到它说

    def __init__(self, app):
        self.a, self.win = app, None

    def tick(self, now):
        """每秒一次，最小化时四秒一次。计时一律存绝对时间。"""

    def done(self, entry, cut):
        """一场活动结束。entry 就是写进 social.json 的那条，cut 表示中途停了。"""

    def items(self, now):
        """房间里的小物件：(名, 键, 画法, x, y, 房间)。样子变了，键一定要变。"""
        return ()

    def news(self, now):
        """要在小窗那行字和大窗横幅里说的话：(短名, 颜色, 点了做什么, 一句话, 悬浮条要不要亮)，没有就 None。"""

    def open(self, spot=""):
        """点了房间里的东西或菜单。spot 是点到的那处，从菜单来就是空的。"""

    def close(self):
        """小屋关闭前。"""

    def show(self, make):
        """同一样东西只开一个窗口。make() 返回 nook_ui.Sheet。"""
        if self.win and self.win.alive():
            self.win.lift()
        else:
            self.win = make()
        return self.win

    def redraw(self):
        if self.win and self.win.alive():
            self.win.draw()


class Ask:
    """请本地模型写一两句。排队用，一次只跑一个进程。"""

    def __init__(self, cast, script, reader, limit, then):
        self.cast, self.script, self.reader, self.limit, self.then, self.job = cast, script, reader, limit, then, None
        self.at, self.checked = time.time(), 0


class Nook:
    """App 的一部分。部件出错记一次日志就跳过，小屋照常。"""

    def setup_nook(self):
        self.nook, self.nook_bad, self.nook_seen, self.asks = {}, set(), None, []
        for key, target in PARTS:
            module, _, name = target.rpartition(".")
            part = self.nook_try(key, lambda: getattr(importlib.import_module(module), name)(self))
            if part:
                self.nook[part.key] = part
        self.house.spots = tuple(s for p in self.nook.values() for s in p.spots)
        self.social.listeners.append(lambda entry, cut: self.nook_each(lambda p: p.done(entry, cut), "done"))

    def nook_try(self, name, fn):
        try:
            return fn()
        except Exception as e:  # 哪一样坏了都不能连累整间小屋
            mark = name, repr(e)
            if mark not in self.nook_bad:
                self.nook_bad.add(mark)
                import traceback
                log(self.home, f"小屋里的「{name}」出错：\n{traceback.format_exc()}")

    def nook_each(self, fn, what=""):
        return [r for p in self.nook.values() if (r := self.nook_try(p.key + " " + what, lambda: fn(p)))]

    # ----- 计时 -----

    def nook_tick(self, now):
        self.nook_each(lambda p: p.tick(now), "tick")
        self.house.extras = tuple(item for group in self.nook_each(lambda p: tuple(p.items(now)), "items") for item in group)
        seen = self.nook_each(lambda p: None if p.late else p.news(now), "news")
        self.nook_seen = next(iter(seen or self.nook_each(lambda p: p.news(now) if p.late else None, "news")), None)

    # ----- 点击 -----

    def nook_spot(self, name):
        return next((p for p in self.nook.values() if any(s[0] == name for s in p.spots)), None)

    def nook_open(self, part, spot=""):
        def go():
            part.open(spot)
            if guide := self.nook.get("guide"):
                guide.mark(part, spot)
            if self.tour:
                self.tour.did(part.key)
        self.nook_try(part.key + " open", go)

    def nook_menu(self, menu, look):
        """收成一个子菜单，免得「更多」越来越长。导览放在外面，一眼能看到。"""
        sub = Menu(self, menu, **look)
        for p in self.nook.values():
            (menu if p.key == "guide" else sub).add_command(label=p.label, command=lambda p=p: self.nook_open(p))
        menu.add_cascade(label="小屋里的东西", menu=sub)

    # ----- 本地模型 -----

    def ask(self, cast, script, reader, limit, then):
        """then(结果, 原因)：成功时原因为空，失败时结果是 None。总在界面线程里调用。"""
        self.asks.append(Ask(cast, script, reader, limit, then))
        self.nook_model(time.time())

    @property
    def asking(self):
        return bool(self.asks)

    def nook_model(self, now):
        """每帧看一眼。聚会正在生成时先等它写完，一次只跑一个模型进程。最小化后照主人选的后台方式来。"""
        if not self.asks:
            return
        one, scene, away = self.asks[0], self.house.scene, self.root.state() == "iconic"
        hold = {"暂停": "后台已暂停", "轻量": "后台轻量"}.get(self.social.background, "") if away else ""
        if one.job is None:
            if scene and scene.job and not scene.job.done:
                return
            why = "生成超时" if now - one.at > LATE else "本地聊天已关闭" if self.social.mode == "关闭" else hold if hold else (
                "后台节能间隔" if away and now < self.social.next_inference else "" if hearth.available(self.social.engine) else "未找到模型")
            if not why:
                try:
                    one.job = hearth.Job(self.social.engine, one.cast, one.script, self.social.mode, background=away, reader=one.reader, limit=one.limit)
                    if away:  # 和聚会共用十分钟一次的间隔
                        self.social.next_inference = now + 600
                    return
                except (OSError, RuntimeError) as e:
                    why = f"模型不可用：{e}"
            self.asks.pop(0)
            self.nook_try("回话", lambda: one.then(None, why))
        elif one.job.done:
            self.asks.pop(0)
            lines = getattr(one.job, "lines", None)
            self.nook_try("回话", lambda: one.then(lines, "" if lines else one.job.note))
        elif hold or now >= one.checked:  # 写到一半拔了电源、开了全屏，也马上让路
            one.checked = now + 1
            if why := hold or hearth.power_guard(True):
                one.job.cancel()
                self.asks.pop(0)
                self.nook_try("回话", lambda: one.then(None, why))

    def close_nook(self):
        for one in self.asks:
            if one.job:
                one.job.cancel()
        self.asks = []
        self.nook_each(lambda p: p.close(), "close")
