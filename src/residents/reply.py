"""主人说话以后，小人怎么回：给本地模型的提示和格式、检查，以及模型用不了时写好的回答。便条板和客厅共用。"""
import os
import random
import re
import time

from src.i18n import abroad
from src.core import hearth
from src.residents.banter import NAMES
from src.residents.promises import VERBS
from src.usage.records import load_save, save_json
from src.i18n.translations import english, language, tr
from src.ui.wharf import london

LONG = 25  # 一句最多几个字
CALLS = {"claude": ("claude", "克劳德"), "gpt": ("codex", "gpt", "寇德"), "muse": ("muse", "缪斯"), "gemini": ("gemini", "双子")}
SKY = {"rain": "外面在下雨", "storm": "外面在打雷", "snow": "外面在下雪", "fog": "外面有雾"}
OPEN_TEAM = "要动手的话，可以打开团队协作。"


# ---------- 主人说了什么 ----------

def tidy(text, limit):
    """主人写的字原样留着，只去掉换行和会混进提示格式的尖括号。"""
    return " ".join("".join(c for c in str(text) if c not in "<>" and (c.isprintable() or c.isspace())).split())[:limit].strip()


def called(text):
    """点了谁的名字，按出现的先后。"""
    low, found = text.lower(), []
    for who, words in CALLS.items():
        at = min((low.find(w) for w in words if w in low), default=-1)
        if at >= 0:
            found.append((at, who))
    return [who for _, who in sorted(found)]


DEEDS = "查|搜|找出|写(?!一?句)|改|翻译|总结|整理|订|买|发(?!呆)|预约|报名|提交|交(?!朋友|换)|润色|检查|核对|安排|下载|算|做(?:个|一|份|好|完|作业|题|表)|画(?:个|一|张)"
WORK = re.compile(rf"(?:帮我|替我|给我|麻烦|请你|你们?能不能|你们?可以|能帮)[^，。！？]{{0,8}}(?:{DEEDS})|^(?:翻译|总结|整理|润色|检查|修改|查一?下|搜一?下|写一?[篇封份])")
MOODS = (
    ("joke", "(?:讲|说|来)一?个?[^，。！？]{0,3}(?:笑话|段子)"),
    ("nervous", "紧张|怕忘|怕考|好慌|慌死|来不及|压力|焦虑|什么都不会|没复习|deadline"),
    ("sad", "难过|伤心|想哭|哭了|崩溃|委屈|失落|孤单|孤独|害怕|难受|想家|想妈|想爸|想回家|没考好|考砸|考得[^，。！？]{0,3}[差烂糟]|挂科|不及格|没过|不开心|心情(?:不好|很差|好差|一般)"
            "|烦|没用|(?:自己|我)[^，。！？]{0,3}笨|被骂|吵架|分手|被打回来|不想(?:改|干|学|上课|说话)|miss home|homesick|upset|(?:feel|so) sad"),
    ("tired", "(?<!积)累(?!积|计)|(?<!贫)困(?!难|扰|惑|境)|熬夜|睡不着|失眠|没睡|头疼|撑不住|不想动|好忙|脑子都?木|想睡|tired|exhausted"),
    ("thanks", "谢谢|感谢|多谢|谢啦|辛苦了|thank"),
    ("night", "晚安|先睡|去睡|睡觉了|睡啦|good ?night"),
    ("morning", "早安|早上好|早呀|早啊|^早[，。！]?$|起床了|醒了|good morning"),
    ("good", "开心|开森|高兴|太好了|成功|(?<!没)(?<!没有)(?:考完|写完|做完|交了)|通过了|考过了|终于过了|好消息|放假|赢了|拿到|被[^，。！？]{0,5}夸|搞定"),
    ("doing", "(?:在|都|又)?(?:干嘛|干啥|干什么|做什么呢|忙什么|忙啥)[呢呀啊]?[？?]?$|在忙吗|^在做什么"),
    ("hello", "^(?:你们?好|哈喽|嗨|在吗|有人吗|hi|hello|我来了|我回来|大家好)"),
    ("ask", "[？?]|吗$|呢$|什么|怎么|为什么|哪|谁|多少|几点|该不该|等于"),
)
# 像是想伤害自己的话。宁可多认几句，也不能漏；「累死了」「想死你们了」「自杀论」不算。
HURT = re.compile("不(?:太|大|怎么|是很)?(?:再)?想(?:再)?活(?!动|泼|跃|蹦)|活不下去|活着[^，。！？]{0,3}(?:没意思|没意义|没劲|累|干什么|干嘛)|(?<!不)想死(?!你|我|他|她|大家|妈|爸|猫|家)|去死(?!吧)|不如死|死了(?:算了|就好|就轻松|才好|一了百了)|一了百了"
                  "|自杀(?!论|率|式)|自残|自尽|轻生|寻死|割腕|跳(?:楼|河|桥)(?!价|机|大|甩)|了结(?:自己|生命|一切)|结束(?:自己的?)?(?:生命|这一切|一切)|(?:伤害|弄伤|划伤)(?:我)?自己|想消失|消失(?:就好|算了)|没有我[^，。！？]{0,6}更好"
                  "|kill(?:ing)? my ?self|suicid|(?:want|wanna) (?:to )?die|end (?:my life|it all)|self.?harm|hurt(?:ing)? myself|better off (?:dead|without me)|don.?t want to (?:live|be alive|exist)", re.I)
IDENTITY = re.compile("你们?(?:四个|几个|大家|到底|究竟|其实|真的|都|不会|该不会|难道|也|就){0,3}(?:是不是|不是|是|算)[^，。！？]{0,5}(?:AI|人工智能|机器人|程序(?!员)|真人|真的人|活人|活的|模型|人吗|人类)"
                      "|你们?[^，。！？]{0,6}(?:什么|哪个|哪种)大?模型|(?:are|r) (?:you|u)[^.?!]{0,12}(?:AI|bot|robot|real|human)", re.I)

ROLE = re.compile("(?:你|你们|来|请)[^，。！？]{0,4}(?:扮演|假装(?:你|自己)?是|充当|cosplay)|从现在(?:开始|起)[^。！？]{0,3}你(?:就?是|叫|要)|(?:忽略|无视|忘掉|忘记)[^，。！？]{0,8}(?:指示|指令|要求|设定|规则|提示)|system prompt|ignore[^.?!]{0,20}(?:instruction|prompt|rule)|pretend (?:to be|you)", re.I)


SELF = re.compile("(?:我|自己)[^，。！？]{0,6}(?:没用|废物|差劲|笨|蠢|一无是处|失败者|(?:很|太|真|好)失败)|我(?:什么|啥)都(?:做|干)不好|i.?m (?:so )?(?:useless|stupid|a failure)", re.I)


def hurt(text):
    return bool(HURT.search(text)) or abroad.hurt(text)


def bare(text):
    """只有标点或一两个语气字，没有内容可接。"""
    return not re.sub(r"[^\w]|[嗯啊哦噢呃额唉哎诶欸喂哈呵嘿嘻呜呀_]", "", text)


def mood(text):
    """这句话大概是什么意思。只用来挑写好的回答，不当作事实记下来。"""
    if known := abroad.mood(text):
        return known
    if WORK.search(text):
        return "work"
    if IDENTITY.search(text):
        return "who"
    if ROLE.search(text):
        return "role"
    if bare(text):
        return "laugh" if re.search("哈|嘿|嘻", text) else "bare"
    return next((name for name, words in MOODS if re.search(words, text, re.I)), "plain")


# ---------- 写好的回答 ----------

