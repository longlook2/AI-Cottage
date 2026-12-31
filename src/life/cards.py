"""问答卡：从文字里拆出来，记住对错，按间隔排下次复习。只在本机算，不调用模型。"""
import re
from datetime import date, timedelta

from src.team import team_bridge as bridge
from src.team import team_check as check
from src.core.cottage import sha256
from src.ui.wharf import london

DAYS = (1, 3, 7, 14, 30)  # 连续记住第几次，隔几天再问
GOOD, SOSO, FORGOT = "记得", "模糊", "忘了"

KEYS = {"问题": "q", "题": "q", "问": "q", "Q": "q", "答案": "a", "答": "a", "A": "a", "出处": "src", "据": "src",
        "追问": "ask", "追": "ask", "疑": "doubt"}
LINE = re.compile(r"^[\s>*#•-]*(?:\d{1,2}\s*[.、)）]\s*)?[*]*(问题|题|问|Q|答案|答|A|出处|据|追问|追|疑)"
                  r"(?:\s*(\d{1,2})\s*[*]*\s*[|｜:：.、]|\s*[*]*\s*[|｜:：])[*]*\s*(.*?)\s*$")
TERM = re.compile(r"^(\s*)(?:[-*+•]|\d{1,2}[.、)）])?\s*\*\*\s*(.+?)\s*\*\*\s*(.*)$")
PLAIN = re.compile(r"^(\s*)(?:[-*+•]|\d{1,2}[.、)）])\s*([^\s:：，。？?！!*][^:：，。？?！!*]{0,15})\s*[:：]\s*(\S.*)$")
PAGE = re.compile(r"^【(第 .+? 页)】$")
# 这些加粗的小标题不是概念，拆成卡没法答
PLACE = re.compile(r"来源|出处|限制|说明|备注|附注|注意|提示|链接|结论|总结|小结|摘要|分工|参考|待核实|待确认|下一步|目标|标题|题目|背景|其他|示例|例子|核心|要点|"
                   r"(?:题|答|据|追|疑)\s*\d*|第.{1,4}[章节部分页]|\d+")


