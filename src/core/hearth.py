"""按段离线生成。Tk 线程只收发结果，推理进程不监听端口。"""
from functools import partial
from pathlib import Path
import ctypes
import os
import random
import re
from src.core.child_env import child_environment
import threading
import time
from src.residents.banter import NAMES, TITLES
from src.life.days import pick
from src.residents import topics
from src.usage.records import load_save, save_json
from src.core import cottage
from src.ui import wharf
from src.ui.wharf import london
from src.residents import promises

CHAR = {
    'claude': '温柔细心，先问清楚再帮忙，会注意到小细节，偶尔轻声打趣。',
    'gpt': '务实，话少，说做就做，一本正经地开玩笑，输了嘴硬，不说技术术语。',
    'gemini': '好奇，爱顺着别人的话往下想，偶尔问一个出人意料的小问题。',
    'muse': '活泼俏皮的插画师，点子多，爱拉着大家试新鲜事。'
}
# 各人自己的事。主人问到哪样，只把那一句告诉模型，前后就不会说得不一样。聚会里写好的话也别和这里冲突。
CARDS = {
    'claude': {'吃':'最爱吃热汤面，葱花要多','不吃':'不爱吃香菜，见了会挑出来','做':'平时喜欢整理书架，给花浇水','学':'最近在看一本讲伦敦老街的书','怕':'受不了打雷，一响就去关窗'},
    'gpt': {'吃':'最爱吃煎饺，底要煎焦','不吃':'不爱吃奶油蛋糕，嫌腻','做':'平时喜欢修小东西，拧螺丝','学':'最近在看一本讲修钟表的书','怕':'最嫌别人用完工具不放回去'},
    'gemini': {'吃':'最爱吃烤红薯，要烤出糖的','不吃':'吃不了辣，一点就喝水','做':'平时喜欢观星，看河上的船','学':'最近在看一本星图，学认冬天的星座','怕':'受不了人挤人，地铁宁可等下一班'},
    'muse': {'吃':'最爱吃草莓，蛋糕上的也要抢','不吃':'不爱吃苦瓜，闻着就跑','做':'平时喜欢画画，给人起外号','学':'最近在看一本教水彩的书，边看边画','怕':'受不了虫子，看见就跳上沙发'}
}
PLACE = {'visit':'{0}来{1}的房间串门。','chat':'{n}坐在沙发上闲聊。','game':'{n}坐在沙发上，拿手柄一起闯关，边玩边说。','photo':'{n}在客厅拍合照。'}
TOPICS = {k:tuple(topics.BONES[k]) for k in ('visit','chat','game','photo')}
# 没有草稿的话题（新加的节日之类）才让模型自己发挥，每句说什么也先分好工。
ARC = {
    2:('提起「{t}」','接话，问一个有关的问题','老实回答','说一个具体的做法','说好谁来做什么','接着这句，轻松地说一句'),
    3:('提起「{t}」','接话，问一个有关的问题','老实回答','说一个具体的做法','说自己来做什么','接着这句，轻松地说一句'),
    4:('提起「{t}」','说自己也这么想','问一个有关的问题','老实回答','说一个具体的做法','说自己来做什么','说自己也帮忙','接着这句，轻松地说一句'),
}
# 模型爱反复写的东西。最近出现过就先避开。
MOTIFS=('冰箱','灯泡','超市','牛奶','猫粮','猫抓板','鱼干','曲奇','饼干','咖啡','面包','蛋糕','苹果派','花市','毯子','电筒',
        '海报','画板','地铁','渡船','轻轨','毛线','薄荷','信箱','闹钟','小闪电','雨伞','围巾','拼图','口琴',
        '热可可','爆米花','巧克力','暖手','手抖','发抖','焦糖','望远镜','星星','冷藏','充电','便签','小票','纸条','拍张照','拖鞋','阳台','热茶')
# 这些才算故障。电池、显卡忙、内存不足等是正常的节能避让。
FAULTS={'对白未通过检查','模型启动失败','模型不可用','生成超时','生成出错','未找到模型'}
SKY={'rain':'下雨','storm':'雷雨','clear':'天晴','cloud':'多云','snow':'下雪','fog':'有雾'}
CUES={'study':'今天有学习计划','soon':'快上课了','cold':'天冷','warm':'天暖'}
MODES=('智能','1.7B','4B','关闭')
FILES={'1.7B':('qwen3-1.7b.gguf',1359279776),'4B':('qwen3-4b.gguf',2497280480)}

def words(ban):
    """对白能用的字，写进生成规则。去掉“像”，小模型才不会句句打比方。"""
    out,at='',ord('一')
    for c in sorted(set(map(ord,ban))):
        out+=chr(at)+'-'+chr(c-1)
        at=c+1
    return out+chr(at)+'-鿿a-zA-Z0-9，、…？！'

def overused(history,kind=None):
    """最近写过的东西：近三段出现过，或近八段里出现过两次。猫是室友，近八段里聊过两次才避开。"""
    texts=[''.join(s for _,s in d['said']) for d in history if d.get('model')][:8]
    words=[w for w in MOTIFS if any(w in t for t in texts[:3]) or sum(w in t for t in texts)>1]
    if kind!='photo' and sum('猫' in t for t in texts)>1:words.append('猫')
    return words

def used(history):
    """最近聊过的题目。自己写的和原创的都算，二十段之内不重样。"""
    out=[]
    for d in history:
        t=str(d.get('topic') or '')
        out+=[t,t.rpartition('·')[2],d['title']]
    return [t for t in dict.fromkeys(out) if t]

