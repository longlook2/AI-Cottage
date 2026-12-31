"""前一两天真发生过的事，聊天时偶尔提起：昨晚的连载、拼完的拼图、摘下的薄荷、合照、周报、赴过的约。
只说记录里有的，每件事最多聊一次，聊过的记在 echoes.json。台词照原样说，不交给模型改，免得改成没发生的事。"""
import random
import re
from datetime import timedelta
from pathlib import Path

from src.residents.banter import NAMES
from src.activities.plays import PLAYS
from src.residents.promises import VERBS
from src.usage.records import load_save, save_json
from src.ui.wharf import london

DAILY, GAP = 2, 3 * 3600  # 一天最多两次，隔三小时以上
SOON = 2 * 3600           # 刚发生的先不提

# 每集一行：演了什么 | 看完想问什么 | 猜。最后一集没有后续，改成 没看的人问 | 看过的人答。只写那一集演到的。
SCENES = {
    "mars": """
箱子自己咚咚咚响了三下|箱子里到底装了什么？|我猜是活的，还会敲门
面粉上多出一串圆圆的脚印|谁的脚是圆的？|我猜不是人，就住在那个箱子里
豆子把水全浇给了小树苗|阿禾到底是谁？|我猜船长认识，他藏着话呢
豆子把自己的电池拆给了暖灯|豆子还能醒过来吗？|我猜船长有办法
船长为豆子拆了自己的旧手表|快到火星了，阿禾还在等吗？|我猜在，那边有灯在闪
玻璃房里开满了白花|那棵小树种活了？|豆子留下来陪着小树了""",
    "light": """
没有岛的地方，有盏灯在闪|那边到底是谁？|我猜那个人在等回信
阿岚拿手电筒，照样子回了信号|短短长是什么意思？|我猜是在打招呼
石屋里炉子还热，就是没有人|屋里的人去哪儿了？|我猜走不远，水壶还冒着汽
灯光和钟声把渔船领了出来|对面的灯怎么不亮了？|我猜是风太大，灯坏了
短短长的意思，原来是早点睡|老周还会回来吗？|我猜会，他一直惦记着灯塔
老周回来了，亲手按下了大灯|他不是看不清吗？|阿岚扶着他，爬了两百级台阶""",
    "train": """
七节的火车，车尾多出来一节|那琴声是谁弹的？|我猜是个坐过站的人
第八节锁着，里面还有人说话|车怎么突然停了？|我猜是前面的路不通了
乘客都拿着饭盆，下去铲雪|喊大家喝汤的是谁？|我猜就是第八节里的人
第八节里坐着三位老乐手|只剩两小时，赶得到吗？|我猜赶得到，就差一点点
小樵提着灯，走在车头前面带路|站台都锁门了，怎么办？|我猜会有人出来开门
老乐手在雪地里吹响了第一声|山下的人听见了吗？|窗户一扇一扇都亮了""",
    "post": """
有封信上写着，给最深处的你|最深处住着谁？|我猜八爷知道，他墨水都打翻了
小贝骑着海龟，一路去送信|海沟底下那点光是什么？|我猜是收信的在等
那排尖牙，是条爱看书的灯笼鱼|底下是谁在叹气？|我猜就是收信的那位
信被一股暖流卷走了|那封信到底是谁寄的？|我猜八爷心里有数
八爷八只手一起，抓住了那封信|八爷的信是写给谁的？|我猜是唱歌陪他睡着的那位
鲸鱼又唱起了那首歌|最深处住的是鲸鱼呀？|八爷当面把信念给它听了""",
    "bread": """
牛角包少了一只，还留了张卡|偷面包还提意见，他是谁？|我猜他自己也会烤面包
窗上的铃铛，全被系成了蝴蝶结|怎么会有两串脚印？|我猜他带了个小帮手
小丁拿三颗扣子，当面包钱|配方本是谁拿走的？|我猜不是小丁，他刚当上学徒
阿圆爬上屋顶，堵住了怪盗|配方本还拿得回来吗？|我猜能，已经知道在谁手里了
金老板蹲在炉子边上哭|最后一页怎么在怪盗帽子里？|我猜他早就认识奶奶
街口摆出长桌，大家一起吃面包|金老板也来了吗？|头一盘还是金老板端来的"""}
SCENES = {k: [r.split("|") for r in v.strip().splitlines()] for k, v in SCENES.items()}
# 每幅拼图里藏着的那一下，和 crafts_art.PICTURES 的顺序一样。
HIDDEN = ("栏杆边站着四个人", "有只知更鸟，猫一直盯着它", "水里探出一只海豹", "花箱底下睡着一只狐狸", "高架桥底下有个雪人", "山坡上有一只小鹿")

