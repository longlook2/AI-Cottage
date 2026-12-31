"""小屋周报：Muse 每个周日晚上六点写一页。不调用模型，每个数字和每句话都来自本机记录。存在 weekly.json。"""
from collections import Counter
from datetime import date, timedelta
from itertools import combinations
import os
import zlib

from src.art import crafts_art as pics
from src.ui import pocket
from src.residents import reply
from src.residents.banter import COLORS, NAMES
from src.activities.crafts import NOT_QUOTE, iso
from src.life.moments import TALES
from src.core.nook import Part
from src.residents.promises import VERBS
from src.usage.records import CACHE, NEW, OUT, SLOT, WHO, load_json
from src.ui.wharf import london, moment

KEEP, DAY = 60, 86400
SAY = 600                 # 写好了挂十分钟，没看过第二天再提一次，最多三天
WEEKDAYS = tuple("周" + c for c in "一二三四五六日")
DOING = {**VERBS, "visit": "串门", "chat": "窝在沙发上聊天"}

# 每组挨着轮换，相邻两周不会撞句式。{w} 后面不带空格，见 sp()。
ALL = ("这周小屋聚了 {n} 回，{day}最热闹，有 {m} 回。", "翻了翻日志，这周一共聚了 {n} 次，光{day}就有 {m} 次。",
       "这一周大家碰头 {n} 次，{day}那天占了 {m} 次。", "{n} 场聚会都记下了，{day}最多，{m} 场。")
FEW = ("这周小屋聚了 {n} 回。", "这周不算热闹，聚了 {n} 次。", "这周的聚会一共 {n} 场。")
MOST = ("最常做的是{what}，{k} 回。", "数下来，{what}次数最多，有 {k} 回。", "要说大家爱做什么，{what}排第一，{k} 回。")
PAIR = ("{pair}凑在一起最多，{k} 回。", "最常同场的是{pair}，{k} 回。", "{pair}碰面 {k} 回，比谁都多。", "一起出现最多的是{pair}，{k} 回。")
SEEN = ("{w}露面最勤，{k} 场都在。", "出场最多的是{w}，{k} 场。", "{w}来得最多，一共 {k} 场。")
LEAST = ("话最少的是{w}，一周说了 {k} 句。", "{w}说得最少，{k} 句。", "{w}话不多，这周 {k} 句。")
BYE = ("这周就记到这儿。", "写好了，放进柜子里。", "下周日晚上再写一份。", "好，这一页归档。")


def monday(now):
    day = london(now).date()
    return day - timedelta(day.weekday())


def span(week):
    """这一周从哪一刻到哪一刻，什么时候动笔。按伦敦的钟，换夏令时那周也对。"""
    at = lambda d, clock="": moment((week + timedelta(d)).isoformat() + clock)
    return at(0), at(7), at(6, "T18:00")


def sp(who):
    """名字放进中文里。Muse 写的，说到自己就是「我」。"""
    return "我" if who == "muse" else f" {NAMES[who]} "


def top(counter):
    """并列第一就不说谁最多。"""
    rows = Counter(counter).most_common(2)
    return rows[0] if rows and (len(rows) < 2 or rows[0][1] > rows[1][1]) else None


def tidy(s):
    """句子拼好以后收拾空格。"""
    s = " ".join(s.split())
    for c in "，。、：《":
        s = s.replace(" " + c, c).replace(c + " ", c)
    return s


def hours(m):
    return f"{m} 分钟" if m < 60 else f"{m // 60} 小时" + (f" {m % 60} 分钟" if m % 60 else "")


def pick_quotes(rows, n=3):
    """挑几句有内容的原话，尽量不同的人、不同的场。"""
    try:
        from src.core.hearth import staged  # 把动作念出来的不引
    except ImportError:
        staged = lambda lines: False
    pool, seen = [], set()
    for e in rows:
        for w, s in e["said"]:
            if s in seen or NOT_QUOTE.search(s) or not 8 <= len(s) <= 24 or staged([(w, s)]):
                continue
            seen.add(s)
            score = min(len(s), 16) + 12 * len(set(s)) / len(s) + 4 * bool(e.get("model")) - 5 * s.endswith("？") - 4 * s.startswith(("嗯", "好", "对，", "行"))
            pool.append((score, zlib.crc32(s.encode()), w, s, e))
    pool.sort(key=lambda r: r[:2], reverse=True)
    out = []
    for loose in (0, 1, 2):  # 先要人、场次和活动都不同，不够再放宽
        for r in pool:
            if len(out) < n and r not in out and (loose > 1 or all(r[4] is not o[4] and (r[2] != o[2]) and (loose or r[4]["kind"] != o[4]["kind"]) for o in out)):
                out.append(r)
    return [dict(who=w, text=s, at=e["at"], kind=e["kind"]) for _, _, w, s, e in sorted(out, key=lambda r: r[4]["at"])]


