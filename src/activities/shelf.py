"""成果书架：每次团队协作写成一本书，加密存在本机。"""
import re
import threading
import time
from pathlib import Path

from src.art import art
from src.i18n import audit_words
from src.ui import pocket
from src.team import team_bridge as bridge
from src.team import team_check as check
from src.ui.chat_ui import GOLD
from src.core.nook import Part
from src.usage.records import log
from src.core.cottage import sha256
from src.team.team_bridge import LABEL, Stopped

KIND = {"": "协作", "research": "文献", "debate": "辩论", "quiz": "抽问题", "own": "自己放的"}
OWN_LIMIT = 300000  # 自己放的书最多这么多字，再长翻起来会卡
FRESH = 24 * 3600   # 新书一直没人看，过一天也不再提


def ident(ticket):
    """同一单续接多少次都是同一本。第一次调用的时间从不改变。"""
    first = ticket.usage[0].get("at", "") if ticket.usage else ""
    return sha256(f"{first}|{ticket.task}".encode()).hexdigest()[:12]


def heading(text, limit=30, short=False):
    line = next((s.strip(" #*>\t") for s in str(text).splitlines() if s.strip(" #*>\t")), "没有名字")
    line = re.split(r"[。！？!?；;]", line)[0] or line
    first = re.split(r"[，,]", line)[0]
    if short and len(first) >= 6:  # 任务里逗号后面多半是要求，不是名字
        line = first
    return line[:limit]


def about(ticket):
    """抽问单出的是哪本书的题。书名写在任务里，没有就用资料名。"""
    m = re.search(r"《(.{1,60}?)》", ticket.task)
    return (m[1] if m else heading(ticket.names[0].rsplit(".", 1)[0]) if ticket.names else heading(ticket.task, short=True))[:24] + " · 抽问题"


def bind(ticket, at=None):
    """把做完的一单装订成书。资料原文不进书架。"""
    t = ticket
    kind = t.kind or ("research" if t.query else "")
    title = about(t) if kind == "quiz" else heading(t.task, short=True)
    audit = t.audit()
    return dict(v=1, id=ident(t), at=t.usage[-1]["at"] if t.usage else at or time.time(), kind=kind, title=title, task=t.task, lead=t.lead,
                query=t.query, names=t.names, replies=dict(t.replies), final=t.final, usage=list(t.usage), check=audit.issues, audit=audit.text(),
                repairs=list(t.repairs))


def questions(book):
    r = book["replies"]
    return (book.get("repairs") or [r["quiz"]])[-1] + "\n\n" + r.get("probe", "")


def product(book):
    """「成品」页：[(小标题, 正文)…]，拿来就能用的放前面。"""
    if book["kind"] == "own":
        return [("", book["text"])]
    r, lead = book["replies"], LABEL.get(book["lead"], "")
    if book.get("repairs") and book["kind"] != "quiz":
        return [(f"Claude · 验收返工 {len(book['repairs'])}", book["repairs"][-1])]
    if book["kind"] == "research":
        rows = [(f"{lead} · 主笔稿", r.get("draft")), ("Gemini · 汇报", r.get("summary"))]
        if not r.get("draft"):
            rows.append(("Claude · 检索结果", r.get("search")))
    elif book["kind"] == "debate":
        rows = [("Muse · 辩论总结", r.get("judge"))]
    elif book["kind"] == "quiz":
        from src.life import cards
        rows = [("", "\n\n".join(f"{i}. {c['q']}\n答：{c['a']}" + (f"\n出处：{c['src']}" if c["src"] else "") + (f"\n追问：{c['ask']}" if c["ask"] else "")
                                 + (f"\nCodex 提醒：{c['doubt']}" if c["doubt"] else "")
                                 for i, c in enumerate(cards.lines(questions(book)), 1)))]
    else:
        name = "修订稿" if r.get("revise") else "主笔稿"
        body, note = check.split_note(r.get("report", ""))
        rows = [("Muse · 汇报", body or note), (f"{lead} · {name}", r.get("revise") or r.get("draft")), ("Muse · 附注", body and note)]
    return [(h, s) for h, s in rows if s]


def finished(book, say=str):
    """say 把小标题换成界面语言，正文不动。"""
    return "\n\n".join((f"【{say(h)}】\n" if h else "") + s for h, s in product(book))