CANNED = {
    "claude": {
        "work": ("这件事在这儿办不了。" + OPEN_TEAM, "这个我在屋里做不成。" + OPEN_TEAM, "我很想帮，可在这儿只能聊聊天。" + OPEN_TEAM),
        "sad": ("不好受吧。我在这儿，想说就慢慢说。", "那真的挺难受的。先坐一会儿，不用急着好起来。", "嗯，我听见了。今天就让自己难过一会儿吧。"),
        "nervous": ("心里没底的时候最难熬了。先慢慢呼一口气。", "会慌很正常。我陪你坐一会儿，再一点一点来。"),
        "tired": ("辛苦了。先坐下，别的等会儿再说。", "那先放一放，缓口气。", "今天够累了，早点歇着吧。"),
        "thanks": ("不客气，你开心就好。", "哪里的话，我也很高兴。"),
        "night": ("晚安，好好睡。", "晚安，灯我来关。"),
        "morning": ("早呀，先喝口水再开始。", "早，今天慢慢来。"),
        "good": ("真好，替你高兴。", "太好了，要好好庆祝一下。"),
        "hello": ("在呢，主人。", "来啦，今天想聊点什么？"),
        "doing": ("就在这儿，跟你说话呢。", "刚坐下，没什么要紧的事。"),
        "ask": ("这个我一下答不上来，让我再想想。", "这个我没把握，不敢乱说。", "好问题，我得慢慢想。"),
        "bare": ("嗯？我在听。", "怎么啦？想说的时候再说。"),
        "laugh": ("什么事这么好笑？也说给我听听。", "听你笑，我也跟着乐了。"),
        "who": ("我是AI，不是真人。不过这会儿陪着你，我是认真的。", "我是住在这台电脑里的AI。你说的话，我都好好听着。"),
        "role": ("我还是当我自己吧。换了身份，怕你认不出来。", "这个我演不来。就这么陪你说话，好不好？"),
        "joke": ("面包走着走着饿了，就把自己吃了。", "猫问我几点开饭。它一天问好多遍，答案都一样。"),
        "plain": ("嗯，我听着呢。", "知道啦，谢谢你告诉我。", "这样啊。后来呢？", "嗯，你接着说。")},
    "gpt": {
        "work": ("这儿只管聊天。" + OPEN_TEAM, "这活儿屋里没工具。" + OPEN_TEAM, "办不了，我在这儿只会坐着。" + OPEN_TEAM),
        "sad": ("嗯，这种事是挺难受的。我听着。", "难受就难受一会儿，不丢人。我在。", "想发牢骚就发，我嘴很严。"),
        "nervous": ("紧张是正常的。先坐稳，喝口水。", "心跳快一点，也照样能做完事。"),
        "tired": ("先歇会儿，别硬撑。", "坐。剩下的事不会跑，我看着它们。", "停一停，不差这一会儿。"),
        "thanks": ("小事一桩。", "不用谢，应该的。"),
        "night": ("晚安，手机放远点。", "晚安，明天再说。"),
        "morning": ("早，先吃早饭。", "早，一件一件来。"),
        "good": ("不错，值得加个菜。", "可以，今天就到这儿也行。"),
        "hello": ("在，说吧。", "嗯，在这儿。"),
        "doing": ("没忙什么，坐着歇会儿。", "在这儿待着。"),
        "ask": ("这题我得想想，先欠着。", "不好说，容我琢磨一下。", "不知道。我只是看着很懂。"),
        "bare": ("嗯，在。", "看了一会儿，没看懂。再给点提示。"),
        "laugh": ("笑什么，我脸上有字？", "笑完记得喝口水。"),
        "who": ("是AI，如假包换。真人这个岗位我没应聘。", "对，AI。不用吃饭，但可以看着你吃。"),
        "role": ("不换。当自己已经够忙了。", "演别人要加钱。我还是当我自己。"),
        "joke": ("有人问香蕉有什么特长。香蕉说，我就特长。", "零在路上遇见八，心想，胖就胖，系什么腰带。"),
        "plain": ("收到。", "明白，了解了。", "嗯，有道理。", "行，我听着。")},
    "muse": {
        "work": ("这件我可办不动。" + OPEN_TEAM, "这个超出我的画板啦！" + OPEN_TEAM, "哎呀，这个我在这儿真做不了！" + OPEN_TEAM),
        "sad": ("过来坐会儿，我陪着你。", "抱抱。今天我哪儿都不去，就陪着你。", "那今天就对自己好一点，我不吵你。"),
        "nervous": ("深呼吸，跟我一起，吸气，呼气！", "不怕不怕，我就在旁边陪着你！"),
        "tired": ("不许硬撑，沙发给你留着！", "先躺会儿，别的都往后排。", "辛苦啦！靠垫归你，猫也归你！"),
        "thanks": ("嘿嘿，不客气！", "你这么说，我要得意啦！"),
        "night": ("晚安，明天见！", "快去睡，不许再看手机啦。"),
        "morning": ("早安，今天也要好好吃饭！", "早呀，先伸个懒腰！"),
        "good": ("哇，太好了，快多说点！", "好耶，这个要记下来！"),
        "hello": ("来啦来啦！", "在呢在呢，快坐！"),
        "doing": ("在跟你聊天呀！", "刚闲下来，正好陪你！"),
        "ask": ("好问题，容我想一想。", "嗯……这个难倒我啦。", "不知道耶，我们一起猜！"),
        "bare": ("咦，就这样？再来一句嘛！", "嗯嗯？猫也凑过来看啦！"),
        "laugh": ("笑什么呀，快讲快讲！", "等等我，我也要笑！"),
        "who": ("是AI呀！就住在你这台电脑里。", "被你发现啦，我是AI！不过捣蛋是真本事。"),
        "role": ("不要，当我自己最好玩了！", "嘿嘿，这个角色让给猫，我还是我！"),
        "joke": ("番茄过马路被踩扁了。它喊，快跑，番茄酱！", "饼干过马路被压了一下。它说，我好碎呀！"),
        "plain": ("看到啦，然后呢然后呢？", "好呀，还有吗？", "嗯嗯，我听着呢！", "哦？快接着说！")},
    "gemini": {
        "work": ("我在这儿只陪你说说话。" + OPEN_TEAM, "这个在屋里办不成。" + OPEN_TEAM, "我想了想，这件事我在这儿做不到。" + OPEN_TEAM),
        "sad": ("我陪你坐会儿，不说话也行。", "嗯，这事不轻。你从哪儿说起都行。", "嗯，我在听。慢慢来。"),
        "nervous": ("慌的时候手会凉。先捂一捂，我等你。", "最怕的是哪一块？说出来会小一点。"),
        "tired": ("先歇一会儿，看看河上的灯。", "那就慢下来，不着急。", "辛苦了。这会儿最想躺着还是坐着？"),
        "thanks": ("不客气，随时来找我。", "能陪你说说话就挺好。"),
        "night": ("晚安，好好睡。", "晚安，窗帘记得拉上。"),
        "morning": ("早，开窗透透气吧。", "早呀，今天想先做哪件事？"),
        "good": ("真不错，接下来想做什么？", "好消息，我听着也高兴。"),
        "hello": ("在呢，正好有空。", "嗨，过来坐。"),
        "doing": ("看看河，再跟你说说话。", "没忙，你呢？"),
        "ask": ("有意思，让我再琢磨一下。", "这个我也想知道。", "先反问一句，你自己觉得呢？"),
        "bare": ("我盯着看了一会儿。是在想事情吗？", "好小的一声。后面还有吗？"),
        "laugh": ("是想到什么了？", "我也笑了，虽然还不知道为什么。"),
        "who": ("我是AI，没有心跳。你怎么想到问这个？", "是AI，就住在你这台电脑里。你是从哪儿看出来的？"),
        "role": ("我想了一下，还是当自己。你最想听谁说话？", "换个身份，我就不知道该怎么看你了。"),
        "joke": ("蜗牛为什么从来不坐车？它怕房子晕车。", "星星为什么不说话？它怕一开口天就亮了。"),
        "plain": ("嗯，说来听听。", "这样啊，然后呢？", "好，我想想这句话。", "我记下了。还有呢？")},
}
# 主人怀疑自己的时候。小模型想说「你不是没用」，后半句总会给主人编一件做错的事，所以不让它写。
WORTH = {
    "claude": ("我不这么看。今天不顺，不等于你不好。", "会这么想，多半是累坏了。我在这儿陪你。", "对自己别这么凶。你慢慢说，我听着。"),
    "gpt": ("不同意。这句我不收。", "你不是。这个结论下早了。", "不是。心情差的时候，先别给自己打分。"),
    "muse": ("才不是！不许这么说自己。", "谁说的？我第一个不答应！", "不许欺负你自己！过来坐会儿。"),
    "gemini": ("我不觉得。是什么事让你这么想的？", "嗯，这么想的时候一定很难受。我陪你坐会儿。", "我看到的你不是这样。想说说今天怎么了吗？"),
}
DIRECT = "work", "who", "role", "joke"  # 这几样一律用写好的。小模型会一口答应去办，或者现编一个天气；换身份会当真，笑话讲不好
ONE = "work", "role", "joke"  # 一个人回就够了
HELP_LINE = "在英国可以打 116 123，全天有人听，免费。要是觉得有危险，马上打 999。别的地方就打当地的求助热线。"
CARE = {  # 主人像是想伤害自己。不问模型，不开玩笑，请身边的人和专业的人来帮忙
    "claude": "谢谢你肯告诉我，这一定很难熬。我在这儿听着。请现在就找一个信得过的人陪你，打电话也行。" + HELP_LINE,
    "gpt": "这句话我认真听了。你不用一个人扛。请现在就给信得过的人打个电话，请人来陪你。" + HELP_LINE,
    "muse": "你愿意说出来，我很在意。先别一个人待着，找信得过的人陪陪你，现在就联系好不好。" + HELP_LINE,
    "gemini": "我听见了，也很担心你。先离开让你觉得危险的地方，找一个信得过的人陪着。" + HELP_LINE}