def shows(app, start, end):
    """连载看到哪。剧场的记录换过写法，认得出多少算多少。"""
    part = app.nook.get("theatre")
    log = getattr(part, "log", None)
    if log is None:
        data = load_json(os.path.join(app.home, "theatre.json"))
        log = data.get("log") if isinstance(data, dict) else None
    best = None
    for r in log if isinstance(log, list) else ():
        if isinstance(r, dict) and reply.stamp(r.get("at")) and start <= r["at"] < end and type(r.get("ep")) is int and not r.get("replay") and (best is None or r["at"] > best["at"]):
            best = r
    if not best:
        return ""
    name = str(best.get("series") or best.get("play") or "")
    try:
        from src.activities.plays import PLAYS
        name = PLAYS[name].name
    except (ImportError, KeyError, AttributeError):
        name = name if any("一" <= c <= "鿿" for c in name) else ""
    return (f"《{name[:16]}》" if name else "短剧") + f"看到第 {best['ep']} 集"


def usage(app, start, end):
    """每天用了多少，按 {谁: 七天}。只画走势，不折成额度百分比。"""
    out = {}
    for who in WHO:
        days = [0] * 7
        for k, cell in app.records.slots[who].items():
            if start <= k * SLOT < end:
                days[(london(k * SLOT).date() - london(start).date()).days] += cell[NEW] + cell[OUT] + cell[CACHE]  # 和大窗的用量图同一种算法
        if any(days):
            out[who] = days
    return out


def compose(app, week, now, old=None):
    """写一页。什么都没发生就不写。old 是周日晚上先写好的那份，周一零点后补齐数字，原话不换。"""
    (start, end, _), n = span(week), week.toordinal() // 7
    rows = [e for i in range(7) for e in reversed(app.social.diary.get((week + timedelta(i)).isoformat()))
            if e.get("event") in ("chat", "invite", "done") and not e.get("cut") and start <= e["at"] < end]
    days, here, words = [0] * 7, dict.fromkeys(NAMES, 0), dict.fromkeys(NAMES, 0)
    pairs, kinds = Counter(), Counter(e["kind"] for e in rows)
    for e in rows:
        days[(london(e["at"]).date() - week).days] += 1
        pairs.update(combinations([k for k in NAMES if k in e["cast"]], 2))
        for k in set(e["cast"]):
            here[k] += 1
        for w, _ in e["said"]:
            words[w] += 1
    intro = []
    say = lambda options, **kw: intro.append(options[(n + len(intro)) % len(options)].format(**kw))
    if rows:
        best = top({i: k for i, k in enumerate(days) if k})
        if best and best[1] > 1 and best[1] < len(rows):
            say(ALL, n=len(rows), day=WEEKDAYS[best[0]], m=best[1])
        else:
            say(FEW, n=len(rows))
        if (one := top(kinds)) and one[1] > 1 and len(kinds) > 1:
            say(MOST, what=DOING[one[0]], k=one[1])
        if (one := top(pairs)) and one[1] > 1:
            a, b = sorted(one[0], key=lambda k: k == "muse")
            say(PAIR, pair=sp(a) + "和" + sp(b), k=one[1])
        if (one := top(here)) and one[1] > 1:
            say(SEEN, w=sp(one[0]), k=one[1])
        talk = {k: -v for k, v in words.items() if v}
        if len(talk) > 1 and (one := top(talk)):
            say(LEAST, w=sp(one[0]), k=-one[1])
    notes = []
    note = lambda tag, text, private=None: text and notes.append([tag, text, text if private is None else private])
    log = app.moments.log
    met = [k for k, _, at in log if start <= at < end]
    if met:
        whole = len(log) < 30 or log[-1][2] < start  # 奇遇只留最近三十条，不全就不报总数
        note("奇遇", (f"{len(met)} 回，" if whole else "") + f"最近是{TALES[met[0]].name}")
    note("剧场", shows(app, start, end))
    nook = app.nook
    if part := nook.get("crafts"):
        w = part.week(start, end)
        if w["finished"]:
            note("拼图", "拼完了" + "".join(f"《{s}》" for s in w["finished"]))
        elif w["parties"]:
            note("拼图", f"拼了 {w['parties']} 场，{w['board']}到 {w['got']} / {pics.PIECES} 块")
        if w["mint"]:
            note("薄荷", f"采了 {w['cuts']} 次泡茶，剪回去再长" if w["cuts"] else f"第 {w['age']} 天，{w['mint']}")
        if w["photos"]:
            note("合照", f"拍了 {w['photos']} 张，在相册里")
    if (part := nook.get("focus")) and (m := part.minutes(start, end)):
        note("陪读", "陪你看了 " + hours(m))
    if part := nook.get("quiz"):
        a, b = part.recent(start), part.recent(end)
        if a[0] > b[0]:
            note("抽问", f"练了 {a[0] - b[0]} 张卡，记得 {a[1] - b[1]} 张")
    if part := nook.get("shelf"):
        books = [r[2] for r in part.recent(start) if r[0] < end]
        if books:
            note("书架", f"新到 {len(books)} 本：" + "".join(f"《{s[:18]}》" for s in books[:2]), f"新到 {len(books)} 本")
    if part := nook.get("notes"):
        k = sum(r.get("by") == "owner" and start <= r["at"] < end for r in part.notes)
        note("便条", f"你贴了 {k} 张" if k else "")
    if not rows and all(t == "薄荷" for t, *_ in notes):
        return None
    ahead = [[r["at"], r["kind"], r["title"], bool(r["timed"])] for r in app.agenda.items if r["kind"] in ("课程", "截止") and r["at"] is not None and end <= r["at"] < end + 7 * DAY]
    used = usage(app, start, end)
    page = dict(week=week.isoformat(), made=int(now), final=now >= end, phase=app.house.term if start <= now < end else "", count=len(rows), here=here, words=words,
                intro=tidy("".join(intro)), quotes=pick_quotes(rows), notes=[[t, tidy(a), tidy(b)] for t, a, b in notes], usage=used,
                ahead=sorted(ahead)[:40], bye=BYE[n % len(BYE)])
    if old:
        page.update(made=old["made"], phase=old["phase"], quotes=old["quotes"] or page["quotes"], ahead=old["ahead"] or page["ahead"])
        for who, d in old["usage"].items():  # 隔了很久才补，早的用量已经清掉了
            if sum(d) > sum(used.get(who, ())):
                used[who] = d
    return page


