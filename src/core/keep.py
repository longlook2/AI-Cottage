"""存档备份：每天留一份记忆、约定、日记和书架，放在存档旁边的备份文件夹。"""
import io
import os
import re
import threading
from datetime import date
import time
from pathlib import Path

from src.core.nook import Part
from src.core.cottage import BACKUPS, PROFILE, Later

tempfile, zipfile = Later("tempfile"), Later("zipfile")  # 写备份时才用

DAYS, BY_HAND = 14, 10  # 自动的留最近两周和每月第一份，手动的留最近十份
TRIES, LATER = 3, 600  # 没写成就隔十分钟再试，一天最多三次
SAVES = frozenset("""
agenda.json bonds.json crafts.json decor.json dislikes.json echoes.json focus.json guide.json
memories.json moments.json muse_budget.json notes.json promises.json seat.json settings.json
social.json term.json theatre.json weekly.json team_private/quiz.bin team_private/books/quiz.bin team_private/books/shelf.bin
""".split())
NAME = re.compile(r"存档-(\d{8})(-\d{6})?\.zip")
BUSY = threading.Lock()  # 同一时间只写一份


def shelf(home):
    """只有真正的小屋才写自动备份。测试和临时副本没有备份位置。"""
    return BACKUPS if Path(home).resolve() == PROFILE.resolve() else None


def safe_path(home, path):
    for component in path.relative_to(home).parts:
        home = home / component
        if home.is_symlink() or home.is_junction():
            return False
    return True


def collect(home):
    """Only intentional saves, dated diaries and books. Never follow linked folders."""
    home = Path(home)
    files = {}
    paths = [home / name for name in SAVES]
    for folder, pattern in (("life_logs", r"\d{4}-\d\d-\d\d\.json"),
                            ("team_private/books", r"[0-9a-f]{12}\.bin")):
        parent = home / folder
        if not safe_path(home, parent) or not parent.is_dir():
            continue
        for path in parent.iterdir():
            if not re.fullmatch(pattern, path.name):
                continue
            if folder == "life_logs":
                try:
                    date.fromisoformat(path.stem)
                except ValueError:
                    continue
            paths.append(path)
    for path in paths:
        if safe_path(home, path) and path.is_file() and path.stat().st_nlink == 1:
            files[path.relative_to(home).as_posix()] = path.read_bytes()
    return files


def remove_old_tasks(folder):
    """Manual only. Drop archived handoffs one verified archive at a time."""
    changed = 0
    target = "team_private/last.bin"
    if folder.is_symlink() or folder.is_junction():
        raise OSError("备份文件夹是链接")
    with BUSY:
        for path, _, _ in copies(folder):
            if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                continue
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
                if target not in names:
                    continue
                if len(names) != len(set(names)) or sum(x.file_size for x in archive.infolist()) > 128*1024**2:
                    raise OSError("备份过大或含重名条目")
                files = {name: archive.read(name) for name in names if name != target}
            write(path, files)
            changed += 1
    return changed


def copies(to):
    """已有的备份，新的在前：(路径, 日期, 是不是手动)。别的文件一概不认。"""
    found = [(p, m[1], bool(m[2])) for p in Path(to).glob("存档-*.zip") if (m := NAME.fullmatch(p.name))] if to and Path(to).is_dir() else []
    return sorted(found, key=lambda c: c[0].name, reverse=True)


def write(path, files):
    """写完读回来核对一遍再改名，半截的文件不会冒充备份。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as z:
        for name, body in files.items():
            z.writestr(name, body)
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as tmp:
        part = Path(tmp.name)
    try:
        part.write_bytes(data.getvalue())
        with zipfile.ZipFile(part) as z:
            if {n: z.read(n) for n in z.namelist()} != files:
                raise OSError("写出来的备份和存档对不上")
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)


def prune(to):
    """只删自己写的旧备份。"""
    auto = [c for c in copies(to) if not c[2]]
    first = {day[:6]: p for p, day, _ in auto}  # 新的在前，最后留下的就是当月最早那份
    for p, _, _ in [c for c in auto[DAYS:] if c[0] not in first.values()] + [c for c in copies(to) if c[2]][BY_HAND:]:
        try:
            p.unlink(missing_ok=True)
        except OSError:  # 主人正开着那一份。新的已经写好，旧的下次再删
            pass


def save(home, to, stamp, state=None, wait=False):
    """读在这里做，压缩和写盘交给后台。state 记下结果，给窗口看。"""
    state = {} if state is None else state

    def work(files):
        try:
            with BUSY:
                write(to / f"存档-{stamp}.zip", files)
                prune(to)
            state.update(error="", at=time.time())
        except (OSError, zipfile.BadZipFile) as e:
            state.update(error=str(e))
        state["busy"] = False
    state["busy"] = True
    try:
        files = collect(home)
    except OSError as e:
        state.update(busy=False, error=str(e))
        return state
    t = threading.Thread(target=work, args=(files,), name="HutBackup", daemon=True)
    t.start()
    if wait:
        t.join()
    return state


STATE = {}


def morning(home, now=None):
    """小屋启动、还没改写任何存档时调用。今天已经有一份就不再写。"""
    to, day = shelf(home), time.strftime("%Y%m%d", time.localtime(now))
    if to and not (to / f"存档-{day}.zip").exists():
        save(home, to, day, STATE)


class Keeper(Part):
    key, label = "keep", "存档备份"

    def __init__(self, app):
        super().__init__(app)
        self.day, self.shown = time.strftime("%Y%m%d"), None
        self.tries = self.again = 0

    def tick(self, now):
        day = time.strftime("%Y%m%d", time.localtime(now))
        if day != self.day and not STATE.get("busy"):  # 小屋一直开着，过了零点也要留一份
            self.day, self.tries, self.again = day, 0, 0
            morning(self.a.home, now)
        elif not STATE.get("error"):
            self.again = 0
        elif self.retrying() and not STATE.get("busy"):
            if not self.again or self.again - now > LATER:  # 刚失败，或者电脑时钟往回调过
                self.again = now + LATER
            elif now >= self.again:
                self.tries, self.again = self.tries + 1, 0
                morning(self.a.home, now)
        seen = STATE.get("busy"), STATE.get("at"), STATE.get("error")
        if seen != self.shown:
            self.shown = seen
            self.redraw()

    def retrying(self):
        """今天那份还缺着，也还没试够。手动那份没写成不归这里管。"""
        to = shelf(self.a.home)
        return bool(to) and self.tries < TRIES and not (to / f"存档-{self.day}.zip").exists()

    def news(self, now):
        if STATE.get("error") and not self.retrying():
            return "备份", "#ffad9a", self.open, "今天的存档没备份成功，点开看原因", False

    def by_hand(self):
        to = shelf(self.a.home)
        if to and not STATE.get("busy"):
            save(self.a.home, to, time.strftime("%Y%m%d-%H%M%S"), STATE)

    def older(self):
        """升级前留下的整套旧版本，新的在前。"""
        to = shelf(self.a.home)
        return sorted(to.parent.glob("回退点-*/退回这一版.cmd"), reverse=True) if to else []

    def open(self, spot=""):
        from src.ui.keep_ui import Safe
        self.show(lambda: Safe(self))