def endings(history):
    """最近八段的最后一句怎么收的：(结尾的头两个字, 是不是老用“吧”)。"""
    last=[d['said'][-1][1] for d in history if d.get('said') and not d.get('cut')][:8]
    return {s[:2] for s in last},sum(s[-2:-1]=='吧' for s in last)>1

def available(root):
    if not (root/'cuda'/'llama-completion.exe').is_file():return []
    from src.core.models import SPECS
    return [k for k,(name,n) in FILES.items() if (root/name).is_file() and (root/name).stat().st_size in (n,SPECS[k][1])]
tempfile,subprocess=cottage.Later('tempfile'),cottage.Later('subprocess')  # 请模型写对白时才用
FLAG=0x08000000  # CREATE_NO_WINDOW

def excerpt(entry):
    """摘录在场角色原话，约定保留提议和每个人的回复。"""
    lines=entry['said']
    plan=promises.detect(entry)
    if plan:
        lines=promises.dialogue(plan)
    elif len(entry['cast'])>=3:
        lines=lines[-len(entry['cast']):]
    elif entry.get('plan') and len(lines)>=3:
        lines=lines[1:3] if entry['kind']=='movie' else lines[-2:]
    else:
        lines=lines[-2:]
    return '  '.join(NAMES[k]+'「'+v+'」' for k,v in lines)[:100]

def hollow(lines):
    """几个词翻来覆去地说。正常对白里不重复的双字词占八成半以上。"""
    words=[re.sub('[^一-鿿]','',s) for _,s in lines]
    pairs=[w[i:i+2] for w in words for i in range(len(w)-1)]
    return not pairs or len(set(pairs))/len(pairs)<.75

def about_owner(topic):
    return '小屋主人' in topic or topic.startswith('开课·')

def gossip(lines,topic=''):
    """编造小屋主人做过什么、什么样子。模型只知道哪天开课，别的都是猜的。"""
    known=about_owner(topic)
    return any(re.search('昨|前天|上次|上周|刚才|刚刚|最近|(?<![会就能眼])看[见到]|听说|发现|说过|告诉|总是|老是|手抖|(?<!其)他|她',s)
               for _,s in lines if known or '主人' in s)

STAGE=re.compile('[（(【*]|^(?:轻轻)?敲门了|敲了敲门?[，。！]|门(?:开着|没关)[，]我|(?<!跟我)(?<!和我)说了一声[，。]|[，。]说[，。]'
    '|^(?:推门|笑着|点头|点点头|摇头|摇摇头|挥挥手|招招手|叹气|叹了口气|耸耸肩|眨眨眼|清清嗓子|进屋后|进门后|坐下后)(?:进来|说)?[，。]'
    '|(?:笑着|轻声|低声|高兴地|认真地|惊讶地)(?:说|问|答|喊)道?[，。]')

def staged(lines):
    """把动作或旁白念了出来。只抓不会是正常说话的写法。"""
    return any(STAGE.search(s) for _,s in lines)

def common(a,b):
    """两句话最长的相同片段有几个字。"""
    return next((n for n in range(min(len(a),len(b)),0,-1) if any(a[i:i+n] in b for i in range(len(a)-n+1))),0)

# 1.7B 偶尔冒出繁体和日文写法。
OLD_FORM=set('這個們說話來時會過還沒麼樣見開關門問間長車東頭對錢買賣書樓燈裏裡嗎經給讓後從點電氣寫畫聽聲請謝誰認識試調貼紙線縫縦橫橫寬層幾兩雙塊聯飯麵湯鍋鹽雞鴨魚鳥貓熱涼風雲霧陽陰濕乾淨臉腳褲襯圍條隻張單雜誌報圖國園場處進遠運邊選錯鐘鈴鋪長髮發變應當歡歲為與無')

RUDE=re.compile('尿|屎|粪|放屁|呕吐|鼻涕')

def flaw(k,s,before,here):
    """这一句明显说错了的地方，返回原因。只放确定的错，拿不准的不管，免得好好的对白也被扔掉。"""
    if STAGE.search(s):return '把舞台提示念出来了'
    if RUDE.search(s):return '说得不雅'
    if re.search('[12]\\d{3}年|[一二][九零〇][零〇一二三四五六七八九]{2}年',s):return '编了年份'
    if re.search('(?:爆米花|饼干|薯片).{0,8}(?:泡在水|泡进水|水里)',s):return '不合常理'
    if re.search('(?:因为|所以|但是|可是|而且|如果|比如|并且|虽然|除非|以及|打算)[。！～]$',s):return '句子没说完'
    if re.search('你[^，？]{0,8}[吗没]？(?:有|没有|对|是的|嗯)[，。！]',s):return '自己回答自己'
    if re.search(f'^{NAMES[k]}，|(?<!是){NAMES[k]}，你',s):return '叫错了人'
    if any(re.search(f'^{n}，|{n}，你',s) for w,n in NAMES.items() if w not in here):return '叫了不在场的人'
    if any(w not in NAMES.values() and w!='OK' for w in re.findall('[a-zA-Z]{2,}',s)):return '冒出外文'
    if OLD_FORM&set(s):return '冒出繁体'
    if any(common(s,t)>(5 if j==k else 7) for j,t in before):return '翻来覆去'
    return ''

def nonsense(lines):
    here={k for k,_ in lines}
    return next((why for i,(k,s) in enumerate(lines) if (why:=flaw(k,s,lines[:i],here))),'')

