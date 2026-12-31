"""故事和对白换成界面语言。只在显示时换：存下来的、用来认约定的，一直是中文原句。

中文写在各自的文件里（topics、plays、promises……），译文在 tale_<语言>.py，按 sources() 的顺序一行对一行。
查得到的才换。小屋主人写的字和模型现写的中文不在表里，原样显示。"""
import importlib
import re
import zlib
from functools import lru_cache

ENDS = "。！？～…"
PREFIX = "我说，|刚才，|你看见没，|你们看见没，|看见了，|刚才那一下，|记得，"  # 后面接着另一句现成的话
CAPTIONS = "开场：|前情：|画面：|剧终：|片尾："
WHEN = "今天|昨天|昨晚|前天|前天晚上|早些时候|前几天|上回"
DAYS = "周一|周二|周三|周四|周五|周六|周日"
SOLO = "聊天|串门|看连载|看电影|干活|休息|歇着|歇口气|沙发上坐坐|陪主人坐着|在沙发上歇着"  # 「在做什么」里 SAY 和 LEISURE 以外的
# 一起做过的事，接在「咱们」后面
DID = "看电影|喝咖啡|拼图|写卡片|玩游戏|拍合照|串门聊天|坐一起聊了半天|接星星|聊到{题}|看了{题}|重温了{题}"
# 散在代码里、拼起来说的句子。{} 里的字决定认什么，见 Tale.slot
LOOSE = """啊？我刚才在倒水，没看见|就一小会儿，我也差点错过|下回谁先看见，就喊一嗓子|行，嗓门我有|那我先把拖鞋穿好，随时能跑
我也在，看得清清楚楚|我揉了两回眼睛|该记到本子上，写清楚几点|我看了钟，记得住|那你来写，我去拿笔
我还愣了一下|要是再来一回，得喊上大家|行，谁先看见谁喊一声|那我坐窗边，看得远|我就守在门口这边
我也看见了，没敢出声|我到现在还想着呢|下回拿相机拍下来|好，相机就放在手边|说好了，谁也别吓着它
还记得呢，我以为你忘了|说过就得做，现在就来吧|好，要我帮什么忙？|你坐着就行，我来|那我可等着了
说过，我还记着呢|今天正好有空，说做就做|行，那咱们现在就开始|好了，这下不欠你的了|不错，说到做到
算数，我正想跟你说呢|那就今天？|就今天，等我两分钟|我还以为你忘了|说过的话，我都记着
是我说的，没忘|那今天有空吗？|有空，现在就行|好，我来给你搭把手|两个人做，快多了
我说话算数，上次说的是，{话}|上次我说，{话}|你上次说，{话}，还算数吗？|上次谁说的，{话}|我还说，{话}|你还说，{话}|{名}还说，{话}
说到做到|算我一份！|我也记得|我就在隔壁，想说话随时叫我|上回你说「{原}」，我还记得|在休息
{名}在干活，做完就过来|{名}在休息，还没起来|{名}正和{友}{活}呢|{名}刚起身，要去{活}|{名}刚和{友}一起{活}，在歇着|{名}在{活}
又聊起{题}|上次的《{书}》|以前的事|刚才的奇遇|上次说好的事|刚才的事
和{友}一起{事}|和{友}如约一起{事}|和{友}约好一起{事}|和{友}商量一起{事}|和{友}一起玩游戏，聊到{题}|去{友}那儿串门，聊到{题}|{名}来串门，聊到{题}|和{友}聊到{题}|和{友}拍合照，聊到{题}|和{友}一起看了{题}|和{友}一起重温了{题}|和{友}一起玩游戏|和{友}拍合照
，约好一起{事}|。我说「{引}」|今天{记}
沙发上歇着，等人来聊天|这句是写好的回答"""


def grid():
    """散句，一行几条。"""
    return [tuple(r.split("|")) for r in LOOSE.splitlines()]


def doing():
    from src.residents import house
    from src.residents import reply
    return tuple(dict.fromkeys([*reply.SAY.values(), *house.LEISURE.values(), *SOLO.split("|")]))


