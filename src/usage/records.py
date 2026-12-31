"""读取本机 Claude Code 和 Codex 的记录，算出状态和用量。

只用标准库，只读 ~/.claude 和 ~/.codex，不联网，也不读取登录凭据。
为了省内存：只往后读新增的行，用量按 10 分钟累加，不保留任何对话内容。
核对 Claude 额度：python -m src.usage.records 5小时已用 重置时间 每周已用 重置时间
"""
from src.usage import codex_state
import binascii
import ctypes
import json
import os
import re
import sys
import time
import zlib
from pathlib import Path
from src.core.cottage import PROFILE, preferences
from src.usage import desktop_usage
from array import array
from bisect import bisect_left
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
SLOT = 600  # 每格 10 分钟
KEEP = 35 * 86400  # 用量保留 35 天，够画 30 天的图和算本月
HOT = 12 * 3600  # 这么久没动过的文件，只在重新列目录时才看
LIST_EVERY = 5
STALE = 30 * 60  # Codex 任务超过这么久没有新记录，就不再算“工作中”
HELPER_QUIET = 5 * 60  # 帮手超过这么久没有新记录，就当它已经走了
WHO = ("claude", "gpt")
NEW, OUT, CACHE, REPLIES, COST = range(5)

ASSISTANT = re.compile(rb'"type":\s*"assistant"')
USER = re.compile(rb'"type":\s*"user"')
RESULT = re.compile(rb'"tool_use_id":\s*"([\w-]+)"')
# 同样的词元，贵的模型占额度更多。这里按公开价格的比例折算，只用来估算 Claude 额度
WEIGHT = {"fable": 8, "mythos": 8, "opus": 4, "sonnet": 2, "haiku": 0.1}
RATE = {18000: 1.5e-6, 604800: 1.9e-7}  # 每单位折算量约占多少额度（%），核对次数够了就用自己算出来的


