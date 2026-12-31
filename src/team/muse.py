"""只读 Muse 桌面端的状态标记。不读取会话库，不写入 Muse 目录。"""
import json
import os
import time
from collections import deque
from pathlib import Path

from src.usage.records import stamp

ROOT = Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData/Local") / "Packages/Facebook.Muse_8xx8rvfyw5nnt/LocalState"
MARKS = {"running": "run", "completed": "complete", "pending_user_confirmation": "ask",
         "failed": "failed", "cancelled": "cancel", "canceled": "cancel", "other": "other"}
TRAY = {"needs_you": "need", "normal": "normal", "offline": "offline", "signed_out": "signed_out"}
NODE = {"registered": "online", "connecting": "connecting", "backing_off": "connecting",
        "signed_out": "signed_out", "offline": "offline"}
CONNECTION = {"online": "已连接", "normal": "已连接", "connecting": "连接中", "offline": "已断开",
              "signed_out": "未登录", "unknown": "连接未知", "closed": "桌面端未运行", "stale": "心跳过期"}
WORDS = {"run": "正在处理", "reply": "正在回复", "ask": "等你确认", "need": "等你处理",
         "complete": "任务完成", "finish": "回复结束", "failed": "任务失败", "cancel": "任务取消",
         "resume": "确认已结束"}


def mark(line, debug):
    # 先匹配固定标记，不解析其他调试记录，也不保留原始行。
    if debug:
        if not any(x in line for x in (b"[Chat]", b"[Notify] Suppressed a finished turn",
                                       b"[Embed] A turn finished out of sight")):
            return
    elif b"tray_state_changed" not in line and b"node_state_changed" not in line:
        return
    try:
        row = json.loads(line)
        if debug:
            s = row.get("message", "")
            if s.startswith("[Chat] task_status status="):
                action = MARKS.get(s.split("=", 1)[1].split(" ", 1)[0])
            elif s.startswith("[Chat] The reply's first text came "):
                action = "reply"
            elif s.startswith(("[Notify] Suppressed a finished turn", "[Embed] A turn finished out of sight")):
                action = "finish"
            else:
                return
        else:
            states = {"node_state_changed": NODE, "tray_state_changed": TRAY}
            action = states[row["event_name"]].get(row["event_extras"]["state"])
        if action:
            t = stamp(row["ts"])
            if t >= 0:
                return t, int(row["pid"]), action
    except (ValueError, OSError, AttributeError, KeyError, TypeError, OverflowError, RecursionError):
        return


class Tail:
    """重读替换或截短后的文件。末尾还没写完的一行留给下次。"""
    def __init__(self, path, debug):
        self.path, self.debug = path, debug
        self.items = deque(maxlen=12000)
        self.pos = self.ident = self.version = None

    def read(self):
        stat = self.path.stat()
        version = stat.st_mtime_ns, stat.st_size, stat.st_ino
        if version == self.version:
            return False
        reset = (self.pos is None or self.ident != stat.st_ino or stat.st_size <= self.pos)
        start = 0 if reset else self.pos
        with self.path.open("rb") as f:
            f.seek(max(start, stat.st_size - 2**21))
            lines = f.read(stat.st_size - f.tell())
            end = f.tell()
        cut = lines.rfind(b"\n") + 1
        self.pos, self.ident, self.version = end - len(lines) + cut, stat.st_ino, version
        if reset:
            self.items.clear()
        changed = reset
        for line in lines[:cut].splitlines():
            item = mark(line, self.debug)
            if item:
                self.items.append(item)
                changed = True
        return changed