@lru_cache(None)
def sources():
    """全部要翻的中文：{哪一节: [(一行里的几格), …]}。译文文件照这个顺序写。"""
    from src.residents import banter
    from src.residents import echoes
    from src.core import hearth
    from src.life import moments
    from src.residents import owner_friends
    from src.residents import owner_life
    from src.activities import plays
    from src.residents import promises
    from src.residents import reply
    from src.activities import seat
    from src.residents import topics
    out = {k: [(t, *r[1]) for t, r in v.items()] for k, v in topics.BONES.items()}
    out |= {"invite " + k: [(t, *r[1]) for t, r in v.items()] for k, v in topics.INVITES.items()}
    out["banter"] = [(t, *said) for some in (banter.VISITS, banter.CHAT, banter.TOPICS.values(), banter.GAMES, banter.PHOTOS, banter.TRIO_CHATS) for t, said in some]
    out["closings"] = list(banter.CLOSINGS.values())
    out["plays"] = [row for p in plays.PLAYS.values() for row in ((p.name, p.kind, p.blurb, *p.names), *((e.name, e.recap, *(s for s, _ in e.shots), *e.said, e.hook[0]) for e in p.eps))]
    out["dates"] = [(t, *said) for some in (promises.SCRIPTS, promises.GROUP_SCRIPTS, promises.FAMILY) for t, said in some.values()]
    out["asking"] = [(t, *said) for sizes in promises.GROUP_INVITES.values() for some in sizes.values() for t, said in some] + list(promises.DUOS)
    out["scenes"] = [tuple(r) for some in echoes.SCENES.values() for r in some]
    out["echoes"] = [tuple(s) for some in echoes.TOGETHER.values() for s in some] + [tuple(t for _, t in s) for some in echoes.ASKING.values() for s in some] + [tuple(echoes.TITLES.values()), echoes.HIDDEN]
    out["tales"] = [(t.name, t.intro, *t.left[:2], *t.right[:2], t.hint) for t in moments.TALES.values()]
    out["past"] = [hearth.OPEN, hearth.SURE, hearth.MINE, hearth.YOURS, *(p for some in hearth.LAST.values() for p in some), *hearth.THEN, *hearth.ASK_YOU, *hearth.IDLE, *hearth.DUET, tuple([*hearth.THEN_WHAT.values(), "那次聚会"])]
    out["extra"] = [part for some in topics.FILL.values() for part in some] + [topics.COUNT, *topics.GREET, tuple(dict.fromkeys(y for r in topics.YES for y in r))]
    out["loose"] = grid()
    out["words"] = [tuple(s.split("|")) for s in (WHEN, DAYS, "我|你", "两|三|四", PREFIX, DID)] + [tuple(topics.THINGS.values()), ("{时}{们}一起{事}{吧}",), doing(), tuple(CAPTIONS.split("|"))]
    out["replies"] = [tuple(s.removesuffix(reply.OPEN_TEAM) for s in said) for some in reply.CANNED.values() for said in some.values()]
    out["care"] = [*reply.WORTH.values(), tuple(s.removesuffix(reply.HELP_LINE) for s in reply.CARE.values()), (reply.HELP_LINE, reply.OPEN_TEAM), reply.STAY, reply.AFTER]
    out["telling"] = [(said,) if isinstance(said, str) else said for some in reply.TELL.values() for said in some.values()]
    out["seat"] = [said for some in seat.GREET.values() for said in some.values()] + [tuple(seat.BYE.values())]
    out["friends"] = [p for p in owner_friends.PRESENTS.values()] + [(d.title, d.line) for d in owner_life.DATES.values()]
    return out


def stamp():
    """中文原句的指纹。改了中文，测试会提醒把译文也改掉。"""
    return zlib.crc32("\n".join("|".join(r) for some in sources().values() for r in some).encode())


def read(text):
    """译文文件：# 开头是哪一节，下面一行一条，竖线隔开。"""
    out, rows = {}, None
    for line in text.strip().splitlines():
        if line.startswith("# "):
            rows = out[line[2:]] = []
        elif line:
            rows.append(tuple(line.split("|")))
    return out


def clip(s):
    return s.strip().rstrip("。.")


