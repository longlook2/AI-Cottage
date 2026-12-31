"""小屋的小插曲。只受本地时钟、天气和日程类别影响，不生成联网请求。"""
from collections import namedtuple
import os
import random
from src.usage.records import load_save, save_json
from src.ui.wharf import london


# left、right 都是（按钮，结局，空闲角色可做的动作）
Tale = namedtuple("Tale", "name intro left right hint rare", defaults=(False,))

TALES = {
    "wool": Tale("毛线大逃跑", "一团红毛线滚出了沙发底，猫已经压低了身子。",
        ("抛给猫咪","猫把线团扑进怀里，尾巴还在打拍子。","pet"),
        ("织个小心心","打了三个结，毛线居然变成了一颗爱心。","sofa"), "客厅里总有动静"),
    "plane": Tale("逆风的纸飞机", "一架薄荷色纸飞机钻进了小屋，机翼上画着河道。",
        ("再飞一次","纸飞机绕过书架，沿着走廊滑翔。","watch"),
        ("折成小船","纸船载着那张小地图，摇摇晃晃地出发了。","plan"), "窗边随时可能来信"),
    "cup": Tale("咖啡里的云", "咖啡机今天多打出了一团绵密的奶泡。",
        ("画猫爪","杯面留下四个小脚趾，猫咪盯得出了神。","brew"),
        ("画爱心","奶泡里浮起一颗心，连蒸汽都变甜了。","brew"), "咖啡机偶尔有灵感"),
    "train": Tale("口袋里的轻轨", "一辆迷你红色轻轨开进走廊，车头亮起了灯。",
        ("开往书房","下一站，书房。乘客是一摞迷你课本。","novel"),
        ("开往咖啡吧","小列车把一杯刚做好的拿铁送到了客厅。","brew"), "留意走廊里的红灯"),
    "duck": Tale("码头散步队", "鸭妈妈在门口停下了，身后似乎少了点什么。",
        ("等一等","两只走慢了的小鸭一路小跑，终于跟上了。","watch"),
        ("带它认路","小鸭沿着一串水脚印，找到了回码头的路。","stretch"), "白天更爱出门"),
    "bloom": Tale("窗台的新芽", "绿植旁边冒出一颗从没见过的花苞。",
        ("浇点水","花瓣一片接一片展开，露出了金色花心。","water"),
        ("挪到窗边","一只蓝蝴蝶循着花香飞了过来。","watch"), "暖和的白天更常见"),
    "ticket": Tale("夹在书里的车票", "复习笔记里夹着一张旧车票，背面还空着。",
        ("做成书签","一枚红穗书签停在了下次要读的那一页。","novel"),
        ("画张地图","票根上多了一条线，从小屋一直画到校园。","plan"), "有学习安排时更常见"),
    "parcel": Tale("门口的神秘包裹", "门口多了一只缠着金色丝带的礼物盒。",
        ("拆开看看","一颗小星星从盒子里跳了出来。","stretch"),
        ("留给小猫","猫咪对礼物毫无兴趣，倒是很喜欢这个纸箱。","pet"), "节日更容易收到"),
    "fox": Tale("深夜访客", "一只红狐探出头，耳朵朝着屋里转了转。",
        ("静静观察","小狐狸放下戒心，把尾巴卷成了一个枕头。","watch"),
        ("挥挥手","红狐摇了摇尾巴，留下了几枚梅花脚印。","stretch"), "暮色或夜晚才出现"),
    "rain": Tale("随风来的黄伞", "一把小黄伞打着转儿落下来，带来几滴雨。",
        ("撑开小伞","雨滴沿着伞沿，串成了一圈玻璃珠。","watch"),
        ("接点雨水","雨水落进花盆，一朵粉色小花探出了头。","water"), "多半在雨天，偶尔也从别处的雨里飘来"),
    "star": Tale("码头流星雨", "楼顶上方划过一束金光，还有第二束。",
        ("许个愿","一颗金星悄悄落在了窗沿。","watch"),
        ("连成星座","散落的星星连成一只尖耳朵的小猫。","pet"), "没有降水的夜晚",True),
    "whale": Tale("会飞的蓝鲸", "一头戴着小礼帽的蓝鲸从码头上空游过。",
        ("吹个泡泡","蓝鲸回赠了一串天蓝色泡泡。","watch"),
        ("打个招呼","它摘下礼帽，向小屋鞠了一躬。","stretch"), "极少见，任何时候都有可能",True),
    "horn": Tale("雾里的汽笛", "河上起了雾，传来一声长长的汽笛，看不见船。",
        ("点灯回应","一盏船灯穿过雾气，朝小屋闪了两下。","watch"),
        ("学它叫一声","隔了三秒，一条小拖船开出雾来，也短短叫了一声。","stretch"), "有雾的日子，或者清早和深夜"),
    "heron": Tale("栏杆上的苍鹭", "一只苍鹭落在栏杆上，一动不动地盯着河面。",
        ("陪它等一等","它忽然一低头，叼起了一条银亮的小鱼。","watch"),
        ("给它拍张照","快门一响，它张开翅膀，贴着水面飞走了。","stretch"), "白天的河边"),
    "seal": Tale("河里的海豹", "河面冒出一个圆脑袋，两只黑眼睛望着小屋。",
        ("吹声口哨","它翻过身来，用前爪拍了拍肚皮。","stretch"),
        ("让它歇会儿","它爬上一根漂过的浮木，打起了盹。","watch"), "涨潮时会游到码头来"),
    "rainbow": Tale("雨里的双彩虹", "雨还没停，对岸架起了两道彩虹。",
        ("数数颜色","七种颜色一种不少，外面那道是反着排的。","watch"),
        ("拍下来","照片里还多了一只从彩虹下飞过的海鸥。","memo"), "白天下雨时抬头看看",True),
    "lantern": Tale("漂来的灯笼", "一盏熄了的纸灯笼，顺着潮水漂到栏杆底下。",
        ("续上蜡烛","烛光亮了起来，它又慢慢漂向下游。","watch"),
        ("看看字条","里面写着：看到的人，今晚睡个好觉。","memo"), "天黑以后的河面"),
    "hedgehog": Tale("迷路的小刺猬", "一只小刺猬在门口转圈，找不到回树篱的路。",
        ("给它带路","它跟着手电的光一路小跑，钻回了树篱。","stretch"),
        ("给碗清水","它喝饱了水，蜷起来睡着了。","watch"), "春天到秋天的晚上，冬天它在睡觉"),
    "violin": Tale("对岸的小提琴", "对岸有人站在窗前拉小提琴，琴声传过了河。",
        ("开窗听完","一曲拉完，河边一扇扇窗户里都有人鼓掌。","watch"),
        ("跟着打拍子","小猫的尾巴也跟着拍子，一左一右。","pet"), "安静的晚上，不下雨才听得见"),
    "snow": Tale("第一片雪", "一片六角雪花贴在窗玻璃上，还没有化。",
        ("堆个雪人","露台上多了一个小雪人，戴着红瓶盖当帽子。","stretch"),
        ("留住它","雪花化成了一滴水，里面有一盏小小的灯。","watch"), "下雪天，或者冷得快要下雪时"),
    "blackout": Tale("停电的三分钟", "对岸的楼闪了两下，忽然全黑了。",
        ("点支蜡烛","烛光照亮窗台，对岸也有人点起了一支。","watch"),
        ("抬头看星星","三分钟里没有灯，整条银河都露了出来。","stars"), "没有雨雪的深夜"),
    "runners": Tale("晨跑队伍", "一队晨跑的人从河边经过，领头的挥了挥手。",
        ("在终点等","跑在最后的那位加了把劲，第一个撞了线。","watch"),
        ("一起热身","大家都抬起了手，跑在最前面的是猫。","stretch"), "清早五点到十点，天气要好"),
    "eclipse": Tale("月食", "月亮缺了一角，慢慢变成古铜色。",
        ("等它复圆","影子一点点退开，又是一个完整的月亮。","stars"),
        ("画下来","四张小画，正好记下月亮的四个样子。","memo"), "晴朗的深夜，很难碰上",True),
    "robin": Tale("唱歌的知更鸟", "一只红胸脯的知更鸟站在栏杆上唱歌。",
        ("撒点燕麦","它吃了几粒，又衔走一粒。","watch"),
        ("学它唱一句","它歪着头听完，接着唱起了下一句。","stretch"), "白天都可能来，冬天最常见")
}
INTERVALS = {"热闹": (75,165), "日常": (300,600), "偶尔": (900,1500), "关闭": (0,0)}
MODES = ("混合","安静","互动")


