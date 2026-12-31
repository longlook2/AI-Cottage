"""读 Claude 桌面版自己留在本机的用量记录，用来自动核对额度。只读，不联网，不碰登录信息。

桌面版开着时约每 15 分钟记一次已用百分比，也可能隔几小时才记。里面没有重置时间，也没有公开的格式说明，
所以对不上格式就当没有，回到手动填写。"""
import json
import math
import os
from pathlib import Path

NAME = "plan-usage-history.json"
KEEP = 14 * 86400
BIG = 1024 * 1024


def sources():
    """几种装法各自放在哪。"""
    local, roaming = os.environ.get("LOCALAPPDATA"), os.environ.get("APPDATA")
    found = []
    if local:
        for folder in ("claude_*", "anthropicpbc.claude_*"):
            found += Path(local, "Claude-Data").glob(folder + "/" + NAME)
    if roaming:
        found.append(Path(roaming, "Claude", NAME))
    return found


class Monitor:
    """rows 是 [(什么时候, 5 小时已用, 每周已用)…]，按时间排好。"""
    def __init__(self, find=sources):
        self.find, self.due, self.key, self.rows = find, 0, None, []

    def read(self, now):
        if not 0 < self.due - now <= 15:
            self.due = now + 15
            try:
                files = [(p.stat().st_mtime_ns, p.stat().st_size, p) for p in self.find() if p.is_file()]
            except OSError:
                files = []
            key = max(files, default=None, key=lambda f: f[0])
            if key != self.key:
                self.key, self.rows = key, load(key[2]) if key else []
        return [r for r in self.rows if now - KEEP < r[0] <= now]


def load(path):
    try:
        with open(path, "rb") as f:
            raw = f.read(BIG + 1)
        data = json.loads(raw) if len(raw) <= BIG else {}
        if data["version"] != 2:
            return []
        rows = sorted(((r["t"], r["org"], r["u"]["fh"], r["u"]["sd"]) for r in data["samples"]), key=lambda r: r[0])
        for t, org, *used in rows:
            if type(t) is not int or not isinstance(org, str) or not all(
                    type(u) in (int, float) and math.isfinite(u) and 0 <= u <= 100 for u in used):
                return []
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        return []
    mine = []  # 换过账号就只用现在这个账号的
    for t, org, five, week in reversed(rows):
        if org != rows[-1][1]:
            break
        mine.append((t / 1000, five, week))
    return mine[::-1]
