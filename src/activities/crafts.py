"""共同作品：一起拼的拼图、窗台的薄荷、客厅的合照。每一样都从小屋真发生过的事里长出来，记在 crafts.json。"""
from datetime import date, timedelta
import re
import time
import zlib

from src.art import crafts_art as pics
from src.ui import pocket
from src.residents import reply
from src.residents.banter import NAMES
from src.ui.chat_ui import GOLD
from src.residents.house import sky
from src.core.nook import Part
from src.ui.wharf import london

ALBUM = 60                          # 相册最多留这么多张
STAGES = ("刚插下的小枝", "冒新芽了", "小苗", "长开了", "满满一盆", "可以采了")
NEED = (0, 2, 6, 12, 20, 28)        # 长到各个阶段要攒多少。浇了水一天长 2，主人浇的那天长 3
CUT, DRY = 6, 3                     # 采完剪回小苗；三天没水就蔫
SAY = 600                           # 好消息挂十分钟就收
WEATHERS = ("clear", "cloud", "fog", "snow", "storm", "rain", "unknown")
# 模型偶尔写进台词里的动作、不雅的话、关于主人的话，都不拿来当原话引。
NOT_QUOTE = re.compile(r"主人|尿|屎|粪|放屁|呕吐|鼻涕|^[^，。！？]{0,3}敲|敲(?:了?敲)?门|说了?一声|[，。]说[，。]|（|\(")


def ident(e):
    return str(e.get("event_id") or e.get("id") or f"{e['at']}-{e['kind']}-{'-'.join(e['cast'])}")


def remark(said):
    """挑一句能代表这场的原话。"""
    rows = [(w, s) for w, s in said if not NOT_QUOTE.search(s)] or list(said)
    return list(max(rows, key=lambda r: (min(len(r[1]), 18), "？" not in r[1])))


def group(cast):
    names = [NAMES[k] for k in cast]
    return names[0] if len(names) == 1 else "、".join(names[:-1]) + " 和 " + names[-1]


def good(e):
    """各种记录共有的几样：编号、时间、谁。"""
    return (isinstance(e, dict) and isinstance(e.get("id"), str) and type(e.get("at")) is int and 0 < e["at"] < 1e10
            and isinstance(e.get("cast"), list) and 2 <= len(e["cast"]) <= 4 and all(k in NAMES for k in e["cast"]) and len(set(e["cast"])) == len(e["cast"]))


def party(e):
    return good(e) and type(e.get("n")) is int and 0 <= e["n"] < 10000 and type(e.get("add")) is int and 0 < e["add"] <= 14


def shot(e):
    q = e.get("quote") if isinstance(e, dict) else None
    return (good(e) and isinstance(e.get("title"), str) and e.get("sky") in pics.SKY and e.get("weather") in WEATHERS
            and isinstance(q, list) and len(q) == 2 and q[0] in NAMES and isinstance(q[1], str) and len(q[1]) < 100)


def iso(s):
    try:
        return date.fromisoformat(s) if isinstance(s, str) else None
    except ValueError:
        return None


def rows(value, test):
    """坏一条丢一条。"""
    def fine(r):
        try:
            return test(r)
        except TypeError:  # 该是文字的地方放了列表
            return False
    return [r for r in value if fine(r)] if isinstance(value, list) else []


def units(mint, today):
    """到今天攒了多少。只看哪几天浇过水，同样的记录随时算都一样。"""
    wet = {}
    for d, who in mint["water"]:
        wet[d] = max(wet.get(d, 0), 3 if who == "owner" else 2)
    got, d = mint["base"], iso(mint["since"])
    while d < today and got < NEED[-1]:
        d += timedelta(1)
        got += wet.get(d.isoformat(), 0) or (2 if (d - timedelta(1)).isoformat() in wet else 0)
    return min(got, NEED[-1])


def stage(got):
    return max(i for i, n in enumerate(NEED) if got >= n)


