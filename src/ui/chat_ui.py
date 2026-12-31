"""活动控制、大小窗字幕，以及仅包含小屋台词的对话回看。"""
import re
import tkinter as tk
from src.i18n.translations import tr,snug,flow,language
import time
from src.residents.banter import NAMES,COLORS
from src.residents.social import Social, FREQ, FAMILY, BACKGROUND
from src.residents import life
from src.life import decor
from pathlib import Path
from src.usage.records import load_save
from src.core.hearth import CHAR,MODES
from tkinter import messagebox
from src.ui.wharf import london
from src.i18n import abroad
from src.art import art
from src.residents import promises

BG,CARD,TEXT,SOFT,MINT,GOLD="#201925","#312739","#fff1df","#c8b9ce","#9de5cc","#ffd28d"


class ChatUI:
    def setup_chat(self):
        self.social=Social(self.home,time.time())
        self.social.tell=lambda s:tr(self,s)
        self.social.speech=lambda:language(self)
        self.social.echoes.parts=lambda:getattr(self,'nook',{})  # 连载、拼图这些部件稍后才装好
        self.studio=None
        self.house.layout=decor.layout(load_save(Path(self.home)/'decor.json'))
        self.social.autonomy=self.settings.get('initiative',True) is not False
        mode=self.settings.get("local_chat","智能" if self.social.engine.is_dir() else "关闭")
        self.social.mode=mode if mode in MODES else "智能"
        policy=self.settings.get('background_life','节能')
        self.social.background=policy if policy in BACKGROUND else '节能'
        self.life_date=self.life_item=None
        self.life_page=0
        self.book_view=None
        self.book_page=0
        self.chat_win=None
        self.chat_pair=None
        self.chat_idx=0
        self.chat_item=None
        self.chat_error=""
        self.avatars={}
        self.chat_signature=None
        self.settings.setdefault("cameos",True)
        if self.settings.get("chat_freq") not in FREQ:
            self.settings["chat_freq"]=self.moments.freq

    def open_studio(self):
        from src.life.studio import Studio
        if self.studio and self.studio.top.winfo_exists():
            self.studio.top.deiconify()
            self.studio.top.lift()
            self.studio.draw()
        else:self.studio=Studio(self)
        self.toured("life")

    def toured(self,name,cover=None):
        """点了引导指着的东西。cover 是刚弹出来的菜单占的地方。"""
        if self.tour:self.tour.did(name,cover)

    def lesson(self,button,label,action):
        """练习用同一颗按钮和同一个回调。窗口重画后，位置也跟着更新。"""
        top=button.winfo_toplevel()
        if not hasattr(top,'lessons'):top.lessons={}
        top.lessons[label]=button
        def click():
            action()
            if self.tour and self.tour.child is top:self.toured(label)
        button.configure(command=click)

    def touring(self,now):
        """Muse 正在带路，小人先不自己开场。"""
        return bool(self.tour and self.tour.holding(now))

    def chat_why(self):
        """现在为什么不能聚会。能聚就是空的。"""
        if not self.data:return "小屋刚打开，等几秒再试。"
        if self.zero:return "Codex 每周额度用完了，等重置后再聚。"
        if self.preview:return "正在预览动作，等它结束再试。"
        if self.team and self.team.actor:return "团队正在干活，做完再试。"
        who=next((k for k in NAMES if self.data[k]["state"]=="waiting"),None)
        return NAMES[who]+" 在等你处理请求，处理完再试。" if who else ""

    def chat_blocked(self):
        return bool(self.chat_why())

    def social_tick(self,now,background=False):
        h=self.house
        s=self.social
        before=h.scene
        last=self.moments.log[0][0] if self.moments.log else None
        if background:self.moments.hidden=True
        s.tick(h,now,self.chat_blocked(),self.settings['chat_freq'],self.settings['cameos'],
               self.house.reserved or self.asking or self.touring(now) or not background and (self.moments.shown or now<self.notice_end),last,background=background)
        if background:
            if h.scene is not before:self.chat_idx=0 if h.scene else min(1,len(s.history))
            return
        self.sync_chat(now,before)
        minute=int(now//60)
        if self.studio and self.studio.tab:
            state=(id(h.scene),h.scene.stage if h.scene else -1,s.diary.version,minute,
                   h.cue,self.settings['chat_freq'],s.background,self.chat_blocked())
            if state!=getattr(self.studio,'seen',None):
                self.studio.seen=state
                self.studio.draw()
        update=(minute,s.diary.version)
        if self.book_view in ('plans','life') and update!=getattr(self,'plans_minute',None):
            self.plans_minute=update
            self.draw_chat()

    def sync_chat(self,now,before):
        scene=self.house.scene
        sig=(id(scene),scene.index,scene.phase,scene.caption,scene.model,scene.reason) if scene else None
        if sig!=self.chat_signature:
            self.chat_signature=sig
            if self.settings['mini'] and before is scene:self.show()
            if before is not scene:
                if scene:
                    if not (self.chat_idx>1 and self.chat_win and self.chat_win.winfo_exists()):self.chat_idx=0  # 正翻着旧的就不带走
                    self.chat_error=""
                elif self.chat_idx==0:
                    self.chat_idx=1 if self.social.history else 0
                else:  # 正在回看的那段往后挪了一位，跟着它走
                    self.chat_idx=next((i for i,e in enumerate(self.social.history,1) if e is self.chat_item),self.chat_idx)
                self.facts=None
                self.show()
            self.wharf_key=None
            self.draw_banner(now)
            if self.book_view!='life':self.draw_chat()
            if before and not scene:self.toured('听他们聊')

    def play_chat(self,kind=None,invite=None):
        now=time.time()
        self.chat_error=""
        if self.chat_blocked():
            self.chat_error=self.chat_why()
        elif self.house.scene:
            self.chat_error="先等他们聊完，或点「结束这段」。"
        else:
            recent=self.moments.log[0][0] if self.moments.log else None
            self.chat_error=self.social.begin(self.house,now,kind,self.chat_pair,self.settings['cameos'],recent,invite=invite)
        if self.chat_error:
            self.draw_chat()
            self.tell(self.chat_error)
            return
        self.notice_end=0
        self.chat_idx=0
        self.sync_chat(now,None)
        self.beat(once=True)

    def end_chat(self):
        before=self.house.scene
        if not before:return
        now=time.time()
        self.chat_error=""
        self.social.end(self.house,now,self.settings["chat_freq"],True,manual=True)
        self.sync_chat(now,before)
        self.beat(once=True)

    def avatar(self,who):
        if who not in self.avatars:
            im=art.person(who,"speak","down",1)
            self.avatars[who]=tk.PhotoImage(data=im.png(),format="png")
        return self.avatars[who]

    def speaking_label(self,who):
        s=self.house.scene
        if not s or who not in s.cast:return
        if self.data[who]['state'] not in ('idle','offline'):return
        guest=self.data[who]['state']=='offline'
        doing={**promises.VERBS,"visit":"串门","chat":"聊天"}[s.kind]
        if 0<=s.stage<3:
            doing=s.steps[s.stage] if who==s.host else "等"+NAMES[s.host]
        if s.kind=='visit' and who==s.cast[1]:
            doing="招待客人"
        return ("离线客串 · " if guest else "在")+doing

    def social_banner(self,label):
        w,h,cv,px=self.bw,self.bh,self.canvas,self.px
        s=self.house.scene
        speaker,line=s.speaking or (None,s.caption)
        name=NAMES.get(speaker,promises.label(s.kind,s.cast))
        color=COLORS.get(speaker,MINT)
        wide=min(int(w*.405),px(434))
        x=w-wide
        cv.create_rectangle(x,0,w,h,fill="#251e32",outline="",tags="info")
        cv.create_rectangle(x,0,x+px(3),h,fill=color,outline="",tags="info")
        for i,k in enumerate(s.cast):
            cv.create_image(x+px(27+i*24),h*.47,image=self.avatar(k),tags="info")
        left=x+px(48+24*(len(s.cast)-1))
        label(left,h*.22,("赴约 · " if s.plan else "")+promises.label(s.kind,s.cast)+"   /   "+s.title,13,GOLD,True,width=w-left-px(9))
        if language(self)=='zh':label(left,h*.5,name+"   "+line,13,TEXT,True,width=w-left-px(9))
        else:  # 外文长，折成两行，别截掉
            said=tr(self,name)+"   "+tr(self,line)
            item=cv.create_text(left,h*.5,text=said,font=self.font(13,True),fill=TEXT,anchor='w',width=w-left-px(9),tags='info')
            flow(self,cv,item,lambda n:self.font(n,True),13,h*.34)
        label(left,h*.78,"打开小屋对话   ›",12,color)
        self.banner_targets.append((x,0,w,h,self.open_chat))

    def open_chat(self):
        if self.social.broken and not self.social.fault_seen:
            self.social.fault_seen=True
            self.wharf_key=None
        self.book_view=None
        self.chat_idx=0 if self.house.scene else min(1,len(self.social.history))
        self.chat_error=""
        if self.chat_win and self.chat_win.winfo_exists():
            self.chat_win.deiconify()
            self.chat_win.lift()
            self.draw_chat()
            return self.toured("chat")
        top=self.chat_win=tk.Toplevel(self.root,bg=BG)
        top.title(tr(self,"小屋对话"))
        top.transient(self.root)
        top.resizable(False,False)
        top.bind("<Escape>",lambda _:top.destroy())
        self.draw_chat()
        top.update_idletasks()
        x=self.root.winfo_rootx()-top.winfo_reqwidth()-12
        if x<6:
            x=self.root.winfo_rootx()+self.root.winfo_width()+12
        if x+top.winfo_reqwidth()>top.winfo_screenwidth()-12:
            x=self.root.winfo_rootx()+10
        y=min(self.root.winfo_rooty()+20,top.winfo_screenheight()-top.winfo_reqheight()-92)
        top.geometry("+{}+{}".format(*self.apart(top,max(0,x),max(0,y),top.winfo_reqwidth(),top.winfo_reqheight())))
        self.dark_title(top)
        self.toured("chat")

    def below(self,x,y,w,h):
        """别盖住大窗顶上那排按钮，开着窗口也能接着点别的。往下挪会出屏幕，就还放原处。"""
        if self.settings["mini"]:
            return y
        b,left=self.top_buttons["快捷入口"],self.root.winfo_rootx()
        low=self.root.winfo_rooty()+int(b.place_info()["y"])+b.winfo_reqheight()+self.px(8)
        meets=x+w>left+int(b.place_info()["x"])-b.winfo_reqwidth() and x<left+self.root.winfo_width()
        return low if meets and y<low and low+h<=self.root.winfo_screenheight()-self.px(80) else y

    def apart(self,top,x,y,w,h):
        """新窗口别盖住开着的窗口的标题栏：先往下错开，下面没地方就往旁边挪。"""
        guide=(self.tour.card,self.tour.shade.top) if self.tour else ()
        y=self.below(x,y,w,h)
        others=[tuple(map(int,re.findall(r"\d+",t.geometry()))) for t in self.root.winfo_children()
                if isinstance(t,tk.Toplevel) and t is not top and t not in guide and re.fullmatch(r"\d+x\d+\+\d+\+\d+",t.geometry())]
        right,bottom=top.winfo_screenwidth()-w-20,top.winfo_screenheight()-h-92
        def hides(x,y):
            return any(v>y-30 and v<y+h and max(x-u,u+uw-x-w)<90 for uw,_,u,v in others)
        spots=[(x,y),*((x,y+36*n) for n in range(1,9) if y+36*n<=bottom),
               *((x+d*n*100,y) for n in range(1,15) for d in (-1,1) if 8<=x+d*n*100<=right)]
        return next((p for p in spots if not hides(*p)),(x,y))

    def draw_chat(self):
        top=self.chat_win
        if not top or not top.winfo_exists():return
        px=self.px
        for child in top.winfo_children():
            child.destroy()
        cv=tk.Canvas(top,width=px(528),height=px(606),bg=BG,bd=0,highlightthickness=0)
        cv.pack()

        def text(x,y,msg,size=13,c=TEXT,b=False,anchor='w',width=None,high=0):
            msg=tr(self,msg)
            if high and language(self)!='zh':  # 外文台词长，一行放不下就折成两行
                item=cv.create_text(px(x),px(y),text=msg,width=px(width),font=self.font(size,b),fill=c,anchor=anchor)
                return flow(self,cv,item,lambda n:self.font(n,b),size,px(high))
            font=snug(self,msg,width and px(width),lambda n:self.font(n,b),size)
            cv.create_text(px(x),px(y),text=self.fit(msg,font,px(width)) if width else msg,font=font,fill=c,anchor=anchor)
        def rect(x,y,w,h,c):
            cv.create_rectangle(px(x),px(y),px(x+w),px(y+h),fill=c,width=0)
        def button(x,y,w,label,fn,on=False,off=False):
            key=label
            label=tr(self,label)
            b=tk.Button(cv,text=label,font=snug(self,label,px(w-6),lambda n:self.font(n,True),12),bg=MINT if on else "#44364c",fg=BG if on else TEXT,
                        activebackground=GOLD,activeforeground=BG,command=fn,cursor='hand2',bd=0,relief='flat',
                        highlightthickness=0,disabledforeground="#51495f" if on else "#c3b6c9",state='disabled' if off else 'normal')
            b.place(x=px(x),y=px(y),width=px(w),height=px(28))
            if key in ('四人一起','闲聊','角色记忆  ›'):self.lesson(b,key.removesuffix('  ›'),fn)
        def navigate(index):
            self.chat_idx=index
            self.chat_error=""
            self.draw_chat()
        def select(pair):
            self.chat_pair=pair
            self.chat_error=""
            self.draw_chat()
        def config(key,value):
            self.settings[key]=value
            if key=='local_chat':
                self.social.mode=value
                self.social.fails,self.social.fault_seen=0,False
                if value=='关闭' and self.house.scene:self.house.scene.fallback('本地模型已关闭')
                self.social.delay=self.social.interval(self.settings['chat_freq'])
                self.wharf_key=None
                self.draw_banner(time.time())
            if key=='background_life':self.social.background=value
            if key=='chat_freq':
                self.social.delay=self.social.interval(value)
                self.wharf_key=None
                self.draw_banner(time.time())
            self.save_settings()
            self.chat_error=""
            self.draw_chat()

        h=self.house
        s=h.scene
        if self.book_view=='life':
            return self.draw_life(cv,text,rect,button)
        if self.book_view=='plans':
            return self.draw_plans(cv,text,rect,button)
        if self.book_view=='settings':
            return self.draw_settings(cv,text,rect,button,config)
        if self.book_view:
            return self.draw_book(cv,text,rect,button)
        past=self.social.history
        self.chat_idx=min(self.chat_idx,len(past))
        if not s and past and not self.chat_idx:self.chat_idx=1
        idx=self.chat_idx
        text(17,26,"小屋对话",19,GOLD,True,width=98)
        text(122,26,"现场" if s and not idx else (f"回看   {idx} / {len(past)}" if idx else "等待故事开始"),12,MINT,True)
        button(293 if s and idx else 369,13,68,"上一段",lambda:navigate(idx+1),off=idx>=len(past))
        button(367 if s and idx else 443,13,68,"下一段",lambda:navigate(idx-1),off=idx<=(0 if s else 1))
        if s and idx:button(441,13,70,"看现场",lambda:navigate(0),on=True)
        rect(17,53,494,315,"#261f30")
        lines=[]
        self.chat_item=past[idx-1] if idx else None
        if idx:
            item=past[idx-1]
            label=("赴约 · " if item.get("plan") else "")+(item['title'] if item.get('show') else promises.label(item['kind'],item['cast'])+"   ·   "+item['title'])  # 连载写清第几集就够了
            stamp=london(item["at"]).strftime("%m/%d  %H:%M")+("   ·   提前散场" if item.get("cut") else "")
            lines=item["said"]
            text(495,74,stamp,12,SOFT,anchor='e')
        elif s:
            label=("赴约 · " if s.plan else "")+(s.title if s.show else promises.label(s.kind,s.cast)+"   ·   "+('正在构思' if s.job else s.title))
            lines=s.lines[:s.index+1]
            text(495,74,"  ×  ".join(NAMES[k] for k in s.cast),12,SOFT,anchor="e")
            if not lines:text(36,127,s.caption,14,MINT)
        else:
            label="要不要叫上大家？"
            for j,k in enumerate(NAMES):
                cv.create_image(px(204+j*40),px(182),image=self.avatar(k))
            text(264,233,"选好搭档和活动，就能看到他们的对话。",14,MINT,anchor="center")
            text(264,265,"空闲时也会随机开始。",13,SOFT,anchor='center')
        text(32,74,label,14,GOLD,True,width=225 if s and not idx else 290)
        total=len(s.lines) if s and not idx else len(lines)  # 按整段的句数排，说着说着不会突然变挤
        rate=idx and not item.get('show')  # 下面留一行放「不喜欢这段」
        step=(40 if total<=6 else max(24,240//total)) if rate else 44 if total<=6 else max(26,264//total)
        for i,(k,line) in enumerate(lines[:10]):
            y=96+i*step
            live=i==len(lines)-1 and not idx and s and s.speaking
            rect(29,y,469,step-4,"#49384f" if live else CARD)
            rect(29,y,3,step-4,COLORS[k])
            text(42,y+step//2-2,NAMES[k],12,COLORS[k],True)
            text(108,y+step//2-2,line,13,TEXT,bool(live),width=386,high=step-5)

        if rate:
            hate=self.social.dislikes
            told=hate.has(item)
            def mark():
                (hate.undo if told else hate.add)(item)
                self.draw_chat()
            tip=('没存上，过一会儿再试' if hate.failed else '记下了，'+('以后不聊这个' if hate.subject(item)[1] else '这几句不再说'))+' · 撤回' if told else '不喜欢这段'
            wide=226 if told else 84
            tip=tr(self,tip)
            tk.Button(cv,text=tip,font=snug(self,tip,px(wide-4),self.font,11),bg="#261f30",fg=MINT if told else SOFT,activebackground=GOLD,activeforeground=BG,
                      command=mark,cursor='hand2',anchor='e',bd=0,relief='flat',highlightthickness=0).place(x=px(498-wide),y=px(340),width=px(wide),height=px(23))

        picked=self.chat_pair or ()
        trio=len(picked)>=3
        def toggle(k):
            next_set=set(picked)^{k}
            select(tuple(w for w in FAMILY if w in next_set) or None)
        def row(y,title,items):
            text(17,y+14,title,13,SOFT,True)
            for i,(label,fn,on,off) in enumerate(items):
                a,b=round(451*i/len(items)),round(451*(i+1)/len(items))
                button(66+a,y,b-a-6,label,fn,on,off)
        row(381,"谁来",[("随机",lambda:select(None),not picked,False)]+
            [(NAMES[k],lambda k=k:toggle(k),k in picked,False) for k in FAMILY]+
            [("四人一起",lambda:select(FAMILY),picked==FAMILY,False)])
        choices=[(None,"都行"),('chat','闲聊'),('movie','看电影'),('game','打游戏'),('photo','拍合照')]
        if not trio:choices.append(('visit','串门'))
        row(419,"做什么",[(caption,lambda k=kind:self.play_chat(k),False,bool(s) or len(picked)==1) for kind,caption in choices])
        broken=self.social.broken
        trouble=self.chat_error or ("本次未能保存，检查目录权限。" if self.social.bad_save else
            f"本地聊天连续 {self.social.fails} 次没生成：{self.social.fault}。详见 error.log" if broken else '')
        if s:
            button(418,457,93,"结束这段",self.end_chat)
            msg=trouble or '聚会进行中，真实工作和待确认随时优先。'
        elif len(picked)==1:
            msg='再点一位伙伴，或选「四人一起」。'
        elif trio:
            msg=trouble or '也可以先约好，约十分钟后再聚。'
            button(313,457,94,'约看电影',lambda:self.play_chat(invite='movie'))
            button(416,457,95,'约打游戏',lambda:self.play_chat(invite='game'))
        else:
            msg=trouble or '选好人，点活动就开始。三人及以上还可以预约。'
        text(17,471,msg,12,GOLD if trouble else SOFT,width=289 if trio and not s else 390)
        rect(17,499,494,1,"#48384c")
        queue=self.social.plans.waiting()
        for i,(label,fn,on) in enumerate(((f"约定  {len(queue)}",lambda:self.book('plans'),bool(queue)),('生活日志',self.open_life,False),
                ('角色记忆',lambda:self.book('claude'),False),('聚会设置',lambda:self.book('settings'),False))):
            button(17+i*125,514,119,label+'  ›',fn,on)
        text(17,560,"自动聚会 "+self.settings["chat_freq"]+"   ·   离线客串 "+("开" if self.settings["cameos"] else "关")+
             "   ·   模型 "+self.social.mode+"   ·   后台 "+self.social.background,12,SOFT,width=492)
        model=item.get('model') if idx else s.model if s else ''
        why=item.get('reason') if idx else s.reason if s else ''
        desc="按需生成，聊完释放显存。只记小屋对白。" if self.social.mode!='关闭' else "原创台词模式，不运行模型。"
        if idx or s:desc=('Qwen3 '+str(model)+'   ·   本机生成') if model else ('原创台词'+('   ·   '+str(why) if why else ''))
        if s and not idx and s.job:desc="正在本机生成对白，稍等几秒…"
        text(17,584,'记忆、约定或日志保存失败，请检查磁盘。' if self.social.memory.failed or self.social.plans.failed or self.social.diary.failed else desc,12,MINT,width=492)

    def book(self,k,page=0):
        self.book_view,self.book_page=k,page
        self.chat_error=''
        self.draw_chat()

    def open_life(self):
        if not self.chat_win or not self.chat_win.winfo_exists():self.open_chat()
        self.chat_win.deiconify()
        self.chat_win.lift()
        self.life_date=self.life_item=None
        self.life_page=0
        self.book('life')

    def draw_life(self,cv,text,rect,button):
        diary=self.social.diary
        now=time.time()
        dates=diary.dates(now)
        key=self.life_date if self.life_date in dates else life.day(now)
        index=dates.index(key)
        entries=diary.get(key)
        labels={'chat':'聚会','invite':'约好了','done':'已兑现','cut':'中断','missed':'待补约','cancelled':'已取消'}
        def tag(e):
            if e.get('event')=='done' and e.get('missed'):return '已补约'
            if e.get('event')=='missed':return '补约排队'
            return labels.get(e.get('event'),'聚会')
        def source(e):
            if e.get('origin')=='system':return '约定变更'
            origin={'auto':'自动','manual':'手动'}.get(e.get('origin'),'旧记录')
            return ('后台' if e.get('background') else '')+origin
        def activity(e):
            return promises.label(e['kind'],e['cast'])
        def go(date,page=0,item=None):
            self.life_date,self.life_page,self.life_item=date,page,item
            self.draw_chat()
        def cast(e):
            who=e['who']
            peers='、'.join(NAMES[k] for k in e['cast'] if k!=who)
            if e.get('origin')=='system':verb='  +  '
            elif e.get('plan'):verb='  与  '
            elif e.get('origin')=='manual' and e.get('event')!='invite':verb='  +  '
            elif e.get('origin')=='auto' or e.get('event')=='invite':verb='  邀请  '
            else:verb='  +  '
            return NAMES[who]+verb+peers
        text(17,27,'生活日志',19,GOLD,True)
        text(125,28,'小屋时间  ·  '+key.replace('-','.'),12,SOFT)
        button(401,13,110,'返回对话',lambda:self.book(None))
        e=self.life_item
        if e:
            button(17,59,103,'‹  当天记录',lambda:go(key,self.life_page))
            text(138,73,london(e['at']).strftime('%H:%M')+'   ·   '+source(e)+'   ·   '+tag(e),13,MINT,True)
            text(18,116,activity(e)+'   /   '+e['title'],17,GOLD,True,width=483)
            text(18,149,cast(e),14,TEXT,True)
            for i,(k,line) in enumerate(e['said'][:8]):
                y=173+32*i
                rect(17,y,494,29,CARD)
                rect(17,y,3,29,COLORS[k])
                text(31,y+14,NAMES[k],12,COLORS[k],True)
                text(103,y+14,line,13,TEXT,width=404,high=28)
            if e.get('due'):
                act=promises.label(e.get('invite',e['kind']),e['cast'])
                msg=act+'   ·   原定 '+london(e['due']).strftime('%m/%d  %H:%M')
                if e['event']=='done':msg+='   ·   完成 '+london(e['finished']).strftime('%m/%d  %H:%M')
                text(18,449,msg,12,GOLD,True,width=482)
            elif e.get('prepared') and not e.get('cut'):
                text(18,449,'准备完成   ·   '+str(e.get('intent','')),12,GOLD,True,width=482)
            else:
                text(18,449,'这段对话提前结束，未写入角色记忆。' if e.get('cut') else '记录来自小屋里的对话。',12,SOFT)
            if e.get('origin')=='system':desc='上方保留当初的邀请和答复。'
            elif e.get('model'):desc='Qwen3 '+e['model']+'  ·  本机生成'
            else:desc='小屋原创台词'+('  ·  '+e['reason'] if e.get('reason') else '')
            text(18,480,desc,12,MINT,width=480)
        else:
            button(17,55,79,'‹  前一天',lambda:go(dates[index+1]),off=index+1==len(dates))
            button(102,55,65,'今天',lambda:go(None),key==life.day(now))
            button(173,55,79,'后一天  ›',lambda:go(dates[index-1]),off=index==0)
            button(402,55,109,'查看约定  ›',lambda:self.book('plans'))
            complete=[v for v in entries if v.get('event') in ('chat','invite','done')]
            for j,(title,n) in enumerate([('聚会',len(complete)),('三人及以上',sum(len(v['cast'])>=3 for v in complete)),
                    ('后台完成',sum(bool(v.get('background')) for v in complete)),('兑现约定',sum(v['event']=='done' for v in complete))]):
                x=17+j*125
                rect(x,98,119,40,'#2b343d' if j%2 else CARD)
                text(x+10,118,title,12,SOFT,width=83)
                text(x+105,118,str(n),17,MINT if j%2 else GOLD,True,anchor='e')
            page=self.life_page=min(self.life_page,max(0,(len(entries)-1)//5))
            if not entries:
                text(264,269,'今天还没有聚会记录。',16,GOLD,True,anchor='center')
                text(264,302,'聚会结束后，会在这里留下每个人的原话。',13,SOFT,anchor='center')
            for i,item in enumerate(entries[page*5:page*5+5]):
                y=149+i*79
                tint=COLORS[item['who']]
                rect(17,y,494,72,CARD)
                rect(17,y,3,72,tint)
                text(30,y+15,london(item['at']).strftime('%H:%M'),12,tint,True)
                text(82,y+15,activity(item)+'  ·  '+item['title'],13,TEXT,True,width=240)
                text(408,y+15,tag(item),12,GOLD,True,anchor='e')
                text(30,y+37,cast(item),12,SOFT,width=280)
                text(408,y+37,source(item),12,MINT,anchor='e')
                line=item['said'][0][1] if item['said'] else item['title']
                text(30,y+57,'「'+line+'」',12,TEXT,width=384)
                button(426,y+22,72,'展开  ›',lambda row=item:go(key,page,row))
            text(18,571,'新记录标明发起方式，旧记录只显示参与者。' if not diary.failed else '日志保存失败，请检查磁盘。',12,SOFT,width=262)
            button(285,557,73,'上一页',lambda:go(key,page-1),off=page==0)
            text(397,571,f'{page+1} / {max(1,(len(entries)+4)//5)}',12,SOFT,anchor='center')
            button(438,557,73,'下一页',lambda:go(key,page+1),off=(page+1)*5>=len(entries))
    def draw_settings(self,cv,text,rect,button,config):
        """四组开关集中在一页，每组写明现在会怎样。"""
        freq,mode,policy=self.settings['chat_freq'],self.social.mode,self.social.background
        guests=self.settings['cameos']
        text(17,27,'聚会设置',19,GOLD,True)
        text(125,28,'改动立刻生效',12,SOFT)
        button(401,13,110,'返回对话',lambda:self.book(None))
        often={'热闹':'大约每 1–2 分钟','日常':'大约每 5–10 分钟' if mode!='关闭' else '大约每 3–5 分钟','偶尔':'大约每 8–13 分钟'}
        groups=(('自动聚会','chat_freq',[(v,v) for v in FREQ],freq,
                 '不会自己开始，约定也要手动赴约。' if freq=='关闭' else often[freq]+'聚一次，上课时不自动开始。'),
                ('离线客串','cameos',[('开',True),('关',False)],guests,
                 '离线的小人可以来客串，卡片仍显示真实状态。' if guests else '只邀请在线且空闲的小人。'),
                ('对白模型','local_chat',[(v,v) for v in MODES],mode,
                 {'智能':'优先用 4B，显存或内存不够时改用 1.7B。','1.7B':'固定用小模型，更省资源，对白会差一些。',
                  '4B':'用 4B，显存或内存不够时仍会改用 1.7B。','关闭':'只用原创台词，不运行模型。'}[mode]),
                ('最小化后','background_life',[(v,v) for v in BACKGROUND],policy,
                 '自动聚会已关，最小化后也不会自己开始。' if freq=='关闭' else
                 {'节能':'本地模型已关，后台使用原创台词。' if mode=='关闭' else
                         '聚会和赴约照常，只用原创台词，不加载模型。' if language(self) not in ('zh',*abroad.WRITES) or language(self)!='zh' and mode=='1.7B' else
                         ('用 1.7B' if mode=='1.7B' else '条件够才用 4B')+'，每十分钟最多一次，其余用原创台词。',
                  '轻量':'聚会和赴约照常，只用原创台词，不加载模型。',
                  '暂停':'最小化后暂停活动，恢复窗口时优先补约。'}[policy]))
        for i,(title,key,items,value,tip) in enumerate(groups):
            y=58+i*120
            rect(17,y,494,110,CARD)
            rect(17,y,3,110,MINT)
            text(33,y+20,title,14,GOLD,True)
            for j,(label,v) in enumerate(items):
                a,b=round(468*j/len(items)),round(468*(j+1)/len(items))
                button(33+a,y+38,b-a-6,label,lambda key=key,v=v:config(key,v),v==value)
            text(33,y+88,tip,12,TEXT,width=462)
        text(17,558,'节能避让（电池、全屏、显卡忙）始终有效。',12,MINT)

    def open_plans(self):
        self.open_chat()
        self.book('plans')

    def meet(self,p):
        now=time.time()
        h=self.house
        if self.chat_blocked() or self.moments.shown or h.cue=='class' or h.coffee_queue or h.together:
            self.chat_error='先等当前活动、提醒或课程结束，约定会保留。'
        else:
            self.chat_error=self.social.begin(h,now,guests=self.settings['cameos'],plan=p)
        if self.chat_error:return self.draw_chat()
        self.notice_end=0
        self.book_view=None
        self.sync_chat(now,None)
        self.beat(once=True)

    def cancel_meet(self,p):
        if not messagebox.askyesno(tr(self,'取消这次约定？'),tr(self,'保留原来的对话和记忆，取消这一次赴约。'),parent=self.chat_win):return
        if promises.pending(p) and not (self.house.scene and self.house.scene.plan is p):
            p['cancelled']=int(time.time())
            self.social.plans.save()
            if self.social.plans.failed:p['cancelled']=0
            else:self.social.diary.change(p,'cancelled',p['cancelled'])
            self.wharf_key=None
            self.draw_banner(time.time())
        self.book('plans')

    def draw_plans(self,cv,text,rect,button):
        book=self.social.plans
        scene=self.house.scene
        now=time.time()
        rows=book.items
        page=self.book_page=min(self.book_page,max(0,(len(rows)-1)//4))
        text(18,27,'小屋约定',19,GOLD,True)
        text(124,28,f'小屋时间   ·   {len(book.waiting())} 件待赴约',12,MINT,True)
        button(400,14,110,'返回对话',lambda:self.book(None))
        auto=self.settings['chat_freq']!='关闭'
        text(18,61,'到点自动相聚，忙完再赴约。点「现在去」可提前开场。' if auto else
             '自动聚会已关。点「现在去」仍可手动赴约。',12,SOFT)
        if not rows:
            text(264,253,'等他们说好一起做一件事。',16,GOLD,True,anchor='center')
            text(264,289,'看电影、喝咖啡、拼图、写卡片、打游戏或拍合照',13,SOFT,anchor='center')
        for i,p in enumerate(rows[page*4:page*4+4]):
            y=83+111*i
            trio=len(p['cast'])>=3
            active=scene and scene.plan is p
            waiting=promises.pending(p)
            status=('补约中' if active and p.get('missed') else '赴约中' if active else '已补约' if p['done'] and p.get('missed') else '已兑现' if p['done'] else '已取消' if p['cancelled'] else
                    '待补约' if p.get('missed') and auto else
                    '等空闲' if now>=p['due'] and auto else '待赴约' if auto else '手动')
            color=MINT if active or p['done'] else GOLD if waiting else SOFT
            rect(17,y,494,102,'#2b383e' if active else CARD)
            rect(17,y,3,102,color)
            text(32,y+18,promises.label(p['kind'],p['cast']),15,TEXT,True)
            stamp=london(p['due']).strftime('%m/%d  %H:%M')
            text(144,y+18,stamp,13,GOLD,True)
            text(269,y+18,status,12,color,True)
            for j,(k,line) in enumerate(promises.dialogue(p)):
                text(32,y+(39+j*17 if len(p["cast"])==4 else 45+j*22),NAMES[k],12,COLORS[k],True)
                text(95,y+(39+j*17 if len(p["cast"])==4 else 45+j*22),line,12,TEXT,width=394)
            if active:button(409,y+6,87,'看现场',lambda:self.book(None),True)
            elif waiting:
                button(337,y+6,66,'取消',lambda p=p:self.cancel_meet(p),off=bool(scene))
                button(409,y+6,87,'现在去',lambda p=p:self.meet(p),True,off=bool(scene))
            hint=p.get('extra') or '约于 '+london(p['at']).strftime('%m/%d  %H:%M')
            if p['done']:hint='已于 '+london(p['done']).strftime('%m/%d  %H:%M')+' 一起完成'
            elif waiting and p.get('retry',0)>now:hint='临时散场，稍后再约'
            elif waiting and p.get('missed'):hint='保留原来的搭档，有空时优先补约。' if auto else '已错过，自动聚会关闭时可手动补约。'
            if not trio:text(32,y+87,hint,11,SOFT,width=451)
            elif p['done']:text(495,y+18,hint,11,SOFT,anchor='e',width=165)
        text(18,550,'看电影 · 喝咖啡 · 拼图 · 写卡片 · 游戏 · 合照',12,SOFT,width=279)
        button(313,535,94,'上一页',lambda:self.book('plans',page-1),off=not page)
        button(416,535,94,'下一页',lambda:self.book('plans',page+1),off=(page+1)*4>=len(rows))
        text(18,581,'约定保存失败，请检查磁盘。' if book.failed else self.chat_error or
             '只安排小屋里的活动，不会写入你的日历。',12,GOLD if self.chat_error or book.failed else MINT,width=490)

    def draw_book(self,cv,text,rect,button):
        k=self.book_view
        mem=self.social.memory
        notes=mem.books[k]
        page=self.book_page=min(self.book_page,max(0,(len(notes)-1)//5))
        color=COLORS[k]
        text(18,29,'角色记忆',19,GOLD,True)
        button(400,15,110,'返回对话',lambda:self.book(None))
        for i,a in enumerate(NAMES):
            button(18+i*125,61,119,NAMES[a]+'   '+str(len(mem.books[a])),lambda a=a:self.book(a),k==a)
        cv.create_image(self.px(43),self.px(127),image=self.avatar(k))
        text(70,114,NAMES[k],15,color,True)
        cv.create_text(self.px(70),self.px(131),text=tr(self,CHAR[k]),width=self.px(440),font=self.font(12),fill=TEXT,anchor='nw')  # 外文长，分两行
        if not notes:
            text(264,306,'等一次完整的 AI 聚会，留下第一则回忆。',14,MINT,anchor='center')
        for j,e in enumerate(notes[page*5:page*5+5]):
            y=170+j*65
            rect(18,y,492,58,CARD)
            rect(18,y,3,58,color)
            did,_,said=e.get('note','').partition('。我说')
            if said:
                text(32,y+12,london(e['at']).strftime('%m.%d')+'   /   '+e['title'],12,SOFT,width=457)
                text(32,y+29,did,12,color,width=457)
                text(32,y+46,said,12,TEXT,True,width=457)
                continue
            text(32,y+16,london(e['at']).strftime('%m.%d')+'   与 '+ '、'.join(NAMES[n] for n in e['peers'])+'   /   '+e['title'],12,SOFT,width=457)
            note=e.get('note') if len(e['peers'])<2 else '我说「'+e['quote']+'」'
            text(32,y+39,note or '「'+e['quote']+'」',13 if note else 14,TEXT,True,width=457)
        def forget():
            if messagebox.askyesno(tr(self,'清空这本记忆？'),tr(self,'仅清空 '+NAMES[k]+' 的长期记忆。其他人的记忆与最近 20 段回看仍会保留。'),parent=self.chat_win):
                mem.books[k]=[]
                mem.save()
                if mem.failed:
                    mem.books[k]=notes
                    messagebox.showerror(tr(self,'保存失败'),tr(self,'未清空记忆。请检查磁盘。'),parent=self.chat_win)
                self.book(k)
        button(18,504,92,'清空这本',forget,off=not notes or bool(self.house.scene))
        button(313,504,94,'上一页',lambda:self.book(k,page-1),off=not page)
        button(416,504,94,'下一页',lambda:self.book(k,page+1),off=(page+1)*5>=len(notes))
        text(18,555,'每人保留最近 80 则。新记忆摘自完整对话和赴约现场。',12,MINT)
        text(18,579,'智能模式优先 4B，资源紧张时改用 1.7B 或原创台词。',12,SOFT)