def valid(r):
    """坏一份只丢一份。"""
    count = lambda v: type(v) is int and v >= 0
    try:
        return (iso(r["week"]) is not None and iso(r["week"]).weekday() == 0 and reply.stamp(r["made"]) and isinstance(r["final"], bool) and count(r["count"])
                and all(isinstance(r[k], str) for k in ("phase", "intro", "bye")) and all(count(r[k][w]) for k in ("here", "words") for w in NAMES)
                and isinstance(r["quotes"], list) and all(q["who"] in NAMES and isinstance(q["text"], str) and reply.stamp(q["at"]) and q["kind"] in DOING for q in r["quotes"])
                and isinstance(r["notes"], list) and all(len(t) == 3 and all(isinstance(s, str) for s in t) for t in r["notes"])
                and isinstance(r["usage"], dict) and all(w in WHO and len(d) == 7 and all(isinstance(v, (int, float)) and v >= 0 for v in d) for w, d in r["usage"].items())
                and isinstance(r["ahead"], list) and all(reply.stamp(t[0]) and isinstance(t[1], str) and isinstance(t[2], str) and len(t) == 4 for t in r["ahead"]))
    except (KeyError, TypeError, ValueError, IndexError):
        return False


def clock(at, timed=True):
    t = london(at)
    return WEEKDAYS[t.weekday()] + (t.strftime(" %H:%M") if timed else "")


def ahead(r, private):
    """下周有什么：[一行话…]。"""
    out = []
    lessons = [t for t in r["ahead"] if t[1] == "课程"]
    if lessons:
        at, _, title, timed = lessons[0]
        out.append(f"{len(lessons)} 节课，第一节是{clock(at, timed)}" + ("" if private else f" 的 {title}"))
    for at, kind, title, timed in [t for t in r["ahead"] if t[1] == "截止"][:3]:
        out.append(f"{clock(at, timed)} 截止" + ("" if private else f"：{title}"))
    return out