class Crafts(Part):
    key, label = "crafts", "共同作品"
    spots = (("puzzle", 191, 76, 17, 10, "一起拼的拼图"), ("mint", 260, 12, 14, 14, "窗台的薄荷"), ("photos", 297, 2, 10, 23, "相册"))

    def __init__(self, app):
        super().__init__(app)
        self.store, now = reply.Store(app.home, "crafts.json"), time.time()
        data = self.store.load()
        first = not isinstance(data, dict) or not data.get("filled")
        data = data if isinstance(data, dict) else {}
        self.parties, self.photos = rows(data.get("puzzle"), party), rows(data.get("photos"), shot)
        self.mint = self.pot(data.get("mint"), london(now).date())
        fresh = data.get("fresh")
        self.fresh = fresh if type(fresh) is int and 0 <= fresh < 10000 else None  # 刚拼完、主人还没看过的那幅
        self.until, self.day, self.version = 0, None, 0
        if first:
            self.backfill(now)
        for e in reversed(app.social.history):  # 上次关得太急，聚会记下了，这里没来得及记
            self.take(e, e.get("cut"))
        if first or self.version:
            self.save()

    @staticmethod
    def pot(m, today):
        ok = isinstance(m, dict) and iso(m.get("born")) and iso(m.get("since")) and type(m.get("base")) is int and 0 <= m["base"] <= NEED[-1]
        if not ok:
            return dict(born=today.isoformat(), since=today.isoformat(), base=0, water=[], cuts=[])
        return dict(born=m["born"], since=m["since"], base=m["base"],
                    water=rows(m.get("water"), lambda r: isinstance(r, list) and len(r) == 2 and iso(r[0]) and (r[1] in NAMES or r[1] == "owner")),
                    cuts=rows(m.get("cuts"), good))

    def save(self):
        m = self.mint
        keep = min(m["since"], (london(time.time()).date() - timedelta(30)).isoformat())  # 这一茬的浇水记录都要留着算
        m["water"] = [r for r in m["water"] if r[0] >= keep]
        return self.store.save(dict(v=1, filled=True, puzzle=self.parties, mint=m, photos=self.photos, fresh=self.fresh))

    def backfill(self, now):
        """第一次用：把日志里已经一起拼过的、拍过的补上。"""
        diary = self.a.social.diary
        for key in sorted(diary.dates(now)):
            for e in reversed(diary.get(key)):
                if e.get("event") in ("chat", "invite", "done"):
                    self.take(e, e.get("cut"), old=True)

    # ----- 小屋来叫 -----

    def take(self, e, cut, old=False, live=False):
        """收下一场。同一场只算一次。old 是从日志里补的。返回这场带来的变化。"""
        if cut or e.get("kind") not in ("puzzle", "photo", "coffee") or not e.get("said"):
            return ""
        key, at, cast = ident(e), int(e.get("finished") or e["at"]), list(dict.fromkeys(e["cast"]))
        if e["kind"] == "puzzle" and all(r["id"] != key for r in self.parties):
            n, got = self.board()
            self.parties.append(dict(id=key, at=at, cast=cast, n=n, add=min(pics.PIECES - got, 9 + zlib.crc32(key.encode()) % 6)))
            self.version += 1
            if self.pieces(n) >= pics.PIECES:
                self.fresh = n
                return "puzzle"
            return "party"
        if e["kind"] == "photo" and all(r["id"] != key for r in self.photos):
            h = self.a.house
            self.photos.append(dict(id=key, at=at, cast=cast, title=e["title"], quote=remark(e["said"]),
                                    sky=live and h.sky or sky(london(at)), weather=h.weather if live else "unknown"))
            self.photos = sorted(self.photos, key=lambda r: r["at"])[-ALBUM:]
            self.version += 1
            return "photo"
        if live and e["kind"] == "coffee" and self.stage(at) == len(STAGES) - 1:
            self.mint["cuts"] = [*self.mint["cuts"], dict(id=key, at=at, cast=cast)][-200:]
            self.mint.update(since=london(at).date().isoformat(), base=CUT)
            self.version += 1
            return "mint"
        return ""

    def done(self, entry, cut):
        what = self.take(entry, cut, live=True)
        if not what:
            return
        self.save()
        self.redraw()
        n = len(self.mint["cuts"])
        words = {"puzzle": f"《{self.name(self.fresh or 0)}》拼完了，挂在客厅墙上", "mint": f"采了一把薄荷，泡了第 {n} 壶茶"}.get(what)
        if words:
            self.a.tell(words)
            notes = self.a.nook.get("notes")
            if notes:
                notes.pin(entry["cast"][0], words + "。", "crafts")

    # ----- 拼图 -----

    def pieces(self, n):
        return min(pics.PIECES, sum(r["add"] for r in self.parties if r["n"] == n))

    def board(self):
        """茶几上是第几幅，拼了几块。拼完的下一场才换新的。"""
        n = max((r["n"] for r in self.parties), default=0)
        got = self.pieces(n)
        return (n + 1, 0) if got >= pics.PIECES else (n, got)

    def shown(self):
        """茶几上看到的。刚拼完那幅先留在桌上，等下一场再换。"""
        n, got = self.board()
        return (n - 1, pics.PIECES) if n and not got else (n, got)

    def finished(self):
        """拼完的每一幅：(第几幅, 拼完的时间, 几场, 有谁)。"""
        out = []
        for n in range(self.board()[0]):
            some = [r for r in self.parties if r["n"] == n]
            if some:
                out.append((n, some[-1]["at"], len(some), [k for k in NAMES if any(k in r["cast"] for r in some)]))
        return out

    @staticmethod
    def name(n):
        return pics.PICTURES[n % len(pics.PICTURES)][0]

    # ----- 薄荷 -----

    def stage(self, now):
        return stage(units(self.mint, london(now).date()))

    def dry(self, now):
        """几天没浇水了。刚种下那天也算浇过。"""
        last = max([self.mint["since"], *(d for d, _ in self.mint["water"])])
        return max(0, (london(now).date() - iso(last)).days)

    def water(self, who, now):
        """每人每天算一次。"""
        row = [london(now).date().isoformat(), who]
        if row in self.mint["water"]:
            return False
        self.mint["water"].append(row)
        self.save()
        self.redraw()
        return True

    def gather(self, kind, why=""):
        """请他们现在来一场。来不了就返回原因。"""
        a, now = self.a, time.time()
        if a.house.scene:
            return "先等他们这一场聚完。"
        if a.house.quiet:
            return "大家正在陪读，读完再来。"
        if a.chat_blocked():
            return a.chat_why()
        reason = a.social.begin(a.house, now, kind, None, a.settings["cameos"], intent=why)
        if not reason:
            a.notice_end = a.chat_idx = 0
            a.sync_chat(now, None)
            a.beat(once=True)
        return reason

    # ----- 给周报 -----

    def week(self, start, end):
        """这段时间一起做的东西，只给查得到的数。"""
        some = [r for r in self.parties if start <= r["at"] < end]
        n = some[-1]["n"] if some else 0
        got = sum(r["add"] for r in self.parties if r["n"] == n and r["at"] < end)
        today, m = min(london(end - 1).date(), london(time.time()).date()), self.mint
        return dict(parties=len(some), got=got, board=f"《{self.name(n)}》" if got >= pics.BORDER else f"第 {n + 1} 幅",
                    finished=[self.name(i) for i, at, *_ in self.finished() if start <= at < end],
                    photos=sum(start <= r["at"] < end for r in self.photos), cuts=sum(start <= r["at"] < end for r in m["cuts"]),
                    mint=STAGES[stage(units(m, today))] if iso(m["since"]) <= today else "", age=(today - iso(m["born"])).days + 1)

    # ----- 每秒 -----

    def tick(self, now):
        if self.store.due(now):
            self.save()
        for who, m in self.a.house.people.items():
            if m.routine == "water" and not m.path and m.arrived and who not in self.a.preview:
                self.water(who, now)
        day = london(now).date()
        if day != self.day:  # 过了零点，薄荷长一格
            self.day = day
            self.redraw()

    def items(self, now):
        n, got = self.shown()
        age, thirsty = self.stage(now), self.dry(now) >= DRY
        out = [("puzzle", (n % len(pics.PICTURES), got), lambda: pics.table(n, got), 192, 77, "lounge"),
               ("mint", (age, thirsty), lambda: pics.mint(age, thirsty), 262, 13, "lounge")]
        if self.photos:
            p = self.photos[-1]
            out.append(("photo", (tuple(p["cast"]), p["sky"]), lambda: pics.small_photo(p["cast"], p["sky"]), 297, 3, "lounge"))
        done = self.board()[0] - 1
        if done >= 0:
            out.append(("poster", done % len(pics.PICTURES), lambda: pics.small_puzzle(done), 297, 14, "lounge"))
        return out

    def news(self, now):
        if self.fresh is None or self.a.root.state() == "iconic" or pocket.reminder(self.a, now):
            return None
        self.until = self.until or now + SAY
        if now > self.until:
            return None
        return "拼图", GOLD, lambda: self.open("puzzle"), "一幅拼图拼完了，点开看看", False

    def open(self, spot=""):
        from src.activities.crafts_ui import Works
        self.show(lambda: Works(self)).turn(spot)

    def seen(self):
        if self.fresh is not None:
            self.fresh, self.until = None, 0
            self.save()

    def close(self):
        if self.store.failed:
            self.save()
