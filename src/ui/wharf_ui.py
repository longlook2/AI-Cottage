"""窗景、今日手账和小人互动。窗口刷新只在 Tk 主线程运行。"""
import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox
from src.i18n.translations import tr, Menu, language, snug
from src.ui import dock
from src.ui import pocket

from src.residents.house import LEISURE, sky
from src.ui import wharf
from src.core import cottage
from src.ui.wharf import Weather, Agenda, london, condition, notion_page
from src.art.river import Vista
from src.life import days
from src.life.album import Album

BG, PANEL, INK, SOFT, GOLD, MINT = "#1d171c", "#2c252f", "#fff2e5", "#c7b9c9", "#ffcf8e", "#94e3cb"
WEEKLY = "每周额度已用完 · 请暂停并交接"
from src.residents.banter import NAMES
CUES = {"soon":"快上课了，先核对一下课表。", "class":"上课时间，小屋放轻动作，陪你看书。",
        "study":"今天有学习安排，看看书和便签。", "cold":"窗外有些冷或在下雨，来杯热咖啡吧。",
        "warm":"天气暖和，给绿植浇点水。", "night":"夜深了，去窗边看看河上的灯。",
        "day":"课间留点空，喝杯咖啡，陪猫玩一会儿。"}
ACTIONS = ("brew","pet","stretch","water","vinyl","novel","watch","stars","plan")


def exhausted(data, now):
    return any(w.get("span")==604800 and (w.get("reset") or 0)>now and
               (w.get("used") or 0)>=100 and not w.get("guess")
               for w in (data.get("limits") or {}).get("windows", []))


