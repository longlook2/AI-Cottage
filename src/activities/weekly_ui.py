"""小屋周报的窗口：一页手账纸，能往回翻，能复制。"""
from datetime import timedelta
import time

from src.art import art
from src.residents.banter import NAMES
from src.ui.nook_ui import BG, SOFT, WARN, Sheet
from src.ui.pocket import ACCENT
from src.i18n.translations import date, language, tr
from src.activities.weekly import DOING, WEEKDAYS, ahead, clock, dates, iso, plain

PAPER, RULE, INK, FADED, PLUM = "#f9efdc", "#efe0c8", "#43303a", "#8d7379", "#8a5fa8"
TAGS = {"奇遇": "#d98a3d", "剧场": "#b3516a", "拼图": "#4d7fb0", "薄荷": "#3f8a63", "合照": "#8a5fa8", "陪读": "#b8862b", "抽问": "#3f8a86", "书架": "#8a5a3c", "便条": "#c0584a"}
# 纸是浅色的，名字要用深一点的颜色才看得清
TONE = {"claude": "#c65f35", "gpt": "#2f8a63", "muse": "#8a5fa8", "gemini": "#2f7fb5"}


def face(who):
    """小头像，20×15。"""
    p, src = art.Pixels(20, 15), art.person(who, "stand")
    for y in range(15):
        o = ((y + 3) * src.w + 2) * 4
        p.buf[y * 80:y * 80 + 80] = src.buf[o:o + 80]
    return p