def steps(book, say=str):
    """「每一步」页：原文照登，只有小标题跟着界面语言。"""
    if book["kind"] == "own":
        return say("这本是你自己放进来的，没有协作过程。")
    from src.team.team import Ticket
    t = Ticket.__new__(Ticket)  # 只借它的分工表，不重放校验
    t.lead = book["lead"]
    from src.team.team import STEPS
    out = [say("任务") + "\n" + book["task"]]
    if book["query"]:
        out.append(say("公开检索词") + " · " + book["query"])
    if book["names"]:
        out.append("\n".join(f"S{i} · {s}" for i, s in enumerate(book["names"], 1)))
    out.extend(f"{LABEL[t.who(k)]} · {say(STEPS[k])}\n{v}" for k, v in book["replies"].items() if k in STEPS)
    out.extend(say(f"Claude · 验收返工 {i}") + f"\n{s}" for i, s in enumerate(book.get("repairs", []), 1))
    return "\n\n".join(out)


def source(book):
    """给抽问用的文字。定稿和汇报都看，题库书看原始问答行。"""
    if book["kind"] == "quiz":
        return questions(book)
    return "\n\n".join(s for _, s in product(book))


def handout(book, task):
    """出题时发给 Claude 和 Codex 的那部分：(资料名, {谁: 正文})。书里已有的 S 编号照旧。"""
    from src.team import team_sources
    if book["kind"] != "own":
        text = source(book)
        return book["names"] or [book["title"]], {"claude": text[:12000], "gpt": text[:2400]}
    parts = re.split(r"(?m)^【(第 .+? 页)】$", book["text"])
    rows = [("正文", parts[0])] + list(zip(parts[1::2], parts[2::2]))
    items = [(book["title"], [(a, b) for a, b in rows if b.strip()], "")]
    # 放得下就按原来的顺序整份给，太长才挑和重点相关的段落
    return [book["title"]], {"claude": team_sources.select(items, task, 0 if len(book["text"]) < 9000 else 12000),
                             "gpt": team_sources.select(items, task, 2400)}


def reminder(code, text):
    mark = dict(en="Note: ", ja="注意：", ko="알림: ", es="Aviso: ", fr="Rappel : ", de="Hinweis: ").get(code, "提醒：")
    return mark + audit_words.tell(code, text)


def acceptance(book, code="zh"):
    if book.get("audit"):
        return audit_words.tell(code, book["audit"])
    return audit_words.tell(code, "旧版未保存逐项验收结果。\n\n" + ("\n".join(book.get("check", [])) or "没有旧提醒，请对照任务自行核对。"))


def markdown(book, whole=False, say=str, code="zh"):
    from src.ui.wharf import london
    out = [f"# {book['title']}", f"> {say(KIND[book['kind']])} · {london(book['at']).strftime('%Y-%m-%d')}"]
    if not book.get("audit"):
        out += ["> " + reminder(code, s) for s in book.get("check", [])]
    if whole:
        body = steps(book, say)
    else:
        body = "\n\n".join((f"## {say(h)}\n\n" if h else "") + s for h, s in product(book))
        if book.get("names"):
            body += f"\n\n## {say('用到的资料')}\n\n" + "\n".join(f"- S{i} {s}" for i, s in enumerate(book["names"], 1))
    if book.get("audit"):
        body += f"\n\n## {say('成果验收')}\n\n" + audit_words.tell(code, book["audit"])
    return "\n".join(out) + "\n\n" + body + "\n"


def valid(b):
    """坏一本只丢一本。"""
    try:
        if not (re.fullmatch("[0-9a-f]{12}", b["id"]) and b["kind"] in KIND and isinstance(b["title"], str) and b["title"]
                and type(b["at"]) in (int, float)):
            return False
        if b["kind"] == "own":
            return isinstance(b["text"], str) and bool(b["text"])
        return (all(isinstance(b[k], str) for k in ("task", "lead", "query")) and all(isinstance(b[k], list) for k in ("names", "usage", "check"))
                and all(isinstance(r, dict) for r in b["usage"]) and all(isinstance(s, str) for s in b["names"] + b["check"])
                and isinstance(b.get("audit", ""), str) and isinstance(b["replies"], dict)
                and isinstance(b.get("repairs", []), list) and all(isinstance(s, str) and s.strip() for s in b.get("repairs", []))
                and all(isinstance(s, str) for s in b["replies"].values()) and bool(product(b)))
    except (KeyError, TypeError, AttributeError):
        return False