def happened(entry,me,book=()):
    """这次一起做了什么。只用小屋已知的活动、话题和约定来写，不让模型概括，免得编出没发生的事。"""
    kind,cast=entry['kind'],entry['cast']
    peers='、'.join(NAMES[k] for k in cast if k!=me)
    topic=str(entry.get('topic') or '')
    tag,_,rest=topic.partition('·')
    verb=promises.VERBS.get(kind,'')
    if entry.get('plan') or tag in ('赴约','现场') or kind not in TITLES:  # 看电影这类活动，没约也说清做了什么
        return '和'+peers+('如约' if entry.get('plan') or tag=='赴约' else '')+'一起'+(verb or TITLES[kind])
    text={'visit':'去'+peers+'那儿串门' if cast[0]==me else NAMES[cast[0]]+'来串门',
          'game':'和'+peers+'一起玩游戏','photo':'和'+peers+'拍合照'}.get(kind,'和'+peers)
    text+='聊到' if kind=='chat' else '，聊到'
    plan=promises.detect(entry)
    if tag=='相约':
        return '和'+peers+('约好' if plan else '商量')+'一起'+rest
    if tag=='回忆':
        old=next((e['title'] for e in book if str(e['at'])==rest),'')
        text+='上次的《'+old+'》' if old else '以前的事'
    elif tag=='奇遇':
        text+='刚才的奇遇'
    elif tag=='兑现':
        text+='上次说好的事'
    else:
        text+=rest or topic or '《'+entry['title']+'》'
    if plan:text+='，约好一起'+promises.VERBS[plan['kind']]
    return text

def recollect(entry,me,quote,book=()):
    """一句经过加一句自己的原话。"""
    return (happened(entry,me,book)[:66]+'。我说「'+quote[:28]+'」')

def scraps(note):
    """旧记忆里只有对白摘录、没写经过的那种。"""
    return isinstance(note,str) and any(note.startswith(n+'「') for n in NAMES.values())

def repair_notes(history,memory):
    """旧版回忆里的具体数字必须有原话依据，零散摘录补上经过。仅在有对照的记录中修复。"""
    changed=updated=False
    for e in history:
        if e.get('cut'):continue
        spoken=' '.join(s for _,s in e['said'])
        def unsupported(note):
            return isinstance(note,str) and any(x not in spoken for x in
                re.findall(r'\d+(?:年代|年|月|日|点|岁|分钟|小时)?',note))
        if unsupported(e.get('memo')):
            e['memo']=excerpt(e)
            changed=True
        for k in e['cast']:
            for r in memory.books[k]:
                if r['at']!=e['at'] or r['title']!=e['title']:continue
                if scraps(r.get('note')) or ('。我说「' not in r.get('note','') and unsupported(r.get('note'))):
                    if hollow(e['said']) and not e.get('plan'):del r['note']  # 原话留着，只是不再拿来接着聊
                    else:r['note']=recollect(e,k,r['quote'],memory.books[k])
                    updated=True
    if updated:memory.save()
    return changed

class Memory:
    def __init__(self,home):
        self.path=str(Path(home)/'memories.json')
        self.books={k:[] for k in NAMES}
        self.failed=False
        data=load_save(self.path)
        if isinstance(data,dict):
            for k,book in self.books.items():
                items=data.get(k)
                if not isinstance(items,list):continue
                for e in items[:80]:
                    if (isinstance(e,dict) and isinstance(e.get('at'),int) and 0<e['at']<1e10
                        and isinstance(e.get('kind'),str) and e['kind'] in promises.LABELS
                        and isinstance(e.get('peers'),list) and 1<=len(e['peers'])<=3
                        and all(isinstance(p,str) and p in NAMES for p in e['peers'])
                        and all(isinstance(e.get(j),str) and 0<len(e[j])<=64 for j in ('title','quote'))
                        and isinstance(e.get('note',''),str) and len(e.get('note',''))<=100):
                        book.append(e)

    def save(self):
        try:
            save_json(self.path,self.books)
            self.failed=False
        except OSError:
            self.failed=True

    def remember(self,entry):
        if entry['cut'] or (hollow(entry['said']) and not entry.get('plan')):return
        plan=promises.detect(entry)
        for k in entry['cast']:
            own=[v for w,v in entry['said'] if w==k]
            if not own:continue
            if plan:own=[v for w,v in promises.dialogue(plan) if w==k] or own  # 约好了就记约定那句
            # Keep a personal remark or promise, never an inferred fact about the user.
            quote=max(own,key=lambda v:(any(x in v for x in ('下次','明天','我','喜欢','约好','再来')),len(v)))
            rec=dict(at=entry['at'],kind=entry['kind'],title=entry['title'],peers=[w for w in entry['cast'] if w!=k],quote=quote[:64])
            rec['note']=recollect(entry,k,quote,self.books[k])
            if entry.get('plan'):rec['completed']=True
            self.books[k]=[rec,*self.books[k][:79]]
        self.save()

    @staticmethod
    def sound(k,note):
        """编了主人的事、念了动作或说错了常理的旧话，不再拿出来聊。记录留着。"""
        said=[(k,note.partition('。我说「')[2].rstrip('」') or note)]
        return not (gossip([(k,note)]) or nonsense(said))

    def recall(self,k,cast,kind,recent=(),avoid=()):
        """挑一件和在场伙伴共同经历、最近没提过的事。只有零散原话的旧记忆不拿来接着聊。"""
        past=[e for e in self.books[k] if e.get('note') and not scraps(e['note']) and self.sound(k,e['note']) and set(e['peers'])==set(cast)-{k}
              and f'回忆·{e["at"]}' not in recent and not any(w in e['note'] for w in avoid)]
        if not past:return None
        related=[e for e in past if e['kind']==kind]
        return dict(random.choice(related[:5] or past[:5]),me=k)

