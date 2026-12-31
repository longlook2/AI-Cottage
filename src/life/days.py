"""今天是什么日子：节日、周末和开课倒计时。只看小屋所在城市的日期和本地课表的上课时间，不读课程标题。"""
from datetime import date, timedelta
import os
import random
from src.usage.records import load_save, save_json
from src.core import cottage
from src.ui import wharf
from src.ui.wharf import london

# 农历节日按年份查表：春节、端午、七夕、中秋。元宵和除夕由春节推算。2032 年之后需要补。
LUNAR = {2026: ((2, 17), (6, 19), (8, 19), (9, 25)), 2027: ((2, 6), (6, 9), (8, 8), (9, 15)),
         2028: ((1, 26), (5, 28), (8, 26), (10, 3)), 2029: ((2, 13), (6, 16), (8, 16), (9, 22)),
         2030: ((2, 3), (6, 5), (8, 5), (9, 12)), 2031: ((1, 23), (6, 24), (8, 24), (10, 1)),
         2032: ((2, 11), (6, 12), (8, 12), (9, 19))}
# 名称 -> (对应的原创小故事, 当天可以聊的事)
FESTS = {
    "平安夜": ("圣诞", ("圣诞袜该挂在哪里", "偷偷猜礼物盒里是什么", "给圣诞树挂上最后一颗星", "等着听圣诞颂歌", "给圣诞老人留一张字条")),
    "圣诞节": ("圣诞", ("一起拆圣诞礼物", "圣诞拉炮里掉出的冷笑话", "谁的圣诞毛衣最花", "圣诞大餐谁来掌勺", "戴上纸皇冠")),
    "节礼日": ("圣诞", ("拆完礼物剩下一地包装纸", "圣诞大餐的剩菜怎么吃", "吃太饱了出门散步", "给送礼的朋友写感谢卡", "圣诞毛衣要不要再穿一天")),
    "跨年夜": ("新年", ("去河边看跨年烟花", "倒数的时候许什么愿", "今年最开心的一件小事", "谁能撑到零点不打瞌睡")),
    "元旦": ("新年", ("新年第一个小目标", "新日历挂在哪面墙", "昨晚的烟花好不好看", "新年第一顿早餐")),
    "除夕": ("春节", ("一起包饺子", "贴春联贴歪了", "年夜饭点哪道菜", "守岁讲故事")),
    "春节": ("春节", ("互相拜年说吉祥话", "红包里装了什么", "去唐人街看舞狮", "谁的新衣服最红")),
    "元宵节": ("春节", ("猜灯谜", "汤圆吃什么馅", "做一盏小灯笼")),
    "情人节": ("", ("给朋友写一张卡片", "把花插在哪个瓶子里", "巧克力怎么分")),
    "煎饼日": ("", ("比赛翻煎饼", "煎饼配糖还是柠檬", "一张煎饼粘在了锅上")),
    "复活节": ("", ("在屋里找彩蛋", "给彩蛋画表情", "巧克力兔子舍不得吃")),
    "端午节": ("", ("粽子吃甜的还是咸的", "在河上赛龙舟", "学着包粽子")),
    "七夕": ("", ("找牛郎星和织女星", "在桥上看星星", "许一个小心愿")),
    "中秋节": ("", ("月饼怎么切", "去阳台赏月", "给远方的朋友寄明信片")),
    "万圣节": ("", ("雕一个南瓜灯", "扮成什么去要糖", "讲一个不太吓人的鬼故事")),
    "篝火节": ("", ("去公园看烟花", "手里的仙女棒", "热红酒还是热可可")),
}
# 只有这些地方才过的日子。没写的哪儿都过。
ONLY = {"煎饼日": ("GB",), "篝火节": ("GB",), "节礼日": ("GB", "HK", "AU", "CA")}
CHINESE = "CN", "HK", "TW"  # 舞狮就在街上，不用去唐人街
BEFORE = ("商量那天怎么过", "准备一点小装饰", "列一张要买的清单")
WEEKEND = ("周末睡个懒觉", "去逛周末集市", "周末大扫除谁做什么", "找一部老电影一起看", "沿着河边走一圈")
TERM = ("给小屋主人准备一个开课小礼物", "帮小屋主人把闹钟调回早起", "帮小屋主人收拾书桌", "给小屋主人写一张加油字条", "趁假期还没完再玩一次")


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    return date(y, (h + k - 7 * m + 114) // 31, (h + k - 7 * m + 114) % 31 + 1)


def festivals(y):
    out = {"元旦": date(y, 1, 1), "情人节": date(y, 2, 14), "煎饼日": easter(y) - timedelta(47), "复活节": easter(y),
           "万圣节": date(y, 10, 31), "篝火节": date(y, 11, 5), "平安夜": date(y, 12, 24), "圣诞节": date(y, 12, 25),
           "节礼日": date(y, 12, 26), "跨年夜": date(y, 12, 31)}
    if y in LUNAR:
        spring, *rest = (date(y, *md) for md in LUNAR[y])
        out |= {"除夕": spring - timedelta(1), "春节": spring, "元宵节": spring + timedelta(14)}
        out |= zip(("端午节", "七夕", "中秋节"), rest)
    land = cottage.CITIES[wharf.CITY].land
    return {name: d for name, d in out.items() if land in ONLY.get(name, (land,))}


def countdown(now, items, updated):
    """放假后离下一次上课还有几天。平常的周末不算。"""
    today = london(now).date()
    times = [r["at"] for r in items if r["kind"] == "课程" and r["at"] is not None]
    ahead = [t for t in times if t > now]
    if not ahead:
        return None
    n = (london(min(ahead)).date() - today).days
    if 5 <= n <= 21:
        return n
    # 只剩几天时，要能确认前几天真的没课。刚更新过的日程不含过去的课，无从确认。
    quiet = updated and now - updated > 5 * 86400 and not any(now - 5 * 86400 < t <= now for t in times)
    return n if 1 <= n < 5 and quiet else None


def about(now, items=(), updated=None):
    """返回 [(出现机会, 名目, 说法, 话题, 原创故事)]。"""
    t = london(now)
    today, out = t.date(), []
    coming = sorted(((d - today).days, name) for y in (today.year, today.year + 1) for name, d in festivals(y).items())
    for n, name in coming:
        if n == 0:
            here = cottage.CITIES[wharf.CITY].land in CHINESE
            out.append((.5, name, f"今天是{name}。", tuple(t for t in FESTS[name][1] if not (here and "唐人街" in t)), FESTS[name][0]))
        elif 0 < n <= 3 and not out:  # 只惦记最近的一个
            out.append((.25, name + "前", f"{('明天', '后天', '大后天')[n - 1]}是{name}。", BEFORE, ""))
    n = countdown(now, items, updated)
    if n:
        out.append((.2, "开课", "小屋主人明天开课。" if n == 1 else f"小屋主人还有{n}天开课。", TERM, "开课"))
    if today.weekday() >= 5:
        out.append((.25, "周末", f"今天是周{'六日'[today.weekday() - 5]}。", WEEKEND, "周末"))
    elif today.weekday() == 4 and t.hour >= 17:
        out.append((.25, "周末", "今天是周五晚上，明天就是周末。", WEEKEND, "周末"))
    return out


def pick(days, recent, avoid=()):
    """按机会挑一件今天的事，最近聊过的不重复。返回 (话题编号, 给模型的提示) 或 None。"""
    for chance, key, say, topics, _ in days:
        fresh = [t for t in topics if f"{key}·{t}" not in recent and not any(w in t for w in avoid)]
        if fresh and random.random() < chance:
            t = random.choice(fresh)
            return f"{key}·{t}", f"{say}围绕「{t}」展开。"
    return None


# ---------- 学期 ----------

DAY, GAP, AHEAD = 86400, 14, 7  # 十四天没课才算放过假；往后看七天
PHASES = ("开课周", "截止周", "假期", "平时")


def openings(items, since):
    """哪几天开课：前面至少十四天没课。日程只导出更新之后的课，since 是第一节课之前确实没课的起点。"""
    times = sorted(r["at"] for r in items if r["kind"] == "课程" and r["at"] is not None)
    if not times:
        return []
    return [london(t).date() for p, t in zip([since, *times], times) if p is not None and t - p >= GAP * DAY]


def term(now, items, updated, coverage, starts=()):
    """现在是哪一段：开课周、截止周、假期，还是平时。starts 是以前记下的开课日。"""
    today = london(now).date()
    monday = today - timedelta(today.weekday())
    if any(monday <= d <= monday + timedelta(6) for d in (*starts, *openings(items, updated))):
        return PHASES[0]
    ends = [r for r in items if r["kind"] == "截止" and r["at"] is not None]
    if any(r["at"] - now <= AHEAD * DAY and (r.get("until") or r["at"]) >= now for r in ends):
        return PHASES[1]
    lessons = [r for r in items if r["kind"] == "课程" and r["at"] is not None]
    busy = any(r["at"] <= now + AHEAD * DAY and (r.get("until") or r["at"]) > now for r in lessons)
    if (lessons or starts) and coverage and now + AHEAD * DAY <= coverage and not busy:
        return PHASES[2]
    return PHASES[3]


class Season:
    """记住开课日和上一节课。更新日程以后，过去的课就查不到了。记在 term.json。"""

    def __init__(self, home):
        self.file = os.path.join(home, "term.json")
        data = load_save(self.file)
        data = data if isinstance(data, dict) else {}
        raw = data.get("starts")
        self.starts = [d for d in map(self.day, raw if isinstance(raw, list) else ()) if d]
        self.last, self.checked = (v if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e10 else None for v in (data.get("last"), data.get("checked")))

    @staticmethod
    def day(s):
        try:
            return date.fromisoformat(s)
        except (TypeError, ValueError):
            return None

    def phase(self, now, items, updated, coverage):
        if not items:  # 日程还没读出来，别把记下的冲掉
            return term(now, items, updated, coverage, self.starts)
        old, today = (self.starts, self.last, self.checked and london(self.checked).date()), london(now).date()
        if self.last is None or updated and self.checked and self.checked < updated - 3 * DAY:
            self.last = updated  # 中间好久没开小屋，不知道漏了哪些课，只能从更新那天算起
        found = {d for d in openings(items, self.last) if d - today <= timedelta(120)}
        gone = [r["at"] for r in items if r["kind"] == "课程" and r["at"] is not None and r["at"] <= now]
        coming = min((r["at"] for r in items if r["kind"] == "课程" and r["at"] is not None and r["at"] > now), default=None)
        # 已经到了的留着；还没到的，新日程里最近一节课仍在那天才留，改期了不会认错
        keep = {d for d in self.starts if d <= today or coming and d == london(coming).date()}
        self.starts = sorted(d for d in keep | found if today - d <= timedelta(30))
        self.last = max([*gone, *([self.last] if self.last and self.last <= now else ())], default=None)
        self.checked = now
        if (self.starts, self.last, today) != old:
            try:
                save_json(self.file, dict(v=1, starts=[d.isoformat() for d in self.starts], last=self.last, checked=int(now)))
            except OSError:
                pass  # 记不上也只影响更新日程之后的那几天
        return term(now, items, updated, coverage, self.starts)
