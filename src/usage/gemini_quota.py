"""反重力版的剩余额度。只问官方命令行工具 agy，不碰登录凭据，不发提示词。

默认不查，在「更多 → Gemini 状态与额度」里打开。官方写明 `agy usage` 查的是额度，不开对话。
没装或没登录就不问，也不会替主人弹出登录页。
看不懂回答时宁可不显示，不猜数字。
"""
import json
import os
import re
import threading
import time
from datetime import datetime

from src.core.child_env import child_environment
from src.core.cottage import Later

subprocess, tempfile = Later("subprocess"), Later("tempfile")  # 没打开额度时用不到

EXE = os.path.join(os.environ.get("LOCALAPPDATA") or "", "agy", "bin", "agy.exe")
OPEN, SHUT = 15 * 60, 3600  # 反重力版开着时多久问一次，没开时多久问一次
GAP = 120  # 做完一轮会再问，但至少隔这么久
OLD = 2 * 3600  # 超过这么久没问到新的，就标上约等于
OFF, MISSING, SIGNED_OUT, BAD, BUSY = "未开启", "待装命令行工具", "命令行工具未登录", "这次没读到", "正在读取"


def ask(*args):
    return subprocess.run([EXE, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=40,
                          creationflags=subprocess.CREATE_NO_WINDOW, env=child_environment("cli"), cwd=tempfile.gettempdir())


def left(row):
    """一条额度还剩百分之几。只认写明是剩余或已用比例的数。"""
    for key, value in row.items():
        name = re.sub("[^a-z]", "", key.lower())
        text = isinstance(value, str) and re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*%\s*", value)
        if text:
            value = float(text[1])
        elif type(value) not in (int, float):
            continue
        if name == "remainingfraction" and not text and 0 <= value <= 1:
            return value * 100
        if (name in ("remainingpercent", "remainingpercentage", "percentremaining", "percentleft") or text and name in ("remaining", "left")) and 0 <= value <= 100:
            return value
        if (name in ("usedpercent", "usedpercentage", "percentused") or text and name == "used") and 0 <= value <= 100:
            return 100 - value


def end(row, now):
    for key, value in row.items():
        name = re.sub("[^a-z]", "", key.lower())
        try:
            if name in ("resetinseconds", "resetsinseconds") and type(value) in (int, float):
                at = now + value
            elif name in ("resettime", "resetat", "resetsat"):
                at = datetime.fromisoformat(value).timestamp() if isinstance(value, str) else float(value)
            else:
                continue
        except (ValueError, TypeError, OverflowError, OSError):
            continue
        if now < at <= now + 8 * 86400:
            return at


def parse(raw, now):
    """挑出 Gemini 自己的五小时和每周额度。反重力版里 Claude 和 GPT 的那份不算。"""
    found = {}

    def walk(node, path):
        if isinstance(node, list):
            for one in node:
                walk(one, path)
        elif isinstance(node, dict):
            some = left(node)
            if some is None:
                if isinstance(node.get("name"), str):  # 一组模型的名字，下面每条额度都算它的
                    path += " " + node["name"]
                for key, value in node.items():
                    walk(value, path + " " + str(key))
                return
            text = " ".join((path, *(v for k, v in node.items() if isinstance(v, str) and k != "description"))).lower()
            span = 604800 if "week" in text else 18000 if re.search(r"(five|5)[\s_-]*h", text) else 0
            if span and "gemini" in text and node.get("disabled") is not True and (span not in found or some < found[span][0]):
                found[span] = some, end(node, now)  # 同一档有几条时，按最紧的算
    walk(raw, "")
    return [dict(span=span, used=100 - found[span][0], reset=found[span][1], guess=False) for span in (18000, 604800) if span in found]


class Quota:
    def __init__(self, on=False):
        self.job = None
        self.switch(on)

    def switch(self, on):
        self.on, self.limits, self.note = on, None, BUSY if on else OFF
        self.asked = self.done = 0

    def read(self, now, running=False, done=0):
        """该问时在后台问一次，马上返回手上最新的。"""
        if not self.on:
            return None
        if not self.job or not self.job.is_alive():
            if not os.path.isfile(EXE):
                self.limits, self.note, self.asked = None, MISSING, 0
            elif now - self.asked >= (OPEN if running else SHUT) or done > self.done and now - self.asked >= GAP or now < self.asked:
                if not self.limits:
                    self.note = BUSY
                self.asked, self.done = now, done
                self.job = threading.Thread(target=self.work, name="HutQuota", daemon=True)
                self.job.start()
        lim = self.limits
        if lim and now - lim["at"] > 86400:
            return None
        if lim and now - lim["at"] > OLD:
            return dict(lim, windows=[dict(w, guess=True) for w in lim["windows"]])
        return lim

    def work(self):
        try:
            if ask("login", "--status").returncode:
                if self.on:
                    self.limits, self.note = None, SIGNED_OUT
                return
            r = ask("usage", "--json")
            now = time.time()
            rows = parse(json.loads(r.stdout[:200000]), now) if not r.returncode else []
        except (OSError, ValueError, RecursionError, subprocess.SubprocessError):
            rows = []
        if not self.on:  # 问的时候主人关掉了
            return
        if rows:
            self.limits, self.note = {"at": now, "windows": rows}, ""
        else:
            self.note = BAD
