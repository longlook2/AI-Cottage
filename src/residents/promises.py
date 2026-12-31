"""只从已经说出口的对话认领约定。日期按说话当天的伦敦时间解释。"""
from datetime import timedelta
from pathlib import Path
import random
import re
from src.residents.banter import NAMES, TITLES
from src.ui.wharf import london, moment
from src.usage.records import load_save, save_json

ACTS={'movie':'沙发电影','coffee':'一起喝咖啡','puzzle':'一起拼图','card':'一起写卡片','game':'双人游戏','photo':'拍合照'}
LABELS={**TITLES,**ACTS}
VERBS={'movie':'看电影','coffee':'喝咖啡','puzzle':'拼图','card':'写卡片','game':'玩游戏','photo':'拍合照'}

def label(kind,cast):
    if len(cast)==4:
        return {'game':'四人游戏','chat':'四人闲聊','movie':'四人电影夜','photo':'全家福'}.get(kind,LABELS[kind])
    if len(cast)==3:
        return {'game':'三人游戏','chat':'三人闲聊','movie':'三人电影夜','photo':'三人合照'}.get(kind,LABELS[kind])
    return LABELS[kind]

def dialogue(plan):
    return list(zip(plan['cast'],[plan['ask'],plan['yes'],plan.get('third',''),plan.get('fourth','')]))
SUBJECTS={
    'movie':r'电影|影片|片子|旧片|老片|科幻片|动画片|看个?片|观影|连载',
    'coffee':r'咖啡|拿铁|美式|卡布奇诺',
    'puzzle':r'拼图|一起拼',
    'card':r'(?:写|做|画)(?:[一张个份]*|个小)(?:感谢|贺|明信)?卡|谢卡|贺卡|明信片',
    'game':r'游戏|打[一两]局|玩[一两]局|再来[一两]局|再开一局|双打|手柄|接星星',
    'photo':r'合[照影]|拍[个张]?照|自拍|合张照|拍张照片'}
LATER=r'今[晚夜天早]|明[晚早天日夜]|后天|下[回次]|待会|一会儿?后|等[会你我]|稍后|过会|晚点|晚些|晚上|下午|傍晚|中午|上午|早上|周末|周[一二三四五六日天]|分钟后|小时后|[零一二两三四五六七八九十\d]+(?:点|[:：]\d)'
REFUSE=r'不(?:要|去|看|喝|玩|约|行|能|想|来|拍|方便|一定|确定|了|好意思|可以|太想)|没(?:空|时间|法)|算了|别了|下次再说|再看看|到时候再说|改天再说|取消|改天吧|没问题才怪|再考虑|去不了|有事'
CONSENT=r'^(?:嗯[，！]?|那就|那|当然|太)?(?:好(?!像|奇|难)|行|可以|没问题|成[！啊呀。，]|一言为定|说定|就这么定|就这么办|约好了|不见不散|成交|收到|没错|走起|我(?:带|来|负责|陪)|等你|我也去|我也要|我等你|赞成|同意|一定去|当然|乐意|正好)'
PERIODS={'凌晨':1,'清晨':7,'早上':9,'上午':10,'中午':12,'午后':14,'下午':15,'傍晚':18,'晚上':20,'夜里':21,'今晚':20,'明晚':20,'明早':9,'今早':9,'今夜':20,'明夜':20}
NUM=r'[零〇一二两三四五六七八九十\d]{1,3}'
CLOCK=re.compile(rf'({NUM})(?:[点时](半|一刻|三刻|{NUM}分?)?|[:：](\d\d))')
def number(raw):
    raw=raw.replace('两','二').replace('〇','零')
    if '十' in raw:
        a,b=raw.split('十',1)
        return 10*number(a or '一')+number(b or '零')
    return int(''.join(str('零一二三四五六七八九'.index(x)) if x in '零一二三四五六七八九' else x for x in raw))

