"""小屋里的所有图：房间、小人、猫、屏幕、气泡。全部用代码画成像素，没有图片素材。"""
import math
from src.life import decor
from src.residents import motion
from src.art import skyline
import struct
import zlib

W, H = 426, 176
DOOR_Y = 110
# 左右双人工作室、中庭、下层双卧和临水露台。横向通行带在两排房间之间。
ROOMS = {
    'study':dict(x=5,w=53,door=31,aisle=101),
    'studio':dict(x=62,w=53,door=88,aisle=101),
    'lounge':dict(x=120,w=187,door=213,aisle=104),
    'office':dict(x=312,w=52,door=338,aisle=101),
    'annex':dict(x=368,w=53,door=394,aisle=101),
    'bed':dict(x=5,w=102,door=56,aisle=135,lower=True),
    'deck':dict(x=112,w=202,door=213,aisle=139,lower=True),
    'east':dict(x=319,w=102,door=370,aisle=135,lower=True)}
LOOK = {
    'claude':dict(room="study",desk=31, bed=10, sofa=202, wait=77, lane=119, shelf=65, hair='#5a3a35',
                  shirt='#d97757',shade='#ac4935',light='#ffad7e',quilt=('#ac555f','#ed9081','#854754'),
                  walls=('#83494a','#8f6251','#994e51','#f3b181')),
    'gpt':dict(room="studio",desk=88, bed=67, sofa=224, wait=104, lane=126, shelf=91, hair='#2f3550',
               shirt='#10a37f',shade='#076453',light='#62d9b6',quilt=('#317670','#79d0ae','#2a585a'),
               walls=('#32595d','#80604e','#316362','#83d6b0')),
    'muse':dict(room="office",desk=332, bed=324, sofa=180, wait=314, lane=120, shelf=65, hair='#192f61',
                shirt='#0866ff',shade='#1447ac',light='#56c9ff',quilt=('#2f61ab','#80bfff','#274a85'),
                walls=('#33507f','#6a5b68','#2b5294','#8bc3f7')),
    'gemini':dict(room="annex",desk=394, bed=381, sofa=246, wait=367, lane=126, shelf=91, hair='#372c68',
                  shirt='#9981f5',shade='#624cbc',light='#d3b3ff',quilt=('#6b56a6','#c4aefa','#514183'),
                  walls=('#4b4375','#64526a','#51458c','#bda8ef'))}  # walls 依次是墙面、地板、地毯和镶边
SKIN, INK, PAPER, DARK = "#f3cdb0", "#2b1d22", "#f3e9e4", "#141022"
UNLIT = "#18162c"  # 没开灯的书房罩着这层颜色


def rgba(color, known={}):
    if color not in known:
        known[color] = tuple(int(color[i:i + 2], 16) for i in range(1, len(color), 2)) + (255,) * (len(color) == 7)
    return known[color]


def mix(c, a, known={}):
    """一个颜色通道叠上 c（不透明度 a）以后的对照表。"""
    if (c, a) not in known:
        known[c, a] = bytes((d * (255 - a) + c * a) // 255 for d in range(256))
    return known[c, a]


class Pixels:
    """一小块像素画布。"""

    def __init__(self, w, h, fill=None):
        self.w, self.h, self.buf = w, h, bytearray(w * h * 4)
        if fill:
            self.rect(0, 0, w, h, fill)

    def rect(self, x, y, w, h, color):
        x, y = round(x), round(y)
        x0, x1, y0, y1 = max(0, x), min(self.w, x + w), max(0, y), min(self.h, y + h)
        if x0 >= x1:
            return
        r, g, b, a = rgba(color)
        n, row = (x1 - x0) * 4, bytes((r, g, b, a)) * (x1 - x0)
        for j in range(y0, y1):
            o = (j * self.w + x0) * 4
            if a == 255 or not self.buf[o + 3]:
                self.buf[o:o + n] = row
            else:
                for i, c in enumerate((r, g, b)):
                    part = slice(o + i, o + n, 4)
                    self.buf[part] = self.buf[part].translate(mix(c, a))

    def dim(self, a, color=DARK):
        """整张压暗，用在关了灯的房间里。"""
        for i, c in enumerate(rgba(color)[:3]):
            self.buf[i::4] = self.buf[i::4].translate(mix(c, a))
        return self

    def png(self):
        n = self.w * 4
        raw = b"".join(b"\0" + self.buf[i:i + n] for i in range(0, len(self.buf), n))

        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        head = struct.pack(">IIBBBBB", self.w, self.h, 8, 6, 0, 0, 0)
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw, 1)) + chunk(b"IEND", b"")


# ---------- 房间 ----------

# 九格高的桌面摆件。主色、暗面和高光跟着住户的衣服走。
KEEPSAKES = {
    "claude": (  # 白耳尖小狐狸
        "S.....S.", "SW...WS.", "SOOOOOS.", "OLLOOOO.", "W#OOO#W.", ".WW#WW.W", "..OWO..W", ".SOWOOSS", ".##SS##."),
    "gpt": (  # 天线机器人
        "...Y....", "...S....", ".LLLLLL.", "LOOOOOOS", "O######S", "O#W##W#S", ".SSSSSS.", "..OYYO..", ".SS..SS."),
    "muse": (  # 画笔和铅笔
        "....R...", ".B..R..Y", ".B..W.Y.", "..W.S.Y.", "..Y.SW..", ".LLLLLL.", ".OLOOOS.", ".OLOYOS.", "..SSSS.."),
    "gemini": (  # 土星仪
        "...LL...", "..LLOO..", ".LOOOOSY", ".LOOOYY.", ".OSYYYS.", "YYYSSS..", "...SS...", "...Y....", "..###..."),
}


# 摆件动起来的几格，只写和原样不同的行。第 0 格就是原样。
MOVES = {
    "claude": ({5: ".WW#WW..W"},  # 尾巴尖往外甩
               {5: ".WW#WW..", 6: "..OWO.WW"}),  # 往里收
    "gpt": ({5: "O######S"},),  # 眨眼
    "muse": ({0: ".....R..", 1: "..B.R..Y", 2: ".B..W..Y"},  # 笔往右歪
             {0: "...R....", 1: "B...R.Y.", 2: ".B..W.Y."}),  # 往左歪
    "gemini": ({5: "WWYSSS.."},  # 亮点沿着环走，后面拖一小段暗的
               {4: ".OSWYYS.", 5: "DDWSSS.."},
               {4: ".OSDWWS.", 5: "YYDSSS.."},
               {3: ".LOOOWW.", 4: ".OSYDDS."},
               {2: ".LOOOOSW", 3: ".LOOODD."}),
}


def desk_keepsake(R, who, desk, frame=0):
    look = LOOK[who]
    colours = {"O": look["shirt"], "S": look["shade"], "L": look["light"],
               "W": "#fff2d9", "#": "#241a33", "Y": "#ffdc71", "R": "#ee4562", "B": "#26f3d7", "D": "#b9772f"}
    if who == "claude":  # 橙色木桌上加深狐狸的轮廓
        colours.update(O="#f36925", S="#883023")
    x = desk + (10 if who == "muse" else 12)
    moved = MOVES[who][frame - 1] if frame else {}
    for y, row in enumerate(KEEPSAKES[who]):
        for i, mark in enumerate(moved.get(y, row)):
            if mark != ".":
                R(x+i, y+53, 1, 1, colours[mark])


