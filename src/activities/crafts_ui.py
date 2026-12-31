"""共同作品的窗口：拼图、薄荷、相册三页。"""
from datetime import timedelta
import time

from src.art import crafts_art as pics
from src.residents.banter import COLORS, NAMES
from src.activities.crafts import DRY, NEED, STAGES, group, units
from src.residents.house import festival, sky
from src.ui.nook_ui import CARD, GOLD, MINT, SOFT, TEXT, WARN, Sheet
from src.i18n.translations import date, language, quoted, tr
from src.ui.wharf import london

TABS = (("puzzle", "拼图"), ("mint", "薄荷"), ("photos", "相册"))
OWNER = "#ffe08a"


def day(app, at, now):
    t, today = london(at), london(now)
    if t.date() == today.date():
        return "今天 " + t.strftime("%H:%M")
    said = date(app, t.month, t.day)
    return said if t.year == today.year else f"{t.year} 年 {said}" if language(app) == "zh" else f"{said} {t.year}"


class Works(Sheet):
    title, W, H = "共同作品", 528, 600

    def __init__(self, part):
        self.tab, self.look, self.page = "puzzle", None, 0
        super().__init__(part)

    def turn(self, tab=""):
        """换一页。从菜单进来就停在原来那页。"""
        self.tab, self.look, self.message = tab or self.tab, None, ""
        self.draw()

    def paint(self):
        self.head("共同作品", "刚才没存上，正在重试" if self.part.store.failed else "他们一起做的，都留在这儿")
        for i, (key, name) in enumerate(TABS):
            self.button(17 + i * 90, 48, 82, name, lambda key=key: self.turn(key), on=key == self.tab)
        getattr(self, "paint_" + self.tab)(time.time())

    def ask_for(self, kind, why):
        self.say(self.part.gather(kind, why) or "这就去准备。")

    # ----- 拼图 -----

    def paint_puzzle(self, now):
        c = self.part
        c.seen()
        table, got = c.shown()
        n = table if self.look is None else self.look
        got = got if self.look is None else pics.PIECES
        some = [r for r in c.parties if r["n"] == n]
        self.button(self.W - 117, 48, 100, "拼一会儿", lambda: self.ask_for("puzzle", "主人请大家拼图"), off=bool(self.a.house.scene))
        self.image(self.W // 2, 86, pics.puzzle(n, got), 2, anchor="n")
        done, known = got >= pics.PIECES, got >= pics.BORDER
        self.text(17, 440, f"第 {n + 1} 幅" + (f" · {c.name(n)}" if known else ""), 15, GOLD, True)
        self.text(self.W - 17, 440, "拼完了" if done else f"{got} / {pics.PIECES} 块", 14, MINT if done else TEXT, True, anchor="e")
        self.rect(17, 455, 494, 4, CARD)
        self.rect(17, 455, 494 * got / pics.PIECES, 4, MINT if done else GOLD)
        if some:
            x = 17
            for k in NAMES:
                times = sum(k in r["cast"] for r in some)
                if times:
                    self.text(x, 477, f"{NAMES[k]} {times} 场", 12, COLORS[k], True)
                    x += 92
            last = some[-1]
            line = pics.PICTURES[n % len(pics.PICTURES)][3] + f" {day(self.a, last['at'], now)}拼完，一共 {len(some)} 场。" if done else (
                f"上次是{day(self.a, last['at'], now)}，{group(last['cast'])} 拼上了 {last['add']} 块。")
        else:
            line = "还没开始。下次他们一起拼图，就从四个角拼起。"
        self.text(17, 499, self.message or line, 12, SOFT, width=494)
        rounds = {m % len(pics.PICTURES): m for m, *_ in c.finished()}
        for i in range(len(pics.PICTURES)):
            x, m = 19 + i * 85, rounds.get(i)
            if m is not None and m == n and done:
                self.rect(x - 2, 518, 69, 49, MINT)
            self.image(x + 32, 520, pics.thumb(i, m is not None), 1, anchor="n")
            self.text(x + 32, 580, c.name(i) if m is not None else "还没拼到" if i != table % len(pics.PICTURES) else "正在拼",
                      11, TEXT if m is not None else SOFT, anchor="center", width=80)
            if m is not None:
                self.click(x, 520, 66, 46, lambda m=m: self.pick(m))
        if self.look is not None:
            self.button(self.W - 227, 48, 102, "回到茶几上", lambda: self.pick(None))

    def pick(self, n):
        self.look, self.message = n, ""
        self.draw()

    # ----- 薄荷 -----

    def paint_mint(self, now):
        c, a = self.part, self.a
        m, age, dry, today = c.mint, c.stage(now), c.dry(now), london(now).date()
        thirsty, ripe, got = dry >= DRY, age == len(STAGES) - 1, units(c.mint, today)
        self.image(17, 90, pics.windowsill(age, thirsty, a.house.sky or sky(london(now)), a.house.weather), 4)
        x = 300
        born = (today - type(today).fromisoformat(m["born"])).days
        self.text(x, 104, STAGES[age], 18, MINT, True)
        self.text(x, 130, f"搬上窗台第 {born + 1} 天" + (f"，采过 {len(m['cuts'])} 次" if m["cuts"] else ""), 13)
        for i in range(len(STAGES)):
            self.rect(x + i * 34, 150, 30, 6, MINT if i <= age else CARD)
        if ripe:
            words = "长成了。下次他们喝咖啡，会先采一把泡茶。"
        elif thirsty:
            words = f"{dry} 天没浇水，叶子蔫了。浇了水就会缓过来。"
        else:
            more = max(1, -(-(NEED[age + 1] - got) // 2))
            words = f"天天有人浇的话，再过 {more} 天左右换下一个样子。你浇过的那天长得快一点。"
        y = self.wrap(x, 178, words, 211, 13, WARN if thirsty else SOFT)
        mine = [today.isoformat(), "owner"] in m["water"]
        self.button(x, 262, 100, "今天浇过了" if mine else "浇水", self.pour, on=not mine, off=mine)
        if ripe:
            self.button(x + 108, 262, 103, "采来泡茶", lambda: self.ask_for("coffee", "摘了薄荷，泡一壶茶"), off=bool(a.house.scene))
        if self.message:
            self.text(x, 302, self.message, 12, MINT, width=211)
        self.rect(17, 334, 494, 138, CARD)
        self.text(33, 356, "最近一周谁浇了水", 13, GOLD, True)
        for i in range(7):
            d = today - timedelta(6 - i)
            left, who = 33 + i * 68, [w for t, w in m["water"] if t == d.isoformat()]
            self.text(left + 27, 454, "今天" if i == 6 else "周" + "一二三四五六日"[d.weekday()], 12, TEXT if i == 6 else SOFT, anchor="center")
            self.rect(left, 436, 54, 2, "#4a3c50")
            for j, w in enumerate(who):
                self.rect(left + 5 + j % 3 * 16, 418 - j // 3 * 18, 13, 13, OWNER if w == "owner" else COLORS[w])
        x = 210 if self.wide("你", 11) < 15 else 192
        for w, name in (("owner", "你"), *NAMES.items()):
            self.rect(x, 351, 10, 10, OWNER if w == "owner" else COLORS[w])
            self.text(x + 14, 356, name, 11, SOFT)
            x += 34 + (x < 200) * 18 if w == "owner" else 64
        if m["cuts"]:
            last = m["cuts"][-1]
            self.text(17, 496, f"上次采是{day(self.a, last['at'], now)}，{group(last['cast'])} 泡了茶。采过以后剪回小苗，再从头长。", 12, SOFT, width=494)
        else:
            self.text(17, 496, "长到「可以采了」，他们就会采一把泡茶，剪回小苗再长。", 12, SOFT, width=494)
        self.text(17, 520, "小人浇花的时候会顺手给它浇一点。几天没人管会蔫，不会死。", 12, SOFT, width=494)

    def pour(self):
        self.say("浇好了。" if self.part.water("owner", time.time()) else "今天已经浇过了。")

    # ----- 相册 -----

    def paint_photos(self, now):
        rows = self.part.photos[::-1]
        pages = max(1, -(-len(rows) // 4))
        self.page = min(self.page, pages - 1)
        self.button(self.W - 117, 48, 100, "拍一张", self.snap, off=bool(self.a.house.scene))
        for i, r in enumerate(rows[self.page * 4:self.page * 4 + 4]):
            x, y, t = 17 + i % 2 * 252, 88 + i // 2 * 228, london(r["at"])
            self.rect(x, y, 242, 220, "#fff6e6")
            self.image(x + 121, y + 10, pics.photo(r["cast"], r["sky"], r["weather"], int(r["at"]) % 97, festival(t) == "xmas" and t.day in (24, 25, 26)), 2, anchor="n")
            ink, faded = "#3b2a33", "#806873"
            self.text(x + 13, y + 158, r["title"], 14, ink, True, width=140)
            self.text(x + 229, y + 158, day(self.a, r["at"], now), 11, faded, anchor="e")
            said = quoted(self.a, r["quote"])
            two = len(self.lines(said, 216, 12)) > 1  # 长的话折成两行，不截断
            self.wrap(x + 13, y + (176 if two else 180), said, 216, 12, ink, limit=2, gap=4, own=True)
            self.text(x + 13, y + (209 if two else 201), group(r["cast"]), 11, faded, width=216)
        if not rows:
            self.rect(17, 88, 494, 120, CARD)
            self.text(self.W // 2, 148, "还没有合照。他们拍了，就会贴在这里。", 14, SOFT, anchor="center")
        self.button(17, 556, 82, "‹ 新一点", lambda: self.leaf(-1), off=self.page == 0)
        self.text(self.W // 2, 570, self.message or f"{len(rows)} 张 · 第 {self.page + 1} / {pages} 页 · 最多留 60 张", 12, MINT if self.message else SOFT, anchor="center")
        self.button(self.W - 99, 556, 82, "早一点 ›", lambda: self.leaf(1), off=self.page >= pages - 1)

    def leaf(self, step):
        self.page, self.message = self.page + step, ""
        self.draw()

    def snap(self):
        self.say(self.part.gather("photo") or "这就去站好。")