def when(at,words):
    t=london(at).replace(tzinfo=None)
    words=re.sub(r'(?:带|喝|吃|买|加|来|拿|留)(?:了|上)?一点','',words)
    if '半小时后' in words:return at+1800
    relative=re.search(rf'({NUM})(分钟|小时)后',words)
    if relative:
        n=number(relative[1])
        return at+n*(60 if relative[2]=='分钟' else 3600) if 0<n<=120 else None
    if re.search('一会|等会|待会|过会|稍后',words) and not CLOCK.search(words):
        return at+600
    shift=2 if '后天' in words else int(bool(re.search('明[天日晚早夜]',words)))
    weekday=re.search(r'(下)?周([一二三四五六日天末])',words)
    if weekday:
        wd='一二三四五六日'.index(weekday[2].replace('天','日').replace('末','六'))
        shift=wd-t.weekday()
        if shift<0 or weekday[1]:shift+=7
    span=next((p for p in PERIODS if p in words),None)
    clock=CLOCK.search(words)
    hour=PERIODS.get(span,20 if shift or weekday else None)
    minute=0
    if clock:
        hour=number(clock[1])
        m=clock[2] or clock[3] or '0'
        minute={'半':30,'一刻':15,'三刻':45}.get(m)
        if minute is None:minute=number(m.rstrip('分'))
        if hour>23 or minute>59:return None
        if span and PERIODS[span]>=12 and 0<hour<12:hour+=12
        if span=='凌晨' and hour==12:hour=0
    if hour is None:return at+2700
    target=(t+timedelta(days=shift)).replace(hour=hour,minute=minute,second=0,microsecond=0)
    if target<=t:
        if weekday:target+=timedelta(days=7)
        elif span or re.search('今天|今晚',words):return at+600
        else:target+=timedelta(days=1)
    # 在换夏令时的跳空小时，顺延一小时，避免落到约定前。
    stamp=int(moment(target.isoformat()))
    if london(stamp).replace(tzinfo=None)<target:stamp+=3600
    return stamp

def subject(text):
    return next((k for k,p in SUBJECTS.items() if re.search(p,text)),None)

def accepts(s):
    # 明确加入后顺带说一件准备工作，保留同意；仍拒绝含糊的条件或改期。
    s=re.sub(r'(?:不过|但是|但)(?=(?:我)?(?:得|要|需要|还得|可以)?先(?:查|拿|带|找|看|准备|学|翻|洗|买|去拿|去找|去买|收拾|充电))','',s)
    return bool((re.search(CONSENT,s) or re.search('^(?:我也来|我也参加|算我一个|加我一个|我加入|带上我|赞同|必须的|我同意|我没问题|包在我身上|一定到)',s)) and not (
        s.endswith(('?','？')) or re.search('改天|再说吧|考虑|可能|不一定|不太|或许|好像|不过|但|还是算|没想好|改时间|不参加|先不了|去不了|不来了|不加入|不了吧|有空再|不打|不玩|不去|没空|不看|没时间|不行|不想|不确定|要是|如果|看情况',s)))