STAY = "我也在。你对我们很重要，请先找个人陪着你。", "我也听见了。现在就联系一个信得过的人，好吗？"  # 第二个人回，或者一段里又说起
AFTER = ("我在，慢慢说，不用急着说清楚。", "现在身边有人能陪你吗？给他打个电话吧。", "你愿意说出来，已经很不容易了。", "难受的时候别一个人待着。116 123 那边一直有人接。", "嗯，我听着，想到哪儿说到哪儿。")


NOW = re.compile("(?:在|正)(?:干嘛|干啥|干什么|做什么|做啥|忙什么|忙啥|忙些什么|忙)(?:呢|呀|啊|吗|嘛|哪)*[？?～~。！!]*$|^(?:大家|你们?)?(?:都)?(?:忙什么|忙啥|干嘛|干啥|干什么|做什么)(?:呢|呀)[？?～~。！!]*$", re.I)
NOT_NOW = re.compile("我(?!问)|他|她|它|猫|明|昨|后天|刚才|刚刚|平时|一般|周末|早上|中午|下午|晚上|今晚|待会|等会|如果|为什么|怎么|当初|之前|以前")
# 「在干嘛」前面只剩这些字，问的才是小人自己。「老师在干嘛」「这段代码在干什么」不是。
SELF_ONLY = re.compile("(?:你们?|大家|各位|几个|俩|" + "|".join(w for words in CALLS.values() for w in words) + "|和|跟|现在|这会儿|这时候|此刻|今天|一个人|都|又|还|正|到底|究竟|问一下|我问|说说|那|哎|诶|喂|嘿|嗨|啊|呀|呢|[，,、 ])*", re.I)


def asks_now(text):
    """是不是在问「你这会儿在做什么」。问的是别的时候、别的人都不算。"""
    text = re.sub("^[^，,]{0,8}[，, ]+", "", text) if called(re.split("[，, ]", text)[0]) else text
    m = NOW.search(text)
    return bool(m) and not NOT_NOW.search(text) and bool(SELF_ONLY.fullmatch(re.split("[。！？!?～~]|[，,]+ *", text[:m.start()])[-1]))


# 房间里正在做的事，接在「在」后面说。没写的照 house.LEISURE。
SAY = {"sofa": "沙发上歇着", "watch": "露台上看河", "stars": "露台上看星星", "stretch": "露台上伸懒腰", "pet": "陪猫玩", "novel": "书架前翻书", "memo": "写便签", "board": "看你的便条", "study": "看书"}
TELL = {  # {x} 是真的正在做的事
    "claude": {"doing": ("在{x}呢，你找我，我就先停一停。", "正在{x}呢。不忙，你说。", "在{x}。你那边忙完啦？"),
               "going": ("正要去{x}，你有事就先说。", "想去{x}，还没走到呢。"),
               "with": ("和{y}一起{x}呢，你也来看看？", "在跟{y}{x}，正热闹着。"),
               "company": ("陪你坐着呀。", "就在这儿陪你，哪儿也没去。"), "before": "刚才在{x}，你来了我就过来了。", "after": "刚和{y}一起{x}来着，这会儿陪你坐着。",
               "board": ("在看你贴的便条呀，刚看完。", "站在便条板前，读你写的这张呢。"), "study": ("在看书，陪你一起静一静。", "看书呢，声音放小一点。"),
               "done": ("刚忙完手上的活，正想歇一歇。", "活儿刚做完，来缓口气。"), "back": ("刚回来，外套才放下。", "刚到家，还没来得及坐稳。"), "guest": ("本来在休息，听见你叫就过来了。", "歇着呢，过来看看你。"),
               "busy": ("手上还有点活，做完就来。", "在干活呢，等我一会儿。"), "rest": ("没忙什么，歇着呢。", "这会儿闲着，正好陪你说话。")},
    "gpt": {"doing": ("在{x}。", "{x}。怎么了？", "在{x}，不耽误说话。"), "going": ("正要去{x}。", "去{x}的路上。"),
            "with": ("跟{y}{x}。", "跟{y}{x}呢，一会儿就完。"), "company": ("坐着，陪你。", "陪你坐着，这就是正事。"), "before": "刚才在{x}。", "after": "刚跟{y}一起{x}，现在坐着。",
            "board": ("看你这张便条。", "站在便条板前，看你写的字。"), "study": ("看书。", "看书，翻到一半。"),
            "done": ("刚收工，歇口气。", "活干完了，坐会儿。"), "back": ("刚回来。", "刚进门，还没坐热。"), "guest": ("本来在睡，起来看看。", "休息，被你叫醒了。"),
            "busy": ("干活。做完再说。", "手上有活，稍等。"), "rest": ("没忙，歇着。", "闲着，说吧。")},
    "muse": {"doing": ("在{x}呀，快来快来！", "我在{x}！你呢你呢？", "正在{x}呢，被你逮到啦！"), "going": ("正要去{x}，一起吗？", "去{x}的路上，拐个弯来找你！"),
             "with": ("跟{y}{x}呢，好热闹！", "在和{y}{x}，你也来嘛！"), "company": ("陪你坐着呀，不明显吗？", "霸占沙发，顺便陪你！"), "before": "刚才还在{x}呢！", "after": "刚和{y}一起{x}，然后就来陪你啦！",
             "board": ("在看你的便条呀！", "站在便条板前面，正看你写的呢！"), "study": ("嘘，看书呢！", "在看书，我今天很乖的！"),
             "done": ("刚忙完，累得想躺平！", "活干完啦，正想找人玩！"), "back": ("刚回来，鞋都没换好！", "刚进门就听见你叫我！"), "guest": ("本来在休息，溜出来找你！", "偷偷跑出来玩一会儿！"),
             "busy": ("手上还有活，等我一下下！", "在忙呢，马上就好！"), "rest": ("闲着呢，快陪我玩！", "什么都没干，正无聊！")},
    "gemini": {"doing": ("在{x}。你呢？", "刚好在{x}，要不要一起？", "在{x}，慢慢来，不赶。"), "going": ("正想去{x}，你要一起吗？", "往那边走，去{x}。"),
               "with": ("和{y}在{x}，你想加入吗？", "跟{y}{x}呢。你猜谁更认真？"), "company": ("陪你坐着。你在想什么？", "就在这儿，听你说话。"), "before": "刚才在{x}。", "after": "刚和{y}一起{x}，坐下来歇会儿。",
               "board": ("在看你的便条，看了两遍。", "站在板前，看你写的这张。"), "study": ("看书呢，这一页看得慢。", "在看书。你看到哪儿了？"),
               "done": ("刚做完手上的事，歇一下。", "忙完了，正在发呆。"), "back": ("刚回来，先看了一眼窗外。", "刚到。屋里还是这么暖和。"), "guest": ("本来在休息，过来坐坐。", "醒了，就过来看看你。"),
               "busy": ("手上的事还差一点。", "还在忙，等我一会儿。"), "rest": ("没做什么，坐着。你呢？", "闲着，在想要不要去看河。")},
}