# 一起经历过的人聊：谁说哪句都行，按顺序轮。
TOGETHER = {
    "show": (("{昨}的《{剧}》，我还在想呢", "我也是。{幕}", "{问}", "{猜}", "要是猜错了呢？", "猜错的，下一集负责搬靠垫"),
             ("《{剧}》{昨}演到第{集}集了", "{幕}，那段我记得最牢", "我就想知道，{问}", "{猜}", "这个猜法，我也投一票", "先别急，等下一集就知道"),
             ("刚才又想起{昨}那集《{剧}》", "想到哪儿了？{问}", "对，就想这个。{猜}", "可是别忘了，{幕}", "有道理，那我再想想", "那就等下一集，看谁猜得准")),
    "last": (("《{剧}》{昨}演完了，有点舍不得", "最后那里，{幕}", "{猜}，这个结尾我喜欢", "那以后晚上看什么？", "看过的也能重温", "行，重温的时候叫上我"),
             ("{昨}那集，把《{剧}》看完了", "一共六集，还是结尾最好", "我就记着那一下，{幕}", "对，{猜}", "哪天从第一集再看一遍？", "好，靠垫还放老地方")),
    "puzzle": (("《{画}》拼完了，挂在客厅墙上", "前前后后拼了{场}场呢", "{藏}，你们看见没有？", "看见了，就在最后几块里", "下一幅拼什么？", "拆开就知道，先找四个角"),
               ("路过客厅，又看了一眼那幅拼图", "《{画}》吧？{昨}刚拼完", "挂得挺正", "凑近看，{藏}", "最后几块拼上，才看得出来", "下一幅也别急，慢慢找")),
    "mint": (("{昨}那壶薄荷茶，还想再喝一杯", "叶子是窗台上现采的", "那盆剪完，还剩多少？", "剩一小截，得重新长", "那这几天记得浇水", "谁路过谁浇，也别浇太多"),
             ("窗台那盆薄荷，{昨}采了一把", "泡成一壶，喝着真清爽", "可惜就采了那么一把", "剪短了才长得密", "那等它长满，再采一回", "行，到时候再泡一壶")),
    "photo": (("{昨}那张合照，看过了吗？", "看过了，挂在客厅墙上", "拍的时候有人说，{话}", "是{人}说的，我记着呢", "那这句也写在照片背面", "行，字写小一点，别透过来"),
              ("相册里多了一张新合照", "{昨}拍的那张吧，我也在里面", "小的那张，挂在客厅墙上了", "进门就能看见，位置挺好", "下回换个地方拍？", "行，先想好谁站中间")),
    "date": (("说好一起{事}，{昨}还真去了", "说到就得做到", "当初是谁先提的？", "是{人}，那句话还记着呢", "那下一回，换个人来提", "行，谁提都算数"),
             ("{昨}那次{事}，总算没白约", "约好了又忘掉，才叫白约", "那次就{数}个人，够热闹了", "再多一个，也坐得下", "那得先把靠垫找齐", "早找齐了，都在沙发上")),
    "paper": (("这一期周报看了吗？", "看了，一共聚了{场}场", "谁去得最多？", "是{多}，{多次}场", "那谁去得最少？", "是{少}，{少次}场，得多叫几回"),
              ("周报上印了一句{人}说的话", "哪一句？", "就这句，{话}", "这句挺好，该印上去", "那下一期印谁的？", "谁说得有意思，就印谁的")),
}
# 有人在场、有人不在：没赶上的问，在场的答。写成 (谁说, 话)，问的和答的各自轮。
ASKING = {
    "show": ((("问", "{昨}那集我没看，演到哪儿了？"), ("答", "《{剧}》第{集}集，{幕}"), ("问", "{问}"), ("答", "{猜}，也不一定准"), ("问", "那下一集，我得早点来坐好"), ("答", "来吧，靠垫给你留一个")),
             (("问", "听说{昨}的《{剧}》挺好看？"), ("答", "好看，{幕}"), ("问", "等等，后面的先别告诉我"), ("答", "后面还没放呢，都在猜"), ("问", "那我只问一句，{问}"), ("答", "{猜}"))),
    "last": ((("问", "《{剧}》的结局，我没赶上"), ("答", "结局真好，{幕}"), ("问", "{问}"), ("答", "对，{猜}"), ("问", "可惜，我光听你说了"), ("答", "能重温，到时候再看一遍")),),
    "puzzle": ((("问", "客厅墙上那幅拼图，哪天拼完的？"), ("答", "{昨}拼完的，叫《{画}》"), ("问", "一共拼了多久？"), ("答", "前后{场}场，每次拼一点"), ("问", "最后几块拼的是什么？"), ("答", "{藏}，你凑近了看")),),
    "mint": ((("问", "窗台那盆薄荷，怎么短了一截？"), ("答", "{昨}采了一把，泡茶喝了"), ("问", "我怎么一口都没喝着？"), ("答", "那会儿你不在，就泡了一壶"), ("问", "下回也给我留一杯"), ("答", "好，等它长满，先喊你一声")),),
    "photo": ((("问", "墙上那张新合照，怎么没有我？"), ("答", "{昨}拍的，那会儿就{数}个人在"), ("问", "那下回喊我一声"), ("答", "行，给你留个位置"), ("问", "我要站中间"), ("答", "站中间的，得负责数三二一")),),
    "date": ((("问", "{昨}你们去{事}了？"), ("答", "对，之前就说好的"), ("问", "谁先提的？"), ("答", "是{人}提的，大家都记着"), ("问", "难怪，客厅那会儿那么热闹"), ("答", "可不是，坐了好一阵子")),),
}
TITLES = {"show": "聊聊那集连载", "last": "连载看完了", "puzzle": "拼完的那幅", "mint": "那壶薄荷茶", "photo": "新挂的合照", "date": "说好就去了", "paper": "这一期周报"}
WHOLE = re.compile("三、二、一|上次|昨|主人|前天|[（）(]")