class WharfUI(Album):
    def setup_wharf(self):
        self.wx, self.agenda = Weather(self.home), Agenda(self.home)
        if not self.settings.get("weather",False):self.wx.sample=None
        self.journal = None
        self.wharf_key = self.journal_key = None
        self.animation_at = 0
        self.notice, self.notice_end = "", 0
        self.zero, self.zero_notified = False, False
        self.season = days.Season(self.home)
        self.setup_album()
        self.context(time.time())

    def context(self, now):
        self.agenda.tick(now)
        self.house.cue = self.agenda.cue(now,self.wx)
        t = london(now)
        stamp = t.date(),t.hour,self.agenda.mtime
        if stamp != getattr(self,'days_key',None):
            self.days_key = stamp
            self.house.days = days.about(now,self.agenda.items,self.agenda.updated)
            self.house.term = self.season.phase(now,self.agenda.items,self.agenda.updated,self.agenda.coverage)
        self.house.sky = self.wx.sky(now)
        sample = self.wx.current(now)
        self.house.weather = condition(sample['code'])[0] if sample else 'unknown'

    def wharf_poll(self):
        now = time.time()
        try:
            self.heartbeat()
            self.mark_taskbar(now)
            if self.settings.get("weather",False):
                self.wx.tick(now)
            else:
                self.wx.sample = None
            self.context(now)
            self.nook_tick(now)
            if self.data:
                self.zero = exhausted(self.data['gpt'],now)
                if self.zero != self.zero_notified:
                    self.zero_notified = self.zero
                    self.facts = None
                    self.show()
                    if self.zero:
                        self.notify()
            if self.root.state() != 'iconic':
                self.draw_banner(now)
                self.draw_journal(now)
        finally:
            self.root.after(4000 if self.root.state()=='iconic' else 1000,self.wharf_poll)

    def build_banner(self, w):
        px,mini = self.px,self.settings['mini']
        self.wharf_key = None
        self.animation_at = 0
        self.bw = w if mini else w-px(48)
        self.bh = self.band
        self.canvas = cv = tk.Canvas(self.ui, width=self.bw, height=self.bh, bd=0, highlightthickness=0,
                                     bg="#161427",cursor="hand2")
        cv.place(x=w//2, y=px(74 if not mini else dock.BAR if self.folded else pocket.ROOM),anchor="n")
        self.vista = None if mini else Vista(cv,self.bw,self.bh,max(1,round(self.scale*2)))
        cv.bind('<Button-1>',self.banner_click)
        cv.bind('<Button-3>',self.activity_menu)
        self.draw_banner(time.time())

    def animate(self,now):
        if not self.vista or now<self.animation_at and self.animation_at - now < 2:
            return
        self.animation_at = now + (.22 if self.house.weather in ('rain','snow','storm') else .45)
        self.vista.render(self.house.sky or sky(london(now)),self.house.weather,now,self.house.still)

    def draw_banner(self, now):
        self.animate(now)
        mini,px,cv = self.settings["mini"],self.px,self.canvas
        t = london(now)
        private = self.settings.get('private',False)
        hint,who = self.agenda.headline(now,private)
        status = self.wx.label(now,True) if self.settings.get("weather",False) else '天气已关闭'
        if self.notice_end>now:
            hint,who = "小屋",self.notice
        if self.zero:
            hint,who = "Codex · 每周剩余 0%", "请暂停并交接，重置后继续"
        show_story = self.moments.shown and not self.zero and self.notice_end<=now
        show_social = self.house.scene is not None and not self.zero and self.notice_end<=now
        # 故障提示让位给快上课、上课中、临时消息和额度交接。打开聊天看过就收起。
        self.ai_alert = (self.social.broken and not self.social.fault_seen and not self.zero
                         and self.notice_end<=now and self.house.cue not in ('soon','class'))
        if self.ai_alert:
            hint,who = "本地聊天", f"连续 {self.social.fails} 次没生成，点开看原因"
        news = self.nook_seen if self.notice_end<=now and not self.zero and not self.ai_alert else None
        if news:
            hint,who = news[0],news[3]
        due = pocket.reminder(self,now) if mini else ''
        wait = dock.waiting(self) if mini and self.folded else ''
        key = self.house.term,news and (news[0],news[3]),wait,due,self.ai_alert,private,self.social.diary.version,t.strftime('%Y%m%d%H%M'),hint,who,status,self.agenda.error,show_story,self.moments.key,self.moments.branch,self.moments.mode,show_social,self.chat_signature
        if self.wharf_key == key:
            return
        self.wharf_key = key
        cv.delete("info")
        w,h = self.bw,self.bh
        self.banner_targets=[]

        def label(x,y,s,size,color,bold=False,width=None,anchor='w'):
            s=tr(self,s)
            font=snug(self,s,width,lambda n:self.font(n,bold),size)
            cv.create_text(x,y,text=self.fit(s,font,width) if width else s,font=font,fill=color,anchor=anchor,tags='info')
        if mini:
            return pocket.ticker(self,t,hint,who,show_social,show_story,due,wait)
        else:
            gutter=px(18)
            maxw=int(w*.255)
            label(gutter,h*.23,cottage.CITIES[wharf.CITY][0]+('    /    '+self.house.term if self.house.term!='平时' else ''),11,GOLD,True)
            label(gutter,h*.50,wharf.CITY+"   "+t.strftime('%H:%M'),19,INK,True)
            label(gutter,h*.77,status,13,SOFT,width=maxw)
            if show_social:
                return self.social_banner(label)
            if show_story:
                return self.banner_story(label)
            x=w-gutter
            label(x,h*.23,"NOTION" if hint=="Notion" else "NOTION    /    "+hint if self.notice_end<=now and not self.zero and not self.ai_alert and not news else hint,
                  12,MINT if not self.zero and not self.ai_alert else '#ffad9a',True,width=maxw,anchor='e')
            label(x,h*.50,who,15,INK,True,width=maxw,anchor='e')
            empty = not (self.agenda.updated or self.agenda.error)
            label(x,h*.77,"打开小屋对话   ›" if self.ai_alert else "点开看看   ›" if news else "看看怎么导入   ›" if empty else "查看课表与任务   ›",12,SOFT,anchor='e')
            if news:
                self.banner_targets.append((x-maxw,0,w,h,news[2]))
            if self.ai_alert:
                self.banner_targets.append((x-maxw,0,w,h,self.open_chat))

    def tell(self, message):
        self.notice,self.notice_end = message,time.time()+4.5
        self.draw_banner(time.time())

    def actions(self):
        for what in ACTIONS:
            if what=="water":
                if self.house.care("feed"):yield "feed"
                if not self.house.care("water"):continue
            yield what

    def activity_menu(self,event,who=None):
        look=dict(tearoff=0,font=self.font(13),bg=PANEL,fg=INK,activebackground='#524059',activeforeground=INK)
        menu=Menu(self, self.root,**look)
        if who:
            menu.add_command(label=NAMES[who]+" · "+self.doing(who),state="disabled")
            if home := self.nook.get("resident"):
                for kind, label in home.greetings:
                    menu.add_command(label="主人 · " + label, command=lambda k=kind: home.act(k, who))
            menu.add_separator()
        menu.add_command(label="小屋对话与聚会",command=self.open_chat)
        menu.add_command(label="团队协作 · 按次开启",command=self.open_team)
        menu.add_command(label="布置小屋与伙伴关系",command=self.open_studio)
        menu.add_command(label="小屋生活日志",command=self.open_life)
        menu.add_command(label="来个随机事件",command=self.manual_moment)
        menu.add_command(label="奇遇图鉴与频率",command=self.open_album)
        self.nook_menu(menu,look)
        menu.add_separator()
        if who:  # 活动多，点人时收成一栏
            sub=Menu(self, menu,**look)
            self.play_items(sub,who)
            menu.add_cascade(label="安排活动",menu=sub)
        else:
            self.play_items(menu,None)
        menu.add_separator()
        menu.add_command(label="码头手账  ·  天气与日程",command=self.open_journal)
        self.pop(menu,event)

    def play_items(self,menu,who):
        for a in self.actions():
            menu.add_command(label=LEISURE[a],command=lambda k=a:self.invite(k,who))
        menu.add_command(label="Claude 和 Codex 碰杯",command=self.pair)

    def play_menu(self,event,who):
        menu=Menu(self, self.root,tearoff=0,font=self.font(13),bg=PANEL,fg=INK,activebackground='#524059',activeforeground=INK)
        self.play_items(menu,who)
        self.pop(menu,event)

    def pop(self,menu,event):
        menu.pop(event.x_root,event.y_root)
        self.pulse.rest()

    person_card,card_shut=None,("",0)

    def touch(self,event,who):
        """左键点到人：在等你的直接带你去，在聚会的看现场，其余弹小卡片。"""
        if self.tour and self.tour.answer(who):
            return
        if who in self.callers():
            return self.visit(who)
        if self.house.scene and who in self.house.scene.cast:
            return self.open_chat()
        self.show_person(event,who)

    def show_person(self,event,who):
        """小卡片。再点同一个人就收起来。"""
        if not self.data:
            return
        if self.person_card:
            same = self.person_card.who == who
            self.person_card.close()
            if same:  # 同一次点击直接收起，不依赖窗口销毁耗时
                return
        # 点窗口时卡片会先因为失去焦点收起，所以记下刚收的是谁，免得又弹出来。
        if self.card_shut[0]==who and time.time()<self.card_shut[1]:
            return
        from src.ui.person_card import Card
        self.person_card=Card(self,who,event.x_root,event.y_root)

    def click_away(self,event=None):
        """点小屋别的地方也收起卡片。刚弹出来的那一下不算。"""
        if self.person_card and time.time()-self.person_card.born>.25:
            self.person_card.close()

    def pair(self):
        if self.house.scene:
            return self.tell("他们正在聚会，稍后再碰杯吧")
        if self.house.quiet:
            return self.tell("陪读中，到点了再碰杯")
        if self.data and all(self.data[n]["state"]=="idle" and n not in self.preview for n in ('gpt','claude')):
            if self.house.share_coffee(time.time()):
                return self.tell("两杯咖啡，沙发上见！")
            return self.tell("咖啡机有人用，稍等一会儿")
        self.tell("等 Claude 和 Codex 都空闲时再碰杯")

    def invite(self, what, who=None):
        if not self.data:
            return
        if what=="agenda":
            return self.open_journal()
        if self.house.scene and (who is None or who in self.house.scene.cast):
            return self.open_chat()
        if self.house.quiet:
            return self.tell("陪读中，到点了再一起玩")
        # 真实工作与待确认优先。离线角色只能通过预览临时叫醒。
        choices = [p for p in NAMES if (not who or p==who) and self.data[p]["state"]=="idle"
                   and self.house.people[p].state=="idle"]
        if what=="stars":
            choices.sort(key=lambda p:p!='gemini')
        elif what=="plan":
            choices.sort(key=lambda p:p!='muse')
        else:
            choices.sort(key=lambda p:self.house.people[p].routine!=what)
        for name in choices:
            if self.house.invite(what,name):
                self.beat(once=True)
                return self.tell(NAMES[name]+" · "+LEISURE[what])
        if choices:
            return self.tell("这个位置有人了，换个活动吧")
        asleep = next((p for p in NAMES if (not who or p==who) and self.data[p]["state"]=="offline"),None)
        if what=='stars' and not who and self.data['gemini']['state']=='offline':
            asleep='gemini'
        if asleep and what!="sofa":
            self.act_out(asleep,"idle",what)
            return self.tell(NAMES[asleep]+" · "+LEISURE[what]+"（预览）")
        self.tell("正在忙，空闲后再来吧")

    def click_person(self,event):
        actor = self.views[0].hit(event)
        self.show_person(event, actor) if actor in NAMES else self.activity_menu(event)

    def open_journal(self):
        if self.journal and self.journal.winfo_exists():
            self.journal.lift()
            return self.toured("journal")
        self.importing,self.import_note = not self.agenda.updated,""  # 还没导入过，打开就教怎么导入
        top = self.journal = tk.Toplevel(self.root,bg=BG)
        top.title(tr(self,"码头手账 · "+wharf.CITY))
        top.transient(self.root)
        top.bind("<Escape>",lambda e:top.destroy())
        top.resizable(False,False)
        self.section = "课程日程" if self.agenda.main in self.agenda.events else "待核对" if self.agenda.main in self.agenda.other else "学习任务"
        self.page = 0
        self.journal_key = None
        self.draw_journal(time.time())
        top.update_idletasks()
        x = max(0,min(self.root.winfo_rootx()+(self.root.winfo_width()-top.winfo_reqwidth())//2,
                    top.winfo_screenwidth()-top.winfo_reqwidth()-20))
        y = max(0,min(self.root.winfo_rooty()+30,top.winfo_screenheight()-top.winfo_reqheight()-90))
        top.geometry(f"+{x}+{self.below(x,y,top.winfo_reqwidth(),top.winfo_reqheight())}")
        self.dark_title(top)
        self.toured("journal")

    importing,import_note = False,""
    sample = None  # 引导里练手用的示例日程，练完就没了

    def import_guide(self,cv):
        """三步把 Notion 的日程放进来：复制说明、选文件、看结果。不联网，也不要密钥。"""
        px=self.px
        left,wide=px(20),int(cv["width"])-px(40)
        def text(x,y,s,size,c,bold=False,width=None):
            return cv.create_text(x,y,text=tr(self,s),font=self.font(size,bold),fill=c,anchor="nw",width=width or 0)
        text(left,px(178),"把 Notion 的日程放进来",16,GOLD,True)
        steps=(("请 AI 整理","把说明发给连好 Notion 的 Claude 或 Codex，它会做出一个 agenda.json 文件。",
                "已复制" if self.import_note=="copied" else "复制说明",self.copy_recipe),
               ("选它做好的文件","小屋先检查，没问题才放进来。原来的日程会留一份备份。","选择文件",self.pick_agenda),
               ("马上就能看到","顶上的横幅和手账一起更新。内容变了，再做一次就好。",None,None))
        for i,(title,about,word,go) in enumerate(steps):
            y=px(208+i*70)
            cv.create_rectangle(left,y,left+wide,y+px(62),fill=PANEL,width=0)
            cv.create_rectangle(left,y,left+px(3),y+px(62),fill=MINT,width=0)
            cv.create_rectangle(left+px(15),y+px(17),left+px(43),y+px(45),fill=GOLD,width=0)
            cv.create_text(left+px(29),y+px(31),text=str(i+1),font=self.font(16,True),fill=BG)
            room=wide-px(60)
            if word:
                b=tk.Button(cv,text=tr(self,word),command=go,bg=MINT,fg=BG,activebackground=GOLD,activeforeground=BG,font=self.font(13,True),
                            relief="flat",bd=0,highlightthickness=0,padx=px(12),pady=px(5),cursor="hand2")
                b.place(x=left+wide-px(12)-b.winfo_reqwidth(),y=y+px(31)-b.winfo_reqheight()//2)
                room-=b.winfo_reqwidth()+px(20)
            text(left+px(58),y+px(7),title,14,INK,True)
            text(left+px(58),y+px(27),about,12,SOFT,width=room)
        failed=self.import_note not in ("","copied")
        text(left,px(422),self.import_note if failed else "小屋不连接 Notion，也不要密钥，只读你选的这个文件。",12,"#ffad9a" if failed else MINT,width=wide)

    def show_import(self,on=True,note=""):
        self.importing,self.import_note,self.journal_key=on,note,None
        self.draw_journal(time.time())

    def copy_recipe(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(wharf.recipe(language(self)))
        self.show_import(note="copied")

    def pick_agenda(self):
        path=filedialog.askopenfilename(parent=self.journal,title=tr(self,"选它做好的文件"),filetypes=[("agenda.json","*.json")])
        if not path:
            return
        if self.agenda.items and not messagebox.askyesno(tr(self,"导入日程"),tr(self,"用这份替换现在的日程？旧的会留一份备份。"),parent=self.journal):
            return
        if wrong:=self.agenda.take(path):
            return self.show_import(note=wrong)
        ag=self.agenda
        self.section="课程日程" if ag.main in ag.events else "待核对" if ag.main in ag.other else "学习任务"
        self.page=0
        self.context(time.time())
        self.facts=self.wharf_key=None
        if self.data:
            self.show()
        self.show_import(False)
        self.tell("日程已导入")

    def draw_journal(self,now):
        top=self.journal
        if not top or not top.winfo_exists():
            return
        ag,wx,px=self.sample or self.agenda,self.wx,self.px
        private = self.settings.get("private",False)
        enabled = self.settings.get("weather",False)
        current=wx.current(now) if enabled else None
        key=(self.house.term,self.section,self.page,ag.mtime,ag.error,int(now//60),wx.busy,wx.error,current,private,enabled,self.importing,self.import_note,self.sample)
        if key == self.journal_key:
            return
        self.journal_key = key
        for c in top.winfo_children():
            c.destroy()
        w,h=px(628),px(542)
        cv=tk.Canvas(top,width=w,height=h,bd=0,highlightthickness=0,bg=BG)
        cv.pack()

        def label(x,y,s,size=13,c=INK,bold=False,width=None):
            if x != 243:
                s=tr(self,s)
            f=snug(self,s,width and px(width),lambda n:self.font(n,bold),size)
            cv.create_text(px(x),px(y),text=self.fit(s,f,px(width)) if width else s,fill=c,font=f,anchor='w')
        def button(x,y,txt,fn,active=False,disabled=False):
            btn=tk.Button(cv,text=tr(self,txt),bg=MINT if active else '#423642',fg=BG if active else INK,activebackground=GOLD,
                          activeforeground=BG,cursor="hand2",font=self.font(12,True),command=fn,relief='flat',
                          padx=px(9),pady=px(4),bd=0,highlightthickness=0,state='disabled' if disabled else 'normal')
            btn.place(x=px(x),y=px(y),anchor='w')
            if txt in ("学习任务","课程日程"):self.lesson(btn,txt,fn)
        def refresh():
            wx.refresh(time.time(),True)
            self.draw_journal(time.time())
        def change(section,page=0):
            self.section,self.page,self.importing=section,page,False
            self.draw_journal(time.time())
        def toggle(setting,prev):
            self.settings[setting]=not prev
            self.save_settings()
            if setting=="weather":
                if prev:
                    wx.sample=None
                else:
                    wx.refresh(time.time(),True)
            self.context(time.time())
            if setting=="private":
                for v in self.views:v.hush()  # 刚念出来的日程也收掉
                self.show()
                self.nook_each(lambda p:p.redraw(),"redraw")
            self.draw_banner(time.time())
            self.draw_journal(time.time())
        def open_link(link):
            if notion_page(link) or link in (
                    "https://calendar.notion.so/","https://open-meteo.com/"):
                os.startfile(link)
        t=london(now)
        label(20,27,wharf.CITY+"    "+t.strftime("%m/%d   %H:%M   %Z"),18,GOLD,True)
        button(423,27,"更新天气" if not wx.busy else "更新中…",refresh,disabled=not enabled or wx.busy)
        button(514,27,"关闭天气" if enabled else "开启天气",lambda:toggle("weather",enabled))
        weather=tr(self,wx.label(now,True) if enabled else '天气已关闭')
        label(20,61,weather,15,INK,True,width=290)
        if current:
            label(min(320,max(244,34+self.font(15,True).measure(weather)/self.scale)),61,"日出 "+london(current["rise"]).strftime("%H:%M")+"     日落 "+london(current["down"]).strftime("%H:%M"),13,SOFT)
        label(20,86,(self.house.term+' · ' if self.house.term!='平时' else '')+CUES[self.house.cue],13,MINT)
        button(493,85,"Open-Meteo ↗",lambda:open_link("https://open-meteo.com/"))
        obs=london(current['at']).strftime("%H:%M")+' 时次  ·  ' if current else ""
        label(20,110,(obs+('获取失败，5 分钟后重试' if wx.error else '天气每 15 分钟更新')) if enabled else "仅使用"+wharf.CITY+"时间",12,SOFT)
        for x,section in ((20,"学习任务"),(122,"课程日程"),(224,"待核对")):
            button(x,150,section,lambda s=section:change(s),self.section==section and not self.importing)
        button(407,150,"显示标题" if private else "隐藏标题",lambda:toggle("private",private))
        button(508,150,"打开日历 ↗" if self.section=="课程日程" else "本周总览 ↗",
               lambda:open_link("https://calendar.notion.so/" if self.section=="课程日程" else ag.overview),
               disabled=self.section!="课程日程" and not ag.overview)
        stamp = london(ag.updated).strftime('%Y/%m/%d %H:%M') if ag.updated else '未导入'
        label(20,491,"这几条是示例，练完自动清掉" if self.sample else ("读取失败 · " if ag.error else "")+"Notion 快照    "+stamp,12,GOLD,width=440)
        self.import_button=b=tk.Button(cv,text=tr(self,"导入日程"),font=self.font(12,True),
                                       bg=MINT if self.importing else '#423642',fg=BG if self.importing else INK,activebackground=GOLD,
                                       activeforeground=BG,cursor="hand2",relief='flat',padx=px(12),pady=px(4),bd=0,highlightthickness=0)
        b.place(x=w-px(20),y=px(491),anchor="e")
        self.lesson(b,"导入日程",lambda:self.show_import(not self.importing))
        label(20,518,"房间里的家具和墙上的东西都能点，右键小人有更多。工作和待确认优先。",12,SOFT)
        if self.importing:
            return self.import_guide(cv)
        rows={"学习任务":ag.tasks,"课程日程":ag.events,"待核对":ag.other}[self.section]
        total=max(1,(len(rows)+5)//6)
        self.page=min(self.page,total-1)
        for i,r in enumerate(rows[6*self.page:6*self.page+6]):
            y=195+i*42
            cv.create_rectangle(px(18),px(y-18),w-px(18),px(y+20),fill=PANEL if i%2==0 else '#251f28',width=0)
            label(29,y,ag.when(r,now),12,GOLD if r is ag.main else SOFT,width=157)
            tag = "进行中" if r in ag.active or r.get("status")=="In progress" else r["kind"]
            label(189,y,tag,12,MINT,True,width=50)
            row_title = tr(self,"已隐藏标题") if private else r['title']
            width = 301 if r.get("link") else 352
            if self.font(13).measure(row_title)>px(width):
                font = self.font(12)
                cut = next((n-1 for n in range(1,len(row_title)+1) if font.measure(row_title[:n])>px(width)),len(row_title))
                if cut<len(row_title):
                    split=row_title.rfind(' ',max(0,cut-12),cut+1)
                    cut=split if split>0 else cut
                label(243,y-8,row_title[:cut],12,INK,width=width)
                label(243,y+8,row_title[cut:].lstrip(),12,SOFT,width=width)
            else:
                label(243,y,row_title,13,INK,width=width)
            if r.get("link"):
                button(553,y,"打开",lambda url=r['link']:open_link(url))
        if not rows:
            label(25,209,"快照内没有这类安排。",14,SOFT)
        label(22,452,f"{len(rows)} 项    ·    第 {self.page+1} / {total} 页",12,SOFT)
        button(453,452,"上一页",lambda:change(self.section,self.page-1),disabled=self.page==0)
        button(533,452,"下一页",lambda:change(self.section,self.page+1),disabled=self.page>=total-1)