VOW=re.compile('(?:下次|下回|回头|明天|明早).{0,4}我(?:来|带|请|教|陪|做|给|帮|洗|画|修)|我(?:下次|下回|回头|明天|明早)(?:再)?(?:来|带|请|教|陪|做|给|帮|洗|画|修)')

def owed(history,cast,now,recent=()):
    """这两人上回聚会快结束时，谁亲口说了下次要做什么。只认原话，返回 {at,me,quote} 或 None。"""
    if len(cast)!=2:return None
    e=next((e for e in history if not e.get('cut') and set(e['cast'])==set(cast)),None)
    if not e or f'兑现·{e["at"]}' in recent or promises.detect(e) or about_owner(str(e.get('topic') or '')):return None
    for k,s in reversed(e['said'][-3:]):
        if vow:=next((q for q in re.split('[，。！？～]',s) if VOW.search(q)),None):  # 只引答应的那半句
            if s[-1]=='？' or len(vow)>14 or '主人' in s or nonsense([(k,s)]):continue
            if re.search('明[天早]',s) and london(now).date()<=london(e['at']).date():continue
            return dict(at=e['at'],me=k,quote=vow)

class Script(tuple):
    """(话题, 提示, 生成规则, 要避开的词)。draft 是草稿，模型哪句写坏了就用草稿里的那句。"""
    draft=()
    title=''   # 往事和奇遇照实说，标题也是现成的
    banned=()  # 主人不喜欢的原句
    least=''   # 填 '4B' 时，只有小模型可用就不写
    heat=.55   # 越低越老实

def together(e):
    """记忆里那次做了什么，能接在“上回咱们”后面。说不顺口的返回空。"""
    peers=re.escape('、'.join(NAMES[k] for k in e.get('peers',())))
    tell=re.fullmatch(f'(?:和{peers}(?:如约)?(?:一起)?|去{peers}那儿串门，|\\w+来串门，)(.+)',e['note'].partition('。我说「')[0]) if peers else None
    what=re.sub('^(玩游戏|接星星|拍合照)，聊到.*',r'\1',tell[1]) if tell else ''
    return what if 2<=len(what)<=13 and not re.search('《|刚才|以前|上次|约好',what) else ''

# 聊往事时只有活动和原话是那天的，其余几句说的都是现在的反应和打算。轮着来，免得像背书。
OPEN=('{}，还记得吗？','刚才忽然想起，{}','{}，你还有印象吧？')
SURE=('记得，你接着说','有印象，你说','记得，后面呢？')
MINE=('还真是我说的，你倒记得牢','我说过吗？好像真说过','这你也记得？','别学我说话')
YOURS=('对，就是这句，我也记着','没错，就是这么说的','就这句，一个字没差')
LAST=dict(game=(('再来一局，这次换个玩法','行，规则我来定，你别赖'),('今天再比一回，我不让你','不用让，让了我也不认账')),
          movie=(('下回看什么，轮到你挑','那挑个短的，省得有人睡着'),('下回我带毯子','行，毯子归你，吃的归我')),
          coffee=(('再冲一壶，接着聊','冲吧，这回杯子我来洗'),('现在就想再来一杯','喝可以，别赶在睡觉前')),
          visit=(('这回轮到我去你那儿坐','来吧，椅子给你擦好'),('往后没事也来坐坐','来可以，拖鞋自己带')),
          photo=(('下回拍，我站前排','行，你站前排，后面的踮脚'),),
          chat=(('等都有空，再来一回','好，到时候叫上我'),('趁今天都闲着，再聊会儿','那你坐过来，站着说多累')))
THEN=(('那今天要不要再来一回？','等我把手上的事忙完','行，忙完喊我一声'),('这句该记到本子上','记就记，字写好看点','那你来写，我在旁边念'))
ASK_YOU=(('下回再说，我拿本子记下来','记它干嘛？','省得你哪天不认账'),)
# 没有原话可引时的闲聊。上面几套谁接都行；下面几套是一问一答，只给两个人用。
IDLE=(('记得，那天挺热闹','今天正好又都有空','那坐下，接着聊','你先说，我去倒杯水','快去快回，话都攒着呢'),
      ('记得，还想再来一回吗？','想，今天就有空','那先把杯子收了，桌上腾块地方','我收左边，你收右边','左边就一个杯子，算得真精'),
      ('记得，该写进日记里','谁来写？','一人写一句，轮着来','那我写第一句','第一句最难写，你可想好了'),
      ('记得，时间过得真快','可不是，一转眼就过去了','往后早点开始，多待一会儿','行，不过得先吃饱','吃饱了犯困，还是带点零食吧'),
      ('有印象，再来一回我也愿意','那得先排个日子','别排了，哪天都闲着就哪天','都闲着的日子可不多','所以啊，今天先坐会儿'))
DUET=(('记得，怎么想起这个了？','刚才擦桌子，忽然想到的','桌子擦完了没有？','擦了一半，光顾着想了','剩下那半归我，你接着想'),
      ('记得，你接着说','没了，就想起这一件','就这一件？椅子我都拉好了','那我再想想别的','慢慢想，椅子先不搬回去'),
      ('有印象，怎么忽然提这个？','翻日历翻到那一页了','日历上还写了什么？','什么都没写，光画了个圈','画圈就是要紧事，记着吧'),
      ('记得，怎么了？','没怎么，看你还记不记得','记得牢着呢，考不倒我','那再考一题，那天是星期几？','这个不算，谁记星期几啊'),
      ('记得，你想说什么？','想说什么来着，一下忘了','别急，先喝口水','想起来了，就是想找你坐会儿','那早说，我把毯子拿来'),
      ('记得，你问这个干嘛？','写日记，怕写错','写错了也没人查','我自己会查，过几天还要翻','那写上，今天又聊了一回'))