def count(n):
    """二十二、三这样的说法。只用到九十九。"""
    d = "零一二三四五六七八九"
    return str(n) if n > 99 else d[n] if n < 10 else (d[n // 10] if n > 19 else "") + "十" + (d[n % 10] if n % 10 else "")


def ago(at, now, night=False):
    """昨天、前天。太近或太久就是空的。night 是晚上的事，凌晨也算前一晚。"""
    a, b = (london(t).replace(tzinfo=None) - timedelta(hours=5 if night else 0) for t in (at, now))
    days = (b.date() - a.date()).days
    if now - at < SOON or london(now).hour < 5:
        return ""
    return {0: "" if night else "今天", 1: "昨晚" if night else "昨天", 2: "前天晚上" if night else "前天"}.get(days, "")


def clause(text):
    """原话里能单独引的那半句。"""
    return next((s for s in re.split("[，。！？～…]", text) if 4 <= len(s) <= 11 and not WHOLE.search(s)), "")


def fill(text, who, cast, words):
    """填进真的内容。提到说话的人自己就说“我”，两个人时对方是“你”。"""
    def put(m):
        v = words[m[1]]
        return ("我" if v == who else "你" if len(cast) == 2 and v in cast else NAMES[v]) if v in NAMES else str(v)
    text = re.sub(r"\{(\w+)\}", put, text)
    if len(cast) == 2:
        text = text.replace("你们看见", "你看见")
    text = re.sub("([？！])[。]", r"\1", text)
    return text if text[-1] in "。！？～" else text + "。"


class Echoes:
    def __init__(self, home, rng=None):
        self.path, self.rng = Path(home) / "echoes.json", rng or random
        self.parts = dict  # 返回小屋里的部件，界面装好后换上
        data = load_save(self.path)
        rows = data.get("told") if isinstance(data, dict) else None
        self.told = [r for r in rows if isinstance(r, list) and len(r) == 2 and isinstance(r[0], str) and type(r[1]) in (int, float) and 0 < r[1] < 1e10] if isinstance(rows, list) else []

    def mark(self, key, now):
        """聊过了，不再提。没存上也不要紧，这次开着的时候记得。"""
        self.told = [*self.told, [key, int(now)]][-200:]
        try:
            save_json(self.path, dict(v=1, told=self.told))
        except OSError:
            pass

    def ready(self, now):
        day = london(now).date()
        return sum(london(at).date() == day for _, at in self.told) < DAILY and all(not 0 <= now - at < GAP for _, at in self.told)

    def events(self, now, history=(), plans=()):
        """最近一两天的事：(编号, 哪一类, 当时在场的人, 台词里要填的, 话题)。"""
        parts, out = self.parts() or {}, []
        if show := parts.get("theatre"):
            row = next((r for r in show.log if not r["replay"]), None)
            if row and (when := ago(row["at"], now, True)):
                play, ep = row["play"], row["ep"]
                a, b, c = SCENES[play][ep - 1]
                seen = {k for r in show.log if (r["play"], r["ep"]) == (play, ep) for k in r["cast"]}  # 后来重温过的也算看过
                name = PLAYS[play].name
                out.append((f"show-{play}-{ep}", "last" if ep == len(SCENES[play]) else "show", seen,
                            dict(昨=when, 剧=name, 集=count(ep), 幕=a, 问=b, 猜=c), f"旧事·《{name}》第{count(ep)}集"))
        if craft := parts.get("crafts"):
            for n, at, times, who in craft.finished()[-1:]:
                if when := ago(at, now):
                    out.append((f"puzzle-{n}", "puzzle", set(who), dict(昨=when, 画=craft.name(n), 场=count(times), 藏=HIDDEN[n % len(HIDDEN)]), "旧事·拼完的那幅拼图"))
            for r in craft.mint["cuts"][-1:]:
                if when := ago(r["at"], now):
                    out.append((f"mint-{r['id']}", "mint", set(r["cast"]), dict(昨=when), "旧事·自己种的薄荷茶"))
            for r in craft.photos[-1:]:
                if when := ago(r["at"], now):
                    out.append((f"photo-{r['id']}", "photo", set(r["cast"]), dict(昨=when, 数="两三四"[len(r["cast"]) - 2], 人=r["quote"][0], 话=clause(r["quote"][1])), "旧事·新挂的合照"))
        if (paper := parts.get("weekly")) and paper.reports:
            r = paper.reports[-1]
            here = sorted((n, k) for k, n in r["here"].items())
            quote = next(((q["who"], c) for q in r["quotes"] if (c := clause(q["text"]))), ("claude", ""))
            if ago(r["made"], now) and r["count"] > 3:
                clear = here[0][0] < here[1][0] and here[-1][0] > here[-2][0] and here[0][0]
                out.append((f"paper-{r['week']}", "paper", set(NAMES), dict(场=count(r["count"]) if clear else "", 多=here[-1][1], 多次=count(here[-1][0]),
                            少=here[0][1], 少次=count(here[0][0]), 人=quote[0], 话=quote[1]), "旧事·小屋周报"))
        first = {p["id"]: p for p in plans}
        for e in history:
            if e.get("cut") or not e.get("plan") or e["kind"] not in ("coffee", "card", "game", "puzzle"):
                continue
            p, at = first.get(e["plan"]), e.get("finished") or e["at"]
            if p and not e.get("missed") and (when := ago(at, now)):
                out.append((f"date-{e['plan']}", "date", set(e["cast"]), dict(昨=when, 事=VERBS[e["kind"]], 人=p["cast"][0], 数="两三四"[len(e["cast"]) - 2]), "旧事·那次说好的" + VERBS[e["kind"]]))
        done = {k for k, _ in self.told}
        return [e for e in out if e[0] not in done]

    def pick(self, cast, now, history=(), plans=()):
        """挑一件在场有人知道的。返回 (标题, 台词, 话题, 编号)，没有就 None。"""
        if not self.ready(now):
            return None
        events = [e for e in self.events(now, history, plans) if e[2] & set(cast)]
        self.rng.shuffle(events)
        for key, kind, there, words, topic in events:
            if said := self.tell(kind, there, words, cast):
                return TITLES[kind], said, topic, key
        return None

    def tell(self, kind, there, words, cast):
        """都在场就一起聊，有人没赶上就由他来问。缺内容的那套不用。"""
        fits = lambda lines: all(words.get(k) != "" for s in lines for k in re.findall(r"\{(\w+)\}", s))
        if set(cast) <= there:
            sets = [s for s in TOGETHER[kind] if fits(s)]
            if not sets:
                return None
            return [(k, fill(s, k, cast, words)) for k, s in zip(list(cast) * 3, self.rng.choice(sets))]
        sets = [s for s in ASKING.get(kind, ()) if fits([t for _, t in s])]
        if not sets:
            return None
        rows = self.rng.choice(sets)
        turn = {"问": [k for k in cast if k not in there], "答": [k for k in cast if k in there]}
        used, out = {"问": 0, "答": 0}, []
        for role, s in rows:
            who = turn[role][used[role] % len(turn[role])]
            used[role] += 1
            out.append((who, fill(s, who, cast, words)))
        return out
