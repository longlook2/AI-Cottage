"""双人接星星、合照相机与敲门小动画。"""
from src.art.art import Pixels,LOOK
import math

def film(f):
    """没有连载时放的 96 帧小电影，云海升空、掠过环星、降落到亮灯的港湾。"""
    p=Pixels(50,34)
    r=p.rect
    r(4,31,42,2,'#23192966')
    r(20,27,10,5,'#281d32')
    r(13,30,24,2,'#49354b')
    r(1,0,48,29,'#72506a')
    r(0,1,50,27,'#221b33')
    r(2,2,46,24,'#0d1125')
    r(43,27,3,1,'#81f2c2')
    sky=('#151a42','#262054','#463673','#855084','#ed8578') if f<30 or f>=65 else ('#0f1234','#161947','#211f58','#2a2360','#393071')
    for i,c in enumerate(sky):r(2,3+i*4,46,4,c)
    r(2,23,46,2,sky[-1])
    for i in range(19):
        x=4+(i*17-f//3)%42
        y=4+(i*7)%16
        r(x,y,1,1,'#ffe9bd' if i%3 else '#8c9bff')
        if (i+f)%23==0:
            r(x-1,y,3,1,'#ffd893')
            r(x,y-1,1,3,'#fffadc')
    if 30<=f<65:
        # 行星自屏幕右端缓慢移过，光环从背后穿向前景。
        x=39-(f-30)//2
        for i in range(-8,9):
            y=11-round(i*.31)
            if 2<=x+i<48:r(x+i,y-2,1,1,'#a886cb')
        for i in range(-6,7):
            w=round(math.sqrt(40-i*i))
            r(x-w,11+i,2*w,1,'#f3a376' if i<0 else '#df6e77')
            r(x-w,11+i,w//2,1,'#febf7c')
        for i in range(-8,9):
            y=11-round(i*.31)
            if 2<=x+i<48:r(x+i,y+1,1,1,'#fff0bb')
    else:
        for i in range(8):
            x=2+6*i
            y=18+(i*3+f//4)%4
            r(x,y,min(6,48-x),25-y,'#764974')
        if f>=65:
            r(2,21,46,4,'#31406a')
            for i in range(7):
                x=3+i*6
                y=12+i*7%6
                r(x,y,5,10-(y-12),'#232741')
                for j in range(2):
                    c='#ffcf72' if f>=76+i*2 else '#4f5678'
                    r(x+1+j*2,y+2,1,2,c)
                    r(x+j*2+f%2,22+j*2,2,1,c)
        else:
            for i in range(7):
                x=2+i*6
                y=20+(i+f//3)%3
                r(x,y,6,25-y,'#f39189')
                r(x+1,y-1,4,2,'#ffd9b3')
    if f<30:x,y=9+f,18-f//2
    elif f<65:x,y=8+(f-30),18+round(math.sin(f*.24)*2)
    else:x,y=8+(f-65)//2,6+min(11,(f-65)//2)
    if f<88:
        r(x-5,y,5,1,'#ee7957')
        r(x-4-f%2,y,3,1,'#ffd16d')
    r(x-3,y-2,3,5,'#d15363')
    r(x-2,y-1,5,3,'#f8e8ce')
    r(x+3,y,1,1,'#f7bd91')
    r(x,y-1,2,2,'#67cdd9')
    return p

def table(kind,f):
    p=Pixels(50,28)
    r=p.rect
    for x in (5,41):r(x,18,4,9,'#51303c')
    r(1,2,48,21,'#58303a')
    r(0,1,50,19,'#b47159')
    r(2,0,46,19,'#d0996c')
    if kind=='puzzle':
        r(8,1,33,17,'#754a53')
        for i in range(16):
            x=9+((i*7)%4)*8
            y=2+((i*7)%16//4)*4
            if i>f:continue
            c=('#515993','#9b87c1','#fdbe82','#579897')[(y-2)//4]
            r(x,y,7,3,c)
            r(x+2,y+1,2,3,c)
            r(x+7,y+1,1,1,c)
        if f>=15:
            r(23,6,5,5,'#ffd873')
            r(19,12,13,2,'#854646')
            r(21,14,9,1,'#613546')
        else:r(42,5+f%5,5,4,'#8cb9bf')
    else:
        r(8,3,36,16,'#945650')
        r(7,2,36,15,'#fff3d4')
        r(24,2,1,15,'#e8c2a9')
        for j in range(min(5,1+f//2)):r(10,4+j*2,10-j%3,1,'#ad7273')
        if f>6:
            r(29,6,9,7,'#ec9858')
            r(29,4,2,3,'#ec9858')
            r(36,4,2,3,'#ec9858')
        if f>9:
            for x in (31,35):r(x,8,1,2,'#362343')
            r(33,10,1,1,'#f9dcb4')
        if f>=14:
            for i,c in enumerate(('#4e938e','#9b68a4')):r(12+i*4,14,3,1,c)
        for i in range(9):r(37+i,13-i+f%2,2,2,'#49869a')
    return p

def prop(kind,frame,cast):
    if kind=='movie':
        if not isinstance(frame,tuple):return film(frame)
        from src.art import theatre_art  # 放映时才加载
        return theatre_art.tv(*frame)
    if kind in ('card','puzzle'):return table(kind,frame)
    if kind=='knock':
        p=Pixels(15,13)
        for i in range(3):
            p.rect(i*4,6-i*2-frame,2,4,"#ffd27f")
        return p
    if kind=='camera':
        p=Pixels(24,14)
        r=p.rect
        for j in range(6):
            r(9-j,8+j,2,1,"#271d29")
            r(14+j,8+j,2,1,"#271d29")
        r(5,3,14,6,"#362e48"); r(8,1,6,3,"#45394a")
        r(10,4,5,4,"#94b9d4");r(11,5,3,2,"#1d243b")
        r(16,4,2,1,"#ff7d73")
        if frame==7:
            for x,y in ((1,3),(18,1),(14,7)):
                r(x,y+1,5,2,"#ffde90");r(x+2,y,1,4,"#fffbe6")
        return p
    p=Pixels(46,31)
    r=p.rect
    ink,cream,gold="#21182b","#fff0ce","#ffca58"
    r(5,28,36,2,"#110e1f55")
    r(17,24,12,4,ink);r(12,27,22,2,"#473749")
    r(1,0,44,26,"#664c57");r(0,1,46,24,ink)
    r(2,2,42,21,"#142039")
    for i in range(10):
        r(3+i*17%39,8+i*3%10,1,1,"#667ca5")
    turn,sub=divmod(frame,10)
    # 三人局各自守一条轨道，挡板颜色沿用座位上角色的衣服。
    trio=len(cast)>=3
    lanes=(8,18,28,38) if len(cast)==4 else (10,23,36)
    players=(0,1,2,0,1) if trio else (0,1,0,1,0)
    if len(cast)==4:players=(0,1,2,3,0)
    for j in range(5):
        x=9+j*6
        clr=gold if j<turn else "#544b64"
        r(x,4,4,2,clr);r(x+1,3,2,4,clr)
    for j,name in enumerate(cast):
        if trio:
            x=lanes[j]
            r(x-4,22,8,1,LOOK[name]['shirt'])
            if j<len(cast)-1:
                for y in (9,12,15,18):r((x+lanes[j+1])//2,y,1,1,"#41517a")
        else:r(3+j*36,3,4,3,LOOK[name]['shirt'])
    if turn<5:
        lead=players[turn]
        target=lanes[lead] if len(cast)==4 else ((8,25,37,12,21) if trio else (9,34,16,29,19))[turn]
        for j,name in enumerate(cast):
            initial=lanes[j] if trio else (13,32)[j]
            pos=round(initial+(target-initial)*min(1,sub/6)) if j==lead else initial+sub%3-1
            r(pos-4,19,9,2,LOOK[name]["shirt"]);r(pos-3,19,7,1,cream)
        x=round(target+(-1 if lead==0 else 1)*(3-min(8,sub)*.375)) if trio else round((target-5+sub*.59) if not lead else (target+5-sub*.59))
        y=7+min(sub,8)*1.14
        r(x-2,y,5,1,gold);r(x,y-2,1,5,gold);r(x-1,y-1,3,3,cream)
        if sub>7:
            for dx in (-6,5): r(target+dx,15,2,2,gold)
    else:
        for j in range(5):
            r(17+j//2,9+j,12-j//2*2,1,gold)
        r(14,9,3,5,cream);r(29,9,3,5,cream)
        r(16,13,4,2,gold);r(26,13,4,2,gold)
        r(21,14,4,4,gold);r(18,18,10,2,cream)
        for j in range(6):
            r(5+(j*7)%36,8+(sub+j*3)%12,1,2,("#fd7484","#87ddcf")[j%2])
    r(40,24,2,1,"#8cf1bd")
    return p
