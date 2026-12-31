"""连载剧场：每晚一集，接着上次往下演。演完整才算数，中途散场下次还是这一集。"""
from datetime import timedelta
import re
import time

from src.core import hearth
from src.residents import reply
from src.residents.banter import NAMES
from src.core.nook import Part
from src.activities.plays import EPISODES, ORDER, PLAYS
from src.residents.promises import pending
from src.ui.wharf import london

GOLD = "#ffd28d"
KEEP = 60  # 重温的记录只留最近这些，头一次放映的一直留着


def night(now):
    """早上五点换日，凌晨还算前一晚。"""
    return (london(now).replace(tzinfo=None) - timedelta(hours=5)).date().isoformat()


def evening(now):
    hour = london(now).hour
    return hour >= 17 or hour < 5


class Show:
    """这一场放哪一集。Scene 只认这几样：title、captions、said、script、read。"""

    def __init__(self, play, ep, replay=False):
        self.play, self.ep, self.replay = play, ep, bool(replay)
        self.p, self.e = PLAYS[play], PLAYS[play].eps[ep - 1]
        self.title = f"《{self.p.name}》第 {ep} 集"
        self.captions = (("开场：" if ep == 1 else "前情：") + self.e.recap, *("画面：" + s for s, _ in self.e.shots),
                         ("剧终：" if ep == EPISODES else "片尾：") + self.e.hook[0])

    def said(self, cast):
        """写好的台词。两三个人说前六句，最后一个画面安静看完。"""
        return [(cast[i % len(cast)], s) for i, s in enumerate(self.e.said[:8 if len(cast) == 4 else 6])]

    def script(self, cast, plan=None):
        """请本地模型照这一集的画面接话。只给看得到的画面，它也就剧透不了。"""
        count = 8 if len(cast) == 4 else 6
        turns = [NAMES[cast[i % len(cast)]] for i in range(count)]
        known = [n for n, first in self.p.names.items() if first <= self.ep and self.told(n)]
        num = "一二三四"
        system = ("几个朋友窝在沙发上看短剧，写他们边看边说的话。中文口语，简短自然，像真人插嘴：猜剧情、替人物着急、惊呼、打趣。"
                  "只说眼前这个画面，后一句接前一句。画面已经写在字幕上，不要复述。剧里没有的人和事不要编。不打比方。只写标题和台词。"
                  "比如画面是「门开了，屋里没有人」，可以这样接：「门自己开的？」「先别进去，喊一声试试。」")
        shots = "\n".join(f"画面{num[i]}：{self.e.shots[i][0]}（{turns[2 * i]}和{turns[2 * i + 1]}各说一句）" for i in range(count // 2))
        user = (f"短剧《{self.p.name}》第{num[self.ep - 1] if self.ep <= 4 else '五六'[self.ep - 5]}集，{self.p.kind}。" + (f"剧中人物：{'、'.join(known)}。" if known else "")
                + f"\n前情：{self.e.recap}\n{shots}\n\n看剧的人：\n" + "\n".join(NAMES[k] + "：" + re.sub("[^，。]*猫[^，。]*，?", "", hearth.CHAR[k]) for k in cast)  # 不提猫，不然什么都猜是猫干的
                + ("\n这集他们看过，这次是重温。" if self.replay else "\n他们没看过后面，只能猜。")
                + f"\n\n第一行写标题，四到六个汉字。接着按顺序说{'八' if count == 8 else '六'}句，每句十五字以内：{'、'.join(turns)}。")
        user = user.replace("<", "").replace(">", "")
        prompt = f"<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n"
        grammar = ('root ::= "标题：" [一-鿿]{2,10} br ' + " br ".join(f'"{t}：" line' for t in turns)
                   + '\nbr ::= " "{0,3} "\\n" "\\n"?\nline ::= [' + hearth.words("像猫") + "]{3,20} [！。？]")
        return ("赴约·movie" if plan else "现场·movie"), prompt, grammar, ()

    def told(self, name):
        """名字已经在字幕里出现过。"""
        return any(name in e.recap + e.hook[0] + "".join(s for s, _ in e.shots) for e in self.p.eps[:self.ep])

    def read(self, raw, cast, topic=""):
        out = hearth.parse(raw, cast, topic)
        shots = [re.sub("[^一-鿿]", "", s) for s, _ in self.e.shots]
        for _, s in out[1]:
            if any(n in s for n, first in self.p.names.items() if first > self.ep):
                raise ValueError("剧透了后面的人物")
            if "主人" in s:
                raise ValueError("扯到剧外去了")
            words = re.sub("[^一-鿿]", "", s)
            if any(words[i:i + 7] in shot for shot in shots for i in range(len(words) - 6)):
                raise ValueError("在念字幕")
        return self.title, *out[1:]


class Theatre(Part):
    key, label = "theatre", "连载剧场"
    spots = (("theatre", 120, 10, 8, 15, "连载剧场"),)

    def __init__(self, app):
        super().__init__(app)
        self.store = reply.Store(app.home, "theatre.json")
        self.want = self.seen = None
        data = self.store.load()
        data = data if isinstance(data, dict) else {}
        at = data.get("at") if isinstance(data.get("at"), dict) else {}
        self.at = {k: at[k] if type(at.get(k)) is int and 0 <= at[k] <= EPISODES else 0 for k in ORDER}
        self.play = data["play"] if data.get("play") in ORDER else ORDER[0]
        self.log = [r for r in data.get("log", ()) if self.valid(r)] if isinstance(data.get("log"), list) else []
        for r in self.log:  # 进度坏了，就按放映记录补回来
            self.at[r["play"]] = max(self.at[r["play"]], r["ep"])
        app.house.theatre = self  # 自发活动和约定从小屋这里问今晚放什么
        for e in reversed(app.social.history):  # 上次关得太急，聚会记下了，这里没来得及记
            self.done(e, e.get("cut"))

    @staticmethod
    def valid(r):
        try:
            return (r["play"] in ORDER and type(r["ep"]) is int and 1 <= r["ep"] <= EPISODES and type(r["at"]) is int and 0 < r["at"] < 1e10
                    and isinstance(r["id"], str) and re.fullmatch(r"\d{4}-\d\d-\d\d", r["night"]) and isinstance(r["replay"], bool)
                    and isinstance(r["cast"], list) and 2 <= len(r["cast"]) <= 4 and all(k in NAMES for k in r["cast"])
                    and len(r["quote"]) == 2 and r["quote"][0] in r["cast"] and isinstance(r["quote"][1], str) and len(r["quote"][1]) < 100)
        except (TypeError, KeyError, IndexError):
            return False

    def save(self):
        old = [r for r in self.log if r["replay"]][KEEP:]
        self.log = [r for r in self.log if r not in old]
        self.store.save(dict(v=1, play=self.play, at=self.at, log=self.log))

    # ----- 今晚放什么 -----

    def aired(self, now):
        """今天已经放过的新一集。全部演完以后，重温也算。"""
        over = all(n >= EPISODES for n in self.at.values())
        return next((r for r in self.log if r["night"] == night(now) and (over or not r["replay"])), None)

    def coming(self):
        """轮到哪部。手上这部演完了，自动接下一部没演完的。"""
        i = ORDER.index(self.play)
        return next((k for k in (*ORDER[i:], *ORDER[:i]) if self.at[k] < EPISODES), None)

    def tonight(self, now):
        """今晚放哪一集。放过了就是重温。"""
        row = self.aired(now)
        if row:
            return Show(row["play"], row["ep"], True)
        key = self.coming()
        if key:
            return Show(key, self.at[key] + 1)
        last = {(r["play"], r["ep"]): r["at"] for r in reversed(self.log)}  # 都演完了，挑最久没看的那集
        return Show(*min(((k, n) for k in ORDER for n in range(1, EPISODES + 1)), key=lambda one: last.get(one, 0)), True)

    def pick(self, now, background=False):
        """聚会要放电影时来问。最小化时主人看不见，不放新的。"""
        if self.want:
            return Show(*self.want, True)
        show = self.tonight(now)
        if background and not show.replay and self.log:
            return Show(self.log[0]["play"], self.log[0]["ep"], True)
        return show

    def free(self, now, background=False):
        """小人能不能自己想起来放电影：只在晚上，今晚还没放，也没有约好要看。"""
        if background or not evening(now) or self.aired(now):
            return False
        return not any(p["kind"] == "movie" and pending(p) and night(p["due"]) <= night(now) for p in self.a.social.plans.items)

    def start(self, replay=None, cast=None):
        """马上开演。replay 是 (哪部, 第几集)，不给就放今晚这集。放不了时返回原因。"""
        a, now = self.a, time.time()
        if a.house.scene:
            return "先等他们聚完这一场。"
        if a.house.quiet:
            return "大家正在陪读，读完再看。"
        if a.chat_blocked():
            return a.chat_why()
        self.want = replay
        try:
            why = a.social.begin(a.house, now, "movie", cast, a.settings["cameos"])
        finally:
            self.want = None
        if not why:
            a.notice_end = a.chat_idx = 0
            a.sync_chat(now, None)
            a.beat(once=True)
        return why

    def switch(self, key):
        if key in ORDER and key != self.play:
            self.play = key
            self.save()

    def first(self, play, ep):
        """头一次看这集的记录。"""
        return next((r for r in self.log if (r["play"], r["ep"]) == (play, ep) and not r["replay"]), None)

    # ----- 小屋来叫 -----

    def done(self, entry, cut):
        show = entry.get("show")
        if cut or not isinstance(show, dict) or not entry.get("said"):
            return
        row = dict(id=str(entry.get("event_id")), play=show.get("play"), ep=show.get("ep"), at=entry.get("finished") or entry["at"], night=night(entry["at"]),
                   cast=list(entry["cast"]), quote=list(entry["said"][-1]), replay=bool(show.get("replay")))
        if not self.valid(row) or any(r["id"] == row["id"] for r in self.log):
            return
        if row["ep"] <= self.at[row["play"]]:  # 以前看过的只算重温
            row["replay"] = True
        elif not row["replay"]:
            self.play = row["play"]
        self.at[row["play"]] = max(self.at[row["play"]], row["ep"])  # 剧场的记录丢了，聚会里还记着看到哪
        self.log.insert(0, row)
        self.save()
        self.remember(entry, Show(row["play"], row["ep"], row["replay"]))
        self.redraw()

    def remember(self, entry, show):
        """记忆里写清看的是哪一集，不只写看电影。"""
        books, changed = self.a.social.memory, False
        for k in entry["cast"]:
            for r in books.books[k]:
                if r["at"] == entry["at"] and r["kind"] == "movie" and "一起看电影" in r.get("note", ""):
                    r["note"] = r["note"].replace("一起看电影", ("一起重温了" if show.replay else "一起看了") + show.title, 1)[:100]
                    changed = True
        if changed:
            books.save()

    def tick(self, now):
        if self.store.due(now):
            self.save()
        s = self.a.house.scene
        state = id(s) if s else 0, night(now), evening(now), len(self.log), self.a.chat_blocked(), self.a.house.quiet
        if state != self.seen:
            self.seen = state
            if self.win:
                self.win.message = ""  # 「开场啦」这类话过了时候就收起
            self.redraw()

    def items(self, now):
        from src.art import theatre_art
        key, new = self.tonight(now).play, evening(now) and not self.aired(now)
        return (("theatre", (key, new), lambda: theatre_art.wall(key, new), 119, 9, "lounge"),)

    def news(self, now):
        """傍晚还没放，安静提一句。快到时间的约定更要紧，让它先说。"""
        if not 17 <= london(now).hour < 21 or self.aired(now) or self.a.house.scene:
            return None
        if any(abs(p["due"] - now) <= 1800 for p in self.a.social.plans.waiting()):
            return None
        show = self.tonight(now)
        text = "今晚有新一集" if self.a.settings.get("private") else ("今晚重温" if show.replay else "今晚") + f"第 {show.ep} 集 · 《{show.p.name}》"
        return "剧场", GOLD, self.open, text, False

    def open(self, spot=""):
        from src.activities.theatre_ui import Playbill
        self.show(lambda: Playbill(self))
