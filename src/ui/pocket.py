"""小窗：整间小屋、一行字幕和四张小卡片。"""
import math
from src.i18n.translations import tr, language, snug
from src.residents.banter import NAMES, COLORS
from src.ui.doorbell import ORDER
from src.residents.promises import label
from src.ui.wharf import london

NIGHT='#161522'
TEXT='#fcf7ed'
DIM='#b9b9d1'
MINT='#8fe6cc'
GOLD='#ffd397'
ACCENT={'claude':'#ffa881','gpt':'#71e2bf','muse':'#7fbcff','gemini':'#c2aaff'}
SURFACE={'claude':'#30232c','gpt':'#192c31','muse':'#1c2a47','gemini':'#28233f'}
EDGE={'claude':'#6c423e','gpt':'#315353','muse':'#34598c','gemini':'#54477c'}
# 从上到下：小屋 176 高，字幕 28 高，再是四张一样大的卡片和按钮。
WIDTH,HEIGHT=426,424
ROOM,LINE=176,28
CARDS={'claude':(8,210,202,84),'gpt':(216,210,202,84),'muse':(8,299,202,84),'gemini':(216,299,202,84)}
CAMERAS={'claude':(17,221,37,33),'gpt':(225,221,37,33),'muse':(17,310,37,33),'gemini':(225,310,37,33)}

def target(a,event):
    x,y=event.x/a.scale,event.y/a.scale
    for k,(cx,cy,w,h) in CARDS.items():
        if cx<=x<cx+w and cy<=y<cy+h:
            return 'journal' if k=='muse' and y>=cy+46 else k  # 下半张写的是日程

def pick(a,event):
    key=target(a,event)
    if key=='journal':
        who=a.callers()
        return a.visit(who[0]) if who and not a.zero else a.open_journal()  # 这一行正写着谁在等你
    if key:a.touch(event,key)

ICONS={
 'team':("01100110","11111111","01100110","00000000","01100110","11111111","11011011","10011001"),
 'house':("00011000","00111100","01100110","11000011","01011010","01011010","01000010","01111110"),
 'chat':("01111110","11000011","10000001","10101011","10000001","11111110","00110000","00100000"),
 'star':("00011000","00011000","00111100","11111111","00111100","00111100","01100110","01000010"),
 'book':("01100110","11111111","10011001","10011001","10011001","10011001","11111111","00011000"),
 'expand':("11100111","10000001","10000001","00000000","00000000","10000001","10000001","11100111")
}

def navigation(a):
    import tkinter as tk
    px=a.px
    for i,(name,caption,fn,tint) in enumerate([
        ('chat','聊天',a.open_chat,MINT),('star','奇遇',a.open_album,GOLD),
        ('book','手账',a.open_journal,'#c8b4ff'),('house','生活',a.open_studio,'#ffada6'),('team','团队',a.open_team,'#92cfff'),('expand','大窗',a.toggle_mini,TEXT)]):
        c=tk.Canvas(a.ui,width=px(65),height=px(28),bg=NIGHT,bd=0,highlightthickness=0,cursor='hand2',takefocus=True)
        c.place(x=px(8+i*69),y=px(389))
        color='#25413f' if not i else '#29283d'
        for x,y,w,h in [(0,3,65,22),(3,0,59,28)]:
            c.create_rectangle(px(x),px(y),px(x+w),px(y+h),fill=color,width=0,tags='btn')
        for y,row in enumerate(ICONS[name]):
            for x,v in enumerate(row):
                if v=='1':
                    c.create_rectangle(px(7+x*2),px(6+y*2),px(9+x*2),px(8+y*2),fill=tint,width=0)
        s=tr(a,caption)
        font=snug(a,s,px(38),lambda n:a.font(n,True),12)
        c.create_text(px(25) if font.measure(s)>px(34) else px(42),px(14),text=s,fill=tint,font=font,anchor='w' if font.measure(s)>px(34) else 'center')
        for ev in ('<Enter>','<FocusIn>'):c.bind(ev,lambda e:e.widget.itemconfigure('btn',fill='#44415a'))
        for ev in ('<Leave>','<FocusOut>'):c.bind(ev,lambda e,col=color:e.widget.itemconfigure('btn',fill=col))
        for ev in ('<Button-1>','<Return>','<space>'):c.bind(ev,lambda e,f=fn:f())

NEAR=1800  # 约定前后各半小时内提醒，更久没聚成的留在约定页
SOON=600   # 悬浮条要多占一行，开始前十分钟才提醒

def reminder(a,now):
    """离现在最近的一件约定，写成一行字。没有快到的就返回空。"""
    if a.settings.get('private'):return ''
    near=[p for p in a.social.plans.waiting() if -NEAR<=p['due']-now<=(SOON if a.folded else NEAR)]
    if not near:return ''
    p=min(near,key=lambda p:abs(p['due']-now))
    left=p['due']-now
    if left>60:word=f'{math.ceil(left/60)} 分钟后'
    elif left>0:word='马上开始'
    else:word='到点了，点开手动赴约' if a.settings['chat_freq']=='关闭' else '到点了，等他们有空'
    line=london(p['due']).strftime('%H:%M')+'   '+label(p['kind'],p['cast'])+' · '+word
    if left>0 and len(p['cast'])<4:line+=' · '+'、'.join(NAMES[k] for k in p['cast'])
    return line