class Page(Sheet):
    title, W, H = "小屋周报", 560, 640

    def __init__(self, part):
        self.at = None  # 停在哪一周，None 是最新一份
        super().__init__(part)

    def pages(self):
        draft = self.part.draft(time.time())
        return self.part.reports + ([draft] if draft else [])

    def turn(self, week):
        self.at, self.message = week, ""
        self.draw()

    def paint(self):
        part, rows = self.part, self.pages()
        if part.reports:
            here = next((i for i, r in enumerate(rows) if r["week"] == self.at), len(part.reports) - 1)
        else:
            here = len(rows) - 1
        self.rect(24, 20, 520, 574, "#120d16")
        self.rect(20, 14, 520, 574, PAPER)
        for y in range(78, 580, 22):
            self.rect(20, y, 520, 1, RULE)
        self.rect(48, 14, 1, 574, "#e9b9b0")
        for y in (90, 300, 510):
            self.cv.create_oval(*(self.a.px(v) for v in (29, y, 39, y + 10)), fill=BG, width=0, tags="page")
        self.rect(236, 6, 88, 18, "#cdb2e6")  # 贴住这一页的胶带
        self.rect(236, 6, 4, 18, "#dcc8ee"), self.rect(320, 6, 4, 18, "#dcc8ee")
        self.text(62, 46, "小屋周报", 21, INK, True)
        if not rows:
            self.text(62, 92, "这周还没有记录。小人们聚过一场，这里就会开始写。", 13, FADED)
        else:
            self.report(rows[here], here < len(part.reports))
            if here == len(part.reports) - 1:
                part.seen()
        self.button(20, 602, 92, "‹ 上一周", lambda: self.turn(rows[here - 1]["week"]), off=here <= 0)
        self.button(120, 602, 92, "下一周 ›", lambda: self.turn(rows[here + 1]["week"]), off=here >= len(rows) - 1)
        self.button(448, 602, 92, "复制", lambda: self.take(rows[here]), off=not rows)
        self.text(436, 616, "刚才没存上，正在重试" if part.store.failed else self.message or (f"第 {here + 1} / {len(rows)} 页" if rows else ""), 12,
                  WARN if part.store.failed else SOFT, anchor="e", width=210)

    def take(self, r):
        rows = plain(r, self.a.settings.get("private"), days=self.dates(r)).split("\n")
        self.copy("\n".join(tr(self.a, s) for s in rows))
        self.say("已复制")

    def dates(self, r):
        """这一周从几号到几号。"""
        a = iso(r["week"])
        b = a + timedelta(6)
        return dates(r) if language(self.a) == "zh" else f"{date(self.a, a.month, a.day)} – {date(self.a, b.month, b.day)}"

    def report(self, r, done):
        private = self.a.settings.get("private")
        year, days = iso(r["week"]).year, self.dates(r)
        if year != time.localtime().tm_year:
            days = f"{year} 年 {days}" if language(self.a) == "zh" else f"{days} {year}"
        self.text(528, 40, days, 14, INK, True, anchor="e")
        note = [r["phase"] if r["phase"] not in ("", "平时") else "", "" if done else "草稿，周日 18:00 定稿"]
        self.text(528, 60, " · ".join(s for s in note if s), 12, PLUM, anchor="e")
        y = self.wrap(62, 86, r["intro"], 464, 13, INK, limit=4, gap=8) if r["intro"] else 80
        if r["count"]:
            y = self.people(r, y)
        if r["quotes"]:
            self.text(62, y + 12, "听到的几句", 13, PLUM, True)
            y += 26
            for q in r["quotes"]:
                self.rect(62, y, 3, 31, TONE[q["who"]])
                self.text(73, y + 8, f"「{q['text']}」", 14, INK, width=452)
                self.text(73, y + 25, f"{NAMES[q['who']]}  ·  {clock(q['at'])}，{DOING[q['kind']]}", 11, FADED)
                y += 36
        rows = [(t, b if private else a) for t, a, b in r["notes"]]
        if rows:
            self.text(62, y + 12, "还记下了", 13, PLUM, True)
            y += 26
            for i, (tag, s) in enumerate(rows[:10]):
                x, top = 62 + i % 2 * 236, y + i // 2 * 21
                self.rect(x, top, 32, 17, TAGS.get(tag, FADED))
                self.text(x + 16, top + 8, tag, 11, PAPER, True, anchor="center", width=30)
                self.text(x + 38, top + 8, s, 12, INK, width=190)
            y += (min(10, len(rows)) + 1) // 2 * 21
        rows = ahead(r, private)
        if rows:
            self.text(62, y + 12, "下周", 13, PLUM, True)
            x = max(104, 72 + self.wide("下周", 13, True))
            for s in rows[:3]:
                self.text(x, y + 12, s, 12, INK, width=526 - x)
                y += 18
        self.image(486, 556, face("muse"), 2)
        self.text(478, 574, (r["bye"] if done else "还在写，周日晚上定稿。") + "   Muse", 12, PLUM, True, anchor="e")

    def people(self, r, y):
        """左边谁来得多，右边两位每天用了多少。"""
        used = r["usage"]
        most, wide = max(r["here"].values()), 96 if used else 300
        self.rect(60, y - 2, 472, 90, PAPER)  # 横格线别从字中间穿过去
        for i, (k, name) in enumerate(NAMES.items()):
            top = y + i * 20
            self.text(62, top + 9, name, 12, TONE[k], True)
            self.rect(110, top + 4, wide, 10, RULE)
            self.rect(110, top + 4, wide * r["here"][k] / most, 10, ACCENT.get(k, TONE[k]))
            self.text(116 + wide, top + 9, f"{r['here'][k]} 场 {r['words'][k]} 句" if r["here"][k] else "没露面", 11, FADED)
        if used:
            left = 318
            for j, (k, days) in enumerate(used.items()):
                tall = 24 if len(used) > 1 else 58
                base, high = y + 34 + j * 37 if len(used) > 1 else y + 71, max(days)
                self.text(left, base - 9, NAMES[k], 11, TONE[k], True)
                for i, v in enumerate(days):
                    h = round(tall * v / high) if v else 0
                    self.rect(left + 48 + i * 23, base, 17, 1, "#d9c5ab")
                    if h or v:
                        self.rect(left + 48 + i * 23, base - max(1, h), 17, max(1, h), ACCENT.get(k, TONE[k]))
            for i in range(7):
                self.text(left + 56 + i * 23, y + 81, WEEKDAYS[i][1], 11, FADED, anchor="center")
            self.text(left, y + 81, "每天用量", 11, FADED)
        return y + 86