def detect(entry):
    size=len(entry['cast'])
    if entry.get('cut') or entry.get('plan') or entry.get('show') or size not in (2,3,4):return  # 看连载时说的「下一集」不算约定
    lines=entry['said']
    for i in range(len(lines)-size,-1,-1):
        a,ask=lines[i]
        group=lines[i:i+size]
        cast=[k for k,_ in group]
        if len(set(cast))!=size or set(cast)!=set(entry['cast']):continue
        answers=[v for _,v in group[1:]]
        yes=answers[0]
        invitation=re.sub('要不要|能不能|想不想|好不好|看不看|喝不喝|玩不玩','要不',ask)
        if re.search(REFUSE,invitation+''.join(s for _,s in lines[i+1:])):continue
        if not all(accepts(v) for v in answers):continue
        if size>=3 and re.search('咱俩|我们俩|我们两个|就你我|二人世界',ask):continue
        if size==4 and re.search('仨|三人|三个',ask):continue
        kind=subject(ask)
        if not kind and re.search('一起看|一起喝|一起拼|一起玩|再看一次',ask):
            kind=next((k for _,v in reversed(lines[:i]) if (k:=subject(v))),None)
            if not kind or VERBS[k][0] not in ask:continue
        if not kind:continue
        # 约好了但在末句才补时间，和对方再次确认前的单方面提议分开。
        tail=next((v for _,v in lines[i+size:] if re.search(LATER,v) and
                   re.search('碰面|见面|说定|见[！。]|就定',v)), '')
        words=ask+''.join(answers)+tail
        collaboration=kind=='card' and '我写' in ask and re.search('我[来画]|等你',yes)
        agreed=re.search('说好|说定|约好|约定|就这么定|一言为定|不见不散',words)
        if not collaboration and not ((re.search(LATER,words) or agreed) and re.search(
            '一起|一块|咱们|我们|要不|约|再来|再玩|再打|再拍|请你|陪我|陪你|来我|去你|好[吗不]|吧|[？?]|说好',ask)):continue
        if kind=='photo' and not re.search(LATER,words) and entry['kind']=='photo':continue
        if re.search(r'上次|昨天|昨晚|前天|已经|看完了|如果|假如|[年月]\d+日',ask):continue
        try:due=when(entry['at'],ask if size>=3 and re.search(LATER,ask) else words)
        except (ValueError,OverflowError):continue
        if due:
            result=dict(id=str(entry['at'])+'-'+'-'.join(cast),at=entry['at'],kind=kind,cast=cast,
                        due=due,ask=ask,yes=yes,extra=tail,done=0,cancelled=0)
            if size>=3:result['third']=answers[1]
            if size==4:result['fourth']=answers[2]
            return result

def pending(p):
    return not (p.get('done') or p.get('cancelled'))

def valid(p):
    try:
        return (isinstance(p,dict) and p['kind'] in ACTS and isinstance(p['id'],str)
            and isinstance(p['cast'],list) and len(set(p['cast']))==len(p['cast']) in (2,3,4)
            and (len(p['cast'])==2 or (isinstance(p.get('third'),str) and 0<len(p['third'])<=100))
            and (len(p['cast'])<4 or (isinstance(p.get('fourth'),str) and 0<len(p['fourth'])<=100))
            and all(k in NAMES for k in p['cast'])
            and all(isinstance(p.get(k,''),str) and len(p.get(k,''))<=100 for k in ('ask','yes','extra'))
            and p['ask'] and p['yes'] and all(isinstance(p[k],int) and 0<p[k]<10**10 for k in ('at','due'))
            and all(isinstance(p.get(k),int) and 0<=p[k]<10**10 for k in ('done','cancelled'))
            and isinstance(p.get('retry',0),int) and 0<=p.get('retry',0)<10**10)
    except (TypeError,ValueError,KeyError):
        return False

class Book:
    def __init__(self,home,history):
        self.path=str(Path(home)/'promises.json')
        self.failed=False
        data=load_save(self.path)
        self.items=[e for e in data if valid(e)] if isinstance(data,list) else []
        # 对话先落盘。若在两次写入间退出，重放时只补缺的结果。
        for e in reversed(history):self.record(e)

    def waiting(self):
        return sorted((p for p in self.items if pending(p)),key=lambda p:p['due'])

    def save(self):
        self.items=self.waiting()+sorted((p for p in self.items if not pending(p)),
                    key=lambda p:max(p['done'],p['cancelled']),reverse=True)[:40]
        try:
            save_json(self.path,self.items)
            self.failed=False
        except OSError:
            self.failed=True

    def record(self,e):
        if e.get('cut'):return
        if e.get('plan'):
            for p in self.items:
                if p['id']==e['plan'] and pending(p):
                    stamp=e.get('finished')
                    p['done']=stamp if isinstance(stamp,int) and 0<stamp<10**10 else e['at']
                    self.save()
            return
        p=detect(e)
        if not p or any(p['id']==q['id'] for q in self.items):return
        # 同一对搭档聊起同一件未完成的事，只留一个场次。重启也记得合并过。
        for q in self.items:
            if q['kind']==p['kind'] and set(p['cast'])==set(q['cast']) and q['at']<=p['at'] and (
                    pending(q) or p['at']<=max(q['done'],q['cancelled'])):return
        self.items.append(p)
        self.save()

