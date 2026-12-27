# 半成品：第 2 批，没做完，没有接进地图
"""第二监狱（ZX03505BA、ZX03517BA）：九龙夜航船最底层的牢区。船身横着切下一段，南面的船壳拿掉：两层空牢房，正中那间装铁门的关着最后一个囚犯摇篮，隔壁是管理室；上面是明亮的甲板。"""
import b4,town
from b4 import *
from tex import T
R=48.;K=b4.Kit(T,R,-6.,seed=3517,NT=4,step=2.2);M,rng,P=K.M,K.rng,K.P
HX=38.;YS,YN=-11.,12.4;Z1,Z2,Z3=1.,5.4,9.9;YB=4.4      # YB：牢房栅栏那条线
PR=[(9.,-3.),(11.8,-.6),(12.9,2.),(13.4,6.),(13.5,Z3+1.1)]
SP=(-5.2,3.4)     # 摇篮那间；管理室紧挨在东边
def hull():
    pv=[0]+list(np.cumsum([math.dist(a,b) for a,b in zip(PR,PR[1:])]))
    for (a,b),(y0,z0),(y1,z1),m in zip(zip(pv,pv[1:]),PR,PR[1:],('red','red','hull','hull')):
        n=8
        for i in range(n):x0,x1=HX-2*HX*i/n,HX-2*HX*(i+1)/n;M.quad(m,(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),uv=[(-x0,a),(-x1,a),(-x1,b),(-x0,b)])
    M.box('white',0,13.05,2.,2*HX,.2,.16,bot=True)
    for z,y in((4.6,13.3),(9.3,13.55)):M.beam('iron',(-HX,y,z),(HX,y,z),.3,.36)
    for i in range(15):x=-35+i*5.;M.beam('iron',(x+2.5,12.95,2.1),(x+2.5,13.5,Z3+1),.12,.12,caps=False)
    for z,yy in((3.4,13.1),(7.8,13.5)):          # 舷窗，外面看
        for x in np.arange(-34.4,35,5.3):
            M.tube('iron',[(x,yy-.1,z),(x,yy+.16,z)],.56,12);M.tube('dark',[(x,yy-.1,z),(x,yy+.05,z)],.44,12,cap=True);[M.tube('steel',[(x+.5*C(a),yy+.1,z+.5*S(a)),(x+.5*C(a),yy+.22,z+.5*S(a))],.05,4,cap=True) for a in np.arange(0,6.2,1.05)]
    for x in(-27,-6,16,31):M.tube('rust',[(x,13.1,3.9 if x<0 else 5.4),(x,13.75,3.8 if x<0 else 5.3)],.3,8,cap=True)
    [M.beam('iron',(20+e*.35,13.75,-.4),(20+e*.35,13.95,Z3+1.2),.09) for e in(-1,1)];[M.beam('iron',(19.65,13.8+.02*i,.1+i*.5),(20.35,13.8+.02*i,.1+i*.5),.06) for i in range(22)]
    # 南面切口：只剩水线附近的船壳
    S_=[(-8.,-3.),(-10.4,-.6),(YS,Z1-.3)]
    for (y0,z0),(y1,z1) in zip(S_,S_[1:]):
        for i in range(8):x0,x1=-HX+2*HX*i/8,-HX+2*HX*(i+1)/8;M.quad('red',(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1),uv=[(x0,z0),(x1,z0),(x1,z1),(x0,z1)])
    M.box('steel',0,YS+.12,Z1-.32,2*HX,.36,.34)
    # 两头的横剖面：肋骨和舱壁
    for e in(-1,1):
        X=e*HX;q=[(YS,-3.),(9.,-3.),(12.9,2.),(13.4,Z3+1),(YB+3,Z3+1),(YB+3,Z2),(YS+4,Z1),(YS,Z1)];V=[(X,y,z) for y,z in q];o=list(range(8))
        M.add('dark',V,[(y,z) for y,z in q],[tuple(o) if e>0 else tuple(o[::-1])]);M.add('dark',[(X-e*.06,y,z) for y,z in q],q,[tuple(o[::-1]) if e>0 else tuple(o)])
        for z in(Z1,Z2,Z3):y0=YS if z==Z1 else YB-2.;M.beam('steel',(X,y0,z-.15),(X,13.2,z-.15),.3,.36)
        for a,b in zip(PR,PR[1:]):M.beam('steel',(X,*a),(X,*b),.34,.34)
        for y in(YB,8.6):M.beam('steel',(X,y,-1),(X,y,Z3),.3,.3)
        [M.beam('iron',(X+e*.05,y,-1.8),(X+e*.05,y+1.6,Z1-.4),.16) for y in(-8,-4,0,4,8)]
