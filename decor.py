"""布置草稿只含主题和固定摆位。摆位均避开走道、活动点和显示器。"""
# 地板、接缝、地毯、镶边、沙发、靠背、坐垫、高光、窗帘
THEMES = {
    '枫糖': ('#aa7357','#93604e','#3a7774','#91bc99','#94475b','#c75a65','#dd7370','#f59576','#d05a5c'),
    '潮汐': ('#607e90','#506779','#324965','#7bc2db','#205263','#23888c','#42a8a1','#9fe6c4','#47b4be'),
    '莓果': ('#876587','#745574','#5c426e','#dfa4dd','#77385f','#b45383','#db7c99','#ffb5b6','#cb83c9'),
    '松林': ('#907259','#765843','#574344','#edba75','#314e43','#49775d','#699868','#bbd87d','#6daa82'),
}
# 以底座中央为锚点
SLOTS = ((14,30),(71,30),(285,51),(301,54),(121,151),(301,151))
PLACES = ('Claude 书房','Codex 书房','窗边左侧','窗边右侧','露台西侧','露台东侧')
PIECES = {'fern':'绿萝','shelf':'书柜','lamp':'暖灯','tank':'鱼缸','bloom':'花瓶','tea':'茶几','empty':'留白'}
DEFAULT = ('枫糖', 'fern','fern','fern','bloom','lamp','fern')


def layout(value):
    if (isinstance(value,(list,tuple)) and len(value)==1+len(SLOTS)
            and all(isinstance(x,str) for x in value) and value[0] in THEMES
            and all(x in PIECES for x in value[1:])):
        return tuple(value)
    return DEFAULT


def draw(p,key,x,y):
    r=p.rect
    if key=='empty':return
    wood,trim,light='#3d2839','#bd7653','#ffdf92'
    r(x-7,y,15,2,'#2317366a')
    if key in ('fern','bloom'):
        r(x-4,y-7,9,7,wood)
        r(x-3,y-6,7,6,'#ce7153' if key=='fern' else '#4fa0ac')
        r(x-3,y-6,2,5,'#ffdda6')
        for i,(dx,dy) in enumerate([(-6,-12),(0,-17),(4,-14),(-4,-15),(1,-12)]):
            r(x+dx+1,y+dy,1,-7-dy,'#34625b')
            r(x+dx,y+dy,4,5,('#397069','#57a880','#377262','#8dc786','#65ae81')[i])
            if key=='bloom' and i<4:
                r(x+dx-1,y+dy,5,3,('#ffa3aa','#fff3d4')[i%2])
                r(x+dx+1,y+dy+1,1,1,'#f89349')
        r(x-5,y-8,11,2,light)
    elif key=='lamp':
        for size in (10,8,6):
            r(x-size,y-12-size,2*size,2*size,'#ffd57522')
        r(x-5,y-2,11,2,wood)
        r(x-1,y-11,3,10,trim)
        r(x,y-9,1,8,light)
        for i in range(4):
            r(x-3-i,y-17+2*i,7+2*i,2,('#e58146','#ffb356',light,'#fff1b3')[i])
    elif key=='shelf':
        r(x-7,y-17,15,17,wood)
        for j in (0,7):
            for i,c in enumerate(('#ffa27d','#a6d2b9','#efcb8a','#a28dd6')):
                r(x-5+3*i,y-15+j+i%2,2,5-i%2,c)
            r(x-6,y-10+j,13,1,trim)
        r(x-7,y-17,15,1,light)
    elif key=='tank':
        r(x-7,y-14,15,14,wood)
        r(x-6,y-12,13,9,'#296481')
        r(x-6,y-12,13,3,'#6ecbcb')
        r(x-4,y-10,1,6,'#97ece6')
        r(x-1,y-8,5,3,'#ff9f56')
        r(x-3,y-8,2,2,light)
        r(x+2,y-8,1,1,wood)
        r(x-6,y-2,13,1,trim)
    elif key=='tea':
        for dx in (-5,4):r(x+dx,y-6,2,6,wood)
        r(x-7,y-8,15,4,wood)
        r(x-7,y-9,15,3,trim)
        r(x-4,y-13,5,5,'#a0d6bf')
        r(x-3,y-14,3,1,light)
        r(x+3,y-11,3,3,'#fff2cd')
        r(x+3,y-11,3,1,wood)