LOOSE='[我你他她咱像吗么今说]|下[次回]|待会|^[那这所但可好行嗯对来走快等还也就再是只]|^(?:记得|不是)|(..)\\1'  # 离了当时就听不懂的、打比方的、说时间的原话，都不引

def ago(at,now):
    days=(london(now).date()-london(at).date()).days
    return '早些时候' if days<1 else '昨天' if days==1 else '前天' if days==2 else '前几天' if days<7 else '上回'

THEN_WHAT=dict(game='那局游戏',movie='那场电影',coffee='那壶咖啡',puzzle='那盒拼图',card='那些卡片',photo='那张合照',visit='那次串门',chat='那次闲聊')

def about_then(e,now):
    """聊往事的标题，说清是哪一次。写成周几或日期，过几天再翻日志也对得上。"""
    what=together(e)
    if what.startswith('聊到'):return '又聊起'+what[2:]
    day=london(e['at']).date()
    when=f'{day.month}月{day.day}日' if (london(now).date()-day).days>6 else '周'+'一二三四五六日'[day.weekday()]
    return when+THEN_WHAT.get(e.get('kind'),'那次聚会')

def lookback(e,cast,now=None,tired=((),False)):
    """聊起一件一起做过的事，只用记下来的活动和原话。没有合适的原话就不引，最近收过尾的那套先歇着。"""
    duo=len(cast)==2
    def one(sets):return random.choice([s for s in sets if s[-1][:2] not in tired[0]] or sets)
    what,quote=together(e) or {'visit':'串门聊天','photo':'拍合照'}.get(e.get('kind'),'坐一起聊了半天'),e['note'].partition('。我说「')[2]
    quote=next((q for q in re.split('[，。！？～…」]',quote) if 5<=len(q)<=11 and not re.search(LOOSE,q) and not re.search('[^一-鿿0-9]|上次|昨|主人',q)),'')
    me,flip=e.get('me'),random.random()<.5
    who=cast[(2 if flip else 1)%len(cast)]  # 引原话的那句轮到谁说
    first=random.choice(OPEN).replace('你','你' if duo else '你们').format(ago(e['at'],now or time.time())+'咱们'+what)
    if not quote or me not in cast:
        said=first,*one(IDLE+DUET*duo)
    else:
        quote=('我还说，' if who==me else '你还说，' if duo else NAMES[me]+'还说，')+quote
        echo=random.choice(MINE if cast[(3 if flip else 2)%len(cast)]==me else YOURS)
        if flip:said=first,random.choice(SURE) if duo else '我也记得',quote,echo,*one(LAST.get(e.get('kind'),())+LAST['chat'])
        else:said=first,'记得，'+quote,echo,*one(THEN+ASK_YOU*(duo and who!=me))
    return topics.spread('chat',said,cast,random)

AS_IS={'绕口令','猜个谜语','猜灯谜','圣诞拉炮里掉出的冷笑话'}  # 改一个字就不对的，照原样说

