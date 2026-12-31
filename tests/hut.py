"""测试用的小屋：在临时文件夹里开窗口但不显示，不读真实记录，不启动模型。"""
import json
import os
import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from src.core import app
from src.ui import doorbell
from src.usage import gemini_act
from src.usage import gemini_quota
from src.team import muse

IDLE = lambda self, once=False: None


def chinese(text):
    """日文里混进来的简体字。日文编码装不下的汉字，加上日文不用的「没」。"""
    return [c for c in text if "\u4e00" <= c <= "\u9fff" and (c == "没" or not c.encode("cp932", "ignore"))]


def words(widget):
    """窗口里所有画布和按钮上的字。"""
    if isinstance(widget, tk.Canvas):
        yield from (widget.itemcget(i, "text") for i in widget.find_all() if widget.type(i) == "text")
    elif isinstance(widget, (tk.Button, tk.Label)):
        yield widget.cget("text")
    for w in widget.winfo_children():
        yield from words(w)


class Room(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="hut-test-")
        self.addCleanup(folder.cleanup)
        self.home = folder.name
        watch = SimpleNamespace(sample=lambda: (), close=lambda: None)
        away = {"CLAUDE_CONFIG_DIR": os.path.join(self.home, "no-claude"), "CODEX_HOME": os.path.join(self.home, "no-codex")}
        for p in (mock.patch.dict(os.environ, away), mock.patch.object(doorbell, "overlay"), mock.patch.object(doorbell, "launch"), mock.patch.object(doorbell, "front"),
                  mock.patch.object(doorbell, "windows", lambda: []), mock.patch.object(app, "Watch", lambda: watch),
                  mock.patch.object(app, "Muse", lambda: muse.Muse(os.path.join(self.home, "no-muse"))), mock.patch.object(tk.Tk, "deiconify", lambda s: None),
                  mock.patch.object(gemini_act, "FOLDER", os.path.join(self.home, "gemini")), mock.patch.object(gemini_act, "CONFIG", os.path.join(self.home, "gemini-hooks.json")),
                  mock.patch.object(gemini_quota, "EXE", os.path.join(self.home, "no-agy.exe")),
                  *(mock.patch.object(app.App, n, IDLE) for n in ("poll", "poll_muse", "beat", "wharf_poll", "notify"))):
            p.start()
            self.addCleanup(p.stop)

    def open(self, **settings):
        Path(self.home, "settings.json").write_text(json.dumps({"monitor": True, "sound": False, "weather": False, "pin": True, **settings}), encoding="utf-8")
        hut = app.App(self.home)
        self.addCleanup(lambda: hut.root.destroy())
        hut.root.withdraw()
        hut.social.delay = max(hut.social.delay, 18)  # 新存档几秒就有人聚会，测试里不要抢着来
        for p in hut.house.people.values():
            p.state = "idle"
        return hut

    def check_layout(self, hut, name, cv=None):
        """按钮不出界、不互相压住，也不压住文字。"""
        cv = cv or hut.chat_win.winfo_children()[0]
        width, height = int(cv["width"]), int(cv["height"])
        boxes = []
        for b in cv.winfo_children():
            at = b.place_info()
            if not at:  # 这一页用不到的按钮，收在旁边等着
                continue
            w, h = (int(at[k] or b[k]) for k in ("width", "height"))
            x = int(at["x"]) - (0 if at["anchor"] == "nw" else w // 2)
            y = int(at["y"]) - (h // 2 if at["anchor"] == "center" else 0)
            boxes.append((b["text"] if isinstance(b, tk.Button) else str(b), x, y, x + w, y + h))
        for i in cv.find_all():
            if cv.type(i) == "text" and cv.itemcget(i, "text"):
                boxes.append((cv.itemcget(i, "text"), *cv.bbox(i)))
        for n, (a, x0, y0, x1, y1) in enumerate(boxes):
            self.assertTrue(x0 >= 0 and y0 >= 0 and x1 <= width and y1 <= height, f"{name}：「{a}」出界")
            for b, u0, v0, u1, v1 in boxes[n + 1:]:
                over = min(x1, u1) - max(x0, u0) > 1 and min(y1, v1) - max(y0, v0) > 3
                self.assertFalse(over, f"{name}：「{a}」和「{b}」叠在一起")

    def check_fit(self, root, name):
        """定了宽度的按钮和标签，字要放得下。"""
        for w in root.winfo_children():
            at = w.place_info()
            if at and isinstance(w, (tk.Button, tk.Label)) and w["text"] and at["width"]:
                if int(str(w["wraplength"])):
                    self.assertLessEqual(w.winfo_reqheight(), int(at["height"]), f"{name}：「{w['text']}」太高")
                else:
                    self.assertLessEqual(w.tk.call("font", "measure", w["font"], w["text"]), int(at["width"]), f"{name}：「{w['text']}」放不下")
            self.check_fit(w, name)
