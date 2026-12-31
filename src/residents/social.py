"""本地社交场景。与客户端的真实状态分开，离线客串不改在线标志。"""
import os
import random
from collections import Counter
from itertools import combinations
from src.residents.banter import NAMES,TITLES,script
from src.usage.records import load_save,log,save_json
from src.art.art import ROOMS,LOOK
from pathlib import Path
import time
from src.i18n import abroad
from src.core import hearth
from src.residents import promises
from src.life import living
from src.residents import topics
from src.residents import echoes
from src.residents.life import Diary

FREQ={"热闹":(65,120),"日常":(155,270),"偶尔":(480,780),"关闭":(0,0)}
PAIRS=list(combinations(NAMES,2))
FAMILY=tuple(NAMES)
TRIO=FAMILY[:3]
TRIO_CHANCE=.75
BACKGROUND=('节能','轻量','暂停')


class Scene:
    def __init__(self,h,kind,cast,title,lines,now,plan=None):
        self.plan=plan
        self.show=None  # 连载的这一集，见 theatre.Show
        self.shot=0     # 0 片头，1 到 4 是四个画面，5 片尾
        self.reel=0
        self.intent=''
        self.stage=-1
        self.aborted=False
        self.manual=False
        self.background=False
        self.host=cast[0]
        self.kind,self.cast,self.title,self.lines=kind,cast,title,lines
        self.phase="walk"
        self.index=-1
        self.elapsed=self.age=self.playtime=0
        self.started=now
        self.job=None
        self.model=''
        self.reason=self.detail=''
        self.topic=self.memo=self.echo=''
        self.judged=False
        self.checked=0
        self.seats=[]
        self.knock=kind=='visit'
        self.visiting=LOOK[cast[1]]['room']
        if kind=="visit":
            door=ROOMS[self.visiting]['door']
            self.seats=[(self.visiting,door+11,99),(self.visiting,door-11,99)]
        elif kind=="photo":
            self.seats=[("lounge",x,100) for x in {2:(200,226),3:(191,213,235),4:(180,202,224,246)}[len(cast)]]
        else:
            self.seats=[("lounge",x,62) for x in {2:(200,226),3:(191,213,235),4:(180,202,224,246)}[len(cast)]]
        for i,k in enumerate(cast):
            m=h.people[k]
            m.routine=m.order=""
            m.spot='social'
            m.cheer=m.done=0
            m.arrived=None
            dest=self.seats[i]
            if i==0 and self.knock:
                dest=(None,ROOMS[self.visiting]['door'],123)
            if (m.x,m.y)!=dest[1:] or m.path:
                m.go(*dest,h.still)
            else:
                m.path=[]
        if kind=='photo':
            h.cat.go('lounge',213,112,h.still)
            h.cat.next=now+55
            h.cat.awake=now+45
        h.last_round=now

    def prepare(self,h,intent):
        self.intent=intent
        self.stage=0
        self.station,self.duration,self.steps=living.ROUTES[self.kind]
        h.people[self.host].go(*self.station,h.still)

    def progress(self,h,dt):
        actor=h.people[self.host]
        if self.stage==0 and not actor.path:
            if (actor.room,actor.x,actor.y)!=self.station:
                self.aborted=True
                return
            self.stage=1
        elif self.stage==1:
            self.elapsed+=dt
            if self.elapsed>=self.duration:
                self.stage=2
                self.elapsed=0
                actor.go(*self.seats[0],h.still)
        elif self.stage==2 and not any(h.people[k].path for k in self.cast):
            for k,dest in zip(self.cast,self.seats):
                p=h.people[k]
                if (p.room,p.x,p.y)!=dest:
                    self.aborted=True
                    return
            self.stage=3
        if self.age>60 and self.stage<3:self.aborted=True

    @property
    def speaking(self):
        return self.lines[self.index] if self.phase=='say' else None

    @property
    def caption(self):
        if 0<=self.stage<3:
            return NAMES[self.host]+' · '+self.steps[self.stage]+'…'
        if self.intent and (not self.job or self.age<=1):return self.steps[3]+'。'
        if self.job and self.age>1:
            if self.job.note=='显卡正忙':return '等显卡空一点，再接着聊…'
            return '正在想下一句…'
        if self.phase=='film':
            return self.show.captions[self.shot]
        if self.phase=="enter":
            return "进门啦，找个位置坐坐。"
        if self.plan:
            return "赴约 · "+promises.label(self.kind,self.cast)+"，正在碰头…"
        if self.show:
            return '去沙发上找位置，'+self.show.title+('重温' if self.show.replay else '')+'要开场啦…'
        return {"visit":"去"+NAMES[self.cast[1]]+" 的房间串门…",
                "chat":"正在沙发边碰头…","game":"去客厅拿手柄…","photo":"正在准备合照…","movie":"去沙发上找位置，电影要开场啦…"}[self.kind]

    def fallback(self,why):
        if self.job:
            self.job.cancel()
            self.job=None
            self.reason=why

    def advance(self,h,dt):
        self.age+=dt
        if 0<=self.stage<3:
            self.progress(h,dt)
            if self.aborted:return False
        job=self.job
        if job:
            if job.done:
                self.job=None
                if job.lines:
                    self.title,self.lines,self.model=self.show.title if self.show else job.title,job.lines,job.model
                    self.topic=job.topic
                else:self.reason,self.detail=job.note,f'{job.model} {job.detail}'.strip()
            elif time.monotonic()-job.started>41:
                self.fallback('生成超时')
            elif self.age>=self.checked:
                self.checked=self.age+1
                why=hearth.power_guard(True)
                if why:self.fallback(why)
            if self.job:return True
        if 0<=self.stage<3:return True
        if self.phase=='film':
            return self.roll(dt)
        if self.phase!='say':
            if any(h.people[k].path for k in self.cast):
                return True
            if self.show:
                self.phase='film'
                self.elapsed=0
                return True
            self.phase='say'
            self.index+=1
            self.elapsed=0
            return True
        self.elapsed+=dt
        self.playtime+=dt
        self.reel+=dt
        words=len(self.lines[self.index][1])
        if self.elapsed<(max(4.2,min(5.6,words*.2+1.6)) if self.show else 6.4 if self.kind=='movie' else max(3.1,min(5.3,words*.19+1.1))):
            return True
        self.elapsed=0
        if self.show and (self.index%2 or self.index+1>=len(self.lines)):  # 一个画面两句话，说完换镜头
            self.cut(self.shot+1)
            return True
        if self.index==1 and self.knock:
            self.knock=False
            self.phase="enter"
            h.people[self.cast[0]].go(*self.seats[0],h.still)
            return True
        if self.index+1>=len(self.lines):
            return False
        self.index+=1
        return True

    def cut(self,shot):
        self.phase,self.shot,self.reel,self.elapsed='film',shot,0,0

    def roll(self,dt):
        """银幕上放画面，大家先不说话。台词说完后剩下的画面接着放，放完片尾才算演完。"""
        self.elapsed+=dt
        self.playtime+=dt
        self.reel+=dt
        if self.elapsed<(6 if self.shot==5 else 3.5):return True
        if self.shot==5:return False
        if self.shot and (self.shot-1)*2<len(self.lines):
            self.phase,self.index,self.elapsed='say',(self.shot-1)*2,0
        else:self.cut(self.shot+1)
        return True

    def pose(self,m):
        pos=self.cast.index(m.who)
        beat=int(self.age*8)%8
        speaking=self.speaking and m.who==self.speaking[0]
        if 0<=self.stage<3:
            if not pos and self.stage==1:
                return ("brew" if self.kind=="coffee" else "vinyl"),"up",beat
            if not pos and self.stage==2 and m.path:
                return {"coffee":"carry","puzzle":"box","movie":"disc"}[self.kind],m.face,int(m.step)%8
            if not m.path:return "sit" if pos or self.stage==2 else "stand","down",beat
        if m.path:
            return "walk",m.face,int(m.step)%8
        if self.kind=='movie':
            return "cinema","down",int(self.playtime*2+pos*5)%12
        if self.kind=='coffee':
            return "sip","down",int(self.playtime*2+pos*3)%8
        if self.kind in ('puzzle','card'):
            return "craft","right" if pos==0 else "left",beat if speaking else 0
        if self.kind=='game':
            if self.phase=='say' and self.index==len(self.lines)-1:
                return "victory","down",beat
            return "pad","down",int(self.age*(3+pos*.35)+pos)%2
        if self.kind=="photo":
            return ("cheer" if self.index in (3,4) else "talk" if speaking else "stand"),"down",beat
        if self.kind=="visit" and pos==0 and self.knock:
            return ("knock" if self.phase=="say" else "watch"),"up",beat
        face="right" if (pos==0)==(self.kind!="visit") else "left"
        if self.kind=='visit':face='right' if pos else 'left'
        if len(self.cast)>=3 and 0<pos<len(self.cast)-1:
            face="left" if self.speaking and self.cast.index(self.speaking[0])<pos else "right"
        if self.kind=="chat":
            return ("speak" if speaking else "sit"),face,beat
        return ("talk" if speaking else "stand"),face,beat

    def prop(self,still):
        if self.show and self.phase in ('film','say'):
            return "movie",(self.show.play,self.show.ep,self.shot,20 if still else min(44,int(self.reel*3))),188,69
        if self.phase!="say": return
        if self.kind=="movie":
            return "movie",42 if still else min(95,int(self.playtime/(6.4*len(self.lines))*96)),188,69
        if self.kind in ('puzzle','card'):
            return self.kind,min(15,self.index*3)+(2 if still else min(2,int(self.elapsed))),188,67
        if self.kind=="game":
            # 过关时最后一帧亮起五颗星。
            frame=min(5, self.index*6//len(self.lines))*10+(0 if still else min(9,int(self.elapsed*3.2)))
            return "game",frame,190,72
        if self.kind=="photo":
            return "camera",self.index*2+int(not still and self.elapsed<.75),252,100
        if self.knock and self.index==0:
            return "knock",0 if still else int(self.age*3)%2,ROOMS[self.visiting]['door']+9,115


class Social:
    def __init__(self,home,now,rng=None):
        self.rng=rng or random.Random()
        self.engine=Path(home)/'engine'
        self.memory=hearth.Memory(home)
        self.mode='关闭'
        self.speech=lambda:'zh'  # 界面语言的代码
        self.tell=str  # 换成界面语言，见 translations.tr。中文界面原样返回
        self.file=os.path.join(home,'social.json')
        self.last=now
        self.delay=self.rng.randint(18,35)
        self.history=[]
        self.bad_save=False
        self.home=home
        self.next_meet=0
        self.fails,self.fault,self.fault_seen=0,'',False
        data=load_save(self.file)
        if isinstance(data,list):
            for item in data[:20]:
                if self.valid(item):
                    self.history.append(item)
        if not self.history:
            self.delay=4  # 刚搬来：不让人对着一屋子睡着的人等
        if hearth.repair_notes(self.history,self.memory):
            try:save_json(self.file,self.history)
            except OSError:self.bad_save=True
        self.autonomy=True
        self.plans=promises.Book(home,self.history)
        self.diary=Diary(home,self.history,self.plans)
        # 这一周聊过的标题，新的在前。回看只留二十段，题目少的活动靠它轮换。启动时读一次日志，之后只在内存里加。
        self.told=[e['title'] for key in self.diary.dates(now)[:7] for e in self.diary.get(key) if e.get('event')!='missed'][:400]
        self.bonds=living.Bonds(home,self.history,self.diary)
        self.background='节能'
        self.next_inference=0
        self.next_review=0
        self.dislikes=topics.Dislikes(home)
        self.echoes=echoes.Echoes(home,self.rng)
        self.listeners=[]  # 一场结束后要知道的人，见 nook.py

    def review(self,now):
        """错过的活动保留原时间和人选。补约不插队覆盖仍未到期的正常约定。"""
        self.next_review=now+30
        for p in self.plans.waiting():
            if now-p['due']<60:break
            if p.get('missed'):continue
            p['missed']=int(now)
            self.plans.save()
            self.diary.change(p,'missed',int(now))

    @staticmethod
    def valid(item):
        try:
            return (isinstance(item,dict) and item['kind'] in promises.LABELS and
                    isinstance(item['title'],str) and len(item['title'])<50 and
                    isinstance(item['at'],int) and 0<item['at']<1e10 and
                    isinstance(item['cast'],list) and 2<=len(item['cast'])<=4 and
                    all(k in NAMES for k in item['cast']) and isinstance(item['said'],list) and
                    1<=len(item['said'])<=10 and all(k in NAMES and isinstance(s,str) and len(s)<100 for k,s in item['said']))
        except (TypeError,KeyError,ValueError):
            return False

    def check(self,s):
        """每段只判一次。成功就清零，节能避让不算故障。"""
        if s.judged or s.job or not (s.model or s.reason):return
        s.judged=True
        if s.model:
            self.fails,self.fault,self.fault_seen=0,'',False
        elif s.reason in hearth.FAULTS:
            self.fails+=1
            self.fault=s.reason
            log(self.home,f'本地聊天没有生成（连续第 {self.fails} 次）：{s.reason}\n{s.detail}')

    @property
    def broken(self):
        return self.fails>=2 and self.mode!='关闭'

    def candidates(self,h,guests):
        return [w for w,p in h.people.items() if p.state=="idle" or (guests and p.state=="offline")]

    def scarce(self):
        """最近二十场谁出场少，谁就更容易轮到。只在有空的人里起作用，忙的人不会被拉来。"""
        n=Counter(k for d in self.history for k in d['cast'])
        mean=sum(n.values())/len(NAMES)
        return {k:max(.5,min(2,(mean+1)/(n[k]+1))) for k in NAMES}

    def odds(self,h,duo,kind,rare):
        n=sum(h.people[k].state=="idle" for k in duo)
        met=[set(d['cast'])>=set(duo) for d in self.history[:10]]
        w=(1,2.5,4)[n]*self.bonds.weight(duo,kind)*rare[duo[0]]*rare[duo[1]]
        if self.history and set(self.history[0]['cast'])==set(duo):w*=.25
        if len(met)==10 and not any(met):w*=1.5
        # Claude、Codex 和 Gemini 平时总有人在干活，难得两个都闲着，多凑一起。
        return w*1.6 if 'muse' not in duo and n==2 else w

    def begin(self,h,now,kind=None,pair=None,guests=True,recent_event=None,auto=False,plan=None,invite=None,background=False,intent=''):
        if h.scene or any(p.state=="waiting" for p in h.people.values()):
            return "有待处理提醒，稍后再聚。"
        if plan:
            if plan not in self.plans.items or not promises.pending(plan):return "这份约定已经结束。"
            kind,pair=plan['kind'],plan['cast']
        elif kind not in TITLES and kind not in (None,'movie') and not (intent and kind in living.ROUTES):
            return "这个活动暂不可用。"
        if intent:
            if kind not in living.ROUTES or plan or invite:return "请选择一种准备活动。"
            if h.cue in ('class','soon') or h.together or h.coffee_queue:return "有课或正在喝咖啡，稍后再试。"
            if any(now-60<=p['due']<=now+60 for p in self.plans.waiting()):return "先给快到时间的约定留座。"
        if invite:
            if invite not in promises.GROUP_INVITES or plan:return "暂时约不了这个活动。"
            kind,pair='chat',pair or TRIO
            if len(pair)<3:return '请选择三人或四人。'
        available=self.candidates(h,guests)
        rare=self.scarce()
        if pair and not all(k in available for k in pair):
            if plan:return "等原来的搭档都有空再赴约。"
            if len(pair)==4:return '等四人都有空再聚，离线角色需要开启客串。'
            if len(pair)==3:return "等三人都有空再聚，离线角色需要开启客串。"
            return "这对搭档暂时没空，换一组试试。"
        if len(available)<2:
            return "等有两位小人能参加时再聚。"
        if kind is None:
            options=[k for k in TITLES if not self.history or k!=self.history[0]['kind']]
            if pair and len(pair)>=3 and 'visit' in options:options.remove('visit')
            if h.cue=='soon' and 'game' in options:
                options.remove('game')
            # 自动聚会别反复在两项之间打转。先遵守课程和人数限制，再看还有没有别的选择。
            if auto and len(options)>1 and len(self.history)>=3:
                last, other, earlier = (e["kind"] for e in self.history[:3])
                if last == earlier and other in options:
                    options.remove(other)
            kind=self.rng.choices(options,weights=[{'chat':5,'game':4,'visit':4,'photo':2}[k] for k in options])[0]
        if pair:
            cast=list(pair)
        elif len(available)>=3 and (kind=='photo' or
                (kind in ('chat','movie','game') and self.rng.random()<TRIO_CHANCE)):
            cast=list(available)
            if len(cast)==4 and kind!='photo' and self.rng.random()<.55:
                cast.remove(self.rng.choices(cast,weights=[1/rare[k]**2 for k in cast])[0])
        else:
            pairs=list(combinations(available,2))
            weights=[self.odds(h,duo,kind,rare) for duo in pairs]
            cast=list(self.rng.choices(pairs,weights=weights)[0])
        if not 2<=len(cast)<=4 or len(set(cast))!=len(cast):
            return "请选择不同的搭档。"
        if kind=='visit' and len(cast)>2:return "串门需要一位访客和一位主人。"
        if auto and any(h.people[k].order or h.people[k].cheer>now or h.people[k].routine in ('brew','sip') for k in cast):
            return "先让他们喝完咖啡。"
        if not plan:self.rng.shuffle(cast)
        if intent and kind=='coffee':
            # 刚结束工作的人优先接咖啡，由最近出场少的那位去冲。
            cast.sort(key=lambda k:(h.people[k].done>now,-rare[k]))
        if kind=="visit" and 'muse' in cast and (self.rng.random()<.67 or any(
                p.state=="busy" and k!='muse' for k,p in h.people.items())):
            cast.remove('muse')
            cast.append('muse')
        pending=[p for p in self.plans.waiting() if set(p['cast'])==set(cast)]
        if invite and any(p['kind']==invite for p in pending):
            return "大家已约好啦，点「约定」就能查看或提前赴约。"
        if len(cast)>=3 and kind=='chat' and not invite and not pending and self.rng.random()<.42:
            invite=self.rng.choice([k for k in promises.GROUP_INVITES if k!='movie' or self.film(h,now,background)])
        no,tired=self.dislikes,hearth.endings(self.history)
        seen=[*hearth.used(self.history),*no.marks]
        debt=None if plan or invite or intent or pending or kind!='chat' else hearth.owed(self.history,cast,now,no.marks)
        theatre=getattr(h,'theatre',None)
        show=theatre.pick(now,background) if theatre and kind=='movie' else None
        code=self.speech()
        foreign=code!='zh'  # 别的语言用写好的台词，英文可以让模型换个说法
        if debt and foreign and self.tell(debt['quote'])==debt['quote']:debt=None  # 以前模型写的话没有译文，不引
        echo=None if plan or invite or intent or pending or debt or background or kind!='chat' or self.rng.random()>.15 else self.echoes.pick(cast,now,self.history,self.plans.items)
        for _ in range(8):  # 抽到主人不喜欢的原句就换一段
            topic=''
            if show:
                title,lines=show.title,show.said(cast)
            elif echo:
                title,lines,topic=echo[:3]
            elif kind!='movie' and (intent or plan and self.rng.random()<.6):
                title=topics.choose(kind,now,h.weather,h.cue,[*(t.rpartition('·')[2] for t in seen),*self.told],(),cast,tired,self.rng,no)
                lines,topic=topics.play(kind,title,cast,self.rng),('赴约·' if plan else '现场·')+kind+'·'+title
            elif plan or kind=='movie':
                title,lines=promises.activity(kind,cast)
            elif invite:
                title,lines=self.ask_all(invite,cast)
            elif debt:
                title,lines,topic='说到做到',topics.promised(debt,cast,self.rng),f'兑现·{debt["at"]}'
            elif kind=='chat' and not pending and self.rng.random()<.12 and (past:=[e for k in cast if (e:=self.memory.recall(k,cast,kind,seen)) and hearth.together(e)]):
                e=self.rng.choice(past)
                title,lines,topic=hearth.about_then(e,now),hearth.lookback(e,cast,now,tired),f'回忆·{e["at"]}'
            elif kind=='chat' and len(cast)==2 and not pending and self.rng.random()<.25:
                film=self.film(h,now,background)
                title,lines=promises.invite(cast,self.rng,film) if self.rng.random()<.3 else self.ask_all(
                    self.rng.choice([k for k in topics.INVITES if k!='movie' or film]),cast)
            else:
                title,lines,topic=script(kind,cast,self.rng,h.cue,h.weather,now,recent_event,seen,h.days,tired,no,self.told)
            if show or not no.heard(lines) and not (foreign and any(self.tell(s)==s for _,s in lines)):break
            echo=None
        h.coffee_queue=None
        h.together=False
        h.scene=Scene(h,kind,cast,title,lines,now,plan)
        h.scene.show=show
        if intent:h.scene.prepare(h,intent)
        h.scene.manual=not auto
        h.scene.topic=topic
        h.scene.echo=echo[3] if echo else ''
        h.scene.background=background
        mode=self.mode
        if show and not show.replay:mode,h.scene.reason='关闭','首映'  # 头一遍用写好的台词，重温才让模型现编
        if echo:mode,h.scene.reason='关闭','真发生的事'  # 照实说，不让模型改
        if foreign and (code not in abroad.WRITES or show or title in hearth.AS_IS or topic.startswith('回忆') or any(self.tell(s)==s for _,s in lines)):mode='关闭'
        if background and mode!='关闭':
            if self.background!='节能' or now<self.next_inference:
                mode='关闭'
                h.scene.reason='后台轻量' if self.background!='节能' else '后台节能间隔'
            else:
                self.next_inference=now+600
        if mode!='关闭':
            try:
                models=hearth.available(self.engine)
                extra={}
                if models and foreign:
                    prompt,rules,read=abroad.scene(code,title,lines)
                    ask=hearth.Script((topic,prompt,rules,()))
                    ask.least,ask.heat='4B',.4  # 1.7B 改写不好，会把名字写进话里
                    h.scene.job=hearth.Job(self.engine,cast,ask,mode,background=background,reader=read,limit=460)
                elif models:
                    if show:extra=dict(reader=show.read)
                    for _ in range(8):
                        prompt=show.script(cast,plan) if show else hearth.scenario(cast,kind,h.cue,h.weather,now,self.memory,
                                            seen,recent_event,hearth.overused(self.history,kind),h.days,plan,pending,invite,
                                            self.bonds.hint(cast),tired,debt,no,self.told)
                        if show or not no.heard(prompt.draft):break
                    if not show and prompt.title and prompt.draft:  # 往事和奇遇照实说，不让模型改
                        h.scene.title,h.scene.lines,h.scene.topic,h.scene.reason=prompt.title,prompt.draft,prompt[0],'真发生的事'
                    else:h.scene.job=hearth.Job(self.engine,cast,prompt,mode,background=background,**extra)
                else:h.scene.reason='未找到模型'
            except (OSError,RuntimeError) as e:h.scene.reason,h.scene.detail='模型不可用',repr(e)
            self.check(h.scene)
        # 留出沙发和拍照位置。第三名角色仍然可以忙自己的事。
        for k,p in h.people.items():
            if k not in cast and p.state=='idle' and (p.order or p.routine) in self.reserved(h.scene):
                h.shift(p)
        self.last=now
        return ""

    def ask_all(self,kind,cast):
        """开口约大家待会儿做什么。几套台词轮着来。"""
        versions = dict(promises.GROUP_INVITES.get(kind, {}).get(len(cast), ()))
        choices = topics.spare([*topics.INVITES[kind], *versions], self.dislikes.names("约"+kind), 1)
        # 先用没听过的。都听过时，随机挑较久没出现的一半，不增加存档。
        seen = {t: i for i, t in enumerate(reversed([*(e["title"] for e in self.history), *self.told]))}
        fresh = [t for t in choices if t not in seen]
        title = self.rng.choice(fresh or topics.spare(choices, seen, (len(choices)+1)//2))
        if title in versions:
            return title, list(zip(list(cast)*2, versions[title]))
        return title,topics.propose(kind,title,cast,self.rng)

    @staticmethod
    def film(h,now,background=False):
        """小人现在能不能自己提议看电影。连载一晚只放一集。"""
        theatre=getattr(h,'theatre',None)
        return theatre.free(now,background) if theatre else living.evening(now)

    @staticmethod
    def reserved(scene):
        if scene.kind in ('game','chat','movie','coffee','puzzle','card'):
            return {'sofa','sip','brew','plan','vinyl','pet'}
        if scene.kind=='photo':
            return {'pet','vinyl'}
        return {'novel'} if scene.visiting in ('study','studio') else {'memo','plan'}

    def end(self,h,now,freq,interrupted=False,manual=False):
        s=h.scene
        if not s:return
        s.fallback('已结束')
        if s.plan:
            self.next_meet=now+(120 if not interrupted and s.plan.get('missed') else 45)
            if interrupted:
                s.plan['retry']=int(now)+(300 if manual else 45)
                self.plans.save()
        if s.intent and (s.stage!=3 or s.index!=len(s.lines)-1):interrupted=True
        if s.index>=0:
            entry=dict(kind=s.kind,title=s.title,cast=s.cast,said=[list(line) for line in s.lines[:s.index+1]],
                       at=int(s.started),cut=interrupted,model=s.model,reason=s.reason,topic=s.topic,memo=s.memo,
                       origin='manual' if s.manual else 'auto',host=s.host,background=s.background,
                       finished=int(now),event_id=str(int(s.started*1000))+'-'+s.kind+'-'+'-'.join(s.cast))
            if s.plan:entry.update(plan=s.plan['id'],due=s.plan['due'],missed=s.plan.get('missed',0))
            if s.intent:entry.update(prepared=True,intent=s.intent)
            if s.show:entry['show']=dict(play=s.show.play,ep=s.show.ep,replay=s.show.replay)
            if not interrupted and (s.intent or s.show or s.model or s.plan or 'gemini' in s.cast or len(s.cast)>=3 or promises.detect(entry)):
                entry['memo']=hearth.excerpt(entry)
                self.memory.remember(entry)
            self.history=[entry,*self.history[:19]]
            self.told=[s.title,*self.told[:399]]
            try:
                save_json(self.file,self.history)
                self.bad_save=False
            except OSError:
                self.bad_save=True
            if s.echo:self.echoes.mark(s.echo,now)
            self.bonds.record(entry)
            self.plans.record(entry)
            self.diary.record(entry,self.plans)
            for tell in self.listeners:tell(entry,interrupted)
        for k in s.cast:
            m=h.people[k]
            m.path=[]
            m.spot="returning"
            m.routine=m.order=""
            m.arrived=None
            m.until=0
        h.scene=None
        h.last_round=now
        self.delay=self.interval(freq)
        self.last=now

    def interval(self,freq):
        return self.rng.randint(*( (300,600) if self.mode!='关闭' and freq=='日常' else FREQ[freq]))

    def tick(self,h,now,blocked,freq,guests,story=False,recent_event=None,background=False):
        dt=max(0,min(5 if background else 1,now-self.last))
        self.last=now
        self.dislikes.retry(now)
        s=h.scene
        if s:
            if background:
                s.background=True
                if s.job and not getattr(s.job,'background',False):s.fallback('转入后台节能')
            if blocked or ((s.plan or background or s.intent) and h.cue=='class') or any(h.people[k].state not in (('idle','offline') if guests else ('idle',)) for k in s.cast):
                self.end(h,now,freq,True)
            else:
                going=s.advance(h,dt)
                self.check(s)
                if not going:self.end(h,now,freq,s.aborted)
            return
        if now>=self.next_review:self.review(now)
        if blocked or story or h.cue=="class" or h.coffee_queue or h.together or freq=='关闭':
            return
        if now>=self.next_meet:
            due=[p for p in self.plans.waiting() if p['due']<=now]
            for plan in sorted(due,key=lambda p:bool(p.get('missed'))):
                if plan.get('retry',0)>now:continue
                if not self.begin(h,now,guests=guests,auto=True,plan=plan,background=background):return
        if getattr(h, "outing", None):
            return
        self.delay-=dt*(.65 if background else 1)*(.6 if h.term=='截止周' else 1)  # 截止前少聚几场
        if self.delay<=0:
            idea=living.intention(self.history,h,now,self.film(h,now,background)) if self.autonomy else None
            if idea and not any(now-60<=p['due']<=now+60 for p in self.plans.waiting()):
                reason=self.begin(h,now,idea[0],guests=guests,auto=True,background=background,intent=idea[1])
            else:
                reason=self.begin(h,now,guests=guests,recent_event=recent_event,auto=True,background=background)
            if reason:
                self.delay=self.rng.randint(8,16)
