"""小屋奇遇的像素精灵，同一幅画也用作纪念邮票。"""
import math
from src.art.art import Pixels

# 坐标为 32 × 26 的透明精灵，0..3 四帧。
def sprite(key,branch=None,frame=0):
    p=Pixels(32,26)
    r=p.rect
    i=frame%4
    b=(0,1,2,1)[i]
    a=i%2
    peach,cream,gold,ink,red,mint,blue="#ffac69","#fff1d5","#ffda76","#322136","#ed6370","#83e7ba","#76cef6"
    def glint(x,y,c=gold):
        r(x-1,y,3,1,c)
        r(x,y-1,1,3,c)
        r(x,y,1,1,cream)
    def heart(x,y,c=red):
        for dy,w in enumerate((0,7,7,5,3,1)):
            if w:r(x-w//2,y+dy,w,1,c)
        r(x-2,y,2,1,c);r(x+1,y,2,1,c)
    def bloom(x,y,size=2):
        for dx,dy in ((0,-1),(0,1),(-1,0),(1,0)):
            r(x+dx*size-1,y+dy*size-1,3,3,"#ff889f" if size==2 else peach)
        r(x-1,y-1,3,3,gold)
    def cup(x,y):
        r(x+8,y+1,3,4,cream);r(x+8,y+2,2,2,ink)
        r(x,y,9,5,cream);r(x+1,y+5,7,1,peach);r(x+1,y,7,1,"#88503c")
    def dot(x,y,c):
        r(x,y,2,2,c)
    def line(x,y,u,v,c):
        n=max(abs(x-u),abs(y-v),1)
        for j in range(n+1):
            r(x+(u-x)*j/n,y+(v-y)*j/n,1,1,c)
    if key in ("wool","cup","train","duck","bloom","ticket","parcel","fox","rain","hedgehog","runners"):  # 落在地上的才有影子
        r(6,22,21,2,"#120e264d")
    if key=="fox":
        fur="#df6339"
        if branch==1:
            for x,y in ((0,20),(4,23),(9,21)):
                dot(x,y,peach)
        r(3,10-b,5,5,cream);r(5,13-b,6,6,fur);r(7,17-b,6,4,peach)
        r(11,14,12,8,fur);r(12,16,12,3,peach)
        if branch!=0:
            r(12,20+a,3,3,ink);r(20,21-a,3,3,ink)
        dy=4 if branch==0 else a
        for x in (14,23):
            r(x,4+dy,4,6,fur);r(x,3+dy,3,2,ink);r(x+1,6+dy,2,3,"#ffb093")
        r(14,8+dy,13,7,fur);r(13,10+dy,15,4,peach)
        r(15,13+dy,11,3,cream);r(18,15+dy,5,2,cream)
        for x in (16,23):r(x,11+dy,2,1 if branch==0 else 2,ink)
        r(19,14+dy,3,2,ink)
        if branch==0:
            r(6,18,12,4,peach);r(13,19,6,3,cream)
            glint(9,6-b)
    elif key=="wool":
        if branch==1:
            for y in range(3):
                heart(16,7+y*2,"#ff778e")
            heart(16,5,red);glint(22,6+b)
        else:
            x=10+b
            r(2,21,12,1,red);r(3,19,4,2,red);r(7,20,5,1,"#ff99aa")
            r(x,12,12,8,"#cb445e");r(x+2,10,8,12,red);r(x+1,12,10,7,red)
            for j in range(3):line(x+1+j*2,14+b,x+6+j*2,10+b,"#ffafb0")
            for j in range(3):line(x+2+j*2,17,x+5+j*2,20,"#a62d54")
            if branch==0:
                for x in (7,21):
                    r(x,14+b,5,6,cream);r(x+1,15+b,3,2,"#ed9f9a")
                heart(16,2-a)
    elif key=="plane":
        if branch==1:
            for j in range(6):r(4+j,14+j,24-2*j,1,cream if j<3 else "#7cbcac")
            for j in range(10):r(16-j,4+j,1+j,1,mint)
            r(16,3,1,12,ink);r(17,4,5,2,red)
            for j in range(3):r(j*10+a,20+j%2,8,1,blue)
        else:
            for j in range(19):
                y=6+j//3
                r(7+j,y,1,12-j*2//3,cream)
                r(7+j,12,1,6-j//3,"#5baf9f")
            line(7,5,27,12,"#b0f6d8");line(7,19,27,12,mint)
            r(2,10,3,1,cream);r(1+b,14,4,1,mint)
            if branch==0:
                glint(23,5-a);glint(14,20+a,cream)
                r(0,7+b,6,1,gold);r(0,16+a,5,1,gold)
    elif key=="cup":
        r(5,20,22,2,peach);r(8,21,16,2,cream)
        r(22,11,6,7,cream);r(23,13,3,3,ink)
        r(8,9,15,10,cream);r(10,18,11,2,"#ef9967")
        r(9,9,13,2,"#a05c43")
        if branch==1:heart(15,12,red)
        elif branch==0:
            r(14,15,4,2,"#9c5547")
            for dx,dy in ((11,14),(13,12),(16,12),(19,14)):dot(dx,dy,"#9c5547")
        else:r(11,13,9,2,"#49b489")
        for j in range(3):
            x=10+j*5+(i+j)%2
            r(x,5-b+j%2,1,3,cream);r(x+1,3-b+j%2,1,2,"#ffedd6")
    elif key=="train":
        r(1,20,30,2,ink);r(1,20,30,1,"#bdaab7")
        for x in (4,12,20,25):r(x,18,3,3,ink);r(x+a*2,18+a*2,1,1,"#bdaab7")  # 车轮在转
        r(2,11,28,8,"#c84453");r(3,10,25,2,red);r(3,12,26,5,cream)
        for x in range(4,28,4):r(x,12,3,4,"#407292")
        r(26,16,4,2,gold);r(14,11,2,8,ink)
        if branch==1:cup(10,4)
        elif branch==0:
            for j,c in enumerate((mint,peach,blue)):
                r(9+j%2,4+j*2,13,2,c);r(11+j%2,5+j*2,10,1,cream)
        else:
            r(6,6-b,4,2,cream);r(3,4-b,3,2,cream)
    elif key=="duck":
        if branch==0:
            for x in (1,8):
                r(x,18-a,6,4,gold);r(x+3,16-a,3,3,gold);r(x+5,17-a,2,1,peach)
        if branch==1:
            for j in range(3):r(j*5,21-2*(j%2),3,1,blue)
        r(13,14,13,7,cream);r(12,13,4,3,cream);r(20,7+b,7,9,cream)
        r(26,11+b,5,2,peach);dot(23,9+b,ink)
        r(16,14+b,6,3,gold);r(17,21,3,1+a,peach);r(22,21,3,2-a,peach)
    elif key=="bloom":
        r(11,16,10,7,"#cc6e4e");r(9,15,14,2,peach)
        r(15,6,2,10,"#4eb780");r(11,10,4,3,mint);r(17,11,5,3,mint)
        if branch is not None:
            bloom(16,6)
            if branch:
                x=23+b
                r(x,4,2,6,ink);r(x-3,4+a,3,4-a,blue);r(x+2,4+a,3,4-a,blue)
            else:glint(8,9-b)
        else:r(14,4+b,4,5,red)
    elif key=="ticket":
        if branch==0:
            r(6,9,20,12,"#6777a4");r(7,8,18,11,cream);r(15,8,1,11,"#b8997a")
            for j in (10,13,16):r(9,j,5,1,"#c39072")
            r(18,6,4,12,red);r(19,18,2,4,gold);r(18,21,4,2,red)
        else:
            r(4,6,24,15,"#c48762");r(5,6,22,13,"#ffe3b3");r(5,6,22,3,"#ea9457")
            if branch==1:
                line(7,16,14,11,"#468798");line(14,11,21,16,"#468798")
                for x,y in ((7,15),(13,10),(21,15)):dot(x,y,red)
            else:
                r(8,11,11,2,ink);r(8,15,8,1,"#8f6350")
                for j in range(4):r(20+j*2,11,1,6,ink)
        glint(26,5-b)
    elif key=="parcel":
        if branch==1:
            r(11,7,3,6,cream);r(19,7,3,6,cream);r(10,10,13,7,cream)
            for x in (12,19):r(x,12+(i==3),2,1 if i==3 else 2,ink)  # 纸箱里的猫会眨眼
            r(15,14,2,1,red)
        if branch==0:
            glint(8,7+b);glint(23,6-b)
            for j,w in enumerate((2,4,4,10,8,6,6,8)):r(16-w//2,4+j-b,w,1,gold)
        r(7,14,18,9,"#cc495b");r(6,13,20,3,red);r(14,13,4,10,gold)
        if branch is None:
            r(10,8-b,5,5,gold);r(17,8-b,5,5,gold);r(14,11-b,4,3,gold)
            r(11,9-b,2,2,ink);r(19,9-b,2,2,ink)
    elif key=="rain":
        if branch==1:
            r(11,16,10,7,peach);r(15,9,2,7,mint);bloom(16,10)
        elif branch is None:
            r(15,3+b,2,18,peach);r(15,3+b,6,2,peach);r(19,4+b,2,3,peach)
            for j in range(12):
                span=5-j//3
                r(16-span,8+j,span*2,1,gold)
                r(15,8+j,2,1,peach)
            r(12,13,8,2,"#dc783d")
        else:
            r(15,5,2,16,peach);r(16,20,5,2,peach);r(19,18,2,3,peach)
            for j,w in enumerate((6,12,16,20,22,22,24)):
                r(16-w//2,5+j,w,1,gold);r(14-j//3,5+j,4+j//2,1,peach)
            for x in (4,10,16,22,27):r(x,12,2,1,gold)
            for x in (4,10,22,27):dot(x,14+(x+i)%4,"#abe8fb")
        for j in range(6):r(2+j*5,(j*11+i*4)%18+2,1,3,blue)
    elif key=="star":
        if branch==1:
            pts=[(6,5),(12,9),(20,9),(26,5),(24,17),(16,21),(8,17),(6,5)]
            for (x,y),(u,v) in zip(pts,pts[1:]):line(x,y,u,v,"#8cbadf")
            for j,(x,y) in enumerate(pts):glint(x,y,gold if j%4==i else cream)
            dot(12,13,gold);dot(19,13,gold)
        else:
            if branch is None:
                for j in range(3):line(11,16+j,28-j*5,2+j*3,("#ffd982",cream,"#ef9967")[j])
            for j,w in enumerate((2,2,4,4,14,12,10,8,8,10,10)):
                r(10-w//2,10+j-b,w,1,gold)
            glint(9,15-b,cream);glint(23,17+b);glint(5,6-a,blue)
    elif key=="whale":
        r(2,12,6,3,blue);r(3,9+b,3,6,blue);r(6,14,6,3,"#549ccf")
        r(9,10,19,10,"#549ccf");r(13,8,13,13,blue);r(11,11,18,7,blue)
        r(13,18,14,3,cream);r(15,21,9,1,cream)
        dot(23,13,ink);r(25,16,3,1,ink);r(12,16+b,5,3,"#3476ae")
        y=3-b if branch==1 else 4
        r(15,y,7,4,ink);r(13,y+3,11,1,ink);r(15,y+2,7,1,red)
        if branch==0:
            for x,y in ((9,6),(5,3),(26,4)):
                r(x,y-a,3,3,"#86e1ff");r(x+1,y+1-a,1,1,cream)
        if branch==1:glint(8,6-a)
    elif key=="horn":
        if branch is None:
            r(3,15,16,5,"#79809a50");r(6,10,8,5,"#79809a50");r(9,6,3,4,"#79809a50")  # 只听得见，船是个影子
            for k in range(3):
                n=3+k*2;x=16+k*4
                c=gold if k<=i or i==3 else "#ffda7648"
                r(x,8-n//2,1,n+2,c);r(x-1,7-n//2,1,1,c);r(x-1,10+n//2+n%2-1,1,1,c)
        elif branch==0:
            r(5,16,22,4,"#4d5670");r(8,12,8,4,"#5d6784");r(18,8,1,8,"#4d5670")
            if i!=1:
                for n,c in ((5,"#ffe08a30"),(3,"#ffe08a60")):r(18-n,8-n,2*n+1,2*n+1,c)
                r(17,7,3,3,cream)
        else:
            r(4,16,24,2,red);r(6,18,20,3,"#8c3c50");r(14,11,9,5,cream);r(16,12,2,2,"#407292");r(20,12,2,2,"#407292");r(9,9,4,7,"#3a3448");r(9,10,4,2,gold)
            r(9-i,5-b,4+a,3,cream);r(6-i,2-b//2,5,2,"#ffffffa0")
        for j in range(4):r((j*13+i)%22-3,(3,9,17,22)[j],17,2+j%2,"#d2dae6"+("70" if branch==1 else "a0"))
    elif key=="heron":
        body,wing="#a9bccd","#64788f"
        if branch==1:
            r(1,13,8,1,"#c99a5b");r(8,12,14,4,body);r(21,9,4,4,cream);r(24,10,6,1,gold);dot(22,10,ink);r(17,9,5,1,ink)
            if i in (0,1):
                for j in range(8-a*3):r(10+j,11-j,8,1,wing if j>3 else body)
            else:
                for j in range(7-a*3):r(10+j,16+j,8,1,wing if j>3 else body)
            glint(4,5+a,cream)
        else:
            r(0,22,32,2,"#d79b63");r(4,23,2,3,"#8a5a48");r(26,23,2,3,"#8a5a48")
            r(14,17,1,5,"#c99a5b");r(18,17,1,5,"#c99a5b");r(13,22,3,1,"#c99a5b");r(17,22,3,1,"#c99a5b")
            r(8,12,13,5,body);r(6,14,12,4,wing);r(4,16,4,2,ink);r(10,11,9,1,cream)
            r(19,6,2,7,cream);r(18,9,2,4,cream);r(19,3+(a if branch is None else 0),5,3,cream);r(15,3+(a if branch is None else 0),5,1,ink);r(22,4+(a if branch is None else 0),1,1,ink)
            y=4+(a if branch is None else 0)
            r(24,y,6,1,gold)
            if branch==0:
                r(26,5,3,5,"#cfe6f4");r(26,6,1,3,blue);r(25+a*2,10,2,2,"#cfe6f4");r(24,13+b,1,2,blue);r(29,12-a,1,2,blue)
    elif key=="seal":
        fur,pale="#8d8796","#c9c2ce"
        if branch==0:
            r(6,13,19,7,fur);r(8,12,14,4,pale);r(24,9,3,8,fur);r(26,7+a,4,3,fur)
            r(2,9,9,9,fur);r(1,11,11,5,fur);dot(4,11,ink);r(4,11,1,1,cream);dot(8,11,ink);r(8,11,1,1,cream);r(5,14,4,2,pale);r(6,14,2,1,ink)
            r(13,8+a*3,3,5,"#6f6a78");r(18,11-a*3,3,5,"#6f6a78")
            if a:glint(16,5);r(11,4,1,2,blue);r(22,4,1,2,blue)
        elif branch==1:
            r(2,18,28,4,"#8a5a42");r(2,18,28,1,"#b98458");r(27,19,3,2,"#e0b080");r(24,15,1,3,"#8a5a42")
            r(9,11,15,7,fur);r(11,16,11,2,pale);r(23,13,5,4,fur);r(4,10+a,8,8-a,fur);r(5,13+a,2,1,ink);r(9,13+a,2,1,ink);r(6,15,4,2,pale);r(7,15,2,1,ink)
            for k in range(2):
                x,y=16+k*6+a,6-k*3-b//2;r(x,y,3+k,1,cream);r(x+1,y+1,1,1,cream);r(x,y+2,3+k,1,cream)
        else:
            y=6+b
            r(20,17,8,5,fur);r(9,y+2,14,16-y,fur);r(11,y,10,16-y,fur);r(12,y,6,1,pale)
            for x in (11,18):r(x,y+4,3,3,ink);r(x,y+4,1,1,cream)
            r(12,y+8,8,4,pale);r(15,y+8,2,2,ink);r(8,y+9,3,1,cream);r(21,y+9,3,1,cream)
        for j in range(6):r((j*7+i*2)%30-1,20+j%3*2,6,1,"#4f86c8" if j%2 else blue)
    elif key=="rainbow":
        colors=(red,peach,gold,mint,blue,"#7f8cf0","#c98bea")
        if branch==1:
            r(3,1,26,23,"#00000040");r(2,0,26,23,cream);r(4,2,22,16,"#7eb4e2")
            for j,c in enumerate(colors[::2]):
                for x in range(22):
                    y=6+j+(x-11)**2//14
                    if y<18:r(4+x,y,1,1,c)
            x=8+i*3;r(x,12-a,3,1,cream);r(x+3,11+a,3,1,cream);r(x+2,12,2,1,ink)
            r(6,20,9,1,"#b8a898")
        else:
            for x in range(32):
                for j,c in enumerate(colors):
                    y=7+j+(x-16)**2//17
                    if y<23:r(x,y,1,1,c)
                    y=1+(x-16)**2//26
                    if j<3 and y+j<23 and (branch==0 or x%2==i%2):r(x,y+j,1,1,colors[6-j*3]+"b0")
            if branch==0:
                for j,c in enumerate(colors):r(2+j*4,20-(j%4==i),3,3,c);r(2+j*4,20-(j%4==i),3,1,"#ffffff80")
            else:
                r(0,21,32,3,"#5478a8");r(8+i,22,6,1,cream);r(22-i,22,5,1,cream)
                for j in range(6):r(2+j*5,(j*11+i*4)%17+2,1,3,"#b8dcf4a0")
    elif key=="lantern":
        lit=branch==0
        x,y=(4 if branch==1 else 10),5+b//2
        if lit:
            for n,c in ((9,"#ffb8501c"),(6,"#ffb85030")):r(16-n,12-n,2*n+1,2*n+1,c)
        r(x+4,y-3,4,1,"#8a5a42");r(x+5,y-2,2,2,"#8a5a42");r(x+2,y,8,1,ink)
        r(x,y+2,12,9,"#ffae52" if lit else "#b8604e");r(x+1,y+1,10,11,"#ffc46a" if lit else "#c97058")
        for j in (3,6,9):r(x+j,y+1,1,11,"#e8843e" if lit else "#93483f")
        r(x+2,y+12,8,1,ink);r(x-2,y+13,16,2,"#8a5a42")
        if lit:r(x+4,y+6-a,4,5+a,cream);r(x+5,y+4+a,2,3,gold)
        if branch==1:
            r(18,2,12,16,"#00000040");r(17,1,12,16,cream);r(17,1,12,1,"#e0cda8")
            for j,w in enumerate((8,6,8,4)):r(19,4+j*3,w,1,"#a0765c")
            heart(26,12,red);glint(14,4+a)
        for j in range(5):r((j*8+i*2)%30-1,21+j%2*2,7,1,("#ffb85a" if lit else blue) if j%2 else "#4f86c8")
    elif key=="hedgehog":
        spine,tip="#5f4336","#a57d5c"
        def body(x,y):
            r(x,y+3,15,7,spine);r(x+2,y+1,11,9,spine);r(x+4,y,7,1,spine)
            for j in range(9):r(x+1+j*5%13,y+1+j*3%7,1,2,tip)
            r(x+13,y+4,5,5,"#e8c49a");r(x+18,y+6,1,2,ink);r(x+14,y+5,1,2,ink);r(x+3,y+10,3,1+a,"#c89a72");r(x+10,y+10,3,2-a,"#c89a72")
        if branch==0:
            for j in range(14):r(1+j,15-j//4,1,3+j//2,"#ffe9a050")
            r(0,15,3,3,blue)
            body(7+a,11)
            for j,(x,y) in enumerate(((26,5),(24,9),(27,12),(24,15),(28,18))):r(x,y,6,5,("#3f8f5a","#57b06a")[j%2])
            r(28,8,2,2,red);r(26,14,1,1,red)
        elif branch==1:
            for j,w in enumerate((5,9,11,13,13,15,15,15,13,13,11,9)):r(10-w//2,10+j,w,1,spine)
            for j in range(11):r(5+j*7%11,12+j*4%8,1,2,tip)
            for x,y in ((4,11),(8,9),(13,9),(16,12)):r(x,y,1,1,tip)
            r(11,17,6,4,"#e8c49a");r(12,18,2,1,ink);r(17,19,1,1,ink);r(9,20,3,2,"#c89a72")
            r(21,17,10,2,cream);r(22,19,8,3,blue);r(23,17,6,1,"#4f86c8")
            for k in range(2):
                x,y=18+k*5,8-k*4-a;r(x,y,3+k,1,cream);r(x+1,y+1,1,1,cream);r(x,y+2,3+k,1,cream)
        else:
            body(5,11)
            for x,y in ((21,3),(27,6)):
                y+=a if x<25 else -a
                r(x,y,3,1,gold);r(x+2,y+1,1,2,gold);r(x+1,y+2,1,1,gold);r(x+1,y+4,1,1,gold)
    elif key=="violin":
        def note(x,y,c):r(x,y,1,5,c);r(x+1,y,2,1,c);r(x-1,y+4,2,2,c)
        if branch==0:
            r(0,1,32,22,"#3a3550")
            for n in range(6):
                x,y=2+n%3*10,3+n//3*10
                r(x,y,8,8,"#ffd98a" if (n+i)%5 else "#ffeab8");r(x+3,y+2,2,2,ink);r(x+2,y+4,4,4,ink)
                up=(i+n)%2;r(x+1,y+3+up,1,2,ink);r(x+6,y+3+up,1,2,ink)
        elif branch==1:
            r(9,12,11,10,cream);r(11,6,9,8,cream);r(11,4,2,3,cream);r(18,4,2,3,cream);r(11,6,3,2,peach);r(15,12,4,4,peach)
            r(13,9,1,2,ink);r(17,9,1,2,ink);r(15,11,1,1,red)
            x=(21,24,27,24)[i];r(19,20,4,2,cream);line(22,20,x,13,cream);line(23,20,x+1,13,cream)
            note(4,5+a,gold);note(28,2-a+1,mint)
        else:
            r(5,1,18,22,"#5a4a5c");r(6,2,16,20,"#ffc86c");r(6,12,16,1,"#e0a050")
            r(9,4,6,5,"#f2c9a4");r(9,3,6,2,"#4a3240");r(8,4,2,4,"#4a3240");r(13,6,1,1,ink)
            r(8,9,7,8,"#3b5c96");r(8,17,3,5,ink);r(12,17,3,5,ink)
            r(13,9,4,3,"#b8562f");r(17,10,4,1,"#8a3a24");r(14,10,1,1,gold);r(15,11,6,1,"#3b5c96");r(20,9,1,2,"#f2c9a4")
            line(12+b,13,17+b,5,cream);r(11+b,12,3,2,"#f2c9a4")
            r(5,22,18,1,"#8a6a70");note(26,9-b,gold);note(29,2+a,peach)
    elif key=="snow":
        if branch==0:
            r(3,21,26,3,cream);r(8,13,15,9,"#f4f8ff");r(10,5,11,9,"#ffffff");r(20,14,3,7,"#c8d8f0");r(18,6,3,7,"#dce8f8")
            r(11,2,9,3,red);r(10,4,11,1,"#a8404c");r(13,8,1,2,ink);r(17,8,1,2,ink);r(15,10,5,1,peach);r(15,16,1,1,ink);r(15,19,1,1,ink)
            line(7,14,3,10-a,"#8a5a42");line(23,14,28,10+a,"#8a5a42")
            for j in range(6):r((j*11+i)%31,(j*5+i*3)%20,1,1,cream)
        else:
            r(3,0,26,24,"#8a5a48");r(5,2,22,20,"#2c3d6c")
            for j in range(5):r(6+j*4,19-j%2,1,2,"#9ab8dc60")
            if branch==1:
                y=9+i
                for n,c in ((6,"#ffd27a24"),(4,"#ffd27a48")):r(16-n,y-n+2,2*n,2*n,c)
                r(15,y-3,2,2,"#fff0c0");r(14,y-1,4,2,gold);r(13,y+1,6,4,gold);r(14,y+5,4,1,peach);r(14,y+1,1,2,cream)
                r(15,2,1,y-5,"#c8e0f8")
            else:
                for x,y,u,v in ((16,3,16,19),(9,7,23,15),(9,15,23,7)):line(x,y,u,v,"#ffffff")
                for x,y in ((14,5),(18,5),(14,17),(18,17),(9,10),(23,10),(9,12),(23,12)):r(x,y,1,1,"#ffffff")
                r(15,10,3,3,"#bfe0ff")
                for j,(x,y) in enumerate(((8,4),(24,4),(8,19),(24,18))):
                    if j==i:glint(x,y,cream)
    elif key=="blackout":
        r(0,0,32,24,"#10142c")
        dark="#1c2242"
        for x,y,w in ((0,12,6),(7,7,6),(14,10,5),(20,5,6),(27,11,5)):r(x,y,w,24-y,dark)
        if branch==1:
            for j in range(26):
                x,y=j*7%32,(j*7%32)//3+j*5%6-3
                if y>=0:r(x,y,1,1,(cream,"#b8a8ff",blue)[j%3] if (j+i)%4 else "#5a6090")
            for j in range(9):r(j*4,j*4//3,5,2,"#c8b8ff26")
            for x,y,w in ((0,16,6),(7,13,6),(14,15,5),(20,18,6),(27,17,5)):r(x,y,w,24-y,"#080a1a")
        else:
            for n in range(14):
                x,y=(1,3,8,10,15,17,21,23,28,30)[n%10],15+n//10*4+n%3*2
                if branch is None and (i==0 or n==i*3):r(x,y,1,1,gold)
            if branch==0:
                r(21,14,3,3,"#ffb85040");r(22,15,1,1,gold)
                r(0,21,32,3,"#a06a4c")
                for n,c in ((7,"#ffb85020"),(4,"#ffb85048")):r(10-n,9-n,2*n+1,2*n+1,c)
                r(8,12,5,9,cream);r(8,12,2,4,"#ffffff");r(6,20,9,2,gold);r(9,6+a,3,5-a,gold);r(10,4+a,1,3,peach);r(10,9,1,2,cream)
            elif i:r(27,3,3,3,"#d8d8c8")
            if branch is None:r(0,22,32,2,"#26406c");r(4+i*3,22,8,1,gold)
    elif key=="runners":
        def runner(x,y,shirt,hair,beat,up=False):
            r(x+1,y,4,2,hair);r(x+1,y+2,4,3,"#f2c9a4");r(x+4,y+3,1,1,ink);r(x+1,y+5,4,5,shirt)
            if up:r(x-1,y+1-beat,1,5,"#f2c9a4");r(x+6,y+1-beat,1,5,"#f2c9a4");r(x+1,y+10,1,4,ink);r(x+4,y+10,1,4,ink)
            elif beat:r(x-1,y+6,2,1,"#f2c9a4");r(x+5,y+5,2,1,"#f2c9a4");r(x-1,y+10,3,1,ink);r(x-1,y+11,1,2,ink);r(x+4,y+10,2,2,ink);r(x+5,y+12,2,2,ink)
            else:r(x+5,y+7,1,2,"#f2c9a4");r(x+2,y+10,2,4,ink)
        if branch==0:
            r(0,1,1,21,cream);r(30,1,2,21,cream);r(1,1,29,4,red)
            for j in range(7):r(2+j*4+a,2,2,2,cream)
            runner(1,9-a,blue,"#5a3a34",1-a);runner(9,9-a,mint,ink,a);runner(20,8-a,gold,"#a85a3a",a,True)
            r(24,14,7,1,peach)
        elif branch==1:
            runner(1,8,blue,"#5a3a34",a,True);runner(10,8,mint,ink,1-a,True)
            x,y=19,14-a
            r(x,y,9,4,cream);r(x+8,y-3,5,5,cream);r(x+8,y-5,1,2,cream);r(x+12,y-5,1,2,cream);r(x+9,y-2,1,1,ink);r(x+11,y-2,1,1,ink);r(x-2,y-3,2,4,cream);r(x+2,y,3,2,peach)
            r(x+(0 if a else 2),y+4,2,3,cream);r(x+(8 if a else 6),y+4,2,3,cream)
        else:
            runner(1,9-a,blue,"#5a3a34",a);runner(11,8+a,red,"#d8a45a",1-a);runner(21,8-a,gold,ink,a)
            r(28,6-b,2,5,"#f2c9a4")
    elif key=="eclipse":
        def moon(x,y,n,c):
            for j in range(-n,n+1):
                w=int(math.sqrt(n*n+n*.7-j*j));r(x-w,y+j,2*w+1,1,c)
        if branch==1:
            r(3,3,26,19,"#00000040");r(2,2,26,19,cream);r(2,2,26,2,"#c9a27a")
            for j in range(4):
                x=6+j*6;moon(x,11,2,(gold,"#c8875a","#8a4638",gold)[j])
                if j in (1,3):r(x-2 if j==1 else x+1,9,2,5,"#5a4a5c")
            for j in range(3):r(5+j*7,17,5,1,"#a0765c")
            line(20+a,20,28+a,11,gold);line(21+a,20,29+a,11,peach);r(19+a,20,2,2,ink)
        else:
            if branch==0:
                for n,c in ((12,"#fff0c014"),(11,"#fff0c024")):moon(16,12,n-(i%2),c)
                moon(16,12,9,"#fff0c0");moon(15,11,8,"#fffae4")
                for x,y,w in ((11,8,3),(18,13,4),(13,16,2),(19,6,2)):r(x,y,w,2,"#e4d4a0")
            else:
                moon(16,12,9,"#f8dca0");r(12,9,3,2,"#d8b880");r(18,15,3,2,"#d8b880")
                for j in range(-9,10):  # 影子一帧一帧往里走
                    w=int(math.sqrt(81+6.3-j*j));u=min(2*w+1,max(0,w-3+i*2+int(math.sqrt(120-j*j))-9))
                    r(16-w,12+j,u,1,"#8c4636");r(16-w+u-1,12+j,1 if u else 0,1,"#b8683e")
            glint(3,4+a,cream);glint(29,20-a,cream);r(28,3,1,1,cream);r(4,19,1,1,cream)
    elif key=="robin":
        def bird(x,y,open_=False,down=False):
            back,breast="#8a6a4e","#ee6a3c"
            r(x+1,y+5,10,7,back);r(x-3,y+9,5,2,"#6a4e3a");r(x+5,y+6,7,6,breast);r(x+6,y+12,4,1,cream);r(x+2,y+7,4,3,"#6a4e3a")
            hy=y+4 if down else y
            r(x+5,hy,7,6,back);r(x+8,hy+1,5,5,breast);r(x+9,hy+2,1,1,ink)
            if down:r(x+12,hy+5,2,2,ink)
            elif open_:r(x+13,hy+1,2,1,gold);r(x+13,hy+4,2,1,gold)
            else:r(x+13,hy+3,2,1,gold)
            r(x+5,y+13,1,3,"#c99a5b");r(x+8,y+13,1,3,"#c99a5b")
        def note(x,y,c):r(x,y,1,5,c);r(x+1,y,2,1,c);r(x-1,y+4,2,2,c)
        r(0,22,32,2,"#d79b63");r(3,23,2,3,"#8a5a48");r(27,23,2,3,"#8a5a48")
        if branch==0:
            bird(4,6,down=bool(a))
            for x,y in ((19,21),(22,20),(25,21),(28,21),(21,21)):r(x,y,2,1,"#f0d8a0")
            if a:r(18,16,1,1,"#f0d8a0")
        elif branch==1:
            bird(2,6,open_=not a);note(20,8-a,gold);note(26,4+a,mint);note(29,13-a,peach)
            r(20,16+a,2,1,cream);r(23,15-a,2,1,cream)
        else:
            bird(8,6-(i==1),open_=i<2)
            if i<2:note(26,6-i,gold)
            else:note(28,2+i,gold)
    return p


def placement(event,still=False):
    key=event.key
    t=0 if still else event.age
    phase=0 if still else int(t*4)%4
    wave=math.sin(t*1.3)
    gone=0 if still else event.elapsed
    x,y={"fox":(121,131),"parcel":(181,134),"ticket":(182,137),
         "cup":(130,49),"wool":(210,87),"bloom":(273,30),"rain":(277,136),
         "duck":(126,140),"plane":(140,103),"train":(106,104),
         "star":(48,42),"whale":(258,15),
         "horn":(140,150),"heron":(186,131),"seal":(236,150),"rainbow":(206,1),
         "lantern":(120,150),"hedgehog":(126,131),"violin":(188,2),"snow":(168,2),
         "blackout":(206,2),"runners":(112,131),"eclipse":(224,1),"robin":(186,131)}[key]
    if key=="fox":
        x+=min(67,int((t if event.branch!=0 else t-gone)*11))
    if key=="wool": x+=int(wave*12)
    if key=="plane":
        x=35+(t*37)%329
        y-=10*math.sin(t*2) if event.branch!=1 else 2*wave
    if key=="train":
        x=25+(t*26)%347 if event.branch is None else (143 if not event.branch else 250)+wave*6
    if key=="duck":x=116+(t*11)%165
    if key in ("whale","star"):
        x=120+(t*17)%170
        y=4+wave*4
    if key=="horn":x=140+(t*3)%110 if event.branch is not None else 170
    if key=="seal":x+=wave*9
    if key=="lantern":x=120+(t*4)%150
    if key=="hedgehog":  # 找不到路时来回转，带上路就往前走
        x+=20+wave*14 if event.branch is None else 54 if event.branch else min(70,gone*7)
    if key=="runners":x=114+(t*22)%166 if event.branch!=1 else 184
    if key=="heron" and event.branch==1:x,y=186+min(105,gone*14),138+wave*4  # 朝右飞，贴着水面
    if key=="ticket":y+=wave*2
    return round(x),round(y),phase