def number(s):
    if s.isdigit():
        return s
    d = "零一二三四五六七八九"
    a, ten, b = s.partition("十")
    return str((d.index(a) if a else 1) * 10 + (d.index(b) if b else 0)) if ten else str(d.index(s))


def bare(s):
    """没说是哪天，就把留给日子的空格去掉。"""
    return re.sub(" +", " ", s.replace("{昨}", "")).replace(" .", ".").strip(" 、,，")


PEOPLE = "Claude|Codex|Muse|Gemini"
SLOTS = {"昨": WHEN, "集": "[零一二三四五六七八九十]+", "数": "[两三四]", "名": PEOPLE, "友": f"(?:{PEOPLE})(?:、(?:{PEOPLE}))*", "时": "待会儿|等会儿|晚点|待会", "们": "(?:咱们|大家)?", "吧": "吗？|好不好？|吧？", "题": "[^。「」]+?", "引": "[^「」]+"}
SLOTS |= {k: SLOTS["集"] for k in ("场", "多次", "少次")} | {k: "我|你|" + PEOPLE for k in ("人", "多", "少", "甲", "乙")}


class Tale:
    def __init__(self, pack, code):
        self.pack = pack
        own, spare = (read(importlib.import_module("src.i18n.tale_" + c).TEXT) for c in (code, "en"))
        self.lines, self.bits, self.shapes, self.lead, self.did = {}, {}, [], {}, {}
        for part, rows in sources().items():
            for i, row in enumerate(rows):
                said = next((t[part][i] for t in (own, spare) if len(t.get(part, ())) == len(rows) and len(t[part][i]) == len(row)), None)
                if said:
                    self.add(part, i, row, said)
        self.shapes.sort(key=lambda s: -s[2])  # 写得越细的越先认

    def add(self, part, i, row, said):
        if part == "words" and (i < 5 or i == 9):
            name = ("昨", "周", "我", "数")[i] if i < 4 else ""
            if not name:
                self.lead |= zip(row, said)
            setattr(self, "row" + str(i), dict(zip(row, said)))
            return
        if part == "words" and i in (6, 8):
            setattr(self, "row" + str(i), dict(zip(row, said)))
            return
        if part == "extra" and (len(row) == 2 and row[0][-1] in "，？" and row[1][-1] == "，" or row[0] == "好啊，"):
            self.lead |= zip(row, said)
            return
        for zh, text in zip(row, said):
            shape = re.sub("[甲乙]", r"{\g<0>}", zh) if part in ("chat", "fest") and re.search("归甲|的是甲", zh) else re.sub(r"\{([xy])\}", lambda m: "{活}" if m[1] == "x" else "{友}", zh)
            shape = shape.replace("{}", "{昨}咱们{动}") if part == "past" else shape
            if re.fullmatch(r"\{\w+\}", shape):
                continue  # 整句都是填进来的，那一句自己有译文
            if "{" in shape:
                self.shape(shape, text.replace("{x}", "{活}").replace("{y}", "{友}").replace("{}", "{动}"), "did" if part == "words" and i == 5 else "")
                continue
            if part == "words" and i == 5:
                self.did[zh], text = text, bare(text)
            self.lines.setdefault(clip(zh), text)
            for bit in re.split("[，。！？～…]", zh):
                if len(bit) > 3:
                    self.bits.setdefault(bit, text)
            a, _, b = clip(zh).partition("，")
            if part == "tales" and b:  # 奇遇会拆成两句说
                one, _, two = text.partition(". ") if ". " in text else text.partition("。")
                if two:
                    self.lines.setdefault(a, one + ("." if ". " in text else "。"))
                    self.lines.setdefault(b, two)

    def shape(self, zh, text, group=""):
        names, seen = [], {}
        def put(m):
            k = m[1]
            if k in seen:
                return f"(?P=g{seen[k]})"
            seen[k] = len(names)
            names.append(k)
            return f"(?P<g{seen[k]}>{SLOTS.get(k, '.+?')})"
        parts = re.split(r"(\{\w+\})", clip(zh))
        body = "".join(re.sub(r"\{(\w+)\}", put, p) if p.startswith("{") else re.escape(p) for p in parts)
        body = body.replace("你们看见", "你们?看见").replace("你还有", "你们?还有")  # 两个人说「你」，再多就说「你们」
        self.shapes.append((re.compile(body + ("" if clip(zh)[-1] in ENDS else "。?")), text, sum(len(p) for p in parts if not p.startswith("{")), group, names))

    def slot(self, name, raw):
        """空格里填的那一段换成外文。换不了返回空，整句就不换。"""
        if name in ("昨", "数"):
            return (self.row0 if name == "昨" else self.row3).get(raw)
        if name in ("集", "场", "多次", "少次"):
            return number(raw)
        if name in ("人", "多", "少", "甲", "乙", "名"):
            return self.row2.get(raw, raw)
        if name == "友":
            return raw.replace("、", self.pack.comma)
        if name == "剧" or name == "画" or name == "书":
            return self.pack.words.get(raw) or self.lines.get(raw)
        if name == "事":
            return self.row6.get(raw)
        if name == "活":
            return self.row8.get(raw)
        if name == "动":
            return self.did.get(raw) or self.match(raw, "did")
        if name == "话":
            text = self.bits.get(raw) or self.say(raw)
            return text
        if name == "题":
            text = self.lines.get(raw) or self.match(raw)
            if text:
                return text if raw not in self.lines or raw in ("以前的事", "刚才的奇遇", "上次说好的事") else self.quote(clip(text))
            text = "" if "，" in raw else self.pack.translate(raw)
            return text if text and text != raw else None
        if name in ("原", "引"):
            return raw if name == "原" else self.bits.get(raw) or self.say(raw) or raw
        if name in ("时", "们", "吧"):
            return ""
        return self.say(raw) if name == "记" else self.lines.get(clip(raw))

    def quote(self, text):
        return text.join(self.pack.marks)

    def match(self, text, group=""):
        for pattern, out, _, kind, names in self.shapes:
            if kind == group and (m := pattern.fullmatch(text)):
                words = {n: self.slot(n, m[f"g{i}"]) for i, n in enumerate(names)}
                if None not in words.values():
                    said = re.sub(r"\{(\w+)\}", lambda s: words.get(s[1], s[0]), out)
                    said = said.replace("{昨}", words["昨"]) if "昨" in words else bare(said)  # 「咱们看了电影」译文里的时间放在哪，由那一句自己定
                    return said[:1].upper() + said[1:]
        return None

    @lru_cache(4096)
    def say(self, text):
        """这句话的译文。不是写好的就返回空。"""
        text = text.strip()
        if not re.search("[一-鿿]", text):
            return None
        if done := self.lines.get(clip(text)):
            return done
        if m := re.fullmatch("「([^「」]+)」", text):
            return (said := self.bits.get(clip(m[1])) or self.say(m[1])) and self.quote(said)
        if text.startswith("我说「"):
            return self.match("。" + text)
        for lead, said in self.lead.items():
            if text.startswith(lead) and (rest := self.say(text[len(lead):])):
                return said + self.pack.space + rest
        if done := self.match(text):
            return done
        if (m := re.fullmatch("(.+?)(，约好一起.+?)?(。我说「.+」)?", text)) and m[1] != text:
            bits = [self.match(b) if i else self.say(b) for i, b in enumerate(m.groups()) if b]
            if len(bits) > 1 and all(bits):
                return self.pack.space.join(bits)
        if m := re.fullmatch(f"({PEOPLE})「(.+)」", text):
            return (said := self.say(m[2])) and m[1] + ": " + said
        if m := re.fullmatch("(?:(周[一二三四五六日])|(\\d+)月(\\d+)日)(那.+)", text):
            what = self.lines.get(m[4])
            return what and what + " · " + (self.row1[m[1]] if m[1] else self.pack.date(int(m[2]), int(m[3])))
        said = re.findall(f"[^{ENDS}]+[{ENDS}]+|[^{ENDS}]+$", text)
        if len(said) > 1 and "".join(said) == text:
            for cut in range(len(said) - 1, 0, -1):  # 几句连着写的，各句都认得才换
                a, b = "".join(said[:cut]), "".join(said[cut:])
                if (x := self.lines.get(clip(a)) or self.match(a)) and (y := self.say(b)):
                    return x + self.pack.space + y
        return None