def cellbars(x0,x1,y,z,h,door=None,m='iron',lamp=True,low=False):
    """一间牢房的铁栅栏，带门、读卡器红灯和门顶灯（画面 711）。"""
    H_=h
    [M.beam(m,(x0,y,z+q),(x1,y,z+q),.1,.12,caps=False) for q in(.06,H_*.42,H_-.1)];n=max(6,int((x1-x0)/.34));dx=door if door is not None else (x0+x1)/2
    for i in range(1,n):M.beam(m,(x0+(x1-x0)*i/n,y,z),(x0+(x1-x0)*i/n,y,z+H_),.055,caps=False)
    for e in(-.62,.62):M.beam(m,(dx+e,y-.03,z),(dx+e,y-.03,z+H_),.14,caps=False)
    M.beam(m,(dx-.62,y-.05,z+2.5),(dx+.62,y-.05,z+2.5),.14);M.box(m,dx+.35,y-.06,z+1.05,.5,.1,.3);M.box('glowr',dx+.45,y-.13,z+1.17,.09,.04,.09)
    if lamp:M.box('white',dx,y-.08,z+2.62,.8,.1,.16)
def bunk(x,y,z,rot=0,two=True):
    with M.at(x,y,z,rot):
        for q in((.45,1.55) if two else (.45,)):M.box('plate',0,0,q-.06,.95,2.1,.08,bot=True);M.box('sheet',0,0,q+.02,.86,2.,.12);M.box('white',0,.8,q+.14,.6,.36,.09)
        [M.beam('iron',(a,b,0),(a,b,2. if two else .8),.06,caps=False) for a in(-.47,.47) for b in(-1.04,1.04)]
def port(x,z,lit=False,s_=1.):
    y=YN-.02;M.tube('steel',[(x,y,z),(x,y-.14,z)],.52*s_,12);M.tube('sun' if lit else 'teal',[(x,y,z),(x,y-.05,z)],.42*s_,12,cap=True);[M.beam('iron',(x+q*s_,y-.12,z-.4*s_),(x+q*s_,y-.12,z+.4*s_),.04,caps=False) for q in(-.15,.15)]
def cell(x0,x1,z,h,i):
    w=x1-x0;K.floor('conc',x0,x1,YB,YN,z+.02);port((x0+x1)/2,z+2.5,i%3==0);e=1 if i%2 else -1;xm=(x0+x1)/2;bunk(xm-e*(w/2-.65),YN-1.4,z);M.box('plate',xm+e*(w/2-.4),YN-.6,z,.55,.6,.42);M.tube('white',[(xm+e*(w/2-.4),YN-.6,z+.42),(xm+e*(w/2-.4),YN-.6,z+.5)],.24,8);M.box('plate',xm+e*(w/2-.3),YN-2.6,z+.85,.5,.9,.06,bot=True);M.box('steel',xm+e*(w/2-.55),YN-3.6,z,.4,.4,.45)
    if i%4==1:M.box('sheet',xm,YB+2,z+.03,1.,.7,.1,rot=30)