class Library:
    """磁盘上的书。每本一个加密文件，全部读进内存后翻页和搜索都不再碰磁盘。"""

    def __init__(self, home):
        self.home, self.folder = home, Path(home) / "team_private" / "books"
        self.books, self.bad, self.deleted, self.fresh = {}, 0, [], []
        for path in sorted(self.folder.glob("*.bin")) if self.folder.is_dir() else ():
            if not re.fullmatch("[0-9a-f]{12}", path.stem):
                continue
            try:
                book = bridge.unseal(path)
                if not valid(book) or book["id"] != path.stem:
                    raise ValueError("内容不完整")
                self.books[book["id"]] = book
            except Exception as e:  # 换过 Windows 账户、写坏了……跳过它，别的书照常看
                self.bad += 1
                log(home, f"书架里的 {path.name} 打不开：{type(e).__name__}")
        try:
            note = bridge.unseal(self.folder / "shelf.bin")
            self.deleted = [s for s in note["deleted"] if isinstance(s, str)]
            self.fresh = [r for r in note["fresh"] if isinstance(r, list) and len(r) == 2 and isinstance(r[1], (int, float))]
        except Exception:
            pass

    def note(self):
        bridge.seal(self.folder / "shelf.bin", dict(deleted=self.deleted[-500:], fresh=self.fresh))

    def list(self, word=""):
        rows = sorted(self.books.values(), key=lambda b: -b["at"])
        word = word.casefold().split()
        return [b for b in rows if all(w in self.text(b) for w in word)] if word else rows

    @staticmethod
    def text(b):
        return "\n".join([b["title"], b.get("task", ""), b.get("query", ""), b.get("text", ""), *b.get("names", []),
                          *b.get("replies", {}).values(), *b.get("repairs", [])]).casefold()

    def save(self, book):
        bridge.seal(self.folder / (book["id"] + ".bin"), book)
        self.books[book["id"]] = book

    def shelve(self, ticket, now, back=False):
        """收一单。重复收是同一本，主人改过的名字不动。back 是从上次交接里补收，删过的不再回来。"""
        key = ident(ticket)
        if ticket.next or (back or ticket.repairs) and key in self.deleted:
            return None
        if back and key in self.books:
            # 最近一单还保留着摘录，可以在内存中补验旧书，不改写旧存档。
            book = self.books[key]
            if 'audit' not in book and book.get('replies') == ticket.replies:
                audit = ticket.audit()
                book.update(audit=audit.text(), check=audit.issues)
            return None
        book, old = bind(ticket, now), self.books.get(key)
        if old and old.get("named"):
            book.update(title=old["title"], named=True)
        self.save(book)
        self.fresh = [r for r in self.fresh if r[0] != key] + [[key, now]]
        self.note()
        return book

    def own(self, title, text, now):
        text = text.replace("\r\n", "\n").strip()
        if not text:
            raise Stopped("还没有内容，先粘贴或选一个文件。")
        if len(text) > OWN_LIMIT:
            raise Stopped(f"这份有 {len(text)} 字，超过 30 万字，请拆开再放。")
        title = heading(title, 40) if title else heading(text)
        book = dict(v=1, id=sha256(f"{now}|{title}|{text}".encode()).hexdigest()[:12], at=now, kind="own", title=title, text=text)
        self.save(book)
        return book

    def rename(self, key, title):
        self.save(dict(self.books[key], title=heading(title, 40), named=True))

    def remove(self, key):
        if key not in self.deleted:
            self.deleted.append(key)
        self.fresh = [r for r in self.fresh if r[0] != key]
        self.note()  # 先记下删过，免得下次又从交接里收回来
        (self.folder / (key + ".bin")).unlink(missing_ok=True)
        self.books.pop(key, None)

    def seen(self):
        """看过就不再提。返回刚才还算新的那几本。"""
        new, self.fresh = [r[0] for r in self.fresh], []
        if new:
            self.note()
        return new