def keepsake_x(who):
    return LOOK[who]["desk"] + 10


def keepsake(who, frame=0, dark=False):
    """单独一件摆件，贴在底图上。没开灯的房间里跟着暗下来。"""
    p = Pixels(11, 9)
    desk_keepsake(lambda x, y, w, h, c: p.rect(x, y - 53, w, h, c), who, -10, frame)
    return p.dim(0x40, UNLIT) if dark else p


def desk_chair(R, x, y, width, look):
    """空座和坐下时共用椅背，坐下时收窄以露出手臂。"""
    left = x - width // 2
    R(x-2, y+7, 4, 3, "#241d2e")
    R(x-4, y+9, 8, 1, "#30283c")
    R(left, y+1, width, 6, "#241d2e")
    R(left+1, y, width-2, 6, look["shade"])
    R(left+1, y+1, width-2, 3, look["shirt"])
    R(left+2, y, width-4, 1, look["light"])
    R(left+2, y+4, width-4, 1, "#17122b55")


def keyboard(R, x, look, active):
    """随座位状态重画，不另开动画计时器。"""
    R(x-9, 57, 18, 4, "#252037")
    if active:
        R(x-10, 56, 20, 6, look["shirt"] + "35")
        R(x-9, 61, 18, 1, look["shirt"])
    for dx in range(-7, 8, 2):
        R(x+dx, 58, 1, 1, look["light"] if active else "#aa9ca6")
        R(x+dx, 59, 1, 1, look["shirt"] if active else "#756979")
    R(x-7, 60, 14, 1, look["light"] if active else look["shade"])