def dates(r):
    a = iso(r["week"])
    b = a + timedelta(6)
    return f"{a.month} 月 {a.day} 日 – " + (f"{b.month} 月 " if b.month != a.month else "") + f"{b.day} 日"


def plain(r, private=False, days=""):
    """复制出去的文字。days 是换好语言的日期。"""
    out = [f"小屋周报 · {iso(r['week']).year} 年 {days or dates(r)}", r["intro"]]
    if r["count"]:
        out.append("\n".join(f"{NAMES[k]}：{r['here'][k]} 场，{r['words'][k]} 句" for k in NAMES if r["here"][k]))
    out.append("\n".join(f"「{q['text']}」 {NAMES[q['who']]}，{clock(q['at'])}，{DOING[q['kind']]}" for q in r["quotes"]))
    out.append("\n".join(f"{t}：{b if private else a}" for t, a, b in r["notes"]))
    rows = ahead(r, private)
    out.append("下周：" + "；".join(rows) if rows else "")
    return "\n\n".join(s for s in out if s) + f"\n\n{r['bye']}\nMuse"


class Weekly(Part):
    key, label = "weekly", "小屋周报"
    spots = (("weekly", 350, 35, 12, 41, "小屋周报"),)

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "weekly.json")
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        raw = data.get("reports")
        self.reports = sorted({r["week"]: r for r in (raw if isinstance(raw, list) else ()) if valid(r)}.values(), key=lambda r: r["week"])[-KEEP:]
        self.read = data["read"] if iso(data.get("read")) else ""
        self.next = self.until = 0
        self.told = self.cache = None
        self.blank = set()  # 过去了又什么都没有的周，不用每十分钟再翻一遍

    def save(self):
        return self.store.save(dict(v=1, reports=self.reports, read=self.read))

    @property
    def unread(self):
        return bool(self.reports) and self.reports[-1]["week"] > self.read

    # ----- 写 -----

    def catch(self, now):
        """到点的都写上。周日晚上写一份，周一零点后把数字补齐。关机错过的，下次开机补。"""
        this = monday(now)
        due = span(this)[2]
        self.next = min(now + 600, due) if due > now else now + 600
        have, new = {r["week"]: r for r in self.reports}, False
        weeks = {this, this - timedelta(7)} | {d - timedelta(d.weekday()) for d in map(iso, self.a.social.diary.dates(now)) if d}
        for week in sorted(weeks)[-KEEP:]:
            _, end, due = span(week)
            old = have.get(week.isoformat())
            if now < due or week in self.blank or old and (old["final"] or now < end):
                continue
            page = compose(self.a, week, now, old)
            if not page and now >= end:
                self.blank.add(week)
            if page or old:
                have[week.isoformat()], new = page or dict(old, final=True), True
        if new:
            self.reports = sorted(have.values(), key=lambda r: r["week"])[-KEEP:]
            self.save()
            self.redraw()

    def draft(self, now):
        """这周写到一半的样子，只给主人先看，不存。"""
        week = monday(now)
        if self.reports and self.reports[-1]["week"] >= week.isoformat() or not self.a.data:
            return None
        key = week, self.a.social.diary.version, int(now // 300)
        if not self.cache or self.cache[0] != key:
            self.cache = key, compose(self.a, week, now)
        return self.cache[1]

    # ----- 每秒 -----

    def tick(self, now):
        if self.store.due(now):
            self.save()
        if self.a.data and (now >= self.next or self.next - now > 900):  # 记录读完了才写，用量才是全的
            self.catch(now)

    def items(self, now):
        return (("weekly", "new", pics.sheet, 351, 50, "office"),) if self.unread else ()

    def news(self, now):
        a = self.a
        if not self.unread or self.win or now - self.reports[-1]["made"] > 3 * DAY or a.root.state() == "iconic" or a.house.cue in ("soon", "class") or pocket.reminder(a, now):
            return None
        today = london(now).date(), self.reports[-1]["week"]
        if self.told != today:
            self.told, self.until = today, now + SAY
        return ("周报", COLORS["muse"], self.open, "Muse 写好了这周的小屋周报" if monday(now).isoformat() == self.reports[-1]["week"] else "Muse 写好了上周的小屋周报", False) if now < self.until else None

    def open(self, spot=""):
        from src.activities.weekly_ui import Page
        self.show(lambda: Page(self))

    def seen(self):
        if self.unread:
            self.read = self.reports[-1]["week"]
            self.save()

    def close(self):
        if self.store.failed:
            self.save()