def scenario(cast,kind,cue,weather,now,mem,recent,last_event=None,avoid=(),days=(),plan=None,waiting=(),invite=None,bond='',tired=((),False),debt=None,hate=None,told=()):
    """told 是这一周的标题，新的在前。只用来挑题目，回忆和节日照旧看最近二十段。"""
    cast=tuple(cast)
    size=len(cast)
    activity=kind
    if plan or kind in promises.ACTS and kind not in TITLES:kind='chat'
    turns=[NAMES[cast[i%size]] for i in range(8 if size==4 else 6)]
    hour=london(now).hour
    day='清晨' if 5<=hour<9 else '白天' if 9<=hour<18 else '夜晚'
    everyone={2:'两人',3:'三人',4:'四人'}[size]
    place=PLACE[kind].format(*(NAMES[k] for k in cast),n=everyone)
    seen=[*(t.rpartition('·')[2] for t in recent),*told]
    clue=name=about=title=''
    draft,forced,fixed=(),{},{}  # forced 是写死的开头，fixed 是整句照搬
    past=[e for e in (mem.recall(k,cast,kind,recent,avoid) for k in cast) if e]
    if hate:days=hate.days(days)
    special=pick(days,recent,avoid) if kind in ('chat','visit') else None
    def choose(kind):return topics.choose(kind,now,weather,cue,seen,avoid,cast,tired,no=hate)
    if plan or activity not in TITLES:
        name=choose(activity)
        topic=('赴约·' if plan else '现场·')+activity+'·'+name
        draft=topics.play(activity,name,cast,random)
        place=(everyone+'正在兑现约定，一起' if plan else everyone+'刚坐好，一起')+promises.VERBS[activity]+'。'
        if plan:clue='约好时的原话：'+''.join(NAMES[k]+'「'+v+'」' for k,v in promises.dialogue(plan))+'。答应准备的东西已经带来了，'
        clue+='不安排下次见面。'
    elif invite or kind=='chat' and size==2 and not waiting and not debt and not any(t.startswith('相约·') for t in recent[:12]) and random.random()<.32:
        activity=invite or random.choice([k for k in promises.VERBS if k!='movie'])
        topic='相约·'+promises.VERBS[activity]
        name=random.choice(topics.rested(topics.spare(topics.INVITES[activity],hate.names('约'+activity) if hate else {},1),seen))
        draft=topics.propose(activity,name,cast,random)
        clue='还没开始'+promises.VERBS[activity]+'，只是商量。'
        # 邀请那句照搬，答应的几句开头写死，约定才认得出来。
        at=len(turns)-size
        fixed={at:draft[at][1]}
        forced={i:draft[i][1].partition('，')[0]+'，' for i in range(at+1,len(turns))}
    elif debt:
        topic,name=f'兑现·{debt["at"]}','说到做到'
        draft=topics.promised(debt,cast,random)
        fixed={i:t for i,(_,t) in enumerate(draft) if debt['quote'] in t}  # 原话照搬
    elif special:
        topic,say=special
        about=topic.partition('·')[2]
        clue=say.partition('围绕')[0]
        fest=topics.BONES['fest'].get(about)
        if fest and fest[0]<=topics.around(now,weather,cue):
            name,draft=about,topics.play('fest',about,cast,random)
    elif past and kind!='photo' and random.random()<(.15 if kind=='game' else .2):  # 正按着快门就别聊往事了
        e=random.choice([e for e in past if together(e)] or past)
        topic=f'回忆·{e["at"]}'
        note,me=e['note'],NAMES[e['me']]
        if '。我说「' in note:  # 记忆是第一人称，写进提示要点明是谁
            note=(me if note.startswith(('和','去')) else '')+note.replace('。我说「','。'+me+'说「')
        clue='共同回忆：'+note+'。只提这里写到的，不编别的往事。'
        if e.get('completed'):clue+='这次约定已经兑现。'
        about,draft,title=note.partition('。')[0],lookback(e,cast,now,tired),about_then(e,now)
        # 谁说过什么，改写时最容易弄混或者添油加醋，原话和接话都照搬。
        at=next((i for i,(_,t) in enumerate(draft) if '还说，' in t),None)
        old=(1,3) if at is None else range(at,min(at+2+(size==4),len(draft)))
        fixed={i:draft[i][1] for i in old}
    elif last_event and kind=='chat' and '奇遇·'+last_event not in recent and random.random()<.4 and (tale:=event(last_event)):
        topic='奇遇·'+last_event
        clue='刚才的事：'+tale
        about,draft,title='刚才的事',topics.rumour(tale,cast,random),tale_name(last_event)
    else:
        topic=name=choose(kind)
        draft=topics.play(kind,name,cast,random)
    if about_owner(topic):clue+='只商量接下来要做什么。不说小屋主人做过什么，也不猜心情和样子。'
    if waiting and not plan and kind!='game':
        clue+='还没去做的约定：'+'、'.join(promises.VERBS[p['kind']] for p in waiting)+'。不要说已经做过，也不要重复邀请。'
    if kind=='visit':
        hello,draft=topics.greet(draft,random)
        forced=dict(enumerate(hello))
    if name in AS_IS:fixed=dict(enumerate(t for _,t in draft))
    elif size==4 and draft and not forced:fixed|={i:draft[i][1] for i in ((5,6) if kind=='photo' else (1,5))}  # 四个人时插的短话，让它改写反而会串行
    if draft:fixed[len(turns)-1]=draft[-1][1]  # 收尾最容易被改坏，照草稿说
    plot='\n'.join(NAMES[k]+'：'+s for k,s in draft) if draft else '\n'.join(f'{i+1} {t}{s.format(t=about)}' for i,(t,s) in enumerate(zip(turns,ARC[size])))
    ban=[w for w in avoid if w not in clue+plot]
    if ban:clue+='最近聊腻了'+'、'.join(ban[:8])+'，不要提到。'
    # 天气天天写进去，句句都会喊冷，所以只偶尔写。
    scene='，'.join(i for i in [day,*((SKY.get(weather),CUES.get(cue)) if random.random()<.2 else ())] if i)
    n='六八'[size==4]
    if draft:
        task='你给生活小品润色对白。草稿的事情、顺序和结论都不变，只换成各人自己的口气，说得自然顺口。'
        ask='\n草稿：\n'+plot+'\n\n'+('' if name else '先写一行标题，四到六个汉字，点出这次的具体事情。再')+'改写这'+n+'句，意思照旧，换成这个人会说的话。说清楚，别省字，不用土话。'
    else:
        task='你给生活小品写对白。室友聊家常，后一句要接住前一句，问了就答，事情具体，遵守生活常识。'
        ask='\n每句说什么：\n'+plot+'\n\n先写一行标题，四到六个汉字，点出这次的具体事情。再按上面的意思写这'+n+'句对白，编号换成说话人的名字。'
    system=task+'每句都是人物说出口的话，不写动作、神态、旁白和括号。用普通话，句子完整，十到二十个字。不打比方，不编年份、家人和往事。'
    user=('人物：\n'+'\n'.join(NAMES[k]+'：'+CHAR[k] for k in cast)
          +('\n关系：'+bond.partition('，')[0].rstrip('。')+'。' if bond else '')
          +'\n\n场合：'+(wharf.CITY if wharf.CITY!=cottage.HERE else '河边')+'的小屋，'+scene+'。'+place+clue
          +('\n题目：'+name if name else '')+ask)
    # ChatML delimiter text cannot come from memory or external input.
    user=user.replace('<','').replace('>','')
    prompt=f'<|im_start|>system\n{system}<|im_end|>\n<|im_start|>user\n{user}<|im_end|>\n<|im_start|>assistant\n'
    # 上限多给一个字：写到那么长多半是被截断的，parse 会换掉它。
    rules=[]
    for i,t in enumerate(turns):
        x=forced.get(i,'')
        rules.append(f'"{t}：{fixed[i]}"' if i in fixed else f'"{t}：{x}" [CHARS]{{2,{24-len(x)}}} [！。？～]' if x else f'"{t}：" line')
    if random.random()<.2:  # 偶尔打一个比方，其余的句子写不出“像”字
        i=random.choice([i for i,x in enumerate(rules) if x.endswith(' line')] or [-1])
        rules[i]=re.sub('line$','simile',rules[i])
    # 不猜小屋主人的过去和性别。串门时不许写“敲”。
    no='像您他她昨' if about_owner(topic) else '像您'
    if kind=='visit':no+='敲'
    if '猫' in ban:no+='猫'
    grammar=(r'root ::= "标题：'+(name+'"' if name else '" [一-鿿]{3,7}')+' br '+' br '.join(rules)+r'''
br ::= " "{0,3} "\n" "\n"?
line ::= [CHARS]{3,24} [！。？～]
simile ::= [像CHARS]{3,24} [！。？～]''').replace('CHARS',words(no))
    out=Script((topic,prompt,grammar,ban))
    out.draft,out.title=tuple(draft),title
    if hate:out.banned=hate.lines
    return out