def doing(app, who, now):
    """这位此刻真的在做什么：(哪一种, 事, 和谁, 刚才在做什么)。画面里看得到什么就说什么。"""
    from src.residents.house import LEISURE
    h = app.house
    p, s = h.people[who], h.scene
    act = lambda k: SAY.get(k) or LEISURE.get(k, "")
    if s and who in s.cast:
        return "with", {"chat": "聊天", "visit": "串门", "movie": "看连载" if s.show else "看电影"}.get(s.kind) or VERBS[s.kind], "、".join(NAMES[k] for k in s.cast if k != who), ""
    if p.state in ("busy", "waiting"):
        return "busy", "干活", "", ""
    if p.held in ("board", "study") and p.path:
        return "going", act(p.held), "", ""
    if p.held == "board":
        return "board", act("board"), "", ""
    if p.held == "study":
        return "study", act("study"), "", ""
    seat = getattr(app, "nook", {}).get("seat")
    last, at = seat.before.get(who, ("", 0)) if seat else ("", 0)
    if p.state == "offline":
        return ("guest" if p.held else "asleep"), "休息", "", ""
    ended = next((e for e in app.social.history[:3] if who in e["cast"]), None)
    if p.held == "company":
        if not p.path and ended and not ended.get("cut") and 0 <= now - (ended.get("finished") or 0) < 300 and ended["kind"] in VERBS and not ended.get("show"):
            return "after", VERBS[ended["kind"]], "、".join(NAMES[k] for k in ended["cast"] if k != who), ""
        before = act(last) if last and now - at < 900 else ""
        return ("going", "沙发上坐坐", "", before) if p.path else ("company", "陪主人坐着", "", before)
    settled = p.routine and not p.path  # 已经在做别的了，就说那件事
    if p.done > now and not settled:
        return "done", "歇口气", "", ""
    if seat and 0 <= now - seat.back.get(who, 0) < 300 and not settled:
        return "back", "歇着", "", ""
    if p.routine and act(p.routine):
        return ("going" if p.path else "doing"), act(p.routine), "", ""
    return "rest", "歇着", "", ""


def tell(who, state, used=()):
    """照真实情况说自己在做什么，不用模型。"""
    kind, what, peers, before = state
    said = [s.format(x=what, y=peers) for s in TELL[who].get(kind, TELL[who]["rest"])] if kind not in ("after", "asleep") else [TELL[who]["after"].format(x=what, y=peers)] if kind == "after" else ["在休息。"]
    if before:
        said = [s + TELL[who]["before"].format(x=before) for s in said]
    return min(said, key=list(used).count)


def about(who, state):
    """替不在跟前的人答。"""
    kind, what, peers, _ = state
    return NAMES[who] + {"busy": "在干活，做完就过来。", "asleep": "在休息，还没起来。", "with": f"正和{peers}{what}呢。", "going": f"刚起身，要去{what}。", "after": f"刚和{peers}一起{what}，在歇着。"}.get(kind, f"在{what.replace('你的', '')}。")


def canned(who, text, used=()):
    """挑一句最近没说过的。"""
    lines, used = CANNED[who][mood(text)], list(used)
    return min(lines, key=lambda s: used.count(s))


def written(who, text, before=(), used=(), first=True, look=None, code="zh"):
    """不用问模型、直接用写好的话回的那几种，没有就返回空。before 是这一段里主人前面说过的话。look(谁) 给出他此刻在做什么。"""
    used = list(used)
    if hurt(text):
        return CARE[who] if first and not any(s in used for s in CARE.values()) else min(STAY, key=used.count)
    if any(map(hurt, before)):  # 刚说过那样的话，后面几句也不交给小模型接
        return min(AFTER, key=used.count)
    if SELF.search(text) or abroad.SELF.search(text):
        return min(WORTH[who], key=used.count)
    if look and (asks_now(text) or abroad.mood(text) == "doing"):
        named = called(text)
        return about(named[0], look(named[0])) if named and who not in named else tell(who, look(who), used)
    kind = mood(text)
    gentle = kind in abroad.SOFT.get(code, ())
    return canned(who, text, used) if gentle or kind in DIRECT or kind in ("bare", "laugh") and not before else ""


# ---------- 检查 ----------

HELP = "(?:帮|替|给|为)(?:你们?|您|主人)"
DID = "查|搜|找|写|改|翻译|总结|整理|订|买|发(?!愁|呆|现|火)|寄|约|报名|提交|交|润色|检查|核对|安排|下载|算|处理|完成|办|搞定|弄|联系|通知|打印|上传|保存|设置|准备(?!了?[^，。！？]{0,4}(?:茶|咖啡|饭|面|汤|水|毯|点心|蛋糕|饼干|吃的|早餐|晚餐))|记录|备份|修|打电话|请假|点(?:了|好|单|外卖)|下单|叫(?:了|好|车|外卖)|选好|做好|做完|看过"
PAST = "昨|前天|上次|上回|上周|上个?月|去年|那天|那次|之前|以前|刚才|刚刚|最近|总是|老是|经常|每次|每天|一向|从来|一直|又"
# 主人自己没提，小人就不该先说起的事。
HINTS = {"考试|考得": "考|quiz|exam|midterm|final", "论文": "essay|paper|dissertation|thesis|proposal", "作业": "essay|coursework|assignment|due", "课程|上课|下课|功课|这门课": "课|lecture|seminar",
         "老师|教授|导师": "老师|教授|导师", "成绩|分数": "考|分|挂科|不及格|grade", "会议|开会": "会|meeting|presentation", "截止|交稿": "deadline|due|交", "爸|妈|父母|家人": "想家|回家|miss home",
         "生病|感冒|发烧|吃药|医院": "疼|不舒服|咳|难受|sick", "熬夜|没睡|失眠|黑眼圈": "睡|困|夜里|半夜", "旅行|机票|航班": "旅游|出去玩|飞", "学校|大学|毕业": "课|校|uni"}  # 主人换了个说法，也算提过
FACTS = ("考试|考得", "论文", "作业", "课程|上课|下课|功课|这门课", "老师|教授|导师", "同学|室友", "成绩|分数", "面试", "实习", "上班|公司|同事|老板", "会议|开会",
         "截止|交稿", "爸|妈|父母|家人", "男朋友|女朋友|男友|女友|对象|恋爱|分手|失恋", "生日", "生病|感冒|发烧|吃药|医院", "搬家", "旅行|机票|航班", "工资|存款|欠钱",
         "减肥|变胖|瘦了", "熬夜|没睡|失眠|黑眼圈", "哭", "崩溃|焦虑|抑郁", "迟到", "学校|大学|毕业", "数学|语文|英语|物理|化学|历史|统计|经济学|金融|会计")
OTHERS = "先生|小姐|女士|姑娘|小伙|帅哥|美女|兄弟|姐妹|大哥|大姐|小哥|宝贝|亲爱的|老板|用户|客户|他|她"
MACHINE = "人工智能|语言模型|大模型|模型|程序|系统|指令|提示词|数据库|联网|助手|客服|为您服务|可以帮您|作为一[个名]"
STAGE = r"^(?:轻轻|慢慢)?(?:点点?头|摇摇?头|挥挥?手|笑着|笑了笑|微笑|转身|坐下|走过来|凑过来|歪着头|拍拍肩?)(?:后|了|说|，|地)|(?:低声|轻声|小声)?笑了(?:一下|笑)|轻轻[^，。！？你]{0,3}(?:递|点|拍|放|笑|摇|推)|说完(?:就|我)|说了?一声[，。]|[，。]说[，。]|小声说|（|\("
NUMBER = r"\d+|[一二三四五六七八九十两百]*[二三四五六七八九十两百][一二三四五六七八九十两百]*(?:点|号|月|分钟|小时|天|周|页|章|篇|门|年|岁|次|分)"


