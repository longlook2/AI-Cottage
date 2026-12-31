"""窗景：每个城市有自己的天际线。背景按天气重画，小船、列车和降水单独移动。"""
from src.art import skyline
from src.art.art import Pixels, rgba

def blend(a,b,f):
    return "#%02x%02x%02x" % tuple(round(x+(y-x)*f) for x,y in zip(rgba(a)[:3],rgba(b)[:3]))

def harbour(width, height, sky, weather):
    p = Pixels(width, height)
    R = p.rect
    night = sky == 'night'
    top, low, water, ink, side, glass, glint, lights = {
        'night': ('#141831','#655078','#1b2943','#181b32','#292b4a','#384564','#6789ab','#ffcc84'),
        'dusk':  ('#654f87','#ffb476','#57496a','#332c4a','#51435e','#6f6383','#b593a3','#ffdf96'),
        'day':   ('#6da6c7','#fce2c4','#477f99','#253854','#3d5a75','#577c97','#9bccdc','#ffecbb')
    }[sky]
    grey = {'rain':.52,'storm':.67,'snow':.42,'fog':.73,'cloud':.27}.get(weather,0)
    low = blend(low, '#434d6a' if night else '#acb8c4',grey)
    top = blend(top, '#202941' if night else '#65778c',grey)
    bank = height * 4 // 5
    for y in range(height):
        R(0,y,width,1,blend(top,low,(y/bank)**1.5) if y < bank else blend(water,ink,(y-bank)/(height-bank)),)
    if weather in ("clear","unknown") and night:
        for j in range(width//6):
            R(j*137%width,(j*43+7)%max(2,bank-10),1,1,'#eae6cd')
    x, y = width//2 - bank*2, max(3,bank//5)
    if weather in ('clear','unknown'):
        for dy, sz in enumerate([4,6,8,8,8,8,6,4]):
            R(x-sz//2,y+dy,sz,1,'#fff1c6')
        if night:
            R(x-4,y+1,4,5,blend(top,low,.14))
    for i in range(22):
        x, y = (i*97+12)%width, 3+i*53%max(5,bank//2)
        length = 8+i*9%29
        tone = (('#9fa0c7' if night else '#fce8d0') if weather not in ('storm','rain') else '#363d54')
        R(x,y,length,1,tone+"38")
        R(x+4,y-2,length//2,2,tone+"26")
        if grey:
            R(x-3,y+2,length+8,2,tone+"29")
    # 对岸的平顶办公楼、远处天际线
    for layer in range(2):
        for i,x in enumerate(range(-4+layer*3,width,9)):
            tall = 4 + ((i*23 + layer*31) % max(3,bank//3))
            c = blend(ink,low,.48-layer*.23)
            R(x,bank-tall,10,tall,c)
            if i%4==0:
                R(x+3,bank-tall-3,1,3,c)
            for j in range(3):
                R(x+1+j*3, bank-tall+2+j%2,2,1,glint)
    center = width//2
    def tower(cx, tall, w, style=""):
        x = center + round(cx*bank/40)-w//2
        y = bank - round(tall*bank/40)
        R(x,y,w,bank-y,side)
        R(x,y,w//3,bank-y,ink)
        R(x+w//3,y,w-w//3,bank-y,glass)
        R(x+w-2,y,2,bank-y,side)
        for j in range(y+2,bank-1,3):
            R(x,j,w,1,ink)
            for dx in range(1,w-2,3):
                v = (dx*37+j*19+x*3+dx*j)%17
                if v < (6 if night else 2):
                    R(x+dx,j-1,2,1,lights)
                elif v < 11:
                    R(x+dx,j-1,2,1,glint)
        R(x+w//3,y,1,bank-y,glint)
        if style=="pyramid":
            for i in range(w//2):
                R(x+i, y-i-1,w-i*2,1,side)
                R(x+w//2,y-i-1,w//2-i,1,glint)
            R(x+w//2-1,y-w//2-2,2,2,'#ff7166')
            R(x,y,w,1,lights)
        elif style=='diamond':
            for i in range(bank-y):
                for k in range(2):
                    R(x+2+(i*(1 if k else -1))%(w-4),y+i,1,1,glint)
        elif style=='steps':
            R(x+2,y-2,w-4,2,side)
            R(x+4,y-3,w-8,1,glint)
        else:
            R(x,y,w,1,glint)
            R(x+2,y+1,3,1,'#ff7b70')
    if skyline.CITY not in skyline.PLAN:  # 伦敦
        tower(-108,18,12)
        tower(-63,31,13,'diamond')
        tower(-45,22,17)
        tower(40,26,15,'steps')
        tower(60,19,22)
        tower(81,24,10,'diamond')
        tower(-21,30,17,'steps')
        tower(20,27,17)
        tower(0,29,16,'pyramid')
        tower(-78,12,13)
        tower(31,14,20)
        tower(102,17,10)
    else:
        tones = skyline.Tones(ink,side,glass,glint,lights,night)
        for shape, cx, tall, w in skyline.PLAN[skyline.CITY][0]:
            if callable(shape):
                shape(R,center+round(cx*bank/40),bank-4,max(4,round(tall*bank/40)-4),w,tones)  # 高架桥挡住的一截不画
            else:
                tower(cx,tall,w,shape)
    # 河岸灯、栈桥和水里断续的倒影
    R(0,bank-2,width,2,ink)
    for x in range(0,width,4):
        col = lights if x%12 else '#ff9975'
        R(x,bank-2,2,1,col)
        for n in range(1+(x*5)%max(1,height-bank-1)):
            if (x*n+23*n)%7<3:
                R(x+(n*7+x)%3-1,bank+n,2+n%3,1,col+("69" if n<3 else "3b"))
    for i in range(50):
        R(i*113%width,bank+((i*31+3)%max(1,height-bank)),5+i%9,1,glint+'60')
    R(0,bank-6,width,2,ink)
    R(0,bank-6,width,1,side)
    for x in range(4,width,18):
        R(x,bank-5,3,6,ink)
        R(x-1,bank-4,5,1,ink)
    if weather == 'fog':
        for y in range(bank):
            R(0,y,width,1,'#c7cdd8'+f'{int(145*y/bank):02x}')
    return p


def train():
    p = Pixels(49,6)
    body, roof = skyline.PLAN[skyline.CITY][1] if skyline.CITY in skyline.PLAN else ('#a83448','#f26455')
    for x in (0,16,32):
        p.rect(x,1,16,4,body)
        p.rect(x+1,0,14,1,roof)
        p.rect(x+1,1,14,3,'#e2dacb')
        for t in range(2,15,3):
            p.rect(x+t,1,2,2,'#355173')
        p.rect(x+1,5,13,1,'#161528')
    p.rect(47,3,2,1,'#ffefa3')
    return p


def ferry(t):
    p = Pixels(28,10)
    R = p.rect
    R(2,5,23,1,'#ffedd6'), R(4,6,20,2,'#b7504a'), R(7,7,17,1,'#283954')
    R(8,2,12,3,'#e1d6c5'), R(9,1,9,1,'#faf1dc')
    for x in (9,12,15,18):
        R(x,3,2,2,'#446584')
    R(22,1,1,4,'#dfba83'), R(22,1,3,1,'#ea6657')
    R(3,8,14,1,'#7ab4c7'), R(20+t%3,8,6,1,'#99d5dc'), R(6+t%2,9,3,1,'#ece2cb')
    return p


class Vista:
    def __init__(self, canvas, w, h, zoom):
        self.cv, self.w, self.h, self.z = canvas, w, h, zoom
        self.key, self.photos, self.streaks = None, {}, []
        self.u, self.v = (w+zoom-1)//zoom,(h+zoom-1)//zoom

    def add(self, label, p, x=0, y=0):
        import tkinter as tk
        photo = tk.PhotoImage(data=p.png(),format="png")
        if self.z>1:
            photo=photo.zoom(self.z)
        self.photos[label] = photo
        self.cv.create_image(x,y,image=photo,tags='scene',anchor='nw')
        return self.cv.find_all()[-1]

    def render(self, sky, weather, now, still):
        cv, w, h, z = self.cv,self.w,self.h,self.z
        t = 37 if still else now
        if self.key != (sky,weather,skyline.CITY):
            cv.delete("scene")
            self.key = sky,weather,skyline.CITY
            self.photos.clear()
            self.add('view',harbour(self.u,self.v,sky,weather))
            self.rail = self.add('train',train())
            self.boat = [self.add('ferry'+str(i),ferry(i)) for i in range(3)]
            self.streaks = []
            if weather in ('rain','storm','snow'):
                for i in range(self.u//3):
                    self.streaks.append(cv.create_line(0,0,0,0,fill=("#f8f7e7" if weather=='snow' else '#aac5db'),width=1 if weather!='snow' else z,tags='scene'))
            shade = Pixels(self.u,self.v)
            for x in range(self.u):
                frac = min(x,self.u-1-x)/self.u
                a = max(0,min(233,round((.37-frac)*1260)))
                if a:
                    shade.rect(x,0,1,self.v,"#110f20"+f'{a:02x}')
            self.add("shade",shade)
            cv.tag_raise("info")
        bank=self.v*4//5
        cv.coords(self.rail, round(t*13%(self.u+95)-50)*z, (bank-12)*z)
        for i,item in enumerate(self.boat):
            cv.coords(item, round(self.u+15-(t*6)%(self.u+54))*z if int(t*3)%3==i else -100*z, (bank-3+int(t*1.4)%2)*z)
        snow=weather=='snow'
        for i,it in enumerate(self.streaks):
            y = int(t*(6+i%4 if snow else 42+i%11)+i*31)%self.v
            x = (i*137 + (int(t*3) if snow else -y//2))%self.u
            cv.coords(it,x*z,y*z,(x if snow else x-1)*z,(y+(1 if snow else 3))*z)