class Muse:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.tasks = Tail(self.root / "logs/debug.jsonl", True)
        self.events = Tail(self.root / "logs/events.jsonl", False)
        self.ordered, self.prev, self.start = [], None, time.time()
        self.seen = 0
        self.rebuild = True

    def sample(self, pids, now=None):
        now = time.time() if now is None else now
        errors = []
        for stream in (self.events, self.tasks):
            try:
                self.rebuild |= stream.read()
            except OSError:
                errors.append(stream)
        if self.rebuild:
            self.ordered = sorted((*self.events.items, *self.tasks.items), key=lambda e: e[0])
            self.rebuild = False
        launch = beat = 0
        try:
            run = json.loads((self.root / "run.json").read_bytes())
            launch = float(run.get("launched_at", 0))
            beat = float(run.get("main_alive_at") or run.get("alive_at") or 0)
        except (OSError, ValueError, AttributeError, TypeError, OverflowError):
            pass
        con, change, last, at, since, action, finished = "unknown", 0, "", 0, 0, "", 0
        day = time.localtime(now)[:3]
        replies = confirms = 0
        last_ask = 0
        for t, pid, e in self.ordered:
            if t > now + 5:
                continue
            if e in ("finish", "ask", "need") and time.localtime(t)[:3] == day:
                if e == "finish":
                    replies += 1
                elif t - last_ask > 2:
                    confirms += 1
                    last_ask = t
            if pid not in pids or t < launch - 2:
                continue
            if e in CONNECTION:
                if e in ("normal", "online") and con in ("normal", "online"):
                    pass
                else:
                    con, change = e, t
                if e == "normal" and action in ("ask", "need"):
                    action, last, at = "", "resume", t
                continue
            if e in ("ask", "need"):
                if action not in ("ask", "need"):
                    action, since = e, t
                elif e == "ask":
                    action = e
                last, at = action, since
            elif e in ("run", "reply"):
                if action in ("ask", "need") and e == "run":
                    continue
                if action not in ("run", "reply"):
                    since = t
                if e == "reply" or action != "reply":
                    action, last, at = e, e, t
            elif e == "other":
                if action in ("ask", "need"):
                    action, last, at = "", "resume", t
            elif e in ("complete", "finish", "failed", "cancel"):
                # 启动时 Muse 常回放上一项 completed，不能据此响铃。
                if action or e != "complete":
                    if e == "finish" or e == "complete" and action in ("run", "reply"):
                        if t - finished > 2:
                            finished = t
                    last, at = e, t
                action = ""
        if not pids:
            con = "closed"
        elif beat and not -90 < now - beat < 180:
            con = "stale"
        elif self.events in errors:
            con = "unknown"
        online = con in ("normal", "online")
        state, act, text = "idle", "", "在待命"
        if con == "closed":
            state, text = "offline", "桌面端未运行"
        elif con == "stale":
            text = "状态待核实"
        elif action in ("need", "ask") and now - since < 43200 and (online or change <= since):
            state, act, text = "waiting", "ask", WORDS[action]
        elif not online and change >= at:
            text = CONNECTION[con]
        elif action in ("run", "reply") and now - at < 1800 and self.tasks not in errors:
            state, act, text = "busy", "reply" if action == "reply" else "tool", WORDS[action]
        elif not online or errors or action:
            text = "状态待核实" if online else CONNECTION[con]
        if state not in ("busy", "waiting"):
            since = 0
        sessions = []
        if since:
            sessions.append(dict(name="Muse · 秘书", state=state, doing=(act, text), since=since, helpers=[]))
        data = dict(state=state, doing=(act, text), since=since, helpers=[], size=0, sessions=sessions, limits=None,
                    connection=CONNECTION[con], recent=WORDS.get(last, ""), at=at, replies=replies,
                    confirms=confirms, available=self.tasks not in errors, events=self.events not in errors,
                    online=online, finished=finished)
        # 在一次轮询内完成的短回复也能响铃。断线、超时、回放历史都不算完成。
        pending = state == "waiting" and (not self.prev or self.prev["state"] != state)
        trigger = since if pending else finished if state == "idle" and online else 0
        data["notice"] = bool(self.prev and trigger > max(self.start, self.seen) and now - trigger < 15)
        self.seen = max(self.seen, finished, since if pending else 0)
        self.prev = data
        return data