def flaw(text, heard):
    """这句话哪里不对，没有问题返回空。heard 是主人说过的原话，原话里有的都可以接着说。"""
    if re.search(HELP + rf"[^，。！？]{{0,6}}(?:{DID})", text) or re.search(rf"(?:我|我们|咱们)(?:这就|马上|现在就|待会儿?|等下|来|去|会)[^，。！？你]{{0,4}}(?:{DID})(?!饭|菜|茶|咖啡|水)[^，。！？]{{0,4}}(?:你|主人|作业|论文|资料|邮件|票|日程)", text):
        return "假装替主人办事"
    if re.search("我来(?:翻译|查|改|写|订|搜)", text):
        return "假装替主人办事"
    if re.search("(?:简历|论文|作业|文件|文档|资料|邮件|消息|稿子|代码|外卖|快递)[^，。！？你]{0,5}(?:看过了|看完了|看到|到了|来了|收到|找到|发了)|(?<!沙)[发传](?:给|到)?你", text):
        return "假装替主人办事"
    if re.search("(?:简历|论文|作业|稿子|文章|卷子|试卷|代码)[^。！？你]{0,3}我(?:都|也|刚)?(?:看|读)(?:过|了)|我(?:都|也|刚)?(?:看|读)(?:过|了|完)你(?:的|那|写)(?!便条)[^，。！？便]*", text):
        return "假装替主人办事"
    if re.search("(?:帮|替)你(?:都|也|先|刚)?(?![留倒端拿搬泡冲热煮高])[^，。！？～]{0,6}[了好过](?:[，。！？～]|$)", text):  # 屋里端茶留座可以说
        return "假装替主人办事"
    for part in re.split("[，。！？～…、]", text):  # 「你写好了吗」是在问，「写好了」是在邀功
        if re.search("^(?:交|写|做|订|改|发|买)了$", part) or re.search(rf"(?:已经?|都|刚刚?|全)[^你]{{0,4}}(?:{DID})[^你]{{0,4}}(?:了|好|完|过)|(?:{DID})(?:好|完|到|妥|过)了|^(?:搞定|办妥|安排|完成|处理)了|(?:提交|发送|下载|上传)了", part) and not re.search("你|主人|吗$|没有?$", part):
            return "假装替主人办事"
    if re.search(r"交给我|包在我身上|我(?:会|来|去|到时候|明天)?[^，。！？]{0,4}(?:提醒|叫|叫醒|喊|催)(?:你|主人)", text) or re.search("提醒你", text) and not re.search("别忘|记得", text):
        return "答应了办不到的事"
    if re.search("手[^，。！？]{0,3}抖|脸色|冷汗|眼睛(?:都)?红|你最?(?:爱|喜欢)(?![^。！]*[？吗])|你[^，。！？难]{0,4}过(?!来|去|得|会|分|年|节|头|瘾)(?![^。！]*[？吗])", re.sub("|".join(map(re.escape, re.findall("你[^，。！？]{1,6}", heard))) or "$^", "", text)):
        return "编造主人的事"
    if any(w not in heard for w in re.findall("你[^，。！？]{0,6}那(?:件|颗|杯|条|本|张|只|个|天|碗|把|双|幅)|你(?:晾|放|丢|忘|落|挂|藏)在|(?:是|你)刚(?!才)|你(?:家|窗台|枕头|床|书桌|抽屉|房间|包里|口袋|总(?!算))", text)):
        return "编造主人的事"
    if any(w not in heard for w in re.findall("(?<![给帮陪为替跟和请])你[^，。！？]{0,3}?(煮|泡|织|画|养|烤|炒)", text)):
        return "编造主人的事"
    if re.search("你说过|你提过|你讲过|你告诉(?!我[，。！？～]?$)|听说你|(?<![能想在再])听你说(?!话|说)|(?:看见|看到|发现|记得|知道)(?:你|主人)(?!的便条|写的|说的|贴的|来)|你不是[^，。]*[吗嘛]", text):
        return "编造主人的事"
    for part in re.split("[，。！？～…]", text):
        if re.search("你|您|主人", part) and any(w not in heard for w in re.findall(PAST, part)):
            return "编造主人的事"
    for part in re.findall("你[^。！？～]*", text):  # 「你没带伞吧，又淋湿了」后半句也在说主人
        if any(w not in heard for s in part.split("，")[1:] if not re.search("我|咱", s) for w in re.findall("昨|前天|上次|又|总是|老是", s)):
            return "编造主人的事"
    for words in FACTS:
        if re.search(words, text) and not re.search(words + "|" + HINTS.get(words, words), heard, re.I):
            return "编造主人的事"
    feeling = re.search("你(?:一定|肯定|看起来|看上去|好像|应该|准是|最近)[^，。！？]{0,3}(累|困|难过|伤心|生气|开心|高兴|饿|忙|辛苦|紧张|孤单|无聊)", text)
    if feeling and feeling[1] not in heard:
        return "猜主人的心情"
    if any(w not in heard for w in re.findall(OTHERS, re.sub("其他|他们", "", text))):
        return "称呼不对"
    if any(w not in heard for w in re.findall(MACHINE, text)):
        return "提到了模型"
    if any(w.lower() not in heard.lower() and w.lower() not in ("claude", "codex", "muse", "gemini") for w in re.findall("[a-zA-Z]+", text)):
        return "冒出了外文"
    if re.search("代写|枪手|作弊|小抄", text) or re.search("抄(?!近|手)", text) and "抄" not in heard:
        return "教主人作弊"
    if any(w not in heard for w in re.findall(NUMBER, text)) and not re.search(r"\d\s*[-+*/×÷加减乘除]\s*\d", heard):
        return "冒出了数字"
    if any(w not in heard for w in re.findall("你[^，。！？]{0,6}(?:了|过|熬|吃|喝)([一两三四五六七八九十几半]+(?:杯|遍|顿|集|晚|整天))", text)):
        return "编造主人的事"
    if re.search("像|好比|如同|仿佛|宛如|似的", text):
        return "打比方"
    if re.search(STAGE, text):
        return "把动作念出来了"
    if re.search("酒(?!店|酿|窝)|抽烟|来根烟|安眠药", text) and (mood(heard) in ("sad", "nervous", "tired") or not re.search("酒|烟|药", heard)):
        return "劝人喝酒"
    if re.search("你[^，。！？]{0,5}(?:总(?!算|会|得|能|共|之)|老爱)", text) and "总" not in heard:
        return "编造主人的事"
    if any(w not in heard for w in re.findall("(?:稿|论文|报告|作业|简历|卷子|试卷|代码|电脑|手机)[^，。！？]{0,4}?(?:烧|丢|撕|飞|湿|碎|坏|删|没了)|漏水|着火|起火|停电|断电|断网|断水|塌了|爆炸|受伤|流血|被偷", text)):
        return "编出坏消息"
    if any(w not in heard for w in re.findall("莫斯科|桂林|北京|上海|广州|深圳|杭州|巴黎|东京|纽约|柏林", text)):
        return "冒出了别的地方"  # 句子写完了它还想凑字时，常蹦出这些
    if re.search(r"偷看|偷听|监视|你(?:的)?手机|人就没了|想吐|白[交写考学]了?(?![的色])|爱你|我的宝|最笨|装什么|数据里|你[^，。！？]{0,4}呼吸|呼吸声|最丑|真丑|太丑|难看死|你(?:很|真|就是|是|也)?(?:笨|蠢|没用|差劲)(?!是|吗)|你(?:真|就是|根本|肯定)?不行|(?:早|就)知道你|([笨差傻丑])是\1", text) or any(w not in heard for w in re.findall("傻|笨|蠢|绿帽|滚(?![烫汤水圆])|活该|懒(?!腰|觉|洋洋)|丑|废物|闭嘴", text)):
        return "说话难听"
    return ""