class Moments:
    def __init__(self,home,now,rng=None):
        self.rng=rng or random.Random()
        self.file=os.path.join(home,"moments.json")
        saved=load_save(self.file)
        data=saved if isinstance(saved,dict) else {}
        self.freq=data.get("freq","日常")
        self.mode=data.get("mode","混合")
        if self.freq not in tuple(INTERVALS): self.freq="日常"
        if self.mode not in MODES: self.mode="混合"
        self.seen={}
        self.log=[]
        if isinstance(data.get("seen"),dict):
            self.seen={k:v for k,v in data['seen'].items() if k in TALES and isinstance(v,int) and 1<=v<=3}
        if isinstance(data.get('log'),list):
            for r in data['log'][:30]:
                if (isinstance(r,list) and len(r)==3 and isinstance(r[0],str) and r[0] in TALES and
                        r[1] in (0,1) and isinstance(r[1],int) and isinstance(r[2],int) and 0<r[2]<1e10):
                    self.log.append(r)
        self.key=None
        self.branch=None
        self.hidden=self.interactive=False
        self.last=now
        self.age=self.elapsed=0
        self.bad_save=False
        self.schedule(first=True)

    def save(self):
        try:
            save_json(self.file,dict(mode=self.mode,freq=self.freq,log=self.log,seen=self.seen))
            self.bad_save=False
        except OSError:
            self.bad_save=True

    def schedule(self,first=False):
        self.delay=self.rng.randint(*INTERVALS[self.freq])
        if first and self.freq in ("日常","热闹"):
            self.delay=self.rng.randint(40,75)

    def configure(self,freq=None,mode=None):
        if freq in INTERVALS:
            self.freq=freq
            self.schedule()
            if freq=="关闭":
                self.key=None
        if mode in MODES:
            self.mode=mode
            if mode=="安静":
                self.interactive=False
        self.save()

    def odds(self,now,sky,weather,cue):
        wet=weather in ("rain","storm")
        late=sky in ("dusk","night")
        day=london(now)
        holiday=day.month==12 or (day.month==1 and day.day<6)
        weights=dict(wool=9,plane=7,cup=14 if wet or cue=="cold" else 7,train=7,
                     duck=3 if late else 9,bloom=12 if cue=="warm" or not late else 3,
                     ticket=23 if cue in ("study","soon","class") else 3,
                     parcel=13 if holiday else 4, whale=1)
        if late:
            weights["fox"]=13
        if sky=="night" and weather not in ('rain','storm','snow','fog'):
            weights["star"]=3
        dry=weather not in ('rain','storm','snow')
        hour,month=day.hour,day.month
        winter=month in (11,12,1,2)
        weights["rain"]=24 if wet else 1
        weights["horn"]=26 if weather=="fog" else 2 if hour<8 or hour>=22 else 0
        weights["heron"]=3 if late else 8
        weights["seal"]=4 if late else 7
        weights["rainbow"]=9 if wet and sky=="day" else 0
        weights["snow"]=26 if weather=="snow" else 2 if cue=="cold" and winter and not wet else 0
        weights["robin"]=0 if late else 11 if winter else 3
        weights["hedgehog"]=0 if not late or month in (12,1,2) else 3 if month in (3,11) else 11
        weights["runners"]=15 if 5<=hour<10 and dry else 0
        if late:
            weights["lantern"]=8
            weights["violin"]=9 if dry else 0
        if sky=="night" and dry:
            weights["blackout"]=6
            weights["eclipse"]=2 if weather!="fog" else 0
        weights={k:w for k,w in weights.items() if w}
        for k,_,_ in self.log[:3]:
            weights.pop(k,None)
        return weights

    @property
    def tale(self):
        return TALES.get(self.key)

    @property
    def shown(self):
        return bool(self.key and not self.hidden)

    @property
    def outcome(self):
        if self.key and self.branch is not None:
            return (self.tale.left,self.tale.right)[self.branch]

    def start(self,now,sky,weather,cue,manual=False):
        if self.key or (not manual and self.freq=="关闭"):
            return False
        weights=self.odds(now,sky,weather,cue)
        self.key=self.rng.choices(list(weights),weights=list(weights.values()))[0]
        self.age=self.elapsed=0
        self.last=now
        self.hidden=False
        self.branch=None
        self.interactive=self.mode=="互动" or (self.mode=="混合" and (manual or self.tale.rare or self.rng.random()<.32))
        return True

    def resolve(self,index,now):
        if not self.shown or self.branch is not None or index not in (0,1):
            return
        self.branch=index
        self.seen[self.key]=self.seen.get(self.key,0)|(1<<index)
        self.log=[[self.key,index,int(now)], *self.log[:29]]
        self.elapsed=0
        self.save()
        return self.outcome[2]

    def tick(self,now,sky,weather,cue,visible=True,blocked=False,holding=False):
        # 只计小屋可见时的时间。电脑睡醒后不追赶错过的事件。
        dt=min(2,max(0,now-self.last))
        self.last=now
        self.hidden=blocked
        if not visible or blocked:
            return
        if not self.key:
            if self.freq!="关闭" and cue!="class":
                self.delay-=dt
                if self.delay<=0:
                    self.start(now,sky,weather,cue)
            return
        self.age+=dt
        if holding and self.interactive and self.branch is None:
            return
        self.elapsed+=dt
        if self.branch is None and self.elapsed>=(45 if self.interactive else 8):
            return self.resolve(self.rng.randrange(2),now)
        if self.branch is not None and self.elapsed>=18:
            self.key=None
            self.branch=None
            self.schedule()
