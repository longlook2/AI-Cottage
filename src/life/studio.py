"""河湾生活。窗口关闭即释放预览，活动页仅在状态变化时更新。"""
import time
import tkinter as tk
from src.i18n.translations import tr, face, snug
import tkinter.font as fonts
from src.art import art
from src.life import decor
from src.core import cottage
from src.life import living
from src.ui import wharf
from src.residents.banter import NAMES
from src.ui.pocket import ACCENT
from src.residents.promises import label
from src.ui.wharf import london
from src.usage.records import save_json
from pathlib import Path

BG='#151625'
PANEL='#22253a'
CARD='#30334d'
TEXT='#fff6e8'
SOFT='#bcbfd7'
JADE='#85e2c6'
GOLD='#ffcc8a'
LILAC='#c6adff'
PINK='#ffaaa1'


class Studio:
    def __init__(self,a):
        self.a=a
        self.top=t=tk.Toplevel(a.root,bg=BG)
        t.transient(a.root)
        t.title(tr(a,'河湾生活'))
        t.resizable(False,False)
        self.z=2 if t.winfo_screenwidth()>=930 and t.winfo_screenheight()>=730 else 1
        self.w=900 if self.z==2 else 720
        self.h=292+art.H*self.z
        self.cv=tk.Canvas(t,width=self.w,height=self.h,highlightthickness=0,bd=0,bg=BG)
        self.cv.pack()
        self.images=[]
        self.fonts={}
        self.tab=0
        self.piece=None
        self.source=None
        self.undo=[]
        self.draft=a.house.layout
        self.note=''
        self.cv.bind('<ButtonPress-1>',self.press)
        self.cv.bind('<B1-Motion>',self.drag)
        self.cv.bind('<ButtonRelease-1>',self.release)
        t.bind('<Escape>',lambda _:self.close())
        t.bind('<Control-z>',lambda _:self.back() if self.tab==0 else None)
        t.protocol('WM_DELETE_WINDOW',self.close)
        self.draw()
        t.update_idletasks()
        x=max(8,min(a.root.winfo_rootx()-self.w-12,t.winfo_screenwidth()-self.w-22))
        if x==8:x=max(8,(t.winfo_screenwidth()-self.w)//2)
        y=max(8,(t.winfo_screenheight()-self.h-48)//2)
        t.geometry(f'+{x}+{y}')
        a.dark_title(t)

    def close(self):
        self.a.studio=None
        self.top.destroy()
        self.images.clear()

    def rect(self,x,y,w,h,c):
        self.cv.create_rectangle(x,y,x+w,y+h,width=0,fill=c)

    def font(self,size,bold=False):
        if (size,bold) not in self.fonts:
            self.fonts[size,bold]=fonts.Font(self.top,family=face(self.a),size=-size,
                                              weight='bold' if bold else 'normal')
        return self.fonts[size,bold]

    def text(self,x,y,s,color=TEXT,size=14,bold=False,anchor='w',width=None):
        s=tr(self.a,s)
        self.cv.create_text(x,y,text=s,anchor=anchor,fill=color,font=snug(self.a,s,width,lambda n:self.font(n,bold),size))

    def image(self,x,y,p,z=1):
        pic=tk.PhotoImage(master=self.top,data=p.png(),format='png')
        if z>1:pic=pic.zoom(z)
        self.images.append(pic)
        self.cv.create_image(x,y,image=pic,anchor='nw')

    def button(self,x,y,w,s,fn,active=False,color=JADE,h=34,offset=0):
        fill=color if active else CARD
        self.rect(x+3,y,w-6,h,fill)
        self.rect(x,y+3,w,h-6,fill)
        self.text(x+(w+offset)//2,y+h//2,s,BG if active else color,14,True,'center',w-offset-8)
        self.targets[s]=(x,y,w,h)
        self.actions.append((x,y,w,h,fn))

    def switch(self,i):
        self.tab=i
        self.note=''
        self.draw()

    def draw(self):
        self.cv.delete('all')
        self.images.clear()
        self.actions=[]
        self.targets={}
        self.source=None
        self.rect(0,0,self.w,62,PANEL)
        for j,c in enumerate((PINK,JADE,LILAC,'#81cafa')):
            self.rect(24+j%2*11,21+j//2*11,9,9,c)
        self.text(58,31,'河湾生活',TEXT,20,True)
        self.text(160,33,cottage.CITIES[wharf.CITY].label,SOFT,11,True)
        for i,(name,col) in enumerate(zip(('布置小屋','伙伴关系','自主生活'),(JADE,PINK,GOLD))):
            self.button(self.w-348+111*i,14,102,name,lambda i=i:self.switch(i),self.tab==i,col)
        (self.editor,self.relations,self.actions_page)[self.tab]()

    def slot(self,e):
        if self.tab:return None
        for i,(x,y) in enumerate(decor.SLOTS):
            if abs(self.left+x*self.z-e.x)<=8*self.z and abs(self.map_y+(y-8)*self.z-e.y)<=11*self.z:return i

    def swap(self):
        """引导里拿哪两件来换：同一排、样子不同的，离得远的优先。都一样就没得换。"""
        return next((p for p in ((4,5),(0,1),(2,3)) if self.draft[p[0]+1]!=self.draft[p[1]+1]),None)

    def middle(self,i):
        """第 i 个绿框的中心，画布上的 (x, y)。"""
        return self.left+decor.SLOTS[i][0]*self.z,self.map_y+(decor.SLOTS[i][1]-8)*self.z

    def press(self,e):
        self.source=self.slot(e)
        if self.source is not None:return
        for x,y,w,h,fn in self.actions:
            if x<=e.x<x+w and y<=e.y<y+h:
                key=next((k for k,box in self.targets.items() if box==(x,y,w,h)),None)
                fn()
                if key:self.a.toured(key)
                return

    def drag(self,e):
        if self.source is None:return
        self.cv.delete('drag')
        self.cv.create_rectangle(e.x-15,e.y-18,e.x+15,e.y+18,outline=GOLD,width=2,tags='drag')

    def release(self,e):
        src,dst=self.source,self.slot(e)
        self.cv.delete('drag')
        self.source=None
        if src is None or dst is None:return
        v=list(self.draft)
        if src!=dst:
            v[src+1],v[dst+1]=v[dst+1],v[src+1]
            if v!=list(self.draft):
                self.change(tuple(v))
                return self.a.toured('换摆件')
        elif self.piece:
            v[dst+1]=self.piece
        else:
            self.pick(v[dst+1])
            return
        self.change(tuple(v))

    def change(self,value):
        if value!=self.draft:
            self.undo=(self.undo+[self.draft])[-32:]
            self.draft=value
        self.note=''
        self.draw()

    def pick(self,k):
        self.piece=None if self.piece==k else k
        self.note=''
        self.draw()

    def back(self):
        if self.undo:self.draft=self.undo.pop()
        self.note=''
        self.draw()

    def apply(self):
        try:save_json(str(Path(self.a.home)/'decor.json'),self.draft)
        except OSError:
            self.note='保存失败，原布置已保留'
        else:
            self.a.house.layout=self.draft
            for p in self.a.house.people.values():
                if p.routine in ('water','feed'):p.order='watch'
            self.note='已保存，大小窗都已换装'
            self.a.beat(once=True)
        self.draw()

    def editor(self):
        w,z=self.w,self.z
        self.left=(w-art.W*z)//2
        self.map_y=128
        self.text(24,95,'配色',GOLD,15,True)
        for i,(name,palette) in enumerate(decor.THEMES.items()):
            x=78+i*112
            self.button(x,78,103,name,lambda name=name:self.change((name,*self.draft[1:])),
                        self.draft[0]==name,TEXT,offset=36)
            for j,k in enumerate((0,2,6)):self.rect(x+10+j*10,88,9,14,palette[k])
        self.text(w-24,95,'6 个安全摆位',SOFT,13,False,'e')
        sig=self.a.house.backdrop(time.time())
        self.rect(self.left-3,self.map_y-3,art.W*z+6,art.H*z+6,CARD)
        self.image(self.left,self.map_y,art.paint(frozenset(art.ROOMS),*sig[1:],self.draft),z)
        for who, k in art.LOOK.items():
            width, height = art.DISPLAYS[who]
            self.image(self.left + (k["desk"] - width//2)*z, self.map_y + (53-height)*z,
                       art.monitor("idle", 0, who), z)
        for i,(x,y) in enumerate(decor.SLOTS):
            x=self.left+x*z
            y=self.map_y+y*z
            self.cv.create_rectangle(x-8*z,y-19*z,x+8*z,y+3*z,outline=JADE,width=2)
            self.rect(x-3,y+2*z,6,4,JADE)
        by=self.map_y+art.H*z
        tip='拖动绿框交换摆件，或先选下方物件再点绿框。' if not self.piece else '已选「'+decor.PIECES[self.piece]+'」 · 点击绿框放置，再点物件取消选择。'
        self.text(24,by+24,tip,SOFT,14)
        self.text(w-24,by+24,'预览中  /  未保存' if self.draft!=self.a.house.layout else '当前布置',GOLD,13,True,'e')
        step=(w-42)//7
        for i,(k,name) in enumerate(decor.PIECES.items()):
            x=24+i*step
            self.button(x,by+45,step-7,name,lambda k=k:self.pick(k),k==self.piece,JADE,h=52,offset=36)
            if k=='empty':
                self.cv.create_rectangle(x+15,by+60,x+35,by+81,outline=BG if self.piece==k else SOFT,dash=(3,2))
            else:
                item=art.Pixels(20,22)
                decor.draw(item,k,9,19)
                self.image(x+6,by+49,item,2)
        self.text(24,by+131,self.note or '窗边放鱼缸会喂鱼，放花草会浇水。',SOFT,13,width=w-393)
        self.button(w-359,by+114,84,'撤销',self.back,False,TEXT)
        self.button(w-267,by+114,108,'恢复默认',lambda:self.change(decor.DEFAULT),False,GOLD)
        self.button(w-151,by+114,127,'保存并应用',self.apply,True)

    def relations(self):
        b=self.a.social.bonds
        w=self.w
        self.text(24,91,'四位伙伴  /  六段关系',PINK,17,True)
        self.text(w-24,91,'每对取最近 40 场完整活动',SOFT,13,False,'e')
        gap=(self.h-176)//6
        stride=(w-430)//3
        for j,(name,c) in enumerate(zip(('熟悉','默契','信任'),(JADE,GOLD,LILAC))):
            self.text(228+j*stride,124,name,c,13,True)
        self.text(w-192,124,'最近一起做了什么',SOFT,13)
        for i,pair in enumerate(living.PAIRS):
            y=145+i*gap
            self.rect(24,y,w-48,gap-5,PANEL)
            mid=y+(gap-5)//2
            for j,k in enumerate(pair):
                x=30+j*93
                self.cv.create_image(x,mid-21,image=self.a.avatar(k),anchor='nw')
                self.text(x+25,mid,NAMES[k],ACCENT[k],13,True)
            for j,(score,c) in enumerate(zip(b.scores(pair),(JADE,GOLD,LILAC))):
                x=228+j*stride
                width=stride-42
                self.rect(x,mid-4,width,8,'#10121e')
                self.rect(x,mid-4,round(width*score/100),8,c)
                self.text(x+width+6,mid,str(score),c,12,True)
            rows=b.rows[living.key(pair)]
            self.text(w-192,mid-9,b.stage(pair),TEXT,13,True)
            detail='等第一次碰面'
            if rows:
                last=rows[0]
                detail=london(last['at']).strftime('%m/%d  ')+('赴约 · ' if last.get('kept') else '')+b.activity(last)
            self.text(w-192,mid+9,detail,SOFT,12,width=164)
        self.text(24,self.h-20,'保存失败，会在下次聚会重试。' if b.failed else
                  '聊天增进熟悉，游戏和拼图培养默契，守约和为伙伴做准备增加信任。',PINK if b.failed else SOFT,13)

    def toggle(self):
        a=self.a
        a.social.autonomy=not a.social.autonomy
        a.settings['initiative']=a.social.autonomy
        a.save_settings()
        self.note=''
        self.draw()

    def start(self,k):
        a=self.a
        now=time.time()
        if a.chat_blocked() or a.moments.shown:
            self.note=a.chat_why() or '奇遇正在上演，等它结束再试。'
        elif a.house.scene:
            self.note='已有聚会，等这场结束再试。'
        else:
            self.note=a.social.begin(a.house,now,k,guests=a.settings['cameos'],intent='你发起的活动')
            if not self.note:
                a.notice_end=0
                a.sync_chat(now,None)
                a.beat(once=True)
        self.draw()

    def actions_page(self):
        w,a=self.w,self.a
        s=a.house.scene
        small=self.z==1
        auto=a.social.autonomy
        self.text(24,96,'空闲时主动准备',GOLD,17,True)
        self.button(w-155,79,131,'主动准备  '+('开' if auto else '关'),self.toggle,auto,GOLD)
        freq=a.settings['chat_freq']
        self.text(24,124,'聚会频率 · '+freq+'     最小化 · '+a.social.background+'     临近上课或赴约会让出时间',SOFT,13)
        self.rect(24,150,w-48,136,PANEL)
        if s and s.intent:
            self.text(42,178,'、'.join(NAMES[k] for k in s.cast)+'   /   '+s.intent,TEXT,15,True,width=w-84)
            for i,step in enumerate(s.steps):
                span=(w-74)//4
                x=42+i*span
                color=JADE if i<s.stage else GOLD if i==s.stage else SOFT
                self.rect(x,212,span-12,4,color if i<=s.stage else CARD)
                self.text(x,246,str(i+1)+'   '+step,color,14,i==s.stage,width=span-14)
        else:
            idea=living.intention(a.social.history,a.house,time.time())
            title='伙伴们正在'+label(s.kind,s.cast) if s else '各自活动中'
            self.text(42,180,title,TEXT,17,True)
            if not auto or freq=='关闭':tip='主动准备已暂停，仍然可以手动发起。'
            elif a.chat_blocked():tip='有提醒、预览或额度限制，暂缓发起活动。'
            elif idea:tip='空闲时的想法   /   '+idea[1]
            else:tip='先留些时间给日常聊天和约定。'
            self.text(42,218,tip,JADE,15)
            self.text(42,260,'两人以上有空才能开始。中途忙起来会停下，完成后才会记入关系。',SOFT,13)
        for i,(k,title) in enumerate(zip(living.ROUTES,('给伙伴送咖啡','合拼河岸拼图','筹备电影夜'))):
            step=(w-36)//3
            self.button(24+i*step,304,step-12,title,lambda k=k:self.start(k),False,(JADE,LILAC,GOLD)[i],42)
        self.text(24,371,self.note or '沿用原来的聚会间隔和模型设置，不额外启动推理。',PINK if self.note else SOFT,13)
        self.text(24,413,'最近完成',TEXT,16,True)
        self.button(w-147,396,123,'生活日志  ›',a.open_life,False,JADE)
        hist=[r for r in a.social.history if r.get('prepared') and not r.get('cut')]
        if not hist:
            self.text(24,451,'完成一次主动准备后，记录会出现在这里。',SOFT,13)
            if not small:
                for i,(who,k) in enumerate(zip(('muse','gpt','claude'),living.ROUTES)):
                    x=24+i*step
                    self.rect(x,486,step-12,124,PANEL)
                    pose=('carry','box','disc')[i]
                    self.image(x+9,506,art.person(who,pose,'right'),2)
                    self.text(x+72,522,('咖啡时间','河岸拼图','沙发影院')[i],(JADE,LILAC,GOLD)[i],15,True)
                    self.text(x+72,552,('忙完来杯热的','先从四个角拼起','天黑后更想看电影')[i],TEXT,13,width=step-92)
                    self.text(x+72,577,'从'+('咖啡机' if k=='coffee' else '唱片柜')+'到沙发',SOFT,12,width=step-92)
        for i,e in enumerate(hist[:1 if small else 4]):
            y=452+i*47
            self.text(24,y,london(e.get('finished') or e['at']).strftime('%m/%d   %H:%M'),SOFT,13)
            self.text(147,y,label(e['kind'],e['cast']),JADE,14,True)
            self.text(295,y,' · '.join(NAMES[k] for k in e['cast']),TEXT,14)
            self.text(w-24,y,('自动' if e.get('origin')=='auto' else '手动')+('  /  后台' if e.get('background') else ''),SOFT,13,False,'e')