def tale_name(key):
    from src.life.moments import TALES
    return TALES[key].name if key in TALES else '刚才的事'

def event(key):
    from src.life.moments import TALES
    return TALES[key].intro if key in TALES else ''

def drift(s,plan):
    """改写时走了样，返回原因：和草稿没什么关系了，问句丢了（后面还等着答），或者添了草稿里没有的数字。"""
    a,b=(set(re.findall('[一-鿿0-9]',t))-set('的了是上下我你在就不也都还有个这那吧啊呢吗好来去得着说一') for t in (s,plan))
    if b and len(a&b)<.2*len(b):return '跑题'
    if '？' in plan and '？' not in s:return '丢了问句'
    return '添了数字' if (a-b)&set('三四五六七八九十百0123456789') else ''

def parse(raw,cast,topic='',draft=(),ban=(),banned=()):
    """有草稿时，写坏的那一句换回草稿里的话。坏了一半以上才算整段不合格。"""
    text=re.sub(r'\x1b\[[0-9;]*[a-zA-Z]', '',raw.decode('utf-8-sig'))
    text=re.split(r'\[end of text\]|<\|im_end\|>|<\|endoftext\|>',text.replace('\r\n','\n').rsplit('assistant\n',1)[-1])[0]
    rows=[re.sub(r'^(\w+)\s*[:：]\s*',r'\1：',s.strip()) for s in text.splitlines() if s.strip()]
    # 仅从最后一个独立标题开始，忽略终端的提示回显。仍严格核对每个说话人和六轮完整性。
    start=next((i for i in reversed(range(len(rows))) if rows[i].startswith('标题：')),len(rows))
    rows=rows[start:]
    count=8 if len(cast)==4 else 6
    if len(rows)==count+2 and rows[-1].startswith('回忆：'):rows.pop()
    if len(rows)!=count+1 or not re.fullmatch('标题：[一-鿿]{2,14}',rows[0]):raise ValueError('标题异常')
    title=rows.pop(0)[3:].strip('丨')
    result,bad,here=[],0,set(cast)
    for i,row in enumerate(rows):
        k=cast[i%len(cast)]
        tag=NAMES[k]+'：'
        msg=row.removeprefix(tag).replace('您','你')  # 室友之间不说“您”
        if not row.startswith(tag):raise ValueError('格式异常')
        why=('句子没说完' if len(msg)>24 else
             '格式异常' if not re.fullmatch('[一-鿿a-zA-Z0-9，、…？！]{1,23}[！。？～]',msg) else
             '对白重复' if not re.search('[一-鿿]',msg) or re.search(r'(.{1,5})\1\1|，[。！？～]$',msg) or any(msg==m for _,m in result) else
             '编造了小屋主人的事' if gossip([(k,msg)],topic) else flaw(k,msg,result,here))
        if draft and not why:why=drift(msg,draft[i][1]) or ('聊腻了' if any(w in msg for w in ban) else '')
        if banned and not why and topics.bare(msg) in banned:why='主人不喜欢这句'
        if why:
            bad+=1
            if not draft or bad>count//2:raise ValueError(why)
            msg=draft[i][1]
        result.append((k,msg))
    if len(set(m for _,m in result))!=count:raise ValueError('对白不完整或重复')
    if hollow(result):raise ValueError('对白空洞')
    return title,result,''

def on_battery():
    """正在用电池。看不出来就当插着电。"""
    try:
        state = (ctypes.c_ubyte * 12)()
        return bool(ctypes.windll.kernel32.GetSystemPowerStatus(state)) and state[0] == 0
    except (AttributeError, OSError):
        return False


def power_guard(running=False):
    if os.name!='nt':return '仅支持 Windows'
    state=(ctypes.c_ubyte*12)()
    if not ctypes.windll.kernel32.GetSystemPowerStatus(state) or state[0]!=1:
        return '电池模式'
    kind=ctypes.c_int()
    if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(kind))==0 and kind.value in (3,4):
        return '全屏或演示中'
    mem=(ctypes.c_ulonglong*8)()
    mem[0]=64
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(mem) or mem[2] < (540 if running else 1250)*1024**2:
        return '可用内存不足'
    return ''

def gpu_guard():
    try:
        out=subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32'/'nvidia-smi.exe'),
            '--query-gpu=memory.free,utilization.gpu','--format=csv,noheader,nounits','-i','0'],
            stderr=subprocess.DEVNULL,timeout=4,creationflags=FLAG,env=child_environment('system'))
        free,load=map(int,out.split(b','))
        if load>=70 or free<3000:return '显卡正忙',0
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        return '显卡不可用',0
    return '',free