def stamp(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def claude_home():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")


def codex_home():
    return os.environ.get("CODEX_HOME") or os.path.expanduser("~/.codex")


def long_path(path):
    """帮手的记录路径会超过 260 个字符，Windows 要加这个前缀才读得到。"""
    path = os.path.abspath(path)
    return path if os.name != "nt" or path.startswith("\\\\") else "\\\\?\\" + path


def load_json(path):
    for delay in (0.02, 0.1, None):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except PermissionError:  # 杀毒软件偶尔会占住一下，等等再读，免得当成没有存档
            if delay is None:
                return None
            time.sleep(delay)
        except (OSError, ValueError):
            return None


STUCK = set()  # 开机时没读出来、又被别的程序占着挪不开的存档


def set_aside(path):
    """读不出来的存档改名成 .bad 留着。"""
    os.replace(path, path + ".bad")
    STUCK.discard(path)
    log(os.path.dirname(path), f"{os.path.basename(path)} 读不出来，已改名为 {os.path.basename(path)}.bad")


def load_save(path):
    """读小屋自己的存档。读不出来就先挪到旁边，不让空记录把它盖掉。"""
    path = str(path)
    data = load_json(path)
    if data is None and os.path.exists(path):
        try:
            set_aside(path)
        except OSError:
            STUCK.add(path)
    return data


def save_json(path, data):
    """先写到旁边再替换，中途断电也不会留下半个文件。"""
    if str(path) in STUCK:  # 先把旧的留好，再写新的
        set_aside(str(path))
    tmp = f"{path}.{os.getpid()}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    for delay in (0.015, 0.045, 0.09, None):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if delay is None:
                raise
            time.sleep(delay)


def log(home, text):
    """问题按时间追加到 error.log，超过 64 KB 只留较新的一半。写不进去也不影响小屋。"""
    path = os.path.join(home, "error.log")
    try:
        if os.path.exists(path) and os.path.getsize(path) > 65536:
            with open(path, "rb") as f:
                f.seek(-32768, 2)
                f.readline()
                rest = f.read()
            with open(path, "wb") as f:
                f.write(rest)
        with open(path, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S\n") + text.rstrip() + "\n\n")
    except OSError:
        pass


# ---------- 进程（Windows 接口） ----------

class ProcessEntry(ctypes.Structure):
    _fields_ = [
        ("dwSize", ctypes.c_ulong), ("cntUsage", ctypes.c_ulong), ("pid", ctypes.c_ulong),
        ("heap", ctypes.c_void_p), ("module", ctypes.c_ulong), ("threads", ctypes.c_ulong),
        ("parent", ctypes.c_ulong), ("priority", ctypes.c_long), ("flags", ctypes.c_ulong),
        ("exe", ctypes.c_wchar * 260),
    ]


if os.name == "nt":
    _k = ctypes.WinDLL("kernel32", use_last_error=True)
    _k.OpenProcess.restype = _k.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
    _k.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
    _k.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    _k.GetProcessTimes.argtypes = [ctypes.c_void_p] * 5
    _k.CreateToolhelp32Snapshot.argtypes = [ctypes.c_ulong, ctypes.c_ulong]
    _k.Process32FirstW.argtypes = _k.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    _k.CloseHandle.argtypes = [ctypes.c_void_p]


def alive(pid, started):
    """进程还在，而且不是别的程序后来捡到了同一个编号。started 是会话开始的时间（秒）。"""
    handle = _k.OpenProcess(0x1000, 0, pid)
    if not handle:
        return ctypes.get_last_error() == 5  # 拒绝访问说明进程存在
    try:
        code, times = ctypes.c_ulong(), (ctypes.c_ulonglong * 4)()
        if not _k.GetExitCodeProcess(handle, ctypes.byref(code)) or code.value != 259:
            return False
        at = ctypes.addressof(times)
        if started and _k.GetProcessTimes(handle, at, at + 8, at + 16, at + 24):
            return times[0] / 1e7 - 11644473600 <= started + 60
        return True
    finally:
        _k.CloseHandle(handle)


GEMINI = {"antigravity.exe": "反重力", "antigravity ide.exe": "反重力", "gemini.exe": "桌面版"}  # 开着哪个，Gemini 都算在线


def process_names(muse_pids=None, gemini_pids=None):
    snap = _k.CreateToolhelp32Snapshot(2, 0)
    names = set()
    if snap in (None, ctypes.c_void_p(-1).value):
        return names
    entry = ProcessEntry()
    entry.dwSize = ctypes.sizeof(ProcessEntry)
    ok = _k.Process32FirstW(snap, ctypes.byref(entry))
    while ok:
        names.add(entry.exe.lower())
        if gemini_pids is not None and entry.exe.lower() in GEMINI:
            gemini_pids[entry.pid] = GEMINI[entry.exe.lower()]
        if muse_pids is not None and entry.exe.lower() == "muse.root.exe":
            muse_pids.add(entry.pid)
        ok = _k.Process32NextW(snap, ctypes.byref(entry))
    _k.CloseHandle(snap)
    return names


# ---------- 正在做什么 ----------

WRITE = {"Write", "Edit", "MultiEdit", "NotebookEdit", "apply_patch"}
READ = {"Read", "Grep", "Glob", "LS", "ToolSearch", "view_image"}
RUN = {"Bash", "PowerShell", "BashOutput", "KillShell", "Monitor", "shell", "exec", "exec_command", "local_shell_call"}
WEB = {"WebSearch", "WebFetch", "web_search", "web_search_call"}
HELP = {"Agent", "Task", "Workflow", "spawn_agent"}
ASK = {"AskUserQuestion", "ExitPlanMode"}
DOING = {"write": "写文件", "read": "翻资料", "run": "运行命令", "web": "上网查资料", "help": "安排帮手",
         "ask": "等你回答", "think": "思考", "reply": "写回复", "tool": "用工具"}


def describe(name, given):
    """工具名 -> (动作种类, 显示的文字)。只取文件名，不取内容。"""
    given = given if isinstance(given, dict) else {}
    file = os.path.basename(str(given.get("file_path") or given.get("notebook_path") or "").replace("\\", "/"))
    for kind, names in (("write", WRITE), ("read", READ), ("run", RUN), ("web", WEB), ("help", HELP), ("ask", ASK)):
        if name in names:
            break
    else:
        low = name.lower()
        kind = ("web" if re.search("browser|chrome", low) else "run" if "terminal" in low
                else "read" if re.search("read|get|list|search|fetch|query|find", low) else "tool")
    if file and kind in ("write", "read"):
        return kind, ("写 " if kind == "write" else "看 ") + file
    return kind, DOING[kind]


# ---------- 读取 ----------

class Records:
    def __init__(self, claude=None, codex=None, home=PROFILE, enabled=True):
        self.enabled=enabled
        self.claude, self.codex = claude or claude_home(), codex or codex_home()
        self.history = os.path.join(home, "history.json")
        self.limits_file = os.path.join(home, "limits.json")
        self.desktop = desktop_usage.Monitor() if enabled and claude is None and Path(home) == PROFILE else None  # 测试和演示不读真的
        self.files = {}  # 路径 -> {"pos": 已读到哪, ...}
        self.slots = {w: {} for w in WHO}  # {格子编号: [新输入, 输出, 缓存, 回复次数, 折算量]}
        self.seen = array("Q")  # 已计入的回复编号，从小到大
        self.recent = []  # 最近 6 小时 Claude 每次用量 (时间, 折算量)，估算额度要精确到秒
        self.listed = self.looked = self.saved = 0
        self.ready, self.todo, self.got = not enabled, 0, 0  # 开窗后有没有完整读过一遍，要读多少字节，读了多少
        self.running = False
        self.gemini_pids = {}  # 进程号 → 反重力还是桌面版
        self.muse_pids = set()
        self.changed = 0  # 用量每变一次加一，界面据此决定要不要重画
        self.dirty = False
        self.live = []  # 开着的 Claude 会话
        if enabled:self.load()

    # ----- 存档：重开时不用从头读，旧记录被清理后图表也还在 -----

    def load(self):
        h = load_json(self.history)
        try:
            if h["v"] != 1 or h["from"] != [self.claude, self.codex]:
                return
            slots = {w: {int(k): v for k, v in h["slots"][w].items() if len(v) == 5} for w in WHO}
            seen = array("Q")
            seen.frombytes(binascii.a2b_base64(h["seen"]))
            files = {str(p): r for p, r in h["files"].items() if isinstance(r["pos"], int)}
            recent = [(float(a), int(c)) for a, c in h["recent"]]
        except (TypeError, KeyError, ValueError, AttributeError):
            return
        self.slots, self.seen, self.files, self.recent = slots, seen, files, recent

    def save(self):
        if not self.enabled or not self.dirty:
            return
        keep = ("pos", "total", "open", "since", "at", "cwd", "limits", "model", "size", "doing", "cx")
        save_json(self.history, {
            "v": 1, "from": [self.claude, self.codex], "slots": self.slots,
            "files": {p: {k: r[k] for k in keep if k in r} for p, r in self.files.items()},
            "seen": binascii.b2a_base64(self.seen.tobytes(), newline=False).decode(), "recent": self.recent,
        })
        self.dirty = False
        self.saved = time.time()

    # ----- 计数 -----

    def count(self, who, rec, key, at, numbers):
        """同一条回复会写成好几行，对话被复制或归档时还会整段重复，所以按编号去重。"""
        tail = rec.setdefault("tail", {})  # 最近几条回复已经计入的数
        if key in tail:
            old = tail[key]
            if old is None:
                return
            slot, before = old  # 后写的一行更准：先减去旧数，再加新数
            replies = 0
        else:
            raw = key.encode()
            mark = int(at // 86400) << 48 | zlib.crc32(raw) << 16 | zlib.crc32(raw[::-1]) & 0xFFFF
            i = bisect_left(self.seen, mark)
            if at < time.time() - KEEP or (i < len(self.seen) and self.seen[i] == mark):
                tail[key] = None
            else:
                self.seen.insert(i, mark)
                slot, before, replies = int(at // SLOT), (0, 0, 0, 0), 1
        if tail.get(key, 0) is not None:
            cell = self.slots[who].setdefault(slot, [0] * 5)
            for i, now, was in zip((NEW, OUT, CACHE, COST), numbers, before):
                cell[i] += now - was
            cell[REPLIES] += replies
            if who == "claude" and at > time.time() - 6 * 3600 and numbers[COST - 1] != before[COST - 1]:
                self.recent.append((at, numbers[COST - 1] - before[COST - 1]))
            tail[key] = (slot, numbers)
            self.changed += 1
        while len(tail) > 8:
            del tail[next(iter(tail))]

    def prune(self):
        old = time.time() - KEEP
        for cells in self.slots.values():
            for k in [k for k in cells if (k + 1) * SLOT < old]:
                del cells[k]
        del self.seen[:bisect_left(self.seen, int(old // 86400) << 48)]
        self.recent = [r for r in self.recent if r[0] > time.time() - 6 * 3600]

    # ----- 逐行解析 -----

    def claude_line(self, rec, line, count=True):
        if ASSISTANT.search(line):
            o = json.loads(line)
            if o.get("type") != "assistant":
                return
            m = o["message"]
            at = rec["at"] = stamp(o["timestamp"])
            u = m.get("usage")
            if u and count and m.get("id"):
                rec["model"] = m.get("model") or ""
                read, made = u.get("cache_read_input_tokens") or 0, u.get("cache_creation_input_tokens") or 0
                hour = (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens") or 0
                new, out = u.get("input_tokens") or 0, u.get("output_tokens") or 0
                rate = next((w for k, w in WEIGHT.items() if k in rec["model"]), 4)
                cost = rate * (new + out * 5 + read * 0.05 + (made - hour) * 1.25 + hour * 2)
                self.count("claude", rec, m["id"], at, (new, out, read + made, round(cost)))
                rec["size"] = new + out + read + made  # 对话现在有多长
            if o.get("isSidechain") and not rec.get("helper"):
                return
            wait = rec.setdefault("wait", {})
            for b in m.get("content") or ():
                if b.get("type") == "tool_use":
                    wait[b["id"]] = describe(b["name"], b.get("input"))
                elif b.get("type") in ("text", "thinking"):
                    rec["act"] = "reply" if b["type"] == "text" else "think"
        elif USER.search(line):
            # 工具结果可能有几 MB，不解析，只认出是哪一次调用结束了
            ids = RESULT.findall(line)
            wait = rec.get("wait") or {}
            if ids:
                for i in ids:
                    wait.pop(i.decode(), None)
            else:
                wait.clear()
            rec["act"] = "think"

    def codex_line(self, rec, line, count=True):
        o = json.loads(line)
        p, kind = o.get("payload") or {}, o.get("type")
        name = p.get("type")
        # 文件首条元数据才是本会话。分叉时从父线程复制的历史不属于当前任务。
        if "ordinal" not in rec.get("cx", {}):
            rec["cx"] = {"wait": {}, "agents": {}, "calls": {}, "ordinal": 0}
        cx = rec["cx"]
        index = cx["ordinal"]
        cx["ordinal"] += 1
        if index and (index < cx.get("start", 0) or kind == "session_meta"):
            return
        if kind == "session_meta":
            start = p.get("subagent_history_start_ordinal")
            if isinstance(start, int) and start > 0:
                cx["start"] = start
            rec["cwd"] = os.path.basename(str(p.get("cwd") or "").replace("\\", "/").rstrip("/"))
        elif kind == "turn_context":
            rec["model"] = p.get("model") or ""
        if o.get("timestamp"):
            at = stamp(o["timestamp"])
            codex_state.update(rec, kind, p, at, describe)
            rec["at"] = at
        if count and kind == "event_msg" and name == "token_count":
            at, lim, info = stamp(o["timestamp"]), p.get("rate_limits"), p.get("info")
            if lim and lim.get("limit_id") in (None, "codex") and (lim.get("primary") or lim.get("secondary")):
                rec["limits"] = [at, [[w.get("window_minutes") or 0, w.get("used_percent") or 0, w["resets_at"]]
                                      for w in (lim.get("primary"), lim.get("secondary")) if w and w.get("resets_at")]]
            total = info["total_token_usage"]["total_tokens"] if info else None
            if info and total != rec.get("total"):  # 只刷新额度时会重复上报同一份用量
                rec["total"] = total
                u = info["last_token_usage"]
                cached = u.get("cached_input_tokens") or 0  # Codex 的输入数已经包含缓存
                new, out = max(0, (u.get("input_tokens") or 0) - cached), u.get("output_tokens") or 0
                self.count("gpt", rec, f"{o['timestamp']}/{total}", at, (new, out, cached, 0))
                rec["size"] = new + out + cached

    def follow(self, path, size):
        """读这个文件新增的完整行。每读一段就让一让，界面不会卡。"""
        rec = self.files.get(path)
        if rec is None or size < rec["pos"]:
            rec = self.files[path] = {"pos": 0}
        ours = path.startswith(long_path(self.claude) + os.sep)
        if not ours and rec["pos"] and "guardian" not in rec.get("cx", {}) and not path.endswith(".zst"):
            # 旧版存档只有文件偏移。首次升级时重放活动事件，绝不重复计费。
            snapshot = {}
            with open(path, "rb") as old:
                for i, line in enumerate(old):
                    if old.tell() > rec["pos"]:
                        break
                    try:
                        self.codex_line(snapshot, line, count=False)
                    except (ValueError, KeyError, TypeError, AttributeError, IndexError):
                        pass
                    if i % 20 == 19:
                        yield
            rec.update(snapshot)
            self.dirty = True
        if size == rec["pos"]:
            return
        if "helper" not in rec and ours:
            rec["helper"] = os.path.basename(os.path.dirname(path)) == "subagents"
        feed = self.claude_line if ours else self.codex_line
        packed = path.endswith(".zst")
        if packed:
            from compression import zstd  # Codex 压缩过的旧记录，遇到才加载
            f = zstd.open(path, "rb")
        else:
            f = open(path, "rb")
        with f:
            if not packed:
                f.seek(rec["pos"])
            for n, line in enumerate(f):
                if not packed:
                    if not line.endswith(b"\n"):
                        break  # 还没写完的一行，下次再读
                    rec["pos"] += len(line)
                try:
                    feed(rec, line)
                except (ValueError, KeyError, TypeError, AttributeError, IndexError):
                    pass
                if n % 20 == 19:
                    yield
        if packed:
            rec["pos"] = size
        self.dirty = True

    def list_files(self):
        """列出所有记录文件，返回 {路径: (大小, 修改时间)}。"""
        found = {}
        ends = (".jsonl", ".jsonl.zst") if sys.version_info >= (3, 14) else (".jsonl",)
        todo = [(os.path.join(self.claude, "projects"), (".jsonl",))]
        todo += [(os.path.join(self.codex, d), ends) for d in ("sessions", "archived_sessions")]
        for top, ends in todo:
            stack = [long_path(top)]
            while stack:
                try:
                    with os.scandir(stack.pop()) as it:
                        for e in it:
                            if e.is_dir(follow_symlinks=False):
                                stack.append(e.path)
                            elif e.name.endswith(ends):
                                s = e.stat()
                                found[e.path] = s.st_size, s.st_mtime
                except OSError:
                    continue
        return found

    def refresh(self):
        """把新增内容读一遍。这是生成器：第一次要读很多旧记录，分成小段来做。"""
        now = time.time()
        if not self.enabled:return
        self.live = self.claude_sessions()
        if not self.ready:  # 先看谁开着，画面不用等旧记录读完
            self.look(now)
            yield
        ids = {s["id"] for s in self.live}
        known = {self.session_of(p) for p in self.files}
        if now - self.listed > LIST_EVERY or (ids - known and now - self.listed > 3):
            found = self.list_files()
            self.listed = now
            for path in [p for p in self.files if p not in found]:
                del self.files[path]  # 文件被清理了；已经累加的用量还在
                self.dirty = True
            if not self.ready:
                self.todo = sum(max(0, size - self.files.get(p, {}).get("pos", 0)) for p, (size, _) in found.items())
            for path, (size, changed) in found.items():
                rec = self.files.get(path)
                if rec is None or size != rec["pos"]:
                    left = max(0, size - (rec["pos"] if rec else 0))
                    yield from self.read(path)
                    self.got += left
                if path in self.files:
                    self.files[path]["changed"] = changed
            self.prune()
        for path, rec in list(self.files.items()):
            if now - rec.get("changed", 0) < HOT or self.session_of(path) in ids:
                yield from self.read(path)
        for s in self.live:
            rec = self.transcript(s["id"])
            if rec and "act" not in rec:
                self.catch_up(rec)
        if now - self.looked > 5:
            self.look(now)
        self.ready = True
        if self.dirty and now - self.saved > 300:
            self.save()

    def look(self, now):
        """哪些程序开着。"""
        self.muse_pids, gemini = set(), {}
        self.running = bool(process_names(self.muse_pids, gemini) & {"chatgpt.exe", "codex.exe"})
        self.gemini_pids, self.looked = gemini, now

    def progress(self):
        """第一遍读到百分之几。读完了是 None。"""
        return None if self.ready else min(99, 100 * self.got // max(1, self.todo))

    def read(self, path):
        try:
            size = os.stat(path).st_size  # 目录里登记的大小会滞后，直接问文件
            rec = self.files.get(path, {})
            if size != rec.get("pos") or ("guardian" not in rec.get("cx", {}) and path.endswith(".jsonl")
                                         and path.startswith(long_path(self.codex) + os.sep)):
                yield from self.follow(path, size)
        except (OSError, EOFError, ImportError):
            pass
        except Exception as e:  # 压缩文件损坏时的专用错误，要加载了才有名字
            if type(e).__name__ != "ZstdError":
                raise

    def catch_up(self, rec):
        """重开小屋时，从记录末尾看出 Claude 手上正在做什么。用量已经算过，不再计。"""
        rec["act"] = "think"
        path = next(p for p, r in self.files.items() if r is rec)
        try:
            with open(path, "rb") as f:
                f.seek(max(0, rec["pos"] - 400_000))
                f.readline()
                for line in f:
                    try:
                        self.claude_line(rec, line, count=False)
                    except (ValueError, KeyError, TypeError, AttributeError):
                        pass
        except OSError:
            pass

    # ----- 状态 -----

    @staticmethod
    def session_of(path):
        return os.path.basename(path)[:-6]

    def transcript(self, session):
        for path, rec in self.files.items():
            if os.path.basename(path) == session + ".jsonl":
                return rec
        return None

    def claude_sessions(self):
        out = []
        folder = os.path.join(self.claude, "sessions")
        try:
            names = [n for n in os.listdir(folder) if n.endswith(".json")]
        except OSError:
            return out
        for name in names:
            s = load_json(os.path.join(folder, name))
            try:
                if not alive(int(s["pid"]), (s.get("startedAt") or 0) / 1000):
                    continue
                raw = str(s.get("status") or "idle")
                since = s.get("statusUpdatedAt") or s.get("updatedAt") or s.get("startedAt") or 0
                out.append({
                    "id": str(s.get("sessionId") or ""),
                    "name": s.get("name") or os.path.basename(s.get("cwd") or "") or "未命名会话",
                    "state": {"busy": "busy", "idle": "idle"}.get(raw, "waiting"),
                    "pid": int(s["pid"]), "desktop": s.get("entrypoint", "claude-desktop") == "claude-desktop",
                    "since": since / 1000,
                })
            except (KeyError, TypeError, ValueError):
                continue
        return out

    def helpers(self, session, rec):
        """这个会话里正在干活的帮手（子任务）的名字。"""
        out = []
        mark = os.sep + session + os.sep + "subagents" + os.sep
        for path, r in self.files.items():
            if mark in path and time.time() - r.get("at", 0) < HELPER_QUIET:
                meta = load_json(path[:-6] + ".meta.json") or {}
                if not meta.get("finished"):
                    out.append(str(meta.get("description") or "帮手"))
        return out

    def view(self):
        """给界面用的一份整理好的数据。"""
        order = {"waiting": 0, "busy": 1, "idle": 2}
        claude = []
        for s in self.live:
            rec, s = self.transcript(s["id"]) or {}, dict(s)
            wait = list((rec.get("wait") or {}).values())
            s["doing"] = wait[-1] if wait else (rec.get("act", "think"), DOING[rec.get("act", "think")])
            if s["state"] == "busy" and s["doing"][0] == "ask":
                s["state"] = "waiting"
            s["helpers"] = self.helpers(s["id"], rec) if s["state"] == "busy" else []
            s["size"] = rec.get("size") or 0
            claude.append(s)
        gpt, limits, now = [], None, time.time()
        for path, rec in self.files.items():
            if rec.get("limits") and (not limits or rec["limits"][0] > limits[0]):
                limits = rec["limits"]
        if self.running:
            gpt = codex_state.sessions(self.files, now, HOT, STALE)
        out = {}
        for who, sessions, on in (("claude", claude, bool(claude)), ("gpt", gpt, self.running)):
            sessions.sort(key=lambda s: (order[s["state"]], -s["since"]))
            first = sessions[0] if sessions else {"state": "idle" if on else "offline", "since": 0, "doing": ("", ""), "size": 0}
            out[who] = {"state": first["state"], "since": first["since"], "doing": first["doing"], "size": first["size"],
                        "helpers": [h for s in sessions for h in s["helpers"]], "sessions": sessions[:8]}
        out["gpt"]["review"] = codex_state.review_status(self.files, now) if self.running else ""
        out["gpt"]["alerts"] = {key for s in gpt for key in s["alerts"]}
        out["claude"]["limits"] = self.claude_limits() if self.enabled else None
        out["gpt"]["limits"] = {"at": limits[0], "windows": [
            {"span": m * 60, "used": used, "reset": reset} for m, used, reset in limits[1]]} if limits else None
        out["gpt"]["installed"] = os.path.isdir(self.codex)
        return out

    # ----- Claude 额度：从桌面版的记录或手动填的数往后估算 -----

    def cost(self, since, until):
        """这段时间 Claude 的折算量。6 小时以内精确到秒，更早的按 10 分钟一格。"""
        edge = max(since, time.time() - 6 * 3600)
        old = sum(v[COST] for k, v in self.slots["claude"].items() if since - SLOT < k * SLOT and (k + 1) * SLOT <= min(edge, until))
        return old + sum(c for at, c in self.recent if edge < at <= until)

    def rate(self, span, checks):
        """核对过几次以后，就知道本机用掉多少对应额度涨了几个百分点。"""
        pairs = []
        for (_, one), (_, two) in zip(checks, checks[1:]):
            a, b = one.get(span), two.get(span)
            if a and b and a[1] == b[1] and b[0] >= a[0] and None not in (a[2], b[2]):  # 同一个窗口里的两次才能比
                pairs.append((b[0] - a[0], max(0, b[2] - a[2])))
        if span == 604800:
            return self.settle(pairs, RATE[span])
        used, spent = sum(p[0] for p in pairs), sum(p[1] for p in pairs)
        return used / spent if used >= 10 and spent > 0 else RATE[span]

    def pace(self, span, rows):
        """桌面版记录里一段段只涨不跌的，和同一段时间的本机用量比。不同套餐差很多倍，默认比例只是起点。"""
        col, gap, runs = (1, 3600, []) if span == 18000 else (2, 2 * 86400, [])
        for a, b in zip(rows, rows[1:]):
            if b[col] < a[col] or b[0] - a[0] > gap or col == 1 and not a[col]:  # 重置过，或隔太久说不准
                runs.append(None)
            elif runs and runs[-1]:
                runs[-1] = runs[-1][0], b
            else:
                runs.append((a, b))
        pairs = [(b[col] - a[col], self.cost(a[0], b[0])) for a, b in filter(None, runs)]
        used, spent = sum(p[0] for p in pairs if p[1]), sum(p[1] for p in pairs)
        if used < 10 or not spent:
            return None
        return min(25, max(1 / 25, used / spent / RATE[span])) * RATE[span]

    @staticmethod
    def settle(pairs, base):
        """每周涨得慢，不等涨满 10 个百分点：默认比例当作 10 个点的旧经验，本机用量越多，实测占的分量越大。

        和默认相差三倍以上的一段多半是额度中途重置，或用了网页、手机版，先不采信；连续两段都这样才算比例真的变了。
        """
        kept, odd = [], []
        for used, spent in pairs:
            expect, side = spent * base, 0
            if max(expect, used) >= 5:  # 用量太少时，百分比取整的误差比变化还大，不判断
                side = -1 if (used + 1) * 3 < expect else 1 if used - 1 > expect * 3 else 0
                if not side:
                    odd = []
            if not side:
                kept.append((used, spent))
                continue
            odd = [*odd, (side, used, spent)] if odd and odd[-1][0] == side else [(side, used, spent)]
            if len(odd) > 1:
                kept = [o[1:] for o in odd]
        return (sum(k[0] for k in kept) + 10) / (sum(k[1] for k in kept) + 10 / base)

    def five_start(self, at, anchors):
        """at 那一刻正在走的 5 小时窗口从哪开始：上一个窗口过完以后，第一次用的那格。没在走就是 None。"""
        free = max((t for t in anchors if t <= at), default=0)  # 这时肯定没有窗口在走
        start = None
        for k in sorted(k for k, v in self.slots["claude"].items() if v[COST] and (k + 1) * SLOT > free and k * SLOT <= at):
            if start is None or k * SLOT >= start + 18000:
                start = max(k * SLOT, free)
        return start if start is not None and at < start + 18000 else None

    def sampled(self, rows, checks):
        """桌面版最近一次记录，补上推得出来的重置时间：{窗口: (已用, 重置时间, 知不知道, 是不是推的)}。"""
        at, five, week = rows[-1]
        known = {span: [c[span][1] for _, c in checks if c.get(span) and c[span][1]] for span in (18000, 604800)}
        reset = known[604800][-1] if known[604800] else None
        while reset and reset <= at:  # 每周重置的钟点不变，填过一次就能一直往后推
            reset += 604800
        out = {604800: (week, reset, bool(reset), False)}
        if not five:
            out[18000] = 0, at, True, False  # 没在走，从下一次使用开始计时
        else:
            running = [r for r in known[18000] if at < r <= at + 18000]
            start = self.five_start(at, [*known[18000], *(t for t, u, _ in rows if not u)])
            end = running[-1] if running else start and start + 18000
            out[18000] = five, end or at + 18000, bool(end), not running
        return {span: out[span] for span in (18000, 604800)}

    def claude_limits(self):
        d, now = load_json(self.limits_file), time.time()
        try:
            checks = [(stamp(c["takenAt"]), {18000 if "5" in w["label"] else 604800: (w["used"], stamp(w["resetsAt"]), w.get("spent"))
                                             for w in c["windows"]}) for c in [*d.get("past", ()), d]] if d else []
        except (TypeError, KeyError, ValueError, AttributeError):
            checks = []
        rows = self.desktop.read(now) if self.desktop else []
        if rows and (not checks or rows[-1][0] > checks[-1][0]):
            at, last = rows[-1][0], self.sampled(rows, checks)
        elif checks:
            at, last = checks[-1][0], {span: (used, reset, True, False) for span, (used, reset, _) in checks[-1][1].items()}
        else:
            return None
        windows = []
        for span, (used, reset, sure, about) in last.items():
            if not sure and now - at >= span:  # 早就重置过了
                if span == 604800:
                    continue
                sure = True
            start = at
            while reset and now > reset:  # 重置过了：每周的接着算，5 小时的从下一次使用开始计时
                begin = reset if span == 604800 else min(
                    (max(k * SLOT, reset) for k, v in self.slots["claude"].items() if (k + 1) * SLOT > reset and v[COST]), default=None)
                start, used, reset, about = begin, 0, begin and begin + span, span == 18000
            if reset or not sure:
                used = min(100, used + (self.pace(span, rows) or self.rate(span, checks)) * self.cost(start, now))
            window = {"span": span, "used": round(used), "reset": reset if sure else None, "guess": now - at > 60}
            if not sure:
                window["unsure"] = True
            elif about and reset:  # 网页和手机上先用了的话，真正的重置会更早
                window["about"] = True
            windows.append(window)
        return {"at": at, "windows": windows}

    def check_limits(self, numbers):
        """记下一次核对到的真实额度。numbers: [(标签, 已用, 重置时间), ...]"""
        d = load_json(self.limits_file) or {}
        past = [*d.get("past", ()), {k: d[k] for k in ("takenAt", "windows")}][-12:] if d.get("windows") else []
        now = time.time()
        save_json(self.limits_file, {
            "takenAt": datetime.fromtimestamp(now).astimezone().isoformat(timespec="seconds"),
            "windows": [{"label": name, "used": used, "resetsAt": reset, "spent": self.cost(stamp(reset) - (604800 if name == "每周" else 18000), now)}
                        for name, used, reset in numbers], "past": past})

    def totals(self, who):
        """按本地时间汇总：今天每小时、最近 30 天每天、今天/近 7 天/本月。"""
        now = datetime.now()
        today = now.date()
        hours, days = [0] * 24, [[0] * 5 for _ in range(30)]
        month = 0
        for k, v in self.slots[who].items():
            t = datetime.fromtimestamp(k * SLOT)
            n, back = v[NEW] + v[OUT] + v[CACHE], (today - t.date()).days
            if 0 <= back < 30:
                days[29 - back] = [a + b for a, b in zip(days[29 - back], v)]
            if back == 0:
                hours[t.hour] += n
            if (t.year, t.month) == (now.year, now.month):
                month += n
        size = [d[NEW] + d[OUT] + d[CACHE] for d in days]
        return {"hours": hours, "days": days, "size": size, "today": size[-1], "week": sum(size[-7:]), "month": month,
                "first": today - timedelta(days=29)}


if __name__ == "__main__":
    five, five_reset, week, week_reset = sys.argv[1:]
    if not preferences(load_json(PROFILE/"settings.json"))["monitor"]:sys.exit("请先启用本机状态与用量。")
    here = Records(home=PROFILE)
    for _ in here.refresh():
        pass
    here.check_limits([("5 小时", float(five), five_reset), ("每周", float(week), week_reset)])
    print("已记下，小屋几秒内就会显示：", here.claude_limits())
