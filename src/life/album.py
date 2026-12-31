"""码头奇遇。只在小屋内显示事件，图鉴由用户主动打开。"""
import tkinter as tk
from src.i18n.translations import tr,snug,flow,language
import time
from src.life.moments import TALES, INTERVALS, MODES, Moments
from src.art.moment_art import sprite
from src.ui.wharf import london
from src.residents.house import sky
from src.ui.chat_ui import ChatUI

EACH = 12  # 图鉴一页几张邮票
INK,SOFT,GOLD,MINT = "#fff0e0","#bdb1c7","#ffcf80","#97e5c5"
PAPER,PLUM,CARD = "#201923","#392d3e","#2c2330"


class Album(ChatUI):
    def setup_album(self):
        self.moments=self.house.moment=Moments(self.home,time.time())
        self.setup_chat()
        self.album=None
        self.selected=None
        self.banner_targets=[]
        self.stamps={}
        self.album_page="图鉴"
        self.leaf=0

    def stamp(self,k,j,z,dim=False,frame=0):
        uid=(k,j,z,dim,frame)
        if uid not in self.stamps:
            im=sprite(k,j,frame)
            if dim:
                im.dim(164)
            photo=tk.PhotoImage(data=im.png(),format='png')
            self.stamps[uid]=photo.zoom(z) if z!=1 else photo
        return self.stamps[uid]

    def blocked(self):
        return self.chat_blocked() or self.house.scene is not None or self.house.reserved

    def tick_moments(self,now):
        e=self.moments
        before=(e.key,e.branch,e.hidden)
        reading=bool(self.album and self.album.winfo_exists() and self.album.state()=='normal' and not self.selected)
        action=e.tick(now,self.house.sky or sky(london(now)),self.house.weather,self.house.cue,
                      blocked=self.blocked() or not e.key and self.touring(now),holding=reading)
        if before!=(e.key,e.branch,e.hidden):
            if before[0] is None and e.key:
                self.selected=None
            self.update_moment(now,action)

    def update_moment(self,now,action=None):
        e=self.moments
        if e.shown and not self.blocked():
            if not action and e.branch is None and e.key in ('wool','parcel') and not self.house.cat.path:
                cat=self.house.cat
                cat.awake=now+40
                if not any(p.routine=="pet" for p in self.house.people.values()):
                    cat.go(*(("lounge",266,111) if e.key=="wool" else (None,60,160)),self.house.still)
                    cat.next=now+70
            if action and not self.house.coffee_queue and not self.house.together:
                for m in self.house.people.values():
                    if (m.state=="idle" and self.data[m.who]["state"]=="idle" and not m.order
                            and not m.path and m.routine not in ("brew","sip") and m.cheer<=now):
                        if self.house.invite(action,m.who):
                            break
        self.wharf_key=None
        self.draw_banner(now)
        self.draw_album()

    def manual_moment(self):
        now=time.time()
        e=self.moments
        if self.blocked():
            if self.zero: msg="额度已用完，暂停奇遇"
            elif self.house.scene: msg="等这段聊天结束后再来吧"
            elif self.preview: msg="先退出动作预览，再来一次"
            elif self.house.quiet: msg="陪读中，到点了再来"
            elif self.house.guest: msg="你正坐在客厅，起身后再来"
            else: msg="等处理完待确认事项再来吧"
            self.tell(msg)
            self.draw_album()
            return
        if e.key and e.branch is None:
            self.selected=None
            return self.open_album()
        if e.key:
            e.key=None
        e.start(now,self.house.sky or sky(london(now)),self.house.weather,self.house.cue,manual=True)
        self.selected=None
        self.notice_end=0
        self.update_moment(now)

    def choose(self,n):
        e=self.moments
        if self.blocked() or not e.shown or e.branch is not None:
            return
        now=time.time()
        action=e.resolve(n,now)
        self.selected=None
        self.update_moment(now,action)

    def banner_click(self,event):
        for x1,y1,x2,y2,fn in self.banner_targets:
            if x1<=event.x<=x2 and y1<=event.y<=y2:
                self.selected=None
                return fn()
        self.open_journal()

    def banner_story(self,label):
        e,px,cv=self.moments,self.px,self.canvas
        w,h=self.bw,self.bh
        prompt=e.interactive and e.branch is None
        name=e.tale.name
        line=e.outcome[1] if e.outcome else e.tale.intro
        width=min(px(408),int(w*.39))
        x=w-width
        cv.create_rectangle(x,0,w,h,fill='#281f32',outline='',tags="info")
        cv.create_rectangle(x,0,x+px(3),h,fill=GOLD if e.tale.rare else MINT,outline='',tags="info")
        cv.create_image(x+px(45),h*.5,image=self.stamp(e.key,e.branch,max(1,round(2*self.scale))),tags="info")
        l=x+px(85)
        label(w-px(12),h*.22,'稀有  ·  图鉴  ›' if e.tale.rare else '奇遇图鉴  ›',11,MINT,anchor='e')
        label(l,h*.22,name,15,GOLD,True,width=cv.bbox('all')[2] and cv.bbox(cv.find_all()[-1])[0]-l-px(8))
        if language(self)=='zh':label(l,h*.48,line,12,INK,width=w-l-px(8))
        else:flow(self,cv,cv.create_text(l,h*.455,text=tr(self,line),font=self.font(12),fill=INK,anchor='w',width=w-l-px(8),tags='info'),self.font,12,h*.31)
        if prompt:
            for j,option in enumerate((e.tale.left,e.tale.right)):
                dx=l+j*px(116)
                cv.create_rectangle(dx,h*.63,dx+px(108),h*.93,fill=MINT if j==0 else '#56445b',outline='',tags='info')
                label(dx+px(54),h*.78,option[0],12,PAPER if j==0 else INK,True,width=px(102),anchor='center')
                self.banner_targets.append((dx,h*.63,dx+px(108),h*.93,lambda n=j:self.choose(n)))
        else:
            label(l,h*.78,'已收藏   ·   '+e.outcome[0] if e.outcome else "故事正在上演…",12,SOFT)
        self.banner_targets.append((x,0,w,h,self.open_album))

    def open_album(self):
        self.selected=None
        self.album_page="图鉴"
        if self.moments.shown:self.leaf=list(TALES).index(self.moments.key)//EACH  # 翻到正在上演的那一页
        if self.album and self.album.winfo_exists():
            self.album.deiconify()
            self.album.lift()
            self.draw_album()
            return
        top=self.album=tk.Toplevel(self.root,bg=PAPER)
        top.title(tr(self,"奇遇图鉴"))
        top.transient(self.root)
        top.resizable(False,False)
        top.bind("<Escape>",lambda _:top.destroy())
        self.draw_album()
        top.update_idletasks()
        x=min(self.root.winfo_rootx()+(self.root.winfo_width()-top.winfo_reqwidth())//2,
              top.winfo_screenwidth()-top.winfo_reqwidth()-20)
        y=min(self.root.winfo_rooty()+35,top.winfo_screenheight()-top.winfo_reqheight()-85)
        x,y=max(0,x),max(0,y)
        top.geometry(f"+{x}+{self.below(x,y,top.winfo_reqwidth(),top.winfo_reqheight())}")
        self.dark_title(top)

    def draw_album(self):
        if not self.album or not self.album.winfo_exists():
            return
        top,px,e=self.album,self.px,self.moments
        for child in top.winfo_children():
            child.destroy()
        cv=tk.Canvas(top,width=px(664),height=px(582),bg=PAPER,bd=0,highlightthickness=0)
        cv.pack()

        def text(x,y,s,size=13,c=INK,b=False,anchor='w',tags=(),width=0,high=0):
            s,f=tr(self,s),lambda n:self.font(n,b)
            if width and not high:return cv.create_text(px(x),px(y),text=s,font=snug(self,s,px(width),f,size),fill=c,anchor=anchor,tags=tags)
            item=cv.create_text(px(x),px(y),text=s,font=f(size),fill=c,anchor=anchor,tags=tags,width=px(width))
            return flow(self,cv,item,f,size,px(high)) if high else item
        def rect(x,y,w,h,c,tags=()):
            cv.create_rectangle(px(x),px(y),px(x+w),px(y+h),fill=c,width=0,tags=tags)
        def button(x,y,w,label,fn,active=False,disabled=False):
            label=tr(self,label)
            bt=tk.Button(cv,text=label,command=fn,font=snug(self,label,px(w-6),lambda n:self.font(n,True),12),fg=PAPER if active else INK,
                         bg=MINT if active else PLUM,activebackground=GOLD,activeforeground=PAPER,
                         bd=0,relief="flat",highlightthickness=0,cursor="hand2",
                         state='disabled' if disabled else 'normal')
            bt.place(x=px(x),y=px(y),width=px(w),height=px(28))
        def select(k):
            self.selected=k
            self.draw_album()
        def page(k):
            self.album_page=k
            self.draw_album()
        def change(freq=None,mode=None):
            e.configure(freq,mode)
            self.update_moment(time.time())

        title=text(20,27,"奇遇图鉴",20,GOLD,True)
        text(max(126,cv.bbox(title)[2]/self.scale+14),28,f"已遇见 {len(e.seen)} / {len(TALES)}    ·    已收藏 {sum(v.bit_count() for v in e.seen.values())} / {2*len(TALES)} 个结局",12,SOFT)
        if e.shown and self.selected:
            button(515,14,128,"回到当前奇遇",lambda:select(None))
        elif e.shown and e.branch is None:
            button(515,14,128,"随机选个结局",lambda:self.choose(e.rng.randrange(2)))
        else:
            button(515,14,128,"来个随机事件",self.manual_moment,True,self.blocked())
        rect(20,54,624,128,CARD)
        rect(20,54,4,128,GOLD)
        k=self.selected or (e.key if e.shown else None)
        live=(not self.selected and e.shown)
        if k:
            story=TALES[k]
            seen=e.seen.get(k,0)
            pic=self.stamp(k,e.branch if live else (1 if seen==2 else 0 if seen else None),
                           max(1,round(3*self.scale)),not live and not seen)
            cv.create_image(px(85),px(118),image=pic)
            text(150,78,(story.name if live or seen else "尚未遇见")+("   ·   稀有" if story.rare else ""),16,GOLD,True,width=484)
            if live:
                text(150,108,story.intro,13,width=486,high=38)
                if e.branch is None and e.interactive:
                    for j,item in enumerate((story.left,story.right)):
                        button(150+j*130,133,120,item[0],lambda n=j:self.choose(n),j==0)
                    text(420,147,"关上图鉴也会自动继续",12,SOFT)
                else:
                    text(150,144,e.outcome[1] if e.outcome else "静静看一会儿，故事会自己继续。",13,MINT,width=486,high=38)
            else:
                text(150,104,story.hint,12,SOFT,width=486)
                for j,option in enumerate((story.left,story.right)):
                    text(150,131+23*j,option[0]+"   ·   "+option[1] if seen&(1<<j) else "结局未解锁",12,MINT if seen&(1<<j) else SOFT,width=486)
        else:
            cv.create_image(px(85),px(118),image=self.stamp('plane',None,max(1,round(3*self.scale))))
            text(150,85,"码头边的小故事",17,GOLD,True)
            text(150,117,"故事会在窗景旁出现。点下面的邮票看线索和已经遇见的结局。",13)
            reason="陪读中或你正坐在客厅，奇遇先等等。" if self.house.reserved else "有工作提醒或正在预览，奇遇已暂停。" if self.blocked() else "课堂期间不自动开启新故事。" if self.house.cue=="class" else "不会响铃、弹窗，也不会打断正在工作的角色。"
            text(150,148,reason,12,MINT)
        for i,name in enumerate(("图鉴","最近记录")):
            button(20+i*98,195,90,name,lambda name=name:page(name),self.album_page==name)
        if self.album_page=="图鉴":
            last=(len(TALES)-1)//EACH
            self.leaf=min(self.leaf,last)
            def turn(n):
                self.leaf+=n
                self.draw_album()
            button(228,195,60,"上一页",lambda:turn(-1),disabled=not self.leaf)
            text(312,209,f"{self.leaf+1} / {last+1}",12,INK,anchor='center')
            button(336,195,60,"下一页",lambda:turn(1),disabled=self.leaf==last)
        text(642,209,"保存在这台电脑上" if not e.bad_save else "本次保存失败，请检查文件权限",12,SOFT,anchor="e")
        if self.album_page=="图鉴":
            for i,(code,tale) in enumerate(list(TALES.items())[self.leaf*EACH:(self.leaf+1)*EACH]):
                x,y=20+(i%6)*105,235+(i//6)*101
                tag='tile'+code
                count=e.seen.get(code,0).bit_count()
                rect(x,y,98,94,"#514050" if code==k else CARD,tag)
                rect(x+7,y+6,84,55,"#392f41" if count else "#261f2e",tag)
                for off in (6,86):
                    for yy in range(10,59,9):
                        rect(x+off,y+yy,4,4,CARD,tag)
                cv.create_image(px(x+49),px(y+33),image=self.stamp(code,None,max(1,round(2*self.scale)),not count),tags=tag)
                text(x+49,y+74,tale.name if count else ("稀有奇遇" if tale.rare else "未遇见"),12,GOLD if tale.rare else INK if count else SOFT,True,"center",tag,width=96,high=25)
                for j in (0,1):
                    rect(x+36+14*j,y+86,11,3,MINT if e.seen.get(code,0)&(1<<j) else "#655369",tag)
                cv.tag_bind(tag,"<Button-1>",lambda _,code=code:select(code))
                cv.tag_bind(tag,"<Enter>",lambda _:cv.config(cursor="hand2"))
                cv.tag_bind(tag,"<Leave>",lambda _:cv.config(cursor=""))
        else:
            for i,(code,j,when) in enumerate(e.log[:6]):
                y=235+i*33
                tale=TALES[code]
                rect(20,y,624,31,CARD if i%2==0 else '#251e2c')
                text(30,y+15,london(when).strftime("%m/%d  %H:%M"),12,SOFT)
                wide=0 if language(self)=='zh' else 34  # 外文的名字长一些
                text(131,y+15,tale.name,12,GOLD,True,width=109+wide)
                text(248+wide,y+15,(tale.left,tale.right)[j][1],12,INK,width=390-wide,high=29)
            if not e.log:text(30,272,"第一段故事结束后，会在这里留下纪念。",13,SOFT)
        text(20,463,"剧情",13,INK,True)
        for i,m in enumerate(MODES):
            button(79+i*78,450,72,m,lambda m=m:change(mode=m),e.mode==m)
        text(324,463,{"混合":"大多自动上演，偶尔请你挑结局","安静":"全部自动上演","互动":"每次都能选，不操作也会继续"}[e.mode],12,SOFT)
        text(20,505,"频率",13,INK,True)
        for i,f in enumerate(INTERVALS):
            button(79+i*78,492,72,f,lambda f=f:change(freq=f),e.freq==f)
        text(401,505,{"热闹":"约 1–3 分钟","日常":"约 5–10 分钟","偶尔":"约 15–25 分钟","关闭":"仅手动触发"}[e.freq],12,SOFT)
        rect(20,534,624,1,PLUM)
        text(20,555,"仅在小屋可见时计时。点窗景仍可打开日程，按 Esc 收起图鉴。",12,SOFT)