def prison():
    M.box('chk',0,(YS+YN)/2,Z1-.4,2*HX-.1,YN-YS-.1,.4);[M.add('!stripe',[(a,YB-.55,Z1+.02),(a+4.,YB-.55,Z1+.02),(a+4.,YB-.25,Z1+.02),(a,YB-.25,Z1+.02)],[(0,0),(2,0),(2,1),(0,1)],[(0,1,2,3)]) for a in np.arange(-37.4,34,4.4)]
    with M.at(-HX,YN,0):M.panel('cwall',2*HX,Z3-Z1,[],f=lambda u,d,v:(u,-d,Z1+v))
    h1=Z2-Z1-.35;cs=[-37.6,-32.3,-27.,-21.7,-16.4,-11.,SP[0],SP[1],9.6,14.9,20.2,25.5,30.8]
    for i,(a,b) in enumerate(zip(cs,cs[1:])):
        M.box('cwall',a,(YB+YN)/2,Z1,.24,YN-YB,h1)
        if i in(6,7):continue
        cell(a+.12,b-.12,Z1,h1,i);cellbars(a+.12,b-.12,YB,Z1,h1)
    M.box('cwall',30.8,(YB+YN)/2,Z1,.24,YN-YB,h1);M.box('cwall',-37.6+.0,YB+.0,Z1,.3,.3,h1)
    # 二层：楼板、栏杆走廊、同样空着的牢房
    h2=Z3-Z2-.35;K.slab('chk',-HX+.1,HX-.1,YB-2.1,YN,Z2,.35,'plate');K.rail([(-HX+.2,YB-2.,Z2),(29,YB-2.,Z2)],'iron',1.05,2.2,.07);c2=list(np.linspace(-37.6,29.8,13))
    for i,(a,b) in enumerate(zip(c2,c2[1:])):M.box('cwall',a,(YB+YN)/2,Z2,.24,YN-YB,h2);cell(a+.12,b-.12,Z2,h2,i+2);cellbars(a+.12,b-.12,YB,Z2,h2)
    M.box('cwall',29.8,(YB+YN)/2,Z2,.24,YN-YB,h2)
    for x in np.arange(-35,36,7.):M.beam('steel',(x,YB-1.9,Z1),(x,YB-1.9,Z2-.3),.26);M.box('white',x+3.5,YB-1.4,Z2-.42,2.2,.24,.1,bot=True);M.box('sun',x+3.5,YB-1.4,Z2-.47,2.,.16,.06,bot=True);M.box('white',x+3.5,YB-1.2,Z3-.42,2.2,.24,.1,bot=True)
    [K.pipe([(-37.5,YB-.9-q,Z2-.62),(37.5,YB-.9-q,Z2-.62)],.1,'rust' if q else 'steel',6) for q in(0,.34)]