def paint(lit, asleep, seated, sky, term, fest, layout=decor.DEFAULT, keepsakes=True):
    """画整间屋子。只有灯、床、座位、天色、学期阶段变了才重画一次。keepsakes=False 时空出桌面摆件，留给会动的那几张小图。"""
    p = Pixels(W, H, "#4a3a3f")
    R = p.rect
    basewood,seam,mat,border,arm,back,cushion,shine,curtain=decor.THEMES[layout[0]]
    def ornament(i):
        decor.draw(p,layout[i+1],*decor.SLOTS[i])

    def floor(x, y, w, h, a, b, plank):
        R(x, y, w, h, a)
        for j in range(0, h, 8):
            t = min(8, h - j)
            R(x, y + j, w, 1, b)
            for i in range(j // 8 % 2 * 14 + 6 if plank else 0, w, 28 if plank else 8):
                R(x + i, y + j, 1, t, b)

    wood,trim,amber,wall='#402f40','#9b6456','#ffd491','#30283d'
    def plank(x,y,w,h,base,seam):
        floor(x,y,w,h,base,seam,True)
        for i in range(2,h,8):
            R(x,y+i,w,1,'#ffd1980a')
    def plant(x,y):
        R(x-1,y+13,15,2,'#27193455')
        R(x+2,y+6,9,7,'#b76852'),R(x+3,y+6,4,6,'#e79663')
        R(x+1,y+5,11,2,'#f9b476')
        for u,v,c in [(0,1,'#397069'),(4,-4,'#57a880'),(9,-1,'#377262'),(2,-2,'#8dc786'),(7,1,'#65ae81')]:
            R(x+u,y+v,4,5,c)
    def rug(x,y,w,h,a,b,c):
        R(x+2,y+2,w,h,'#20163244')
        R(x,y,w,h,a),R(x+2,y+2,w-4,h-4,b),R(x+3,y+3,w-6,h-6,a)
        for j in (y+5,y+h-6):
            for i in range(x+6,x+w-5,6):R(i,j,2,1,c)
        for j in range(y+3,y+h-2,4):
            R(x-1,j,1,2,b),R(x+w,j,1,2,b)
    def lamp(x,y):
        for q in (12,9,6):
            R(x-q,y-q+4,2*q,2*q,'#ffb45010')
        R(x,1,1,y,wood),R(x-3,y,7,2,'#ef925c'),R(x-5,y+2,11,2,amber),R(x-2,y+4,5,2,'#fff3bb')
        for j in range(6):R(x-5-j,y+6+2*j,11+2*j,2,'#ffe38818')
    def star(x,y,c):
        R(x-2,y,5,1,c),R(x,y-2,1,5,c)
    def frame(x,y,w,h,c,edge=wood):
        R(x,y,w,h,edge),R(x+1,y+1,w-2,h-2,c)
    R(0,0,W,H,wall)
    # 玻璃中庭俯看金丝雀码头
    plank(120,26,187,84,basewood,seam)
    R(120,0,187,26,'#76454a')
    glass={'day':'#71bcd6','night':'#232953','dusk':'#ae6b96'}[sky]
    frame(137,1,152,25,glass)
    for x in range(140,284,7):
        height=4+(x*29)%12
        R(x,24-height,6,height,'#3a506e')
        for j in range(25-height,23,3):
            R(x+1,j,1,1,amber),R(x+4,j,1,1,'#8dccf7')
    if skyline.CITY in skyline.PLAN:  # 别的城市，窗外站着两座地标
        tones=skyline.Tones('#2c3f5c','#40597a','#6b90ad','#b8d6e6','#ffd491',sky=='night') if sky!='night' else skyline.Tones('#181b32','#2f3354','#445277','#8dccf7','#ffd491',True)
        for shape,x in zip(skyline.PLAN[skyline.CITY][2],(188,245)):
            shape(R,x,24,19,20 if shape in skyline.WIDE else 9,tones)
    for x in range(137,290,19):R(x,1,2,24,wood)
    R(137,24,153,2,'#d89266')
    for x in (138,280):
        for j in range(4):R(x+j*2,1,2,22-j*2,(arm,curtain)[j%2])
    if term=='假期':  # 窗上挂一条灯串
        for i in range(67):
            x=146+i*2
            y=2+round(4*(1-((i%17-8)/8.5)**2))
            R(x,y,2,1,'#4a2f3f')
            if i%4==2:R(x-1,y+1,3,3,('#ffe08a','#ff9c8a','#9fe6c4','#9fd4ff')[i//4%4]+'55'),R(x,y+1,1,2,('#ffe08a','#ff8f7d','#8fe0b8','#8fcbff')[i//4%4])
    # 三间等大的书房和秘书室。
    for who,k in LOOK.items():
        name=k['room']
        room=ROOMS[name]
        x,w,d=room['x'],room['w'],k['desk']
        panel,base,carpet,edge=k['walls']
        R(x,0,w,31,panel)
        for i in range(0,w,6):R(x+i,1,1,29,'#1c223526')
        R(x,29,w,3,wood)
        plank(x,32,w,78,base,'#50343d55')
        rug(x+4,70,w-8,31,carpet,edge,'#ffe7ac')
        if who in ('claude','gpt'):
            ornament(0 if who=='claude' else 1)
            frame(x+21,13,29,15,wood)
            for i,c in enumerate([edge,amber,'#98ba9b','#af8ebb','#f4e2c2','#d97662']):
                R(x+23+4*i,15+i%3,3,11-i%3,c)
                R(x+23+4*i,20,3,1,'#fff2c888')
            R(x+20,27,31,2,trim)
            lamp(x+17,15)
        elif who=='muse':
            frame(315,12,19,16,'#fff1cb')
            R(316,13,17,3,'#ed8571')
            for j in range(3):
                for i in range(5):R(318+i*3,18+j*3,2,2,carpet if i!=4 else '#d96c56')
            if term=='开课周':  # 月历上圈出这一周的第一天
                R(320,20,4,4,'#d8333f'),R(321,21,2,2,'#fff1cb')
            frame(337,12,23,16,'#ae6e56')
            for i,c in enumerate([amber,'#92deca','#f7c3cc']):
                R(339+i*6,15+i%2,5,7,c),R(341+i*6,14+i%2,1,2,wood)
            if term=='截止周':
                R(339,14,7,8,'#5c2a3c'),R(338,13,7,8,'#e8404a'),R(339,15,5,1,'#ffd9cf'),R(339,17,4,1,'#ffd9cf'),R(341,12,2,2,'#fff4cf')
            frame(350,40,12,36,wood)
            for j in range(3):
                R(351,42+j*11,10,9,'#95615b'),R(354,45+j*11,4,2,amber)
            R(351,37,10,3,'#fff4cf')
            R(352,35,8,2,'#4a3143')
        else:
            frame(x+21,12,29,16,'#232647')
            for i in range(14):R(x+23+i*13%25,14+i*7%12,1,1,'#758bd7')
            for i in range(19):R(x+26+i,17+min(i,18-i)//2,1,1,'#7c92cd')
            for a,b in [(x+26,17),(x+35,22),(x+44,17)]:star(a,b,'#ffe5a0')
            # 架子上一台星球仪，和两边书房的盆栽对着摆
            R(x+3,28,13,2,wood),R(x+7,26,5,2,trim),R(x+9,24,1,2,amber)
            R(x+4,16,9,7,'#7d8ff0'),R(x+5,15,7,9,'#7d8ff0'),R(x+5,16,4,3,'#c3ceff'),R(x+6,22,6,2,'#5461b8')
            for a,b in ((1,21),(4,20),(7,19),(10,18),(13,17)):R(x+a,b,3,1,'#ffe5a0')
            R(x+20,28,31,1,trim)
            lamp(x+17,15)
        half=17 if who=='muse' else 22
        R(d-half,56,2*half,18,'#231a3359')
        frame(d-half,49,2*half,20,'#905443')
        R(d-half+1,50,2*half-2,13,'#d28b60'),R(d-half+1,50,2*half-2,2,'#f3b579')
        R(d-10,64,20,5,wood)
        R(d-2,53,4,3,wood),R(d-6,55,12,1,wood)
        if half>14:
            R(d-15,54,4,6,k['shirt']),R(d-11,55,1,3,k['shirt'])
            R(d-15,54,4,1,'#694130')
            if half>18:
                R(d-half+2,54,5,6,'#ffedc1'),R(d-half+3,56,3,1,trim)
        if term=='开课周' and half>18:  # 一叠新书，还没翻开过
            for i,(c,n) in enumerate((('#4d7fb0',9),('#e8b75c',8),('#5aa07a',9),('#d56a5f',7),('#8a6fc0',8))):
                R(d-22,48-2*i,n,2,c),R(d-22,48-2*i,1,2,'#fff2dd'),R(d-22+n-2,48-2*i,1,2,'#ffffff55')
        elif term=='截止周':  # 显示器边上贴满便签，咖啡续上了
            side = DISPLAYS[who][0] // 2
            for u,v,c in ((d-side-5,35,'#ffe07a'),(d-side-6,42,'#ff9fa8'),(d+side,36,'#9fe6c4')):
                R(u+1,v+1,5,5,'#20163266'),R(u,v,5,5,c),R(u+1,v+2,3,1,'#7a5560')
            R(d+half-8,47,5,6,'#fff5da'),R(d+half-8,47,5,1,'#674031'),R(d+half-3,48,1,3,'#fff5da')
            R(d+half-7,43,1,2,'#fff3d688'),R(d+half-5,44,1,2,'#fff3d688')
        if who not in seated:
            desk_chair(R, d, 81, 14, k)
        else:
            # 侧光贴着各自屏幕，夜里光落在键盘和桌边。只随底图重绘。
            sw, sh = DISPLAYS[who]
            for pad in (5, 3, 1):
                R(d-sw//2-pad, 53-sh-pad, sw+pad*2, sh+pad+2, edge+('16' if sky=='night' else '0a'))
            for row in range(4):
                span = min(half-2, sw//2+row)
                R(d-span, 53+row*2, span*2, 2, edge+('32','24','19','10')[row])
        keyboard(R, d, k, who in seated)
        if half < 19:  # 小桌右侧加一块窄托板
            R(d+10, 61, 9, 3, wood)
            R(d+10, 61, 9, 1, trim)
        if keepsakes:desk_keepsake(R, who, d)
        if name not in lit:R(x,0,w,106,UNLIT+'40')
        for a in (x,room['door']+10):
            R(a,107,(room['door']-10 if a==x else x+w)-a,4,wood)
            R(a,107,(room['door']-10 if a==x else x+w)-a,1,edge)
    # 中央放映厅，四张单独的坐垫和织毯
    rug(158,56,110,49,mat,border,'#e6cb96')
    for x in (169,257):star(x,80,'#8eb693')
    R(164,40,98,28,'#49233488')
    frame(165,30,96,34,arm)
    for x in range(169,254,22):
        R(x,32,21,15,back),R(x,33,21,2,cushion)
        R(x,48,21,12,cushion),R(x,49,21,2,shine)
    for x in (162,257):frame(x,39,8,25,arm)
    for x,c in [(170,'#eeb16a'),(246,'#7bcab5')]:
        R(x,37,10,9,c),star(x+5,41,'#fff0b5')
    frame(190,76,46,13,'#754244'),R(191,77,44,9,'#d8915e')
    R(194,79,11,5,PAPER),R(199,79,1,5,trim)
    R(218,78,10,7,'#644347'),R(219,79,8,5,'#80a0ab')
    for x in (209,229):R(x,79,4,4,'#ffe6bf'),R(x+1,79,2,1,wood)
    lamp(133,9),lamp(291,9)
    # 左侧咖啡站，右侧黑胶柜与窗边绿植
    frame(124,40,31,16,'#a45e47'),R(123,40,33,3,'#ffbb73')
    frame(127,25,22,15,'#39263a'),R(127,25,22,5,'#bc5752')
    for x in (130,141):
        R(x,27,3,2,amber),R(x,31,5,2,'#a29ba7'),R(x,36,5,4,PAPER),R(x+5,37,1,2,PAPER)
    R(128,45,23,1,wood),R(137,50,5,1,amber)
    frame(275,72,30,20,'#7d4544')
    R(276,73,28,11,'#c18562'),R(281,74,13,9,'#231c33'),R(279,76,17,5,'#231c33')
    R(286,77,4,3,'#f08c77'),R(299,75,1,6,PAPER)
    for x in range(278,303,3):R(x,85,1,5,amber)
    ornament(2),ornament(3)
    if term=='假期':  # 收拾好的行李箱
        R(287,106,17,2,'#20163244')
        R(292,91,1,5,wood),R(298,91,1,5,wood),R(292,91,7,1,wood)
        frame(287,95,17,12,'#d98a4e'),R(288,96,15,1,'#f6bb7c'),R(291,96,1,10,'#8a4f41'),R(299,96,1,10,'#8a4f41')
        R(294,99,4,4,'#8fd0d6'),R(295,100,2,2,'#fff2dd')
    if fest=='xmas':
        R(133,99,5,9,wood)
        for y,w in ((71,6),(74,10),(77,14),(81,10),(84,14),(87,18),(91,14),(94,18),(97,22)):
            R(135-w/2,y,w,4,'#44856a'),R(135-w/2,y+3,w,1,'#285554')
        star(135,69,amber)
        for x in (124,139):R(x,102,8,6,'#d46761'),R(x+3,102,2,6,amber)
    else:plant(126,86)
    if 'lounge' not in lit:R(120,26,187,84,'#16132d3e')
    plank(5,110,416,21,basewood,seam)
    R(5,112,416,1,'#d28b63'),R(5,128,416,1,'#d28b63')
    for x in range(11,420,12):R(x,120,2,2,'#b27860')
    for x in (5,319):
        for y in (130,):
            for xx in (x,x+63):
                R(xx,y,39,4,wood),R(xx,y,39,1,'#cc8b66')
        plank(x,134,102,38,'#5e4559','#51384c')
        rug(x+39,145,24,19,'#96535b','#e5a56a',amber)
        star(x+51,154,amber)
    for x in (107,314):
        R(x,130,5,46,wall),R(x,132,1,39,trim)
    for x,w in ((58,4),(115,5),(307,5),(364,4)):
        R(x,0,w,111,wall),R(x,5,1,102,trim)
        if fest=='cny':frame(x-2,104,9,10,'#e75545')
    for who,k in LOOK.items():
        b=k['bed']
        frame(b,138,30,31,'#efc59a')
        R(b+4,140,22,10,PAPER)
        if who in asleep:
            R(b+8,139,14,11,k['hair']),R(b+9,143,12,7,SKIN)
            R(b+11,146,2,1,INK),R(b+17,146,2,1,INK)
        a,c,d=k['quilt']
        R(b+1,150,28,18,a),R(b+1,150,28,3,c),R(b+26,153,3,15,d)
        star(b+15,159,c)
        for x in (b+5,b+24):R(x,164,1,2,c)
    # 南面露台：木板、花箱、栏杆与水面灯影
    plank(112,131,202,28,basewood,seam)
    rug(137,136,40,17,'#428a89','#91dec4',amber)
    star(157,144,'#fff1ac')
    ornament(4),ornament(5)
    # 望远镜的三脚架、黄铜调焦环和蓝色镜片。
    for i in range(12):
        for dx in (-1,1):R(244+dx*(i//2),138+i,2,1,'#39283a')
    R(244,137,2,13,wood)
    for j in range(7):
        R(231+3*j,132-j,4,5,'#29314b'),R(231+3*j,132-j,4,1,'#74aadb')
    R(235,130,2,7,amber),R(247,126,3,7,amber)
    R(251,124,4,9,'#233251'),R(254,125,2,7,'#76d5ed'),R(254,125,1,3,'#ecffff')
    R(242,135,6,4,trim),R(244,136,2,2,amber)
    frame(268,139,18,12,'#c67b59'),R(269,140,16,4,'#eeae75')
    R(272,137,11,4,'#283959'),star(277,139,amber)
    R(112,158,202,15,'#233358' if sky=='night' else '#3c7e94')
    for i in range(0,76,2):  # 另一半波纹会动，见 ambient.py
        R(113+13*i%195,159+7*i%13,2+i%5,1,('#6ca6b1','#ffbe74','#667faa','#385078')[i%4])
    for x in range(112,315,10):R(x,153,2,8,wall)
    R(112,154,202,2,wood),R(112,153,202,1,amber)
    for x in range(113,315,40):
        R(x,150,3,7,wood),R(x-1,148,5,4,amber),R(x,149,3,2,PAPER)
    return p


DISPLAYS = {"claude": (34, 19), "gpt": (34, 19), "muse": (18, 23), "gemini": (34, 19)}


def monitor(kind, tick, who):
    """只用状态和帧号画电脑，不接触工作内容。"""
    width, height = DISPLAYS[who]
    p = Pixels(width, height, "#211d31")
    r = p.rect
    accent = LOOK[who]["shirt"]
    edge = LOOK[who]["shade"]
    night = "#141b31"
    r(1, 0, width-2, 1, edge)
    r(2, height-1, width-4, 1, edge)
    w, h = width-4, height-4
    x, y = 2, 2
    t = tick % 12
    if who == "claude":
        # 左侧参考屏和右侧主屏。
        x, w = 14, 18
        r(11, 0, 2, height, "#312232")
        r(2, 2, 8, h, "#482d43" if kind != "off" else night)
        if kind != "off":
            for j, c in enumerate(("#f9b573", "#db7866", "#9885b3")):
                r(3, 3+j*5, 6, 3, c)
                r(4, 4+j*5, 2+(j+t//4)%3, 1, PAPER)
    if kind == "off":
        r(x, y, w, h, night)
        r(width-3, height-2, 1, 1, "#905363")
        return p
    r(width-3, height-2, 1, 1, accent)
    r(x, y, w, h, night)
    cx, cy = x+w//2, y+h//2
    if kind in ("idle", "cat"):
        if who == "claude":
            r(x,y,w,9,"#884561")
            r(cx-3,y+3,6,6,"#ffbf77")
            r(cx-2,y+2,4,7,"#ffe398")
            for i in range(3):
                r(cx-4+i+(t//2+i)%3, y+9+i*2, 6-i, 1, accent)
        elif who == "gpt":
            for i in range(w):
                a = int(3+2*math.sin((i+t*2)*math.pi/12))
                r(x+i, y+h-a, 1, a, edge)
            for i in range(5):
                r(cx-5+min(i,4-i), cy-4+i, 2, 1, accent)
            if t < 6:
                r(cx+1,cy,5,1,PAPER)
        elif who == "muse":
            r(x,y,w,h,PAPER)
            r(x,y,w,4,accent)
            for i in range(12):
                r(x+2+i%3*4,y+6+i//3*3,2,2,edge if i != t else "#dd664b")
        else:
            for i in range(6):
                a,b = x+2+i*11%26, y+1+i*5%12
                r(a,b,1,1,PAPER)
                if t//2 == i:
                    r(a-1,b,3,1,accent)
                    r(a,b-1,1,3,PAPER)
            r(cx-3,cy-2,6,5,edge)
            r(cx-4,cy+1,8,1,accent)
        if kind == "cat":
            a,b = x+t*(w-8)//11, y+h-5-t%2
            r(a,b+1,7,3,"#362439")
            r(a,b-1,1,3,"#362439")
            r(a+3,b-1,4,4,"#362439")
            for j in (3,6):
                r(a+j,b-2,1,1,"#362439")
                r(a+j,b,1,1,"#ffdf87")
    elif kind == "write":
        r(x,y,3,h,edge)
        for i in range((h-1)//2):
            a,b = x+4+i%3,y+1+2*i
            r(a,b,3,1,("#cd94f6","#6edbd6","#ffd28c")[i%3])
            length = 1+(i*7+4)%(w-10)
            if i == (h-1)//2-1:
                length = 1+t*(w-12)//11
                r(a+4+length,b-1,1,2,PAPER)
            r(a+4,b,length,1,accent)
    elif kind == "run":
        r(x,y,w,h,"#091a1b")
        for i in range(h):
            n = i+t
            if n%2 == 0:
                r(x+1,y+i,1,1,"#dcffad")
                r(x+3,y+i,2+(n//2*5)%(w-5),1,"#63e795")
    elif kind in ("reply","read"):
        a = x+2
        if kind == "read":
            r(x,y+2,w-3,h-2,accent)
            a += t//6
        r(a,y,w-4,h-2,PAPER)
        r(a+1,y+1,w-7,2,edge)
        rows = (h-6)//2
        for i in range(rows):
            length = w-7-i%3
            if kind == "reply":
                length = min(length,max(0,(t+1)*rows*length//12-i*length))
            r(a+1,y+4+i*2,length,1,"#826c73")
        if kind == "read":
            r(a+1,y+4+(t//2)%rows*2,w-7,1,"#ec9a40")
    elif kind == "web":
        r(x,y,w,h,"#d5ebf5")
        r(x,y,w,3,"#5985b9")
        r(x+3,y+1,w-4,1,PAPER)
        for i in range(4,h):
            if (i+t)%4 < 3:
                r(x+1,y+i,4,1,accent)
                if (i+t)%4 != 1:
                    r(x+6,y+i,w-8,1,"#627789")
        a = cx-3+min(t,12-t)
        r(a,cy,1,4,INK)
        r(a+1,cy+1,1,2,INK)
        r(a+2,cy+2,1,1,INK)
    elif kind == "think":
        for i in range(4):
            dx,dy = ((-5,-4),(5,-4),(5,4),(-5,4))[i]
            for j in range(1,5):
                r(cx+dx*j//5,cy+dy*j//5,1,1,accent if i == t//3 else edge)
            r(cx+dx-1,cy+dy-1,2,2,PAPER if i == t//3 else accent)
        r(cx-1,cy-1,3,3,PAPER)
    elif kind == "help":
        for a,c in ((x+1,"#ff975a"),(x+w-5,"#69cbb5")):
            r(a+1,cy-2,2,2,SKIN)
            r(a,cy+1,4,3,c)
        a = x+4+min(t,12-t)*(w-7)//6
        r(a,cy-5,3,4,PAPER)
        r(a+1,cy-4,2,1,edge)
    elif kind == "wait":
        r(x+1,cy-4,w-2,9,"#ffcf70")
        r(cx,cy-3,1,3,INK)
        r(cx,cy+1,1,1,INK)
        r(cx-4,cy+3,3,1,edge)
        r(cx+1,cy+3,4,1,PAPER if t<6 else "#ae502e")
    elif kind == "done":
        for i in range(10):
            r(cx-5+i,cy+2-abs(i-3),2,2,"#86fab1")
        r(cx-5,cy-4,1+t%3,1,PAPER)
    else:
        for i in range(5):
            n = 1+int(3+3*math.sin((t+2*i)*math.pi/6))
            r(cx-5+i*2,cy-n//2,1,n,accent if kind == "tool" else LOOK[who]["light"])
    return p


# ---------- 小人、帮手、猫 ----------

def cargo(kind, step):
    """侧身走路时捧在身前的东西。"""
    def draw(p, x, y):
        R, sway = p.rect, step // 2 % 2
        if kind == "carry":
            R(x, y + 2, 5, 5, "#d18149"), R(x, y + 2, 5, 4, "#fff5da"), R(x + 1, y + 2, 3, 1, "#674031")
            R(x + 1 + sway, y - 1, 1, 2, "#fff3d6cf"), R(x + 3 - sway, y - 3, 1, 2, "#fff3d6b8")
        else:
            R(x - 1, y + 2, 7, 7, "#40314a"), R(x, y + 2, 5, 6, "#499790" if kind == "box" else "#746892")
            R(x - 1, y + 2, 7, 1, "#f4c280"), R(x + 1, y + 4, 3, 3, "#efcf8c" if kind == "box" else "#bbc8fa")
    return draw


BADGES = {
    "claude": ("#ff9c54", (
        "...#...", ".#.#.#.", "..###..", "###*###", "..###..", ".#.#.#.", "...#...")),
    "gpt": ("#75edbb", (
        "..###..", ".##.##.", "#..##.#", "###.###", "#.##..#", ".##.##.", "..###..")),
    "muse": ("#54ccff", (
        "....##.", "...####", "..###.#", ".###.#.", ".##..*.", ".#..***", ".#...*.")),
    "gemini": ("#bdaaff", (
        "...#...", "...#...", "..###..", "###*###", "..+++..", "...+...", "...+...")),
}


def badge(who, mode):
    color, rows = BADGES[who]
    p = Pixels(11, 11)
    rim = {"gold": "#ffcf58", "busy": "#fff4da", "offline": "#938ea0"}.get(mode, color)
    for y, inset in enumerate((3, 2, 1, 0, 0, 0, 0, 0, 1, 2, 3)):
        p.rect(inset, y, 11-2*inset, 1, rim)
    for y, inset in enumerate((3, 2, 1, 1, 1, 1, 1, 2, 3), 1):
        p.rect(inset, y, 11-2*inset, 1, "#20192e")
    palette = {"#": color, "*": "#ffe68b" if who == "muse" else PAPER, "+": "#ff91bd"}
    for y, row in enumerate(rows, 2):
        for x, mark in enumerate(row, 2):
            if mark != ".":
                p.rect(x, y, 1, 1, palette[mark])
    return p.dim(105 if mode == "sleep" else 60) if mode in ("sleep", "offline") else p


def person(who, pose, face="down", tick=0, hat=False, life=motion.CALM):
    """24×38，脚底中心在 (12, 33)。tick 是八帧里的第几帧，life 是呼吸、眨眼、看向哪边和下沉几格。"""
    k, p = LOOK[who], Pixels(24, 38)
    shirt, shade, beat = k["shirt"], k["shade"], tick % 8
    if pose in ("walk","carry","box","disc") and face in ("left","right"):
        d = dict(hair=k["hair"], light=k["light"], shirt=shirt, dark=shade, pants="#3b3550", back="#2f2a42", style=who, hat=hat)
        return motion.profile(p, d, face, tick, None if pose == "walk" else cargo(pose, beat))
    soft, big = motion.SOFT[beat], motion.SWING[beat]
    odd = int(soft > 0)
    breath, blink, glance, dip = life
    walking = pose in ("walk","carry","box","disc")
    air = motion.HOP[beat] if pose in ("cheer","victory") else 0
    if pose == "victory": air = min(air, 1)  # 坐着只是颠一下
    top = 8 + dip - breath - (motion.bob(tick) if walking else 0) - air + (3 if pose=="pet" else -(soft+1)//2 if pose=="vinyl" else -big//2 if pose=="stretch" else 0)

    def R(x, y, w, h, c):
        p.rect(x + 4, y + top, w, h, c)
    if walking or pose in ("stars","stand","book","wave","cheer","brew","watch","pet","stretch","water","feed","vinyl","talk","knock"):
        p.rect(6 + air, 32, 12 - 2 * air, 2, "#00000055")
        if walking:
            motion.legs(p, tick, "#3b3550")
        else:
            p.rect(8, 28 - air, 3, 5, "#3b3550"), p.rect(13, 28 - air, 3, 5, "#3b3550")
            p.rect(8, 32 - air, 3, 1, motion.SHOE), p.rect(13, 32 - air, 3, 1, motion.SHOE)
    if pose in ("type", "think"):
        face = "up"
    R(3, 13, 10, 9 + breath, shirt), R(11, 13, 2, 9 + breath, shade)
    if pose in ("cheer","victory"):
        R(0, 4 - odd, 2, 10, shirt), R(14, 4 - odd, 2, 10, shade), R(0, 2 - odd, 2, 2, SKIN), R(14, 2 - odd, 2, 2, SKIN)
    elif pose == "wave":
        R(1, 14, 2, 6, shirt), R(1, 19, 2, 2, SKIN)
        R(13, 12, 3, 3, shade), R(14, 8, 2, 5, shade)  # 上臂不动，小臂左右摆
        R(14 + soft // 2, 5, 2, 4, shade), R(14 + soft, 3, 3, 3, SKIN)
    elif pose not in ("type","stretch","brew","carry","sip","toast","pet","water","pad","knock"):
        a = (0, 1, 1, 1, 0, -1, -1, -1)[beat] if walking else 0  # 正面走时两手一高一低
        R(1, 14 - a, 2, 6, shirt), R(13, 14 + a, 2, 6, shade), R(1, 19 - a, 2, 2, SKIN), R(13, 19 + a, 2, 2, SKIN)
    R(2, 2, 12, 11, SKIN)
    if face == "up":
        R(2, 0, 12, 12, k["hair"]), R(1, 1, 14, 10, k["hair"])  # 后脑勺：圆角、一道亮光、几缕发丝
        R(4, 2, 5, 1, "#ffffff30"), R(3, 3, 2, 2, "#ffffff22")
        R(4, 9, 1, 3, "#00000033"), R(8, 8, 1, 4, "#00000033"), R(11, 10, 1, 2, "#00000033")
    else:
        R(2, 0, 12, 4, k["hair"]), R(1, 1, 2, 7, k["hair"]), R(13, 1, 2, 7, k["hair"])
        e = {"left": -2, "right": 2}.get(face, 0)
        if e:
            R(11 if e < 0 else 2, 2, 3, 8, k["hair"])
        e += glance
        if blink or pose == "doze" or pose=="sip" and tick in (3,4) or pose=="stretch" and big > 1:
            R(4, 8, 3, 1, INK), R(9, 8, 3, 1, INK)
        else:
            low = pose == "book"
            R(5 + e, 7 + low, 1, 2 - low, INK), R(10 + e, 7 + low, 1, 2 - low, INK)
        R(4 + e, 10, 1, 1, "#e79f8a"), R(11 + e, 10, 1, 1, "#e79f8a")
        if pose in ("cheer", "wave","victory"):
            R(7, 10, 2, 2, "#a8483f")
        if pose in ("talk","speak"):
            R(7+e,10,2,1+(0,1,1,0,1,0,0,1)[beat],"#af5945")
            u=14 if face=="right" else -1
            R(u,14-(soft+1)//2,3,3,shirt)
            R(u+1,12-soft,2,3,SKIN)
    if pose=="knock":
        R(1,14,2,6,shirt);R(1,19,2,2,SKIN)
        hit=(0,2,0,2,1,0,0,0)[beat]
        R(14,9-hit,3,9+hit,shade);R(15,7-hit,2,3,SKIN)
    if who == "gemini":
        # 蓝紫短发、冰蓝和粉色挑染、星形发夹和白色领巾。
        R(1,2,4,2,"#4072b7"), R(2,1,5,2,"#66b6e7")
        R(10,1,4,2,"#ef91c4"), R(12,3,3,2,"#9064ce")
        R(12,4,5,1,"#ffe197"), R(14,2,1,5,"#fff4c7")
        if face!="up":
            R(3,3,5,2,"#315193"), R(4,5,2,1,"#72c8f6")
            R(3,13,10,1,"#d1f5ff"),R(5,14,6,1,PAPER),R(7,15,2,2,"#ffdb86")
    if who == "muse":
        # 发髻、金簪、翻领与胸针
        if not hat:
            R(5, -4, 7, 5, k["hair"]), R(6, -5, 5, 1, k["hair"]), R(5, -1, 7, 1, "#f1c884")
        R(1, 3, 2, 11, k["hair"]), R(13, 2, 2, 12, k["hair"])
        R(12, 4, 3, 1, "#f1c884"), R(13, 3, 1, 3, "#f1c884")
        if face != "up":
            R(3, 3, 3, 2, k["hair"]), R(4, 4, 1, 2, k["hair"])
            R(5, 13, 6, 1, PAPER), R(6, 14, 4, 1, PAPER), R(7, 15, 2, 2, "#f4c477")
            R(3, 20, 10, 2, shade)
    motion.uniform(R, who, k["light"], back=face == "up")
    if hat:
        R(1, 0, 14, 2, "#ffffff"), R(2, -3, 12, 3, "#c4474f"), R(5, -5, 8, 2, "#c4474f"), R(12, -5, 3, 3, "#ffffff")
    if pose in ("type", "think"):
        desk_chair(p.rect, 12, 26, 10, k)
    if pose == "type":
        a, b = motion.KEYS[tick % 12]
        p.rect(2, 14 - a, 2, 7 + a, shirt), p.rect(2, 12 - a, 2, 2, SKIN)
        p.rect(20, 14 - b, 2, 7 + b, shade), p.rect(20, 12 - b, 2, 2, SKIN)
    if pose in ("sit", "tea", "doze","sip","toast","speak","pad","victory","cinema","craft"):
        p.rect(7, 29, 4, 6, "#3b3550"), p.rect(13, 29, 4, 6, "#3b3550")
    if pose=="cinema":
        # 格纹膝毯、条纹爆米花桶，隔一会儿捏一粒送到嘴边。
        R(0,19,16,5,"#52669a")
        for x in (2,7,12):R(x,19,2,5,"#798ec0")
        R(0,20,16,1,"#b1bbdc")
        for x in range(1,16,3):R(x,24,1,1,"#eed0b0")
        R(3,16,8,5,"#fff3d0")
        for x in (3,6,9):R(x,17,2,4,"#cf5358")
        for x in (3,6,9):R(x,15-(x==6),2,2,"#ffcf68")
        R(1,17,3,2,SKIN)
        x,y=((10,16),(11,14),(10,12),(9,11),(9,11),(11,14))[min(tick,5)] if tick<6 else (11,17)
        R(x,y,3,2,SKIN)
        if tick<4:R(x-1,y-1,2,2,"#ffdf87")
        if tick==8:
            for x in (4,10):R(x,6,2,3,SKIN);R(x,8,2,1,INK)
    if pose=="craft":
        R(0,16,16,5,"#84543b")
        R(1,16,14,4,"#ffe8bd")
        R(3,17,6,1,"#c28c6d")
        for i in range(4):R(9+i+odd,18-i,1,2,"#508a90")
        R(0,18,3,2,SKIN);R(11+odd,17,3,2,SKIN)
    if pose=="pad":
        R(1,14,3,5,shirt);R(12,14,3,5,shade)
        R(2,16,12,4,"#312c40");R(3,15,10,1,"#585273")
        R(2,19,3,2,"#241d2c");R(11,19,3,2,"#241d2c")
        R(4,16,1,3,"#83e6bd");R(3,17,3,1,"#83e6bd")
        R(10,16+odd,1,1,"#ff7971");R(12,16,1,1,"#ffe388")
        R(1,17-odd,2,3,SKIN);R(13,16+odd,2,3,SKIN)
    if pose == "tea":
        R(6, 15, 4, 4, PAPER), R(10, 16, 1, 2, PAPER), R(5, 17, 1, 2, SKIN), R(7 + odd, 13, 1, 1, "#ffffff99")
    if pose in ("sip","carry","toast"):
        height = (0,1,3,5,5,3,1,0)[tick] if pose=="sip" else 0
        x,y = (5 if pose=="sip" else -1 if face=="left" else 10),16-height
        if pose=="toast":
            reach = (0,3,6,9,9,6,3,0)[tick]
            x,y=5+(reach if face=="right" else -reach),14-reach//3
            R(0,14,16,3,shirt)
        for a in range(4):
            R(1+a,14+a-height*a//4,2,3,shirt)
            R(13-a,14+a-height*a//4,2,3,shade)
        R(x-1,y+2,2,2,SKIN),R(x+6,y+2,2,2,SKIN)
        R(x,y,6,5,"#d18149"),R(x,y,6,4,"#fff5da"),R(x+1,y,4,1,"#674031")
        R(x+6,y+1,2,1,PAPER),R(x+7,y+2,1,1,PAPER),R(x+2,y+2,2,1,"#db8065")
        if height<3:
            R(x+1+odd,y-3,1,2,"#fff3d6cf"),R(x+4-odd,y-5,1,2,"#fff3d6b8")
    if pose in ("box","disc"):
        R(0,15,16,5,shirt)
        R(2,14,12,7,"#40314a")
        R(3,14,10,6,"#499790" if pose=="box" else "#746892")
        R(2,14,12,1,"#f4c280")
        R(6,16,4,3,"#efcf8c" if pose=="box" else "#bbc8fa")
        R(1,17,3,3,SKIN),R(12,17,3,3,SKIN)
    if pose == "brew":
        R(0,11,3,6,shirt),R(0,9,2,2,SKIN)
        R(14,7+soft,3,9-soft,shade),R(15,5+soft,2,2,SKIN)
        R(16,3-beat//2,1,2,"#fff8e3cc"),R(17+beat//4,0-beat//3,1,2,"#ffefd677")
    if pose == "stretch":
        for i,c in ((0,shirt),(14,shade)):
            R(i,9-big,2,7+big,c),R(i+(-1 if not i else 1),6-big,2,4,c)
            R(i+(-2 if not i else 2),4-big,2,3,SKIN)
        R(7,10,2,1,"#c47d60")
    if pose == "pet":
        R(0,14,4,5,shirt),R(-2,17+odd,4,2,shirt),R(-4,17+soft,3,2,SKIN)
        R(12,15,3,5,shade),R(12,19,2,2,SKIN)
        R(3,20,4,3,"#3b3550"),R(9,20,5,3,"#3b3550")
        R(-3,18+soft,1,5,"#edd59a"),R(-4+(beat in (3,4,5)),21+soft,3,2,"#e3645f")
    if pose=="feed":
        R(10,15,6,5,"#ef994b"),R(11,15,4,1,"#fff1c2")
        R(0,12,4,5,shirt),R(-2,12,3,2,SKIN)
        for i in range(3):R(-2-i,12+(beat+i*3)%8,1,1,"#ffeaa2")
    if pose == "water":
        R(13,14,2,5,shade),R(13,18,2,2,SKIN)
        R(0,14,4,3,shirt),R(1,15,2,2,SKIN)
        R(-2,14+odd,7,5,"#539ea8"),R(-1,12+odd,4,1,"#9ae0de")
        R(-2,12+odd,1,3,"#9ae0de"),R(3,12+odd,1,3,"#9ae0de")
        R(-4,13+odd,3,2,"#96d6d8")
        for i in range(3):R(-3-i%2,15+(beat+i*3)%8,1,2,"#abeaff")
    if pose=="vinyl":
        R(0,5,2,6,"#25253e"),R(14,5,2,6,"#25253e")
        R(0,6,1,3,"#fac881"),R(15,6,1,3,"#fac881")
        R(13,11,3,5,shade),R(14,9,2,3,SKIN)
        R(7,10,2,1,"#b65147")
    if pose=="stars":
        R(11,12,7,3,shade),R(15,10,3,3,SKIN),R(13,8,6,2,'#303950')
        R(4,14,7,2,'#93cfea')
    if pose=="watch":
        R(4,13,8,2,"#ffc16e"),R(4,15,3,4+soft,"#dc7958")
    if pose == "memo":
        R(2, 15, 10, 8, "#805344"), R(3, 15, 8, 7, "#fff2d8"), R(5, 14, 4, 2, "#d19853")
        for j in (17, 19, 21):
            R(4, j, 5, 1, "#b99a92")
        w = (0, 1, 2, 3, 0, 1, 2, 0)[beat]  # 一行行写过去
        R(1, 19, 2, 2, SKIN), R(9 + w, 17 + beat // 4, 3, 2, SKIN)
        for j in range(4):
            R(7 + w + j, 19 + beat // 4 - j, 1, 1, "#55325c")
        p.rect(7, 31, 4, 4, "#3b3550"), p.rect(13, 31, 4, 4, "#3b3550")
    if pose == "book":
        R(1, 14, 14, 8, "#5e7fa0"), R(2, 13, 6, 8, "#fff8ee"), R(8, 13, 6, 8, "#fff8ee"), R(8, 13, 1, 8, "#cfc0b2")
        for i in range(3):
            R(3, 15 + i * 2, 4, 1, "#b8a79c"), R(10, 15 + i * 2, 3, 1, "#b8a79c")
        R(0, 17, 2, 3, SKIN), R(14, 17, 2, 3, SKIN)
        if tick:  # 页角从右翻到左
            R((8, 11, 7, 3)[tick % 4], 12 - (tick % 4 == 2), 3, 8 + (tick % 4 == 2), "#ffffff")
    return p


def helper(pose, face="down", tick=0, who="claude"):
    """帮手，个子小一半，14×22，脚底中心在 (7, 20)。"""
    p, odd = Pixels(14, 22), int(tick % 4 in (1, 2))
    look = LOOK[who]
    R, up = p.rect, pose == "walk" and motion.bob(tick)
    if pose == "walk":
        R(3, 19, 8, 2, "#00000055")
        if face in ("left", "right"):
            s = 1 if face == "right" else -1
            for turn, c in ((math.pi, "#2f2a42"), (0, "#3b3550")):
                a = tick * math.pi / 4 + turn
                R(6 + round(s * 2.6 * math.cos(a)), 17, 2, 3 - round(max(0, -math.sin(a))), c)
        else:
            motion.legs(p, tick, "#3b3550", 4, 4, 2, 18, 20, 2)
    y = 0 if up else 1
    R(3, y + 11, 8, 7, look["light"]), R(9, y + 11, 2, 7, look["shirt"])
    R(3, y + 3, 8, 8, SKIN), R(2, y + 1, 10, 4, look["shade"])
    if face == "up":
        R(3, y + 5, 8, 5, look["hair"])
    else:
        e = {"left": -1, "right": 1}.get(face, 0)
        R(5 + e, y + 7, 1, 2, INK), R(8 + e, y + 7, 1, 2, INK)
        R(1 if face == "left" else 5 if face == "down" else 10, y + 4, 4 if face == "down" else 3, 1, look["hair"])
    if pose == "work":
        R(2, 18, 10, 2, "#3b3550"), R(2, 14, 10, 5, "#c8ccd4"), R(3, 15, 8, 3, "#8fb4d8" if odd else "#a9c7e2")
        R(2, 13 + odd, 2, 2, SKIN), R(10, 14 - odd, 2, 2, SKIN)
    elif face == "down":
        R(4, y + 12, 6, 5, PAPER), R(5, y + 13, 4, 1, "#9b8d88"), R(5, y + 15, 3, 1, "#9b8d88")
    return p


def cat(pose, face="left", tick=0):
    """22×18，脚底中心在 (11, 16)。tick 八帧一轮，加 8 是闭眼，加 16 是抖耳朵。"""
    beat, shut, twitch = tick % 8, tick & 8, tick & 16
    p, soft = Pixels(22, 18), motion.SOFT[beat]
    fur, mark, R = "#eadfce", "#8a7368", p.rect
    if pose == "curl":
        up = int(beat in (2, 3, 4, 5))  # 睡着时肚子慢慢起伏
        R(3, 15, 16, 2, "#00000044")
        R(6, 8 - up, 10, 8, fur), R(4, 9, 14, 6, fur), R(5, 15, 12, 1, fur)
        R(3, 8, 7, 6, fur), R(3, 6, 2, 3, mark), R(8, 6 + bool(twitch), 2, 3, mark), R(4, 11, 2, 1, INK), R(7, 11, 2, 1, INK)
        R(10, 13, 8, 2, mark), R(16, 10, 2, 4, mark)
        return p
    walk = pose == "walk"
    dy = 0
    if walk:
        dy = motion.bob(beat)
        R(4, 15, 14, 2, "#00000044")
        for i, x in enumerate((5, 8, 13, 16)):  # 四条腿按对角线换步
            a = beat * math.pi / 4 + (0, math.pi, math.pi, 0)[i] + (.5 if i > 1 else 0)
            lift = round(1.6 * max(0, -math.sin(a)))
            motion.limb(p, x, 12 - dy, x - round(2 * math.cos(a)), 15 - lift, 2, fur if i % 2 else mark)
        R(5, 7 - dy, 12, 6, fur), R(8, 7 - dy, 2, 2, mark), R(12, 7 - dy, 2, 2, mark)
        R(16, 6 - dy, 2, 3, mark), R(17 + soft // 2, 3 - dy, 2, 4, mark), R(18 - soft // 2, 1 - dy, 2, 3, mark)
        head = 1
    else:
        R(5, 15, 12, 2, "#00000044"), R(8, 8, 8, 8, fur), R(9, 14, 2, 2, "#ffffff"), R(12, 14, 2, 2, "#ffffff")
        R(16, 14 - soft // 2, 4, 2, mark), R(18 + soft // 2, 11 - soft // 2, 2, 4, mark)
        head = 5
    if pose == "treat":
        R(1, 14, 8, 3, "#cd6362")
        R(2, 13, 6, 2, "#ffc55e")
        head, dy = 2, -(soft // 2)
    if pose == "wand":  # 跟着玩具抬爪
        lift = (0, 1, 2, 4, 4, 2, 1, 0)[beat]
        R(4, 9 - lift, 3, 5, fur)
        R(3, 8 - lift, 3, 2, "#ffb1a7")
    y = -dy
    R(head, 3 + y, 9, 7, fur), R(head, 1 + y + bool(twitch), 2, 3, mark), R(head + 7, 1 + y, 2, 3, mark)
    if shut or pose in ("pet", "treat") and soft:
        R(head + 1, 7 + y, 3, 1, INK), R(head + 5, 7 + y, 3, 1, INK)
    else:
        R(head + 2, 6 + y, 1, 2, INK), R(head + 6, 6 + y, 1, 2, INK)
    R(head + 4, 8 + y, 1, 1, "#d98a86")
    return motion.mirror(p) if face == "right" else p


# ---------- 气泡和小物件 ----------

def bubble(kind, tick=0):
    """头顶的气泡，15×14，底边中心对准头顶。"""
    p = Pixels(15, 14)
    R = p.rect
    if kind=="star":
        for x,y,n,c in [(5,6,3+tick,'#ffda84'),(12,3,2-tick,'#8fd8ff'),(11,11,1+tick,'#ffeacc')]:
            R(x-n,y,n*2+1,1,c),R(x,y-n,1,n*2+1,c),R(x,y,1,1,PAPER)
        return p
    if kind == "zzz":
        for i in range(2):
            x, y, z = 1 + i * 6, 8 - i * 6 - (tick + i) % 2, 4 + i
            R(x, y, z, 1, PAPER), R(x, y + z - 1, z, 1, PAPER)
            for j in range(1, z - 1):
                R(x + z - 1 - j, y + j, 1, 1, PAPER)
        return p
    if kind == "heart":
        for y, x, w in ((3, 3, 3), (3, 8, 3), (4, 2, 10), (5, 2, 10), (6, 3, 8), (7, 4, 6), (8, 5, 4), (9, 6, 2)):
            R(x, y - tick % 2, w, 1, "#f0647a")
        return p
    R(1, 0, 13, 11, PAPER), R(0, 1, 15, 9, PAPER), R(6, 11, 3, 1, PAPER), R(7, 12, 1, 1, PAPER)
    if kind == "music":
        R(5,2+tick,6,2,"#80446e"),R(5,3+tick,1,5,INK),R(10,3+tick,1,4,INK)
        R(3,7+tick,3,2,INK),R(8,6+tick,3,2,INK)
    elif kind == "calendar":
        R(3,1,9,8,"#c48956"),R(3,1,9,2,"#d55063"),R(4,4,7,4,"#ffe7c2")
        R(5+tick*3,5,2,2,"#537c68")
    elif kind == "alert":
        R(6, 2, 3, 5, "#c4553a"), R(6, 8, 3, 2, "#c4553a")
    elif kind == "done":
        for x, y in ((3, 5), (4, 6), (5, 7), (6, 6), (7, 5), (8, 4), (9, 3), (10, 2)):
            R(x, y, 2, 2, "#2c7d5c")
    else:
        for i in range(3):
            R(3 + i * 4, 4 + (tick % 3 == i) * -1, 2, 2, "#5a3a35" if tick % 3 == i else "#b8a79c")
    return p


def phone(tick):
    p = Pixels(17, 10)
    for i in (0, 13):
        p.rect(i + (1 if tick else 0), 3, 2, 4, "#ffdb89")
        p.rect(i + 2, 1, 1, 2, PAPER)
    p.rect(3, 8, 11, 2, "#b68265")
    p.rect(3, 5 - tick, 11, 2, "#382741")
    p.rect(3, 6 - tick, 3, 3, "#382741"), p.rect(11, 6 - tick, 3, 3, "#382741")
    return p


def lights(tick):
    """圣诞树上的小灯，22×30。"""
    p = Pixels(22, 30)
    for i, (x, y) in enumerate(((9, 3), (13, 6), (7, 9), (14, 12), (10, 15), (4, 17), (17, 18), (8, 22), (13, 24), (3, 27), (18, 27))):
        p.rect(x, y, 2, 2, ("#f6d36b", "#f0647a", "#8fd0e8")[(i + tick) % 3])
    return p