# 屏幕动作和对白的共同线索。即使关闭推理也可以按约赴会。
SCRIPTS={
 'movie':('沙发放映夜',('说好的电影，给你留了半边沙发。','小毯子带来啦，你也盖一点。','看，飞船正从云里钻出来。','那颗带光环的星球像个甜甜圈。','它掉头了，是要回家吗？','嗯，窗户里的灯都亮了。')),
 'coffee':('两只杯子',('说好的咖啡，一人一杯。','先碰个杯吧。','慢一点，还有点烫。','唔，闻起来好像烤榛子。','试试配这块小饼干？','正好，一杯喝完了。')),
 'puzzle':('最后一片',('约好一起拼的那一盒，打开啦。','我先找四个角。','这片有点蓝，是天空吗？','翻过来，是河里的倒影！','就剩那一块了。','咔哒，拼好啦！')),
 'card':('合写一张卡',('说好的卡片，我写第一行。','给我留块地方画画。','好，右边那一大块都归你。','我添两只尖耳朵。','这下看出来了，是只猫！','落款签上咱俩的名字，完成。')),
 'game':('如约开局',('说好要再玩一局，手柄给你。','我负责右边。','左边这颗接住啦。','小心，中间又来一颗！','最后一颗一起接！','过关了，击个掌！')),
 'photo':('说好的合照',('来拍说好的合照啦。','猫也赶来了。','一起看镜头！','三，二，一！','拍好啦，看看。','咱俩都笑了，只有猫很严肃。'))}

GROUP_SCRIPTS={
 'movie':('三张电影票',('三个位子都留好啦，电影开场！','毯子摊开，正好够咱们仨盖。','爆米花传过来，飞船要起飞啦！','那颗星球的光环好像在转。','瞧，飞船朝亮着灯的地方去了。','到家啦。你们俩的爆米花都留给我了？')),
 'game':('三路接星',('手柄拿好，我接左边！','正中间这颗交给我。','右边也接住了，轮到你啦！','左边又来一颗，差一点！','最后一颗在中间，我来！','五颗全亮了，咱仨击个掌！')),
 'card':('三人联名',('卡片展开了，我先落笔。','我留一块画只小猫。','我来给它加一条围巾！','这两只耳朵有点眼熟。','我照着咱家的猫画的呀。','最后签上咱们三个的名字。')),
 'coffee':('三杯暖意',('三杯都齐了。','我这杯有点坚果香。','先碰一下再喝！','小心烫，慢慢来。','这口正好。','一人一块饼干，刚好分完。')),
 'puzzle':('拼出河岸',('我来找边角。','那我把蓝色的挑出来。','我找到一小段河岸！','这里刚好缺一块蓝色的。','试试我手里这块？','对上了，咱们一起拼完啦！')),
 'photo':('三人同框',('都来拍说好的照片吧。','中间给我留个空！','我把猫也抱来啦。','都看这边，三二一！','这张谁眨眼啦？','是猫，咱仨都笑得挺好。'))}