def cradle():
    """摇篮的牢房（ZX03505BA:38–44、ZX03517BA:32–64）：不同于普通栅栏的铁门，没有任何电子设备，狭小的舷窗斜射进光，板床上一把手枪。前墙切低好往里看。"""
    a,b=SP;h1=Z2-Z1-.35;z=Z1+.03;K.floor('conc',a+.1,b-.1,YB,YN,z);M.box('cwall',b,(YB+YN)/2,Z1,.24,YN-YB,h1)
    # 铁门：敞开着
    M.box('plate',a+.55,YB,Z1,1.1,.4,h1);M.box('plate',a+1.95,YB,Z1+2.75,1.7,.4,h1-2.75);M.box('plate',a+3.05,YB,Z1,.5,.4,h1);M.box('plate',(a+3.3+b)/2,YB,Z1,b-a-3.3,.4,.62);M.box('steel',(a+3.3+b)/2,YB,Z1+.62,b-a-3.3,.44,.06)
    with M.at(a+1.1,YB-.2,z,-112):M.box('iron',.8,0,0,1.6,.18,2.7);[M.box('plate',.8,0,q,1.5,.26,.16) for q in(.3,1.3,2.3)];[M.tube('steel',[(x,-.13,y),(x,-.17,y)],.05,5,cap=True) for x in(.15,.8,1.45) for y in(.38,1.38,2.38)];M.box('dark',.8,-.12,1.75,.6,.04,.2);M.tube('gold',[(1.4,-.14,1.1),(1.4,-.3,1.1)],.09,7,cap=True)
    port(.6,Z1+2.7,True,.86);y0,y1=YB+1.4,YN-2.3;M.add('sun',[(-1.2,y0,z+.02),(-.2,y0,z+.02),(.3,y1-1.6,z+.02),(-.7,y1-1.6,z+.02)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])     # 舷窗光斑
    x,y=.8,YN-2.;M.box('wood',x,y,z+.42,2.7,1.1,.12,bot=True);[M.beam('iron',(x+p*1.2,y+q*.45,z),(x+p*1.2,y+q*.45,z+.42),.07,caps=False) for p in(-1,1) for q in(-1,1)];M.box('sheet',x+.9,y,z+.54,.7,.9,.12);M.box('gun',x-.95,y-.2,z+.55,.34,.07,.09,rot=20);M.box('gun',x-1.08,y-.26,z+.55,.1,.07,.05,rot=20)
    # 坐在床边的老人，抬头看舷窗；胤站在他面前
    X,Y=x-.05,y-.3;q=z+.5;M.tube('sheet',[(X,Y,q),(X,Y,q+.3),(X+.02,Y-.04,q+.6),(X+.02,Y-.04,q+.68)],[.29,.24,.22,.09],8);M.tube('skin',[(X+.02,Y-.05,q+.66),(X+.02,Y-.05,q+.8),(X+.02,Y-.03,q+.96)],[.07,.12,.08],7,cap=True);M.tube('hair',[(X+.02,Y+.04,q+.7),(X+.02,Y+.04,q+.9),(X+.02,Y,q+1.02)],[.13,.14,.06],7,cap=True);[M.tube('sheet',[(X+e*.12,Y,q+.08),(X+e*.13,Y-.5,q+.08),(X+e*.13,Y-.52,z)],[.11,.09,.06],5) for e in(-1,1)]
    K.man(-1.7,YB+3.3,z,38,'robe','dark',1.82,.4);M.quad('gold',(-1.95,YB+3.12,z+.95),(-1.6,YB+2.98,z+.95),(-1.6,YB+2.98,z+1.02),(-1.95,YB+3.12,z+1.02))
    M.box('plate',a+.5,YN-.7,z,.55,.6,.42);M.box('steel',a+.45,YB+3.4,z,.4,.4,.45);[M.beam('dark',(a+.26,YN-2.4-i*.13,z+1.3),(a+.26,YN-2.4-i*.13,z+1.65),.02,.03,caps=False) for i in range(24)]          # 二十多年的刻痕
    # 管理室
    a,b=SP[1]+.12,9.48;K.floor('chk',a,b,YB,YN,z);M.box('cwall',(a+b)/2,YB,Z1,b-a,.3,.9);[M.beam('plate',(x,YB,Z1+.9),(x,YB,Z2-.35),.16) for x in(a+.1,(a+b)/2,b-.1)];K.desk(a+2.6,YB+2.6,z,2.4,1.,180,'plate');K.chair(a+2.6,YB+3.6,z,0,'navy','iron');K.shelf(b-1.,YN-.5,z,1.7,2.3,.6,0,'iron',('sheet','navy','lac'),4);M.box('dwood',a+1.6,YN-.12,z+1.3,1.5,.1,1.);[M.tube('gold',[(a+1.05+i*.22,YN-.2,z+2.1-j*.4),(a+1.05+i*.22,YN-.2,z+1.88-j*.4)],.035,4) for i in range(6) for j in range(2)]
    M.box('ember',a+2.,YB+2.6,z+.84,.24,.24,.32);K.man(a+4.3,YB+2.,z,150,'teal','hair2',1.86,.2);port(a+3.9,Z1+2.7,False);bunk(b-.8,YB+1.6,z,0,False)