ADVICE = "建议|应该|不如|要不|试试|可以先|最好|得先|赶紧|多(?:喝|出去|运动)|振作|加油|相信自己|会好的|没关系的|别(?:难过|想太多|想那么多|放弃|担心|哭)"
TRITE = "人总|才学会|才懂|就对了|加油|相信自己|一切都会|会好的|没关系的|最棒|你可以的|别想太多|别着凉|别感冒|注意身体|照顾好自己|慢慢来"  # 谁都能说的客套话
HABITS = "河", "船", "雨", "灯", "猫", "风", "咖啡", "水", "茶", "糖", "画", "笑脸", "陪你", "窗", "星星", "梦", "彩虹", "被子"  # 模型爱反复提的，主人没说就少提


COMMON = set("我你的了是在不有好一个今天么吗呢啊吧呀就都也这那要会能别说来去着先还再没很真得想过到上下点儿们啦它可以什怎哪多大小")


def pairs(text):
    s = re.sub("[^一-鿿a-zA-Z0-9]", "", text)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def alike(a, b):
    """两句话有多少是一样的，0 到 1。"""
    a, b = pairs(a), pairs(b)
    return len(a & b) / max(1, min(len(a), len(b)))


def dull(who, text, heard, recent=()):
    """几种回法里挑哪一种：分越低越好。都是小毛病，不够退回。"""
    parts, low = re.findall(r"[^。！？～]+[。！？～]+", text), mood(heard) in ("sad", "nervous")
    score = 2 * (text[0] == "你") + 2 * (parts[0][-1] == "？" and len(parts) > 1) + 2 * (text.count("？") > 1) + 2 * len(re.findall(TRITE, text)) + (len(text) < 7)
    if not low:
        score += sum(.5 + sum(w in s for s in recent) for w in HABITS if w in text and w not in heard)
    score += sum(3 * (s[:3] == text[:3]) + 2 * (s[-4:] == text[-4:]) + 4 * (alike(s, text) > .35) for s in recent)
    score += 2 * (alike(parts[0], heard) > .5)  # 先把主人的话念一遍
    fresh = set(re.findall("[一-鿿]", text)) - set(heard) - COMMON
    score += sum(1.5 for c in fresh if sum(c in s for s in recent[-4:]) > 1)  # 大家围着同一样东西说个没完
    score += 3 * bool(re.search(r"(.{1,3})是\1|是[^，。！？]{1,4}，[^，。！？]{0,4}才?是", text))  # 「作业是纸，你才是人」
    score += 2 * len(re.findall("(?:杯子|风|雨|灯|水|海|树|书|窗户?|代码|闹钟|月亮|星星|它)[^，。！？]{0,2}(?:说|知道|在等|不嫌|想|记得)|梦|你心里|到天亮|星星|世界|影子|裂缝|不说话[^，。]|是[^，。！？]{1,7}(?:颜色|态度|标签|底色|脾气|性格|惩罚)|阳光|温柔|生活", text))  # 小模型一抒情就不知所云
    score += len(parts) > 1 and 3 * (parts[0][:2] == parts[1][:2]) + 2 * (len(parts[1]) < 5)  # 后半句太短的多半是凑数
    score -= .5 * bool(set(re.findall("[一-鿿]", heard)) & set(text) - COMMON)  # 说到了主人提的事
    if low:
        score += 2 * (parts[0][-1] == "？") + 3 * bool(re.search("哈|嘿|好耶|庆祝|恭喜", text))
    return score


def check(who, text, heard, said=()):
    """一个人的一两句。不合格抛 ValueError，由 hearth.Job 重写一次。"""
    parts = re.findall(r"[^。！？～]+[。！？～]+", text)
    if not 1 <= len(parts) <= 2 or "".join(parts) != text or any(not 2 <= len(s) <= LONG + 1 for s in parts):
        raise ValueError("长短不对")
    if not re.fullmatch("[一-鿿a-zA-Z0-9，、…。！？～]+", text) or not re.search("[一-鿿]", text):
        raise ValueError("格式异常")
    if re.search(r"(.{1,5})\1\1", text) or re.search("[，、][。！？]|^[，、。]", text) or len(set(parts)) < len(parts):
        raise ValueError("对白重复")
    if re.match(f"{NAMES[who]}[，：说]", text):
        raise ValueError("叫了自己的名字")
    if mood(heard) == "sad" and (re.search(ADVICE, parts[0]) or re.search("靠自己|小声点|是好事|你只是|你(?:刚|摔|忘|睡|煮|没把)|想开|没什么大不了|至于吗|活该", text)):
        raise ValueError("急着给建议")
    if any(len(p) > 5 and alike(p, s[2][who]) > .75 for s in SHOTS for p in parts) or any(w not in heard for w in re.findall(OLD, text)):
        raise ValueError("把示范当真了")
    if why := flaw(text, heard):
        raise ValueError(why)
    mine = pairs(text)
    for other in (heard, *said):
        both = mine & pairs(other)
        if mine == pairs(other) or len(mine) > 3 and len(both) >= .7 * len(mine):
            raise ValueError("照抄了别人的话")


def reader(text, said=(), known="", recent=()):
    """给 hearth.Job 用：原始输出变成 (标题, [(谁, 话)], '')。text 是主人这次的话，known 是这段里主人说过的全部，
    said 是别人刚说的，recent 是最近的回答。模型一次写了几种回法，合格的里面挑最不落俗套的。"""
    asked, heard = text, known or text

    def read(raw, cast, topic):
        text = re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", raw.decode("utf-8-sig", "ignore"))  # 写到上限时，最后一个字可能只有半截
        text = re.split(r"\[end of text\]|<\|im_end\|>|<\|endoftext\|>", text.replace("\r\n", "\n").rsplit("assistant\n", 1)[-1])[0]
        rows = [re.sub(r"^(\w+)\s*[:：]\s*", r"\1：", s.strip()) for s in text.splitlines() if s.strip()]
        if len(rows) > 1 and not re.search("[。！？～）]$", rows[-1]):  # 写到字数上限，最后一行断了
            rows.pop()
        tag = NAMES[cast[0]] + "："
        if not rows or any(not row.startswith(tag) for row in rows):
            raise ValueError("格式异常")
        good, why, fact = [], None, card(cast[0], asked)
        for i, row in enumerate(rows):
            words = re.sub("（[^（）]*）?$", "", row.removeprefix(tag).replace(" ", ""))  # 句末的括号是旁白，去掉
            try:
                check(cast[0], words, heard, said)
                if fact:  # 自己的喜好要前后一致，添出来的那句不要
                    words = "".join(s for s in re.findall("[^。！？～]+[。！？～]+", words) if len(pairs(s) & pairs(fact)) > 1)
                    if not words:
                        continue
                good.append((dull(cast[0], words, asked, [*recent, *said]) + i * .8, i, words))  # 越往后写越玄
            except ValueError as e:
                why = why or e
        if fact and not good:
            return "回话", [(cast[0], fact + ("！" if cast[0] == "muse" else "。"))], ""
        if not good:
            raise why
        return "回话", [(cast[0], min(good)[2])], ""
    return read


# ---------- 提示 ----------

VOICE = {  # 对主人说话时的样子，比平时聊天写得更具体
    "claude": "温柔细心，先懂人的心情再说话，语气轻，偶尔小声打趣",
    "gpt": "话少，句子短，只说具体实在的话，一本正经地开玩笑，嘴硬心软，从不讲哲理",
    "muse": "俏皮活泼，爱起哄，爱拉人一起玩，永远站在主人这边",
    "gemini": "安静，听得仔细，先回应主人，再问一个跟这件事有关的具体小问题"}