def clean(s):
    s = re.sub(r"\*\*|`|^#+\s*", "", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def groups(text):
    """按行归组。模型爱加粗、加列表符号，都认；坏了一行只丢那一题。"""
    out, now, last = [], None, ""
    byno = {}
    for raw in text.splitlines():
        m = LINE.match(raw)
        if not m:
            if not raw.strip() or raw.lstrip().startswith(("#", "```")) or raw.startswith("**") and TERM.match(raw):  # 顶格的加粗词条是下一张卡
                last = ""
            elif last == "a":  # 答案可以写好几行
                now["a"] += "\n" + clean(raw)
            continue
        key, no, body = KEYS[m[1]], m[2], clean(m[3])
        if key == "q":
            old = byno.get(no) if no else None
            now = old if old is not None and not old["q"] else dict(q="", a="", src="", ask="", doubt="")
            if now is not old:
                out.append(now)
            if no:
                byno[no] = now
        elif no:
            now = byno.get(no)
            if now is None:
                now = byno[no] = dict(q="", a="", src="", ask="", doubt="")
                out.append(now)
        elif now is None:
            continue
        if not now[key]:
            now[key], last = body, key
    return out


def lines(text):
    """「题1｜」「答1｜」「据1｜」「追1｜」，或者「问：」「答：」。题和答都有才算一张。"""
    return [g for g in groups(text) if g["q"] and g["a"]]


def broken(text):
    return sum(bool(g["q"]) != bool(g["a"]) for g in groups(text))


def terms(text):
    """「**词**：解释」。加粗的词当题面，后面的话当答案，缩进的下级条目也算进来。"""
    rows, page, out, at = text.splitlines(), "", [], 0

    def tail(i, depth):
        more = []
        for raw in rows[i:]:
            if not raw.strip() or len(raw) - len(raw.lstrip()) <= depth or LINE.match(raw):
                break
            more.append(clean(re.sub(r"^\s*[-*+•]\s+", "· ", raw)))
        return more

    for i, raw in enumerate(rows):
        if m := PAGE.match(raw.strip()):
            page = m[1]
            continue
        m = TERM.match(raw)
        if not m or LINE.match(raw):
            continue
        word, rest = m[2], m[3]
        if word[-1] in ":：":
            word = word[:-1]
        elif re.match(r"[:：]|[-–—]{1,2}\s", rest):
            rest = re.sub(r"^(?:[:：]|[-–—]{1,2})\s*", "", rest)
        else:
            continue
        out.append(term(clean(word), "\n".join(filter(None, [clean(rest), *tail(i + 1, len(m[1]))])), page))
    out = [c for c in out if c]
    if not out:  # 自己记的笔记常常不加粗，至少两条才当成词表
        page = ""
        for i, raw in enumerate(rows):
            if m := PAGE.match(raw.strip()):
                page = m[1]
            elif (m := PLAIN.match(raw)) and not LINE.match(raw):
                out.append(term(clean(m[2]), "\n".join([clean(m[3]), *tail(i + 1, len(m[1]))]), page))
        out = [c for c in out if c]
        out = out if len(out) > 1 else []
    return out


def term(word, answer, page):
    bare = re.sub(r"https?://\S+|\s", "", answer)
    if not 1 < len(word) <= 40 or len(bare) < 4 or PLACE.fullmatch(word):
        return None
    ask = word if word[-1] in "？?" else f"「{word}」讲的是什么？"
    return dict(q=ask, a=answer, src="；".join(check.cites(answer)[:3]) or page, ask="", doubt="")


def split(text):
    """一段文字里能拆出的全部卡片，题面相同的只留一张。"""
    text = "\n".join(s[:2000] for s in text.splitlines())  # 一行再长也只看开头，免得拆卡时卡住
    seen, out = set(), []
    for c in lines(text) + terms(text):
        c = {k: v[:1200 if k == "a" else 240].strip() for k, v in c.items()}
        if c["q"] not in seen:
            seen.add(c["q"])
            out.append(c)
    return out


def mark(book, q):
    return f"{book}-{sha256(q.encode()).hexdigest()[:8]}"


def day(now):
    return london(now).date().isoformat()


def later(today, n):
    return (date.fromisoformat(today) + timedelta(days=n)).isoformat()


def rate(card, result, today):
    """自评一次。同一天反复点「记得」不会把日子越推越远。"""
    card["seen"] += 1
    if result == GOOD:
        card["stage"] = max(1, card["stage"]) if card["last"] == today else min(card["stage"] + 1, len(DAYS))
        card["due"] = later(today, DAYS[card["stage"] - 1])
    else:
        card["stage"] = 0 if result == FORGOT else max(0, card["stage"] - 1)
        card["wrong"] += result == FORGOT
        card["due"] = later(today, 1)
    card["last"], card["res"] = today, result


TEXTS, NUMBERS = ("book", "title", "q", "a", "src", "ask", "doubt", "last", "due", "res"), ("seen", "wrong", "stage")


def valid(c):
    try:
        if c["due"]:
            date.fromisoformat(c["due"])
        return (all(isinstance(c[k], str) for k in TEXTS) and all(type(c[k]) is int and c[k] >= 0 for k in NUMBERS)
                and c["stage"] <= len(DAYS) and bool(c["q"] and c["a"]))
    except (KeyError, TypeError, ValueError):
        return False


class Deck:
    """练过的卡和收到的题。和书放在一起，同样加密。"""

    def __init__(self, folder):
        self.path, self.cards, self.log, self.told, self.version = folder / "quiz.bin", {}, [], "", 0
        self.error, self.stuck = "", False
        if not self.path.exists():
            return
        try:
            raw = bridge.unseal(self.path)
            self.cards = {k: c for k, c in raw["cards"].items() if valid(c)}
            self.log = [r for r in raw.get("log", []) if isinstance(r, list) and len(r) == 3 and isinstance(r[0], (int, float))][-600:]
            self.told = raw.get("told", "")
        except Exception:  # 换过 Windows 账户或文件坏了。旧文件留着，从头开始记
            self.error = "以前的抽问记录打不开，已经另存，从今天重新记。"
            self.stuck = True
            try:
                self.set_aside()
            except OSError:
                pass

    def set_aside(self):
        if self.stuck and self.path.exists():
            self.path.replace(self.path.with_name("quiz-打不开.bin"))
        self.stuck = False

    def save(self):
        self.set_aside()  # 旧的还没挪开就不往上盖
        self.version += 1
        bridge.seal(self.path, dict(v=1, cards=self.cards, log=self.log[-600:], told=self.told))

    def blank(self, book, title, c, due=""):
        return dict(c, book=book, title=title, seen=0, wrong=0, stage=0, last="", due=due, res="")

    def add(self, book, title, found, due=""):
        """存进新题。已经练过的只补上出处和追问，记录不动。"""
        for c in found:
            k = mark(book, c["q"])
            old = self.cards.get(k)
            if old:
                old.update({f: c[f] for f in ("a", "src", "ask", "doubt") if c[f]})
            else:
                self.cards[k] = self.blank(book, title, c, due)

    def due(self, today):
        got = [k for k, c in self.cards.items() if c["due"] and c["due"] <= today]
        return sorted(got, key=lambda k: (self.cards[k]["due"], -self.cards[k]["wrong"]))

    def weak(self):
        """忘过，而且还没连着记住三次。"""
        got = [k for k, c in self.cards.items() if c["wrong"] and c["stage"] < 3]
        return sorted(got, key=lambda k: -self.cards[k]["wrong"])

    def forget(self, book):
        for k in [k for k, c in self.cards.items() if c["book"] == book]:
            del self.cards[k]