def front():
    """过道南边：矮墙切开的两组牢房、提灯笼来过的路、通向甲板的楼梯、红漆大字。"""
    z=Z1+.02
    for x0,n in((-37.2,4),(14.4,2)):
        w=5.2
        for i in range(n):
            a=x0+i*w;[M.box('cwall',a+q,-6.4,Z1,.2,6.,1.15) for q in((0,w) if i==n-1 else (0,))];M.box('cwall',a+w/2,-9.3,Z1,w,.2,.55);bunk(a+.8,-7.6,z,0,False);M.box('plate',a+w-.55,-8.7,z,.55,.6,.42);K.floor('conc',a+.1,a+w-.1,-9.2,-3.4,z)
            [M.beam('iron',(a+j*w/14,-3.4,z),(a+j*w/14,-3.4,z+1.15 if not(5<j<9) else z+2.5),.055,caps=False) for j in range(1,14)];M.beam('iron',(a,-3.4,z+1.15),(a+w,-3.4,z+1.15),.1);M.beam('iron',(a+w*.36,-3.4,z+2.5),(a+w*.64,-3.4,z+2.5),.1)
    [K.crate(x,y,z,s_,r,'wood','iron') for x,y,s_,r in((-14.4,-8.4,1.3,6),(-12.8,-8.8,1.1,20),(-14.2,-6.9,.9,40),(11.6,-8.6,1.2,-8))];[P.drum(x,y,z,'rust') for x,y in((-11.2,-9.2),(-10.5,-8.5),(10.2,-9.4))];K.table(0,-7.2,z,3.,1.2,'plate');[K.chair(x,y,z,r,'plate','iron') for x,y,r in((-1,-6,0),(1,-6,0),(0,-8.4,180))]
    # 灯笼：只有一只灯笼的光（ZX03505BA:29）
    x,y=-7.6,-.2;K.man(x,y,z,20,'teal','hair2',1.86,.8);M.beam('dwood',(x+.4,y+.05,z+1.15),(x+1.3,y+.3,z+1.35),.05);M.tube('iron',[(x+1.3,y+.3,z+1.35),(x+1.3,y+.3,z+1.1)],.02,4);M.tube('ember',[(x+1.3,y+.3,z+.62),(x+1.3,y+.3,z+.7),(x+1.3,y+.3,z+.95),(x+1.3,y+.3,z+1.04)],[.12,.24,.24,.1],8,cap=True);K.man(x-1.5,y-.3,z,15,'white','dark',1.68,.1)
    # 地标灯
    [M.box('glowg',x,q,Z1+.01,.3,.12,.05) for x in np.arange(-34,30,6) for q in(-2.9,3.2)]
    # 楼梯间：东头，从牢区一直通到甲板
    M.box('cwall',34.4,YN-.3,Z1,6.6,.3,Z3-Z1);K.card('paint',34.4,YN-.5,Z1+2.4,6.,1.32);n=14
    K.stairs('plate',32.8,YB-5.,Z1,1.7,(Z2-Z1)/n,.42,n,0,False);K.slab('chk',31,37.6,YB+.9 if 0 else YB+.88,YB+3.,Z2,.3,'plate');K.stairs('plate',35.8,YB+2.9,Z2,1.7,(Z3+1.-Z2)/n,-.42,n,0,False);[M.beam('iron',(x,YB-5.,Z1+1.),(x,YB+.9,Z2+1.),.07) for x in(31.9,33.7)];[M.beam('iron',(x,YB+2.9,Z2+1.),(x,YB-3.,Z3+2.),.07) for x in(34.9,36.7)]
    K.card('paint',-24.,YN-.0,Z1+30,1,1) if 0 else None;M.box('cwall',-18.2,1.4 if 0 else -9.6,Z1,0.01,.01,.01) if 0 else None
    # 西头一堵完整的水泥墙，红漆大字
    with M.at(-HX+.12,YS+.4,Z1,90):M.panel('cwall',13.,Z2-Z1-.4);K.card('paint',6.4,-.05,1.3,8.6,1.9)