def remaining(one,now):
    """还剩百分之几。过了重置时间就当作满的。"""
    return 100 if one.get('reset') and now>one['reset'] else max(0,min(100,100-round(one['used'])))

def ticker(a,t,hint,detail,chat,story,due='',wait=''):
    """小屋下面的一行字：谁在说话、奇遇、提醒、快到的约定，平时是最近的动态。"""
    cv,px,w,h=a.canvas,a.px,a.bw,a.bh
    s,e=a.house.scene,a.moments
    loud=True  # 悬浮条只在有要紧的事时多出这一行
    if wait:
        who=a.callers()
        badge,tint,fn,msg='待处理','#ff9c96',(lambda:a.visit(who[0])) if len(who)==1 else a.unfold,wait
    elif chat and (a.settings['captions'] or not a.folded):
        speaker,msg=s.speaking or (None,s.caption)
        badge,tint,fn=NAMES.get(speaker,'聚会'),COLORS.get(speaker,MINT),a.open_chat
    elif story and not a.folded:
        msg=e.tale.name+' · '+('选个结局' if e.interactive and e.branch is None else e.outcome[1] if e.outcome else e.tale.intro)
        badge,tint,fn='奇遇',GOLD,a.open_album
    elif a.zero:
        badge,tint,fn,msg='交接','#ff9c96',a.open_journal,hint+'  '+detail
    elif a.ai_alert:
        badge,tint,fn,msg='AI','#ff9c96',a.open_chat,hint+detail
    elif a.notice_end>t.timestamp():
        badge,tint,fn,msg='小屋',MINT,a.open_chat,detail
    elif a.nook_seen:
        badge,tint,fn,msg,loud=a.nook_seen
    elif due:
        badge,tint,fn,msg='约定',GOLD,a.open_plans,due
    else:
        loud=False
        badge,tint,fn,msg='动态',MINT,a.open_life,'查看小屋生活日志'
        latest=next((d for d in a.social.history if not d.get('cut')),None)
        if latest and not a.settings.get('private'):
            stamp=london(latest.get('finished') or latest['at'])
            msg=stamp.strftime('%H:%M' if stamp.date()==t.date() else '%m/%d')+'   '+label(latest['kind'],latest['cast'])
            msg+='  ·  '+latest['title']
    def txt(x,s,size,color,bold=False,limit=0,anchor='w'):
        s=tr(a,s)
        f=snug(a,s,px(limit),lambda n:a.font(n,bold),size)
        cv.create_text(px(x),h//2,text=a.fit(s,f,px(limit)) if limit else s,font=f,fill=color,anchor=anchor,tags='info')
    a.strip(loud)
    right=w/a.scale-10
    cv.create_rectangle(0,0,px(3),h,fill=tint,width=0,tags='info')
    txt(12,badge,12,tint,True)
    left=max(66,12+a.font(12,True).measure(tr(a,badge))/a.scale+10)  # 外文标签长，正文往右让
    txt(left,msg,12,TEXT,limit=right-16-left)
    txt(right,'›',17,tint,True,anchor='e')
    a.banner_targets.append((0,0,w,h,fn))

def cards(a,now,short):
    px=a.px
    def box(x,y,w,h,col):a.box(px(x),px(y),px(x+w)-px(x),px(y+h)-px(y),col)
    def txt(x,y,s,sz=12,col=DIM,b=False,num=False,align='w',width=0):
        a.text(px(x),px(y),s,sz,col,b,num,align,px(width) if width else None)
    def panel(x,y,w,h,c):
        box(x+4,y,w-8,h,c)
        box(x,y+4,w,h-8,c)
        box(x+2,y+2,w-4,h-4,c)
    def status(k):
        state=a.state(k)[0]
        scene=a.house.scene
        speaking=scene and scene.speaking and scene.speaking[0]==k
        word={'busy':'工作中','waiting':'待处理','idle':'空闲','offline':'离线' if a.monitor else '未启用'}[state]
        if k=='gemini' and not a.data[k]['work']:word={'busy':'前台','idle':'后台'}.get(state,word)
        if scene and k in scene.cast and state=='offline':word='离线客串'
        if k in a.preview:word='预览'
        color={'busy':MINT,'waiting':'#ff9886','idle':GOLD,'offline':DIM}[state]
        return word,color,speaking
    def frame(k,speaking):
        x,y,w,h=CAMERAS[k]
        panel(x-2,y-2,w+4,h+4,ACCENT[k] if speaking else EDGE[k])
    def reset(one):
        at=one.get('reset')
        if not at:return '时间未定'
        if at<=now:return '待更新'
        t=london(at)
        if one.get('about'):return t.strftime('重置 ≈%H:%M')
        return t.strftime('重置 %H:%M' if t.date()==london(now).date() else '%m/%d %H:%M')
    def action(k):
        return a.doing(k).replace('离线客串 · ','')
    for k in ('claude','gpt','gemini'):
        x,y,w,h=CARDS[k]
        d=a.data[k]
        word,color,speaking=status(k)
        tint=ACCENT[k]
        waiting=a.state(k)[0]=='waiting'
        panel(x,y,w,h,'#442738' if waiting else SURFACE[k])
        box(x+4,y,w-8,2,'#ff9886' if waiting else tint)
        frame(k,speaking)
        txt(x+56,y+17,NAMES[k],14,tint,True)
        txt(x+194,y+17,word,11,color,True,align='e')
        txt(x+56,y+36,tr(a,action(k) if k!='gemini' else a.at_home().replace('离线客串 · ',''))+(' +'+str(len(d['helpers'])) if d['helpers'] else ''),12,TEXT,width=138)
        limits=(d.get('limits') or {}).get('windows',[])[:2]
        for j,one in enumerate(limits):
            yy=y+56+j*17
            rem=remaining(one,now)
            col='#ff8597' if rem<20 else tint
            updated=d['limits'].get('at')
            stale=updated and one.get('guess') and now-updated>=259200
            name=a.label(one)
            txt(x+8,yy,'周' if name=='每周' and language(a)!='zh' else name,11,TEXT,width=33)
            for n in range(9):  # 每格约 11%，不足一格画一部分
                at=x+42+n*6
                box(at,yy-2,5,5,EDGE[k])
                amount=round(5*max(0,min(1,rem*.09-n)))
                if amount:box(at,yy-2,amount,5,col)
            txt(x+134,yy,('≈' if one.get('guess') else '')+str(rem)+'%',13,col,True,True,'e')
            txt(x+197,yy,reset(one),11,GOLD if stale else DIM,num=reset(one)[0].isdigit(),align='e')
        if k=='gemini':  # 还没有额度时写开着哪个版本，只有每周额度时补一行小屋里的事
            app,run=next((p for p in d['apps'] if p[1]=='前台使用中'),None) or next((p for p in d['apps'] if p[1]!='未运行'),d['apps'][0])
            rows=((app,run if a.monitor else '未启用'),('额度',d['quota'])) if not limits else (('上次聚会',a.last_meeting(k)),)
            for yy,(left,right) in zip((y+56,y+73)[len(limits):],rows):
                txt(x+8,yy,left,11,width=70)
                txt(x+194,yy,right,11,TEXT,align='e',width=112)
            continue
        if not limits:txt(x+8,y+56,'用量读取未开启' if not a.monitor else '暂无额度数据' if a.loading is None else '正在读取用量记录',11,width=150)
        if a.loading is not None:
            txt(x+194,y+56,f'{a.loading}%',12,tint,True,True,'e')
            box(x+8,y+70,186,5,EDGE[k])
            box(x+8,y+70,round(186*a.loading/100),5,tint)
            continue
        if len(limits)<2:
            val=a.sums[k]['today']
            txt(x+8,y+73,'今日用量',11)
            txt(x+194,y+73,short(val) if val else '暂无记录',12,tint,True,align='e')
    def head(k,warn=False,tag=''):
        x,y,w,h=CARDS[k]
        word,color,speaking=status(k)
        panel(x,y,w,h,'#422738' if warn else SURFACE[k])
        box(x+4,y,w-8,2,'#ff9886' if warn else ACCENT[k])
        frame(k,speaking)
        txt(x+56,y+17,NAMES[k],14,ACCENT[k],True)
        if tag:txt(x+98,y+17,tag,11,DIM)
        return x,y,word,color
    # 秘书的卡片只显示实时提醒，历史确认次数不代表现在还需要处理。
    d=a.data['muse']
    pending=[k for k in ORDER if a.data[k]['state']=='waiting']
    warn=bool(pending or a.zero)
    x,y,word,color=head('muse',warn,'秘书')
    link='#ffb08f' if warn else ACCENT['muse']
    team=a.team.badge if a.team and not warn else ''
    txt(x+194,y+17,word if word in ('预览','离线客串') else (team or d['connection']),11,color,True,align='e',width=66)
    txt(x+56,y+36,action('muse') if warn else a.budget.brief(),12,GOLD if a.budget.warning() else TEXT,width=138)
    hint,detail=a.agenda.headline(now,a.settings.get('private',False))
    if a.zero:
        hint,detail='Codex 周额度用完','请暂停并交接，重置后继续'
    elif pending:
        hint='待处理  ·  '+'、'.join(NAMES[k] for k in pending)
        detail='请回到 '+NAMES[pending[0]]+' 处理当前请求'
    elif hint=='Notion':
        hint='日程手账'
    txt(x+8,y+56,hint,11,link,True,width=136)
    txt(x+194,y+56,'去处理 ›' if pending and not a.zero else '手账 ›',11,link,True,align='e')
    txt(x+8,y+73,detail,11,TEXT,width=186)