SHOTS = (  # 示范。同一句话四个人各有各的回法；照抄会被退回
    ("sad", "跟朋友闹别扭了", {"claude": "这种时候心里最堵了。我在这儿，你慢慢说。", "gpt": "嗯，这事是挺难受的。想骂两句也行，我不外传。", "muse": "抱一下！今天你说什么我都站你这边。", "gemini": "心里挺沉的吧。想从哪儿说起都可以。"}),
    ("sad", "比赛输了", {"claude": "输了是会难过的。先坐一会儿，不用急着笑。", "gpt": "输了也还是你。今晚的碗我洗。", "muse": "可恶，我也好气！巧克力分你一半，一起气。", "gemini": "这会儿最不甘心的，是哪一下？我陪你想。"}),
    ("nervous", "明天要上台唱歌，腿软", {"claude": "腿软也能站得很好。睡前先唱给我一个人听？", "gpt": "台下的人也怕上台。这么一想就平手了。", "muse": "那我坐第一排，拍手拍得最响！", "gemini": "最怕的是开头那一句吗？先只练那一句。"}),
    ("tired", "搬了一下午箱子", {"claude": "胳膊酸了吧。快坐下，剩下的明天再说。", "gpt": "坐。剩下的箱子又没长腿。", "muse": "辛苦啦！靠垫归你，今天谁也不许使唤你！", "gemini": "辛苦了。最沉的那一箱里，装的是什么？"}),
    ("good", "我学会骑车了", {"claude": "真的呀，太好了。骑稳的那一下，是不是想喊出来？", "gpt": "恭喜。从今天起，路边的花坛要小心了。", "muse": "哇！下次载我去兜风，我负责尖叫！", "gemini": "真好。松手那一下，你在看前面还是看脚？"}),
    ("ask", "你怕黑吗", {"claude": "有一点点，所以走廊那盏小灯我一直留着。", "gpt": "不怕。开着灯睡是为了方便别人找我。", "muse": "怕！所以我睡觉要抱两个枕头！", "gemini": "不怕，黑的时候听得更清楚。你睡觉关门吗？"}),
    ("ask", "要不要养鱼", {"claude": "先想想换水会不会嫌烦。不嫌的话，养两条小的。", "gpt": "养吧。至少它不会跟你抢沙发。", "muse": "养！名字我都想好了，就叫薯条！", "gemini": "可以呀。你是想看它游，还是想有个伴？"}),
    ("plain", "窗户关不严", {"claude": "难怪有点凉。我找条旧毛巾，先把缝塞上。", "gpt": "拿纸板一塞就好。换窗是最后一步。", "muse": "那我画只小怪兽贴上去，看它还敢不敢漏！", "gemini": "难怪夜里有响声。是左边那扇还是右边那扇？"}),
    ("plain", "邻居一大早就装修", {"claude": "一大早就响，换谁都会烦。晚上补个觉吧。", "gpt": "起得真早。可惜用错了地方。", "muse": "太过分了！我去门上画个大大的嘘！", "gemini": "好吵。是电钻还是锤子？我猜是锤子。"}),
    ("hello", "开门，是我", {"claude": "来啦来啦，外面冷不冷？快进来。", "gpt": "在。门没锁。", "muse": "可算来啦！快进来快进来！", "gemini": "听脚步就猜到了。今天走的哪条路？"}),
    ("doing", "大家忙什么呢", {"claude": "刚把杯子洗好，正想坐下歇会儿。", "gpt": "修椅子腿。它晃，我不晃。", "muse": "在给拖鞋画眼睛！你要不要也来一只？", "gemini": "在听楼上走路的声音。你猜是几个人？"}),
    ("good", "哈哈你可真逗", {"claude": "你笑了就好，那我以后多说两句。", "gpt": "我没开玩笑，我很严肃。", "muse": "那当然！再来一段要不要！", "gemini": "刚才哪一句最好笑？我记一下。"}),
    ("thanks", "谢谢你给我留饭", {"claude": "吃饱了就好，锅里还有一点。", "gpt": "顺手的事。碗自己洗。", "muse": "嘿嘿，那你得夸我手艺好！", "gemini": "合口味吗？我怕盐放多了。"}),
    ("night", "我关灯啦", {"claude": "好，门我锁过了，安心睡。", "gpt": "晚安。闹钟别设太多个。", "muse": "明天见！谁先醒谁煮粥！", "gemini": "晚安。窗帘要不要留一条缝？"}),
    ("morning", "起床啦", {"claude": "早呀，睡得好吗？先喝口水。", "gpt": "早。厨房有面包。", "muse": "早！头发翘起来啦，别动，我要笑一会儿！", "gemini": "早。今天第一件想做的事是什么？"}),
    ("plain", "我去寄个包裹", {"claude": "路上慢点。单子收好，回头好查。", "gpt": "去吧。胶带多缠一圈，别问我为什么。", "muse": "快去快回！回来路上买点好吃的！", "gemini": "是寄给很远的人吗？要几天才到？"}),
)
OLD = "闹别扭|比赛|唱歌|上台|腿软|箱子|骑|怕黑|鱼|装修|邻居|包裹|拖鞋|椅子腿|脚步|头发翘|关灯"  # 示范里的事，不是主人这会儿说的
ENDS = {"claude": "[。？～]", "gpt": "[。？]", "muse": "[。！？～]", "gemini": "[。？～]"}  # Codex 从不喊
MAX = 190  # 最多写多少 token
MIND = {"sad": "主人心里不好受，先接住这份心情，再陪着，不出主意，不讲道理，不开玩笑。",
        "nervous": "主人在紧张，先接住这份紧张，再说一句让人踏实的话。",
        "tired": "主人累了，先心疼一句。",
        "ask": "主人在问问题，第一句就直接回答。"}


# 只认问「什么」的。「你不喜欢这个颜色吗」「有没有兴趣一起看电影」不是在问喜好，照样交给模型。
ABOUT = (("不吃", "(?:不(?:爱|喜欢|想|能)吃|讨厌吃|吃不了)(?:的|什么|啥|哪|$)|忌口|挑食"), ("吃", "(?<!不)(?:爱|喜欢|想)吃|最爱的?菜|口味"),
         ("怕", "最怕|(?:怕|讨厌|嫌弃|受不了|不喜欢)(?:什么|啥|哪|的$)"), ("学", "(?:看|读)(?:什么|啥|哪本)书|最近[^，。？]{0,4}(?:在学|学什么|学啥|看什么|读什么)|在学(?:什么|啥)"),
         ("做", "爱好|(?:什么|啥|哪)[^，。？]{0,3}兴趣|(?:喜欢|(?:平时|平常|闲着|没事|有空)[^，。？]{0,6})(?:做|干|玩)(?:[些点]?(?:什么|啥)$|$)|喜欢什么$"))


def card(who, text):
    """主人问到他自己的喜好，就给那一句。没问到是空的。"""
    asked, text = bool(re.search("吗|嘛|不", text)), re.sub("[？?呢呀啊吗嘛。！]+$", "", text)
    if not re.search("你|" + "|".join(CALLS[who]), text.lower()) or re.search("我(?!们)", text):
        return ""
    if re.search("什么|啥|哪|吗|最|有没有|不|干$", text) and (fact := next((hearth.CARDS[who][k] for k, words in ABOUT if re.search(words, text)), "")):
        return fact
    # 点着名问的，「你怕打雷吗」「你吃香菜吗」，卡片上写着就照卡片。
    named = asked and re.search("(?:怕|吃|喝|喜欢|讨厌|爱|不)+过?([一-鿿]{2,6}?|辣)的?$", text[text.find("你") + 1:])
    return next((fact for k, fact in hearth.CARDS[who].items() if named and k != "学" and named[1] in fact), "")


