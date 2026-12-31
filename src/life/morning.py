"""Muse 的早报：用写好的句子把本机已有的记录拼成两三句。不用模型，不写任何日程标题。"""
from datetime import timedelta

from src.activities.crafts import STAGES
from src.life.days import DAY
from src.activities.plays import EPISODES
from src.activities.theatre import night
from src.ui.wharf import london, moment

HOURS = range(5, 13)  # 伦敦时间，过了中午就不算早报
TITLE = "Muse 贴了今天的早报"
MOST, OLD = 3, 30  # 最多几句；日程多少天没更新就不敢再报

# 每样两三个说法，昨天用过的今天不用
WORDS = {
    "today": ("今天有 {what}，{first}。", "先看今天：{what}，{first}。", "今天日程上有 {what}，{first}，别忘了！"),
    "rest": ("今天还有 {what}，{first}。", "后面还剩 {what}，{first}。"),
    "loose": ("今天日程上有 {what}，没写几点。", "今天要做 {what}，几点做你来定。"),
    "due": ("离最近的截止还有 {d} 天。", "最近的截止只剩 {d} 天了，先做它！", "{d} 天后有一个截止。"),
    "tomorrow": ("明天就有一个截止，今天先看它。", "最近的截止是明天，留点时间给它！"),
    "tonight": ("今天有一个截止{t}，先做它！", "最近的截止就是今天{t}。"),
    "cards": ("有 {n} 张抽问卡该复习了。", "抽问卡今天到期 {n} 张，抽空过一遍！", "今天该复习 {n} 张抽问卡。"),
    "weekly": ("上周的周报写好了，在文件柜里。", "上周的小屋周报好了，点文件柜就能看！"),
    "show": ("昨晚放到{show}。", "昨晚大家看了{show}。", "连载昨晚演到{show}。"),
    "final": ("昨晚放完了{show}，整部演完了。", "{show}昨晚放了，这部到此演完。"),
    "puzzle": ("昨天大家拼完了{name}。", "{name}拼图昨天拼完了，去看看！"),
    "mint": ("窗台的薄荷长满了，能摘了。", "薄荷今天可以摘了，能泡茶！"),
}


def agenda(a, now):
    """今天还有几节课、几件事，最早几点；三天内的截止。日程没盖到今天或太旧就不提。"""
    g, day = a.agenda, london(now).date()
    if g.error or not g.updated or not g.coverage or now - g.updated > OLD * DAY or moment((day + timedelta(1)).isoformat()) > g.coverage:
        return
    rows = [r for r in g.items if r["at"] is not None and r["kind"] != "截止" and london(r["at"]).date() == day]
    left = [r for r in rows if not r["timed"] or r["at"] > now]
    lessons = sum(r["kind"] == "课程" for r in left)
    what = "和 ".join(f"{n} {unit}" for n, unit in ((lessons, "节课"), (len(left) - lessons, "件别的事" if lessons else "件事")) if n)
    timed = min((r for r in left if r["timed"]), key=lambda r: r["at"], default=None)
    if timed:
        rest = len(left) < len(rows)
        unit = "节" if timed["kind"] == "课程" else "件"
        t = f"{london(timed['at']):%H:%M}"
        first = ("下一" if rest else "第一") + f"{unit} {t}" if len(left) > 1 else t + " 开始"
        yield ("rest" if rest else "today"), dict(what=what, first=first)
    elif left:
        yield "loose", dict(what=what)
    due = min((r for r in g.items if r["kind"] == "截止" and r["at"] is not None and r["until"] > now), key=lambda r: r["at"], default=None)
    if due:
        d = max(0, (london(due["at"]).date() - day).days)
        if d <= 3:
            yield ("tonight", "tomorrow", "due", "due")[d], dict(d=d, t=f" {london(due['at']):%H:%M}" if due["timed"] and not d else "")


def cards(a, now):
    quiz = a.nook.get("quiz")
    if quiz:
        quiz.load()
        if n := quiz.due(now):
            yield "cards", dict(n=n)


def weekly(a, now):
    part, today = a.nook.get("weekly"), london(now).date()
    if part and not today.weekday() and part.unread and part.reports[-1]["week"] == (today - timedelta(7)).isoformat():
        yield "weekly", {}


def evening(a, now):
    """昨晚放的新一集。重温的不报。"""
    part, last = a.nook.get("theatre"), (london(now).date() - timedelta(1)).isoformat()
    row = part and next((r for r in part.log if r["night"] == last and not r["replay"]), None)
    if row:
        from src.activities.theatre import Show
        yield ("final" if row["ep"] >= EPISODES else "show"), dict(show=Show(row["play"], row["ep"]).title)


def corner(a, now):
    """昨天拼完的拼图、今天刚长满的薄荷。"""
    part, last = a.nook.get("crafts"), (london(now).date() - timedelta(1)).isoformat()
    if not part:
        return
    done = next((n for n, at, *_ in reversed(part.finished()) if night(at) == last), None)
    if done is not None:
        yield "puzzle", dict(name=f"《{part.name(done)}》")
    full = len(STAGES) - 1
    if part.stage(now) == full > part.stage(now - DAY):
        yield "mint", {}


def compose(a, now, used, limit, rng):
    """返回 (正文, 用了哪几句)。没什么可说就是空的。used 是上一张用过的。"""
    text, said = "", []
    for source in (agenda, cards, weekly, evening, corner):  # 前面的更要紧
        for key, facts in a.nook_try("早报", lambda: list(source(a, now))) or ():
            fresh = [s for s in WORDS[key] if s not in used]
            line = rng.choice(fresh or WORDS[key])
            full = line.format(**facts)
            if len(said) < MOST and len(text + full) <= limit:
                text, said = text + full, [*said, line]
    return text, said
