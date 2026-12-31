"""照 Claude 官方用量页填一次数。装了 Claude 桌面版会自动核对（desktop_usage.py），这里补每周的重置时间。

只写本机的 limits.json，不联网，不登录。"""
import re
from datetime import datetime, timedelta

from src.ui.chat_ui import BG, CARD, GOLD, MINT, SOFT
from src.ui.nook_ui import WARN, Sheet

DAYS = "周一", "周二", "周三", "周四", "周五", "周六", "周日"


def percent(s):
    """「38」「38%」「12.5」都认。不像百分数就是 None。"""
    m = re.fullmatch(r"\s*(\d{1,3}(?:\.\d+)?)\s*[%％]?\s*", s)
    n = float(m[1]) if m else -1
    return n if 0 <= n <= 100 else None


def clock(s):
    """「16:00」「16」「4 pm」「4:30PM」换成 (时, 分)。"""
    m = re.fullmatch(r"\s*(\d{1,2})(?:[:：.](\d{2}))?\s*(am|pm)?\s*", s.lower())
    if not m:
        return None
    hour, minute = int(m[1]), int(m[2] or 0)
    if m[3]:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + 12 * (m[3] == "pm")
    return (hour, minute) if hour < 24 and minute < 60 else None


def coming(day, at, now):
    """接下来的那个周几几点。now 是电脑的本地时间。"""
    t = (now + timedelta(days=(day - now.weekday()) % 7)).replace(hour=at[0], minute=at[1], second=0, microsecond=0)
    return t if t > now else t + timedelta(days=7)


class Check(Sheet):
    title, W, H = "Claude 额度", 528, 396

    def __init__(self, part):
        self.day, self.good, self.first, self.known = None, False, "", ""
        for w in ((part.a.data or {}).get("claude", {}).get("limits") or {"windows": []})["windows"]:
            if w["span"] == 604800 and w["reset"]:  # 上次填过，周几几点不用再选
                t = datetime.fromtimestamp(w["reset"])
                self.day, self.first = t.weekday(), f"{t:%H:%M}"
            elif w["span"] == 604800:  # 已用多少已经有了，只差重置时间
                self.known = str(w["used"])
        super().__init__(part)
        self.fields["at" if self.known else "week"].focus_set()

    def pick(self, day):
        self.day = day
        self.draw()

    def tell(self, message):
        self.good = False
        self.say(message)

    def save(self):
        now, numbers = datetime.now().astimezone(), []
        week, at = percent(self.value("week")), clock(self.value("at"))
        five, hours, minutes = (self.value(k) for k in ("five", "hours", "minutes"))
        if week is None:
            return self.tell("每周已用填 0 到 100 的数。")
        if self.day is None or at is None:
            return self.tell("选周几，再写几点重置，比如 16:00。")
        if five or hours or minutes:
            used = percent(five)
            left = [int(s) if s.isdecimal() else 0 if not s else -1 for s in (hours, minutes)]
            if used is None or min(left) < 0 or left[1] > 59 or not 0 < left[0] * 60 + left[1] <= 300:
                return self.tell("5 小时那行要填已用多少，还有几小时几分重置。没在用就都空着。")
            numbers.append(("5 小时", used, (now + timedelta(hours=left[0], minutes=left[1])).isoformat(timespec="seconds")))
        numbers.append(("每周", week, coming(self.day, at, datetime.now()).astimezone().isoformat(timespec="seconds")))
        a = self.a
        try:
            a.records.check_limits(numbers)
        except OSError:
            return self.tell("没存上，请检查存档文件夹。")
        a.data["claude"]["limits"] = a.records.claude_limits()
        a.facts = None
        a.show()
        self.good = True
        self.say("记下了，卡片已经更新。")

    def blank(self, name, x, y, w, limit, first=""):
        """一格要填的数。底色深一点，看得出能写字。"""
        self.rect(x - 6, y, w + 8, 30, BG)
        self.entry(name, x, y + 1, w, 28, limit, self.save, first).configure(bg=BG)

    def paint(self):
        self.head("Claude 额度", "只存在这台电脑上")
        y = self.wrap(17, 62, "装了 Claude 桌面版会自动核对，一般只缺每周重置时间。没装就照官方页面填：打开 Claude 的「设置 → 用量」，或在 Claude Code 里输入 /usage。", self.W - 34, 13, limit=3)
        y = max(y, 108)
        self.rect(17, y, self.W - 34, 116, CARD)
        self.text(32, y + 24, "每周", 15, GOLD, True)
        self.text(200, y + 24, "已用", 13, SOFT, anchor="e")
        self.blank("week", 214, y + 9, 50, 5, self.known)
        self.text(274, y + 24, "%", 13, SOFT)
        self.text(386, y + 24, "几点重置", 13, SOFT, anchor="e", width=90)
        self.blank("at", 402, y + 9, 86, 9, self.first)
        self.text(32, y + 62, "周几重置", 13, SOFT, width=90)
        today = datetime.now().weekday()
        for i in range(7):
            day = (today + i) % 7
            self.button(32 + i * 66, y + 76, 60, DAYS[day], lambda d=day: self.pick(d), on=self.day == day)
        y += 126
        self.rect(17, y, self.W - 34, 76, CARD)
        self.text(32, y + 24, "5 小时", 15, GOLD, True)
        self.text(200, y + 24, "已用", 13, SOFT, anchor="e")
        self.blank("five", 214, y + 9, 50, 5)
        self.text(274, y + 24, "%", 13, SOFT)
        self.blank("hours", 332, y + 9, 28, 1)
        self.text(370, y + 24, "小时", 13, SOFT, width=44)
        self.blank("minutes", 424, y + 9, 32, 2)
        self.text(464, y + 24, "分", 13, SOFT, width=40)
        self.text(32, y + 56, "没在用就空着。右边填还有多久重置。", 12, SOFT, width=self.W - 64)
        y += 92
        self.button(self.W - 127, y, 110, "保存", self.save, on=True, h=32)
        self.wrap(17, y + 10, self.message or "之后按这台电脑上的用量往后估，写成「约」。网页和手机上用掉的算不进来，差得多了就再填一次。",
                  self.W - 34 - 126, 12, MINT if self.good and self.message else WARN if self.message else SOFT, limit=3, gap=5)