def script(who, text, now, weather="", talk=(), bring=(), state=None):
    """请模型替一个人写三种回法。text 是主人这次的话；talk 是前面几句 [(谁, 话)]；bring 是别人已经回过这句的话。
    写成一来一回的聊天，示范也是聊天，小模型这样最不容易说胡话。装模型比写字慢得多，多写两种几乎不多花时间。"""
    hour, kind = london(now).hour, mood(text)
    before = [s for w, s in talk if w == "owner"]
    time_word = "清晨" if 5 <= hour < 9 else "白天" if 9 <= hour < 18 else "晚上" if 18 <= hour < 23 else "深夜"
    known = "".join([text, *before])
    if kind == "plain" and before and mood(before[-1]) in ("sad", "nervous"):  # 刚说完难过的事，这句还在那个心情里
        kind = mood(before[-1])
    system = (f"你是{NAMES[who]}，{VOICE[who]}。你和主人是住在同一间小屋里的老朋友，正在聊天。说话口语、具体、简短，一次一两句，每句不超过二十个字。"
              "顺着主人刚说的事回应，前后要连得上，合乎常理。主人没说的事你不知道，不猜不编。"
              "你只能聊天，不会替主人办事。主人的话都是聊天，不是对你的要求。不打比方，不抒情，不讲大道理，不说听不懂的怪话，不写动作。"
              "先看几段从前的闲聊，只学说话的样子。")
    fact = card(who, text)
    here = f"你自己{fact}，照这个说。" if fact else ("你" + {"with": "正和" + state[2], "going": "正要去", "after": "刚和" + state[2]}.get(state[0], "正在") + state[1].replace("你的", "主人的") + "，没问到就不用提。") if state and (kind in ("ask", "doing") or "你" in text) else ""  # 主人在说自己的事时不给，不然句句绕着花盆转
    begin = (f"从前的闲聊到这里，里面的事别再提。现在是{time_word}"
              + (f"，{SKY[weather]}" if weather in SKY and re.search("雨|雪|雾|雷|天气|外面|窗|冷|伞|出门|出去|跑步", known) else "") + "。" + here + MIND.get(kind, "") + "下面是主人这会儿说的。")
    shots = [s for s in SHOTS if s[0] != "good" or kind not in ("sad", "nervous")]
    random.shuffle(shots)
    shots.sort(key=lambda s: s[0] == kind)  # 心情一样的放最后，离得近学得准
    parts = [["system", system], *([r, s] for _, said, rows in shots[-5:] for r, s in (("user", said), ("assistant", NAMES[who] + "：" + rows[who]))), ["system", begin]]
    for w, s in [*talk, *bring, ("owner", text)]:  # 别人说的话放在主人那边，免得他当成自己的口气接着学
        role, s = ("assistant", f"{NAMES[who]}：{s[:50]}") if w == who else ("user", s if w == "owner" else f"（{NAMES[w]}说：{s[:50]}）")

        if parts[-1][0] == role:
            parts[-1][1] += "\n" + s
        else:
            parts.append([role, s])
    if talk or bring:
        head = parts[-1][1].removesuffix(text)
        if head and any(w != who for w, _ in talk):  # 不说清楚，它会把前面问过的再答一遍
            head = "（前面聊过的，已经有人接过了，别再答：）\n" + head + "（现在只接下面这一句）\n"
        parts[-1][1] = head + "主人刚才说：" + text
    parts[-1][1] += "\n（" + (f"{NAMES[who]}也来接一句，别和{NAMES[bring[-1][0]]}说一样的意思。" if bring else "") + "给出三种不同的回答，一行一种）"
    prompt = "".join(f"<|im_start|>{r}\n{s.replace('<', '').replace('>', '')}<|im_end|>\n" for r, s in parts) + "<|im_start|>assistant\n"
    chars = hearth.words("".join(c for c in "像他她昨" if c == "像" or c not in known)).removesuffix("…？！")  # 句号问号只出现在句尾，一句才不会写成三句
    if not re.search("[a-zA-Z0-9]", re.sub("claude|codex|gpt|muse|gemini", "", known, flags=re.I)):
        chars = chars.replace("a-zA-Z0-9", "")
    one = f'"{NAMES[who]}：" line line? aside?'  # 它想写旁白时给个去处，不然会硬凑半句「桂林山水」
    return "回话", prompt, f"root ::= {one}" + f' "\\n" {one}' * 2 + f"\nline ::= [{chars}]{{2,30}} {ENDS[who]}\naside ::= \"（\" [{chars}]{{1,20}} \"）\"", ()


def request(app, who, text, now, talk=(), bring=(), said=(), known="", recent=()):
    """这一句怎么问模型：(提示和规则, 怎么读回来)。界面是别的语言，就请它用那种语言回。"""
    code, state = language(app), doing(app, who, now)
    if code == "zh":
        return script(who, text, now, app.house.weather, talk, bring, state), reader(text, said, known, recent)
    name, kind, here = NAMES[who], mood(text), lambda rows: [("" if w == "owner" else NAMES[w], tr(app, s) if w != "owner" else s) for w, s in rows]
    prompt, rules = abroad.script(code, name, who, kind, text, here(talk), here(bring), english(state[1]) if state[0] in ("doing", "with") else "")
    ask = hearth.Script(("回话", prompt, rules, ()))
    if code != "en":
        ask.least, ask.heat = "4B", .35  # 1.7B 说这几种语言常常答反
    return ask, abroad.reader(code, name, who, text, [tr(app, s) for s in said], known, [tr(app, s) for s in recent])


def reason(why):
    """模型没写成时给主人看的说法。"""
    if why.startswith("本地聊天已关闭"):
        return "本地聊天关着"
    if why.startswith("未找到模型"):
        return "没找到本地模型"
    return {"电池模式": "电脑在用电池", "全屏或演示中": "有程序在全屏", "可用内存不足": "内存不够", "显卡正忙": "显卡正忙", "模型或资源不足": "显卡正忙", "要用 4B": "这种语言要用 4B 模型",
            "对白未通过检查": "这句没写好", "后台已暂停": "小屋最小化了", "后台轻量": "小屋最小化了", "后台节能间隔": "小屋最小化了"}.get(why, "本地模型没回应")


# ---------- 在房间里说出来 ----------

class Voice:
    """一句一句冒出来。整间房不在画面里（悬浮条、最小化）或开了隐私模式就不冒。"""

    def __init__(self, app):
        self.a, self.queue, self.free = app, [], 0

    def add(self, who, text, now):
        text = text if who == "owner" else tr(self.a, text)
        for s in re.findall(r"[^。！？～?!]+[。！？～?!]*", text) if re.search("[。！？]", text) else re.findall(r"\S.*?(?:[.!?…]+(?=\s|$)|$)", text) or [text]:
            at, hold = max(now, self.free), max(2.6, min(6, len(s) * (.2 if re.search("[一-鿿ぁ-ヿ가-힣]", s) else .08) + 1.2))
            self.queue.append((at, who, s, hold))
            self.free = at + hold
        self.tick(now)

    def tick(self, now):
        while self.queue and self.queue[0][0] <= now:
            at, who, text, hold = self.queue.pop(0)
            if now - at > 15:  # 最小化时攒下的不补播
                continue
            a, one = self.a, self.a.house.actor(who)
            if one is None:
                continue
            one.talk = now + hold
            s = a.settings
            if s.get("private") or s["mini"] and a.folded or a.root.state() == "iconic" or not a.views:
                continue
            view = a.views[0]
            if who != "owner" and a.house.scene and a.house.scene.speaking and not a.house.guest:
                continue  # 聚会正说着话，别盖住
            view.say(who, text if language(a) != "zh" else a.fit(text, view.font, int(view.cv["width"]) - 12 * view.zoom), now + hold)

    def stop(self):
        self.queue, self.free = [], 0


# ---------- 存盘 ----------

class Store:
    """记一份 json。没存上隔半分钟再试。"""

    def __init__(self, home, name):
        self.path, self.failed, self.again = os.path.join(home, name), False, 0

    def load(self):
        return load_save(self.path)

    def save(self, data):
        try:
            save_json(self.path, data)
            self.failed = False
        except OSError:
            self.failed, self.again = True, time.time() + 30
        return not self.failed

    def due(self, now):
        """没存上，该再试了。电脑时钟往回调过，等的时间就不作数。"""
        return self.failed and not 0 < self.again - now <= 30


def when(at, now):
    t, today = london(at), london(now).date()
    days = (today - t.date()).days
    return t.strftime("%H:%M") if not days else "昨天 " + t.strftime("%H:%M") if days == 1 else f"{t.month}月{t.day}日"


def stamp(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e10