def deck():
    """上面是明亮的甲板（ZX03505BA:28）：琉璃瓦小楼、摊位、灯笼、货箱。"""
    z=Z3+1.;K.slab('wood',-HX+.1,HX-.1,YB+1.6,13.4,z,.35,'plate');M.box('plate',0,YB+1.6,Z3-.1,2*HX,.3,1.05);[M.beam('steel',(x,YB+1.6,z-.5),(x,12.4,z-.5),.24,.4) for x in np.arange(-35,36,7.)];K.slab('plate',-HX+.1,HX-.1,YB,YB+1.7,Z3,.3)
    K.rail([(-HX+.2,13.2,z),(HX-.2,13.2,z)],'lac',1.1,2.4,.1);K.rail([(-HX+.2,YB+1.7,z),(34,YB+1.7,z)],'iron',1.05,2.4,.07)
    for x,w,h in((-21,8.6,3.6),(3,11,4.2)):
        y=10.;d=4.6;M.box('cwall',x,y,z,w,d,h) if 0 else None;Q=[(x-w/2,y-d/2),(x+w/2,y-d/2),(x+w/2,y+d/2),(x-w/2,y+d/2)];M.walls('lac',Q,z+h,{0:[dict(x=(i+.5)*w/4,z=z+.9 if i not in(1,2) else z+.05,w=w/4-.6,h=1.9 if i not in(1,2) else 2.7,depth=.15,back='ember',reveal='dwood',frame=('dwood',.12,.07)) for i in range(4)],2:[dict(x=(i+.5)*w/3,z=z+1,w=1.6,h=1.6,depth=.15,back='ember',reveal='dwood',frame=('dwood',.12,.07)) for i in range(3)]},z0=z)
        M.gable('roof',x-w/2,x+w/2,y-d/2,y+d/2,z+h,1.9,over=.9,th=.2,fascia='gold',hip0=1.6,hip1=1.6);M.ridge('gold',(x-w/2+1.4,y,z+h+1.95),(x+w/2-1.4,y,z+h+1.95),.4,.3)
        for e in(-1,1):   # 起翘的檐角和灯笼
            M.beam('roof',(x+e*(w/2+.7),y-d/2-.7,z+h-.5),(x+e*(w/2+1.5),y-d/2-1.4,z+h+.4),.3,.16);u,v=x+e*(w/2-.3),y-d/2-.65;M.tube('iron',[(u,v,z+h-.35),(u,v,z+h-.8)],.02,4);M.tube('ember',[(u,v,z+h-1.5),(u,v,z+h-1.36),(u,v,z+h-.95),(u,v,z+h-.8)],[.14,.32,.32,.14],8,cap=True);M.box('lac',x+e*(w/2-.4),y-d/2-.5,z,.24,.24,h-.2)
    for x,c in((-33,'lac'),(-29.6,'teal'),(-13,'canvas'),(-9.4,'lac'),(13,'teal'),(16.6,'canvas')):
        M.box('wood',x,8.4,z,2.4,1.1,.9);[M.beam('dwood',(x+a*1.2,8.4+b*.8,z),(x+a*1.2,8.4+b*.8,z+2.4),.09,caps=False) for a in(-1,1) for b in(-1,1)];M.quad(c,(x-1.5,7.2,z+2.1),(x+1.5,7.2,z+2.1),(x+1.5,9.5,z+2.8),(x-1.5,9.5,z+2.8));M.quad(c,(x-1.5,9.5,z+2.76),(x+1.5,9.5,z+2.76),(x+1.5,7.2,z+2.06),(x-1.5,7.2,z+2.06));[M.box(str(rng.choice(['gold','lac','teal','sheet'])),x-.8+i*.55,8.3,z+.9,.4,.6,rng.uniform(.15,.4)) for i in range(4)]
    for i,x in enumerate(np.arange(-36,35,4.)):x1=x+4;P.cable((x,7.,z+3.6),(x1,7.,z+3.6),.35,4,.05);M.tube('ember',[(x+2,7.,z+2.75),(x+2,7.,z+2.85),(x+2,7.,z+3.12),(x+2,7.,z+3.2)],[.1,.2,.2,.1],7,cap=True);M.beam('dwood',(x,7.,z),(x,7.,z+3.7),.12,caps=False)
    P.container if 0 else None
    for x,y,c,zz in((23.5,10.6,0,0),(23.5,10.6,2,2.6),(30.4,10.8,1,0)):
        with M.at(x,y,z+zz):M.box(('lac','plate','teal')[c%3],0,0,0,6.1,2.44,2.6);[M.beam('iron',(-3+i*.75,-1.25,.1),(-3+i*.75,-1.25,2.5),.1,caps=False) for i in range(9)];[M.beam('iron',(-3+i*.75,1.25,.1),(-3+i*.75,1.25,2.5),.1,caps=False) for i in range(9)]
    town.crowd(K,[(-31,6.8),(-26,7),(-15.5,7.2),(-11,6.9),(-4.6,7.3),(9.8,7.2),(14.8,6.9),(19,8.2),(-34,11.6),(-3,12.4),(12,11.6)],['navy','teal','white','coatr','sheet','coatb'],z);M.tube('steel',[(33.6,11,z+2.6),(33.6,11,z+7.2)],[.12,.05],5);K.pipe([(-37,11.6,z),(-37,11.6,z+2.),(-37,12.6,z+2.4)],.35,'lac',8)
def main():
    hull();prison();cradle();front();deck()
    W=L.Water((44,66,84),(80,110,128),(120,146,154),seed=7,scale=1.3,foam=.7,caps=.7)
    def col(X,Y,g):d=box_d(X,Y,-HX,HX,-10.6,12.6);return W(X,Y,d+.2,5.)
    K.done(col,skip=('paint',),sk='skirtw',rad=8)
main()
