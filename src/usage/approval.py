"""Windows 桌面审批探测。后台读取控件，主线程只取最新结果。"""
from src.core.child_env import child_environment
import threading
import time
from pathlib import Path

from src.core.cottage import Later

subprocess = Later("subprocess")


class Watch:
    def __init__(self):
        self.latest = (0, ())
        self.proc = None
        self.started = 0
        self.stop = threading.Event()
        self.worker = threading.Thread(target=self.run, name="ApprovalWatch", daemon=True)
        self.worker.start()

    def run(self):
        binary = Path(__file__).resolve().parents[2] / "ApprovalWatch.exe"
        if not binary.is_file():
            return
        while not self.stop.is_set():
            try:
                with subprocess.Popen([str(binary)], env=child_environment("approval"), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW) as proc:
                    self.proc = proc
                    try:
                        while not self.stop.is_set():
                            self.started = time.monotonic()
                            proc.stdin.write(b"scan\n")
                            proc.stdin.flush()
                            raw = proc.stdout.readline()
                            if not raw:
                                break
                            count, ok, *handles = map(int, raw.split())
                            if ok == count or handles:
                                self.latest = time.monotonic(), tuple(sorted(handles))
                            self.started = 0
                            if self.stop.wait(1.4 if count else 5):
                                break
                    finally:
                        self.proc = None
                        self.started = 0
                        if proc.poll() is None:
                            proc.kill()
            except (OSError, ValueError):
                pass
            self.stop.wait(8)

    def sample(self):
        proc, started = self.proc, self.started
        now = time.monotonic()
        if proc and started and now - started > 8:
            # 单个无响应的辅助功能提供程序不能拖住小屋。
            try:
                proc.kill()
            except OSError:
                pass
        last, windows = self.latest
        return windows if now - last < 6 else ()

    def close(self):
        self.stop.set()
        proc = self.proc
        if proc:
            try:
                proc.kill()
            except OSError:
                pass


class ApprovalState:
    """只有新出现的人工审批需要提醒。自动审核只作无声状态提示。"""
    def __init__(self):
        self.windows = {}

    def overlay(self, d, handles, now):
        for h in handles:
            self.windows.setdefault(h, now)
        for h in list(self.windows):
            if h not in handles:
                del self.windows[h]
        d["popup"] = bool(self.windows)
        if self.windows:
            # 一张授权卡片可能同时被日志和界面捕获。沿用已有日志提醒。
            has_record = any("确认" in s["doing"][1] and s["state"] == "waiting" for s in d["sessions"])
            if has_record:
                return
            since = min(self.windows.values())
            d["alerts"].update(("window", str(h), at) for h, at in self.windows.items())
            d.update(state="waiting", doing=("ask", "等你确认"), since=since)
            # 不猜测窗口对应哪个工作区，也不更改工作区的真实活动记录。
            d["sessions"].insert(0, dict(name="Codex 权限审批", since=since, state="waiting",
                                         doing=d["doing"], helpers=[]))
        elif d.get("review") == "active" and d["state"] == "busy":
            d.update(doing=("think", "自动审核"))