FAMILY={
 'chat':('码头暗号',('楼下那条船闪了两下灯。','是不是在打招呼？','给它回个信号吧。','我把台灯借给你。','一长一短，什么意思？','晚饭好了，快回来！','它真的转弯了。','快，给船长也盛一碗。')),
 'movie':('绕过星环',('靠窗的位子留好了。','毯子够我们四个盖。','爆米花往这边传一下。','看，飞船钻到星环里啦！','它的灯好像萤火虫。','驾驶员还认得回家的路吗？','你看，左下角就是地球。','亮灯啦，大家都平安到家了。')),
 'game':('四路接力',('左边归我，准备好了吗？','我守左中，来啦！','右中这颗好快！','最右边我接住了。','还有最后一颗。','向左挪一点点。','漂亮，五颗全亮了。','四个人，一个都没漏！')),
 'photo':('四人合影',('都往中间挤一点。','把猫也叫来吧！','它已经坐好了。','看镜头，三二一！','谁的耳朵在动？','是我头顶上的猫。','给这张取个名字吧。','叫四位房客和一位房东。')),
 'coffee':('四只杯子',('刚磨好的豆子。','四只杯子都在这。','我的加一点奶吧。','这杯拉花像月亮。','靠窗那杯是谁的？','我的，刚刚好。','还闻得到焦糖味。','一起碰个杯吧！')),
 'puzzle':('拼好码头',('先把四个角找出来。','我拿到两块天空。','这边是码头。','右边这一条是河。','小船靠岸啦。','还差塔尖那一块。','在我手里，给你。','合上啦，跟窗外一模一样！')),
 'card':('小屋落款',('我先写第一行。','旁边我画只猫。','我给它添个蝴蝶结。','这里点几颗星吧。','别忘了签名。','我的名字在左边。','右边给你留着呢。','四个名字都在啦。'))}

def activity(kind,cast):
    if len(cast)==4:
        title,lines=FAMILY[kind]
        return title,list(zip(list(cast)*2,lines))
    title,lines=(GROUP_SCRIPTS if len(cast)==3 else SCRIPTS)[kind]
    return title,[(cast[i%len(cast)],v) for i,v in enumerate(lines)]

def script(plan):
    return activity(plan['kind'],plan['cast'])

