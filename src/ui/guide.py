"""小屋导览：房间里能点的东西都在哪、能干什么。位置从各部件现取，新添的东西自动进来。"""
from src.ui import dock
from src.ui import pocket
from src.residents import reply
from src.ui.chat_ui import GOLD
from src.core.nook import Part
from src.ui.wharf import london

SHOW, DAYS = 600, 3  # 横幅每天最多亮十分钟，最多提三天
ROOM = 426, 176
DOT = 5.5            # 圆点半径，房间坐标
# 点一下是什么。没写的只显示名字。
WORDS = {
    "shelf": "看团队成品和验收清单，也能自己放书",
    "quiz": "把书拆成问答卡，到该复习那天提醒你",
    "theatre": "每晚一集短剧，看简介，也能重温",
    "seat": "你的小人进屋坐下，和他们说话",
    "puzzle": "看拼到第几块了，也能叫他们来拼",
    "focus": "选 15 到 45 分钟，他们陪你看书",
    "mint": "每天浇一次水，长满了能采来泡茶",
    "photos": "每次合照留一张，配一句当时的话",
    "notes": "贴张便条，小人看到会走过去回",
    "weekly": "周日晚上，Muse 写好这周的小结",
    "resident": "回房写便签、陪猫玩、给伙伴送礼",
    "keep": "存档每天自动打包，也能马上备份",
}


def dots(boxes):
    """每样东西旁边找个地方放圆点：不和别的圆点叠，也尽量不盖住东西。"""
    out = []
    for x, y, w, h in boxes:
        r, best = DOT, None
        for n, (a, b) in enumerate(((x + w + r, y + r), (x - r, y + r), (x + w + r, y + h - r), (x - r, y + h - r), (x + w / 2, y + h + r),
                                    (x + w / 2, y - r), (x + w + r, y + h + r), (x - r, y + h + r), (x + w / 2, y + h / 2),
                                    (x + w + 3 * r, y + r), (x - 3 * r, y + r), (x + w / 2, y + h + 3 * r), (x + w / 2, y - 3 * r))):
            a, b = min(max(r, a), ROOM[0] - r), min(max(r, b), ROOM[1] - r)
            hit = sum((a - u) ** 2 + (b - v) ** 2 < (2 * r + 1) ** 2 for u, v in out)
            cover = sum(max(0, min(a + r, u + p) - max(a - r, u)) * max(0, min(b + r, v + q) - max(b - r, v)) for u, v, p, q in boxes)
            cost = hit * 1e6 + cover * 10 + n
            if best is None or cost < best[0]:
                best = cost, a, b
        out.append(best[1:])
    return out


class Guide(Part):
    key, label = "guide", "小屋导览"
    late = True  # 别人都没话说了才轮到它

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "guide.json")
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        rows = lambda k: [s for s in data[k] if isinstance(s, str)] if isinstance(data.get(k), list) else []
        self.opened, self.seen, self.days = data.get("opened") is True, set(rows("seen")), rows("days")[-DAYS:]
        self.left = self.last = 0  # 那句话今天还能亮几秒、上回亮着是几时
        self.shown = None

    def save(self):
        return self.store.save(dict(v=1, opened=self.opened, seen=sorted(self.seen), days=self.days))

    def things(self):
        """[(记号, 部件, 名字, 一句话, 位置)…]。房间里的从左到右，只在菜单里的排最后，没有位置。"""
        a, rows, have = self.a, [], {self.key}
        for name, x, y, w, h, text in sorted(a.house.spots, key=lambda s: s[1]):
            part = a.nook_spot(name)
            if part and part is not self:
                have.add(part.key)
                rows.append((name, part, text, WORDS.get(name, ""), (x, y, w, h)))
        return rows + [(p.key, p, p.label, WORDS.get(p.key, ""), None) for p in a.nook.values() if p.key not in have]

    def mark(self, part, spot=""):
        """打开过了。从菜单或横幅进来的没有点到哪处，算它的第一处。"""
        if part is self:
            return
        names = [s[0] for s in part.spots]
        name = spot if spot in names else names[0] if names else part.key
        if name not in self.seen:
            self.seen.add(name)
            self.save()
            self.redraw()

    def tick(self, now):
        if self.store.due(now):
            self.save()
        for p in list(self.a.nook.values()):  # 点横幅不经过这里登记，看到窗口开着也算
            if p is not self and p.win and p.win.alive() and not any(k in self.seen for k in (p.key, *(s[0] for s in p.spots))):
                self.mark(p)
        shown = self.a.house.spots, len(self.a.nook)
        if shown != self.shown:
            self.shown = shown
            self.redraw()

    def news(self, now):
        """新版头几天提一句。主人看得见那行字时才开始计时，有要紧的事就不出声。"""
        a = self.a
        if self.opened or a.tour or a.house.quiet or a.house.scene or a.zero or a.house.cue in ("soon", "class") or a.root.state() == "iconic" \
                or a.settings["mini"] and a.folded or a.notice_end > now or dock.waiting(a) or pocket.reminder(a, now):
            return None
        today = london(now).date().isoformat()
        if today not in self.days:
            if len(self.days) >= DAYS:
                return None
            self.days.append(today)
            self.left = SHOW
            self.save()
        if self.left <= 0:
            return None
        gap, self.last = now - self.last, now
        self.left -= gap if 0 < gap <= 5 else 0  # 只算亮着的时候，收起来就停表
        return "导览", GOLD, self.open, "小屋里能玩什么，点这里看看", False

    def open(self, spot=""):
        from src.ui.guide_ui import Map
        self.show(lambda: Map(self))
        if not self.opened:
            self.opened = True
            self.save()

    def close(self):
        if self.store.failed:
            self.save()