def read_text(path):
    path = Path(path)
    if path.stat().st_size > 4 * 1024 ** 2:
        raise Stopped("文件超过 4 MB，请拆开再放。")
    raw = path.read_bytes()
    for code in (("utf-16",) if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else ("utf-8-sig", "gb18030")):
        try:
            text = raw.decode(code)
        except UnicodeDecodeError:
            continue
        if "\0" not in text:
            return text
    raise Stopped("认不出这个文件的文字，请另存为 UTF-8 再试。")


def spines(n):
    """盖在 Claude 书架上的烫金书脊，尺寸和原来那排书对齐。"""
    p = art.Pixels(23, 12)
    for i, c in enumerate(("#7d2f45", "#2f4b7a", "#2e6351", "#6a3f7d", "#8a4a2b", "#35506b")[:n]):
        x, y = 4 * i, i % 3
        p.rect(x, y, 3, 12 - y, "#f2c45e")
        p.rect(x, y + 1, 3, 10 - y, c)
        p.rect(x, y + 4, 3, 1, "#ffe08a")
        p.rect(x, 8, 3, 1, "#ffe08a")
        p.rect(x + 1, y + 1, 1, 1, "#fff6cf")
    return p


class Shelf(Part):
    key, label = "shelf", "成果书架"
    spots = (("shelf", 26, 12, 29, 17, "成果书架"),)

    def __init__(self, app):
        super().__init__(app)
        self.lib = self.job = None

    def tick(self, now):
        if self.lib is None:
            self.load(now)
        if self.job and not self.job["work"].is_alive():
            job, self.job = self.job, None
            if not job["stop"].is_set():
                job["then"](job.get("result"), job.get("error", ""))

    def load(self, now):
        self.lib = Library(self.a.home)
        path = Path(self.a.home) / "team_private" / "last.bin"
        if not path.exists():
            return
        try:  # 书架装好之前做完的那一单也收进来
            from src.team.team import Ticket
            t = Ticket(**bridge.Vault(self.a.home).get("last"))
            self.lib.shelve(t, now if t.usage else path.stat().st_mtime, back=True)
        except Exception as e:
            log(self.a.home, f"上次的团队交接没收进书架：{type(e).__name__}")

    def books(self):
        if self.lib is None:
            self.load(time.time())
        return self.lib

    def receive(self, ticket):
        """团队做完一单时调用。"""
        self.books().shelve(ticket, time.time())
        if self.win and self.win.alive():  # 书架正开着，直接出现在书单里
            self.win.arrived()

    def recent(self, since):
        """周报用：这段时间上架的书 [(时间, 类型, 书名)…]。"""
        return [(b["at"], KIND[b["kind"]], b["title"]) for b in self.books().list() if b["at"] >= since]

    def items(self, now):
        n = min(6, len(self.lib.books)) if self.lib else 0
        return [("shelf", n, lambda: spines(n), 28, 15, "study")] if n else ()

    def news(self, now):
        if not self.lib or self.win or pocket.reminder(self.a, now):  # 快到点的约定先说
            return None
        rows = [r for r in self.lib.fresh if now - r[1] < FRESH and r[0] in self.lib.books]
        if not rows:
            return None
        word = "有新书上架，点开看看" if self.a.settings.get("private") else f"新书上架《{self.lib.books[rows[-1][0]]['title'][:16]}》"
        return "书架", GOLD, lambda: self.open(book=rows[-1][0]), word, False

    def open(self, spot="", book=None):
        from src.activities.shelf_ui import ShelfSheet
        self.books()
        win = self.show(lambda: ShelfSheet(self))
        win.arrived(book)

    def read(self, path, pages, then):
        """PDF 在后台线程里提取，做完由 tick 交回界面。"""
        from src.team import team_sources
        job = dict(stop=threading.Event(), then=then)

        def work():
            try:
                name, rows, note = team_sources.read_pdf(path, pages, "", job["stop"])
                job["result"] = name, "\n\n".join(f"【{label}】\n{text}" for label, text in rows), note
            except Stopped as e:
                job["error"] = str(e)
            except Exception:
                job["error"] = "PDF 读取失败，请检查文件。"
        job["work"] = threading.Thread(target=work, daemon=True, name="HutShelf")
        self.job = job
        job["work"].start()

    @staticmethod
    def handout(book, task):
        return handout(book, task)

    def halt(self):
        if self.job:
            self.job["stop"].set()
            self.job = None

    def close(self):
        self.halt()