# 三四人的邀约。前几句随便聊聊，然后一个人开口约，其余的人都答应。每种备几段，轮着来。
GROUP_INVITES={
 'movie':{3:(('沙发预留三席',('今晚的连载该放新一集了。','上一集停得真不是时候。','我一直惦记着后面呢。','待会儿我们仨一起看连载吧？','好啊，我带小毯子。','我也来，爆米花交给我！')),
             ('追到这一集',('海报换过了，你们看见没？','看见了，我还凑近数了集数。','我猜了三种结局。','待会儿我们仨一起看连载，好不好？','行，我去把灯调暗。','算我一个，我占中间的位子。'))),
          4:(('四张电影票',('今晚的连载该放新一集了。','上回停在最要紧的地方。','我昨晚还在琢磨。','四个座位刚好。','待会儿大家一起看连载吗？','好啊，我拿毯子。','我也来，我去做爆米花。','算我一个，我拉窗帘！')),
             ('谁也别剧透',('海报下面的集数又多了一格。','先说好，谁都不许猜结局。','我可忍不住。','那罚你去倒水。','待会儿大家一起看连载吧？','行，水我来倒。','好呀，我把靠垫排好。','没问题，我把手机关了！')))},
 'game':{3:(('三个手柄',('接星星那关能三个人玩。','刚好有三个手柄。','那咱们一人守一路？','待会儿我们仨一起打游戏吗？','好啊，我负责中间。','算我一个，右边交给我！')),
            ('再闯一关',('上次卡在最后一关。','就差两秒，太可惜了。','这回多一个人，准行。','待会儿我们仨一起打游戏吧？','行，我先把手柄充上电。','我也来，我负责喊口号！'))),
         4:(('四个手柄',('接星星能四个人玩了。','我看看手柄够不够。','抽屉里还有两个。','电都充好啦。','待会儿大家一起打游戏吗？','行，我守左中。','好啊，我接右边。','我也来，给我留个位！')),
            ('两两一队',('今天想玩点热闹的。','分两队怎么样？','输的那队洗杯子。','那我可要认真了。','待会儿大家一起打游戏吧？','好，我先练练手。','没问题，我和谁一队都行。','算我一个，我来记分！')))},
 'puzzle':{3:(('五百块拼图',('柜子里还有一盒没拆的拼图。','几百块的那盒？','五百块，画的是一条老街。','待会儿我们仨一起拼图吧？','行，我来分颜色。','我也来，我专找边角！')),
              ('缺一块不行',('上次那盒拼图收好了吗？','收好了，一块都没丢。','我数过两遍。','待会儿我们仨一起拼图，好不好？','好啊，我把茶几擦干净。','算我一个，我带台灯过来。'))),
           4:(('老街那一盒',('茶几空出来了。','正好摆那盒大拼图。','五百块，今天能拼完吗？','四个人就快了。','待会儿大家一起拼图吗？','行，我找边角。','好啊，我分颜色。','我也来，最后一块给我留着！')),
              ('先拼屋顶',('那盒拼图，屋顶全是一个色。','上回我卡了半小时。','多个人就多双眼睛。','我眼神好。','待会儿大家一起拼图吧？','好，屋顶交给我。','没问题，我拼下面的河。','算我一个，我来递零片！')))},
 'coffee':{3:(('新到的豆子',('刚拆了一袋新豆子。','闻着有点果香。','磨粗一点试试。','待会儿我们仨一起喝咖啡吧？','好啊，我来烧水。','我也来，我把饼干带上！')),
              ('午后续杯',('外面风好大。','窗户都关好了。','屋里正好暖和。','待会儿我们仨一起喝咖啡吗？','行，我洗三只杯子。','算我一个，我那杯加奶。'))),
           4:(('四人份',('咖啡机刚清洗过。','那第一壶得好好喝。','豆子够四个人吗？','够，我称过了。','待会儿大家一起喝咖啡吗？','好啊，我来磨豆子。','行，我去热牛奶。','我也来，我负责拉花！')),
              ('谁来冲',('今天轮到谁冲咖啡？','我昨天冲过了。','那我来，你们别嫌淡。','上回是水放多了。','待会儿大家一起喝咖啡吧？','没问题，我帮你看着水量。','好，我摆杯子。','算我一个，我切块蛋糕！')))},
 'card':{3:(('一人写一行',('抽屉里翻出一叠空白卡片。','纸挺厚，适合画画。','写给谁好呢？','待会儿我们仨一起写卡片吧？','好啊，我写给楼下的船长。','我也来，我负责画边框！')),
            ('寄出去之前',('邮票还剩三张。','刚好一人一张。','彩笔我也找到了。','待会儿我们仨一起写卡片，好不好？','行，我先打个草稿。','算我一个，我来贴邮票。'))),
         4:(('四种颜色',('这盒彩笔还没开过。','蓝色归我。','那我用绿的。','正好四种颜色。','待会儿大家一起写卡片吗？','行，我先画条河。','好啊，我写开头那句。','我也来，我来签最后一个名！')),
            ('一张大卡片',('这张卡纸有半张桌子大。','够写好多话了。','一人占一个角？','我要右上角。','待会儿大家一起写卡片吧？','好，我去拿彩笔。','没问题，我来裁边。','算我一个，中间那块一起画！')))}}

def group_invite(cast,kind,rng=random):
    title,lines=rng.choice(GROUP_INVITES[kind][len(cast)])
    return title,list(zip(list(cast)*2,lines))

DUOS=(('沙发留座','今晚的连载该放新一集了。','待会一起看连载吗？','好啊，我带上小毯子。'),  # 两个人的邀约，头一条只在有新一集时用
    ('新豆子','刚打开一袋新豆子。','待会一起喝咖啡吗？','好，我把杯子洗干净。'),
    ('河岸拼图','柜子里找到一盒河岸拼图。','待会一起拼图吧？','行，我负责找边角。'),
    ('双人挑战','刚才又差一颗星。','待会一起打游戏吗？','好啊，我守右边。'),
    ('小屋相册','这页相册还差一张照片。','待会一起拍合照吧？','好啊，把猫也叫来。'),
    ('一封谢意','想给送礼物的朋友回个信。','待会一起写卡片好吗？','好啊，我画一只小猫。'))

def invite(cast,rng,film=True):
    title,lead,question,answer=rng.choice(DUOS if film else DUOS[1:])
    return title,list(zip(cast*2,[lead,'算我一份！',question,answer]))