def choose(mode,models,free,background=False):
    if mode=='关闭':return ''
    if mode in ('智能','4B') and '4B' in models and free>=4400:
        mem=(ctypes.c_ulonglong*8)()
        mem[0]=64
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(mem) and mem[2]>=1850*1024**2:return '4B'
    # 后台没人等着看，4B 跑不动就用原创台词。只有没装 4B 或指定了 1.7B 才用小模型。
    if background and mode!='1.7B' and '4B' in models:return ''
    return '1.7B' if free>=3000 and '1.7B' in models else ''

TURN=threading.Lock()

class Job:
    def __init__(self,root,cast,script,mode='智能',background=False,reader=None,limit=None):
        """reader 把原始输出变成 (标题,台词,回忆)，不合格抛 ValueError；limit 是最多写多少 token。"""
        self.background=background
        self.reader=reader or partial(parse,draft=getattr(script,'draft',()),ban=script[3],banned=getattr(script,'banned',()))
        self.limit=limit or (360 if len(cast)==4 else 290)
        self.root,self.cast=root,tuple(cast)
        self.least,self.heat=getattr(script,'least',''),getattr(script,'heat',Script.heat)
        self.topic,self.prompt,self.grammar,self.ban=script
        self.done=self.stopped=False
        self.stop_event=threading.Event()
        self.lines=self.proc=None
        self.mode,self.model=mode,''
        self.memo=self.detail=''
        self.rewrote=False
        self.note='本地生成中'
        self.started=time.monotonic()
        threading.Thread(target=self.run,name='HutLocal',daemon=True).start()

    def cancel(self):
        self.stopped=True
        self.stop_event.set()
        p=self.proc
        if p and p.poll() is None:
            try:p.kill()
            except OSError:pass

    def run(self):
        """一次只跑一个模型进程，后来的等前一个写完，时间从轮到自己算起。"""
        while not TURN.acquire(timeout=.2):
            if self.stopped:
                self.done=True
                return
        try:
            self.started=time.monotonic()
            self.work()
        finally:TURN.release()

    def work(self):
        raw=b''
        try:
            for delay in ((0,) if self.background else (0,1.2,2.0)):
                if self.stop_event.wait(delay):return
                why=power_guard()
                if why:break
                why,free=gpu_guard()
                if why!='显卡正忙':break
                self.note='显卡正忙'
            if why:
                self.note=why
                return
            self.model=choose(self.mode,available(self.root),free,self.background)
            self.note='本地生成中'
            if self.model and self.least and self.model!=self.least:
                self.model,self.note='','要用 4B'
                return
            if not self.model:
                self.note='模型或资源不足'
                return
            if self.model=='1.7B':self.prompt+='<think>\n\n</think>\n\n'
            if self.stopped:return
            exe=self.root/'cuda'/'llama-completion.exe'
            # -b 要装得下整段提示：分批送时恰好断在结束符，模型会直接交白卷。
            args=[str(exe),'-m',str(self.root/FILES[self.model][0]),'--device','CUDA0','-ngl','99',
                  '-t','2' if self.background else '3','-b','1536','-ub','256','-c','1536','--offline','--no-warmup','--no-display-prompt',
                  '--no-escape','--no-conversation','--simple-io','--temp',str(self.heat),'-n',str(self.limit)]
            env=child_environment('model')
            env['NO_COLOR']='1'  # 否则输出开头会混入终端颜色码，对白检查通不过
            best=None
            for again in (False,True):  # 格式不对或又写到聊腻的东西，重写一次
                if self.stopped:return
                if again:
                    why=power_guard() or gpu_guard()[0]
                    if why:
                        if best:break
                        self.note=why
                        return
                # Prompt and grammar both contain dialogue. Python 3.14 creates this directory
                # with mode 0700. Never retry with text on the command line, and not on stdin:
                # llama-completion has no such option and would exit at once.
                with tempfile.TemporaryDirectory(prefix="cottage-rule-") as temp:
                    grammar=Path(temp)/"output.gbnf"
                    grammar.write_text(self.grammar,encoding="utf-8",newline="\n")
                    prompt=Path(temp)/"prompt.txt"
                    prompt.write_bytes(self.prompt.encode("utf-8"))  # --file 会吃掉末尾的换行，所以用 --binary-file
                    self.proc=p=subprocess.Popen([*args,"--grammar-file",str(grammar),"--binary-file",str(prompt)],cwd=exe.parent,
                        stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                        creationflags=FLAG|subprocess.BELOW_NORMAL_PRIORITY_CLASS,env=env)
                    if self.stopped:self.cancel()
                    try:
                        raw=p.communicate(timeout=max(6,35-(time.monotonic()-self.started)))[0]
                    except BaseException:
                        if p.poll() is None:p.kill()
                        p.communicate()
                        raise
                if self.stopped:return
                if p.returncode:
                    self.note='模型启动失败'
                    self.detail=f'退出码 {p.returncode}'
                    return
                last=self.background or again or time.monotonic()-self.started>15
                try:
                    script=self.reader(raw,self.cast,self.topic)
                except ValueError:
                    if last and not best:raise
                else:
                    stale=any(w in s for w in self.ban for _,s in script[1])
                    if not best or not stale:best=script
                    if not stale:break
                if last:break
                self.rewrote=True
            self.title,lines,self.memo=best
            self.lines=lines
            self.note='本地生成'
        except subprocess.TimeoutExpired:
            self.note='生成超时'
        except (OSError,subprocess.SubprocessError) as e:
            self.note,self.detail='模型不可用',type(e).__name__
        except ValueError as e:
            self.note='对白未通过检查'
            self.detail=f'返回 {len(raw)} 字节'
        except Exception as e:  # 后台线程没有窗口可报错，留给日志
            self.note,self.detail='生成出错',type(e).__name__
        finally:
            self.done=True
