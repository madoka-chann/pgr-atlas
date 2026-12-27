# 半成品：第 2 批，没做完，没有接进地图
"""羽琴酒店（ZX05312BA、ZX05313BA、ZX05315BA）：班恩首都的大酒店，意向条约晚会当夜。裙楼剖开看金碧辉煌的厅堂，塔楼剖开一间客房，天台上有两个人看着城市，烟花升起来。"""
import b4,town
from b4 import *
from tex import T
R=62.;K=b4.Kit(T,R,-6.,seed=5313,NT=4,step=2.6);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-23.,23.,-15.,20.;PH=11.;Z=.7
TX0,TX1,TY0,TY1=-14.,14.,6.,20.;NF=10;FH=3.6;TH=PH+NF*FH
HY=9.   # 大厅的后墙
def podium():
    M.box('stone',0,(Y0+Y1)/2,-.4,X1-X0+1,Y1-Y0+1,Z+.38);K.floor('tile',X0+.5,X1-.5,Y0,HY,Z)
    f=lambda l,n,z=1.6:[dict(x=(i+.5)*l/n,z=Z+z,w=2.3,h=6.2,depth=.35,arch='round',back='glow' if (i%3) else '!win',uvr=L.W8(7),reveal='gold',frame=('gold',.2,.12)) for i in range(n)]
    ln=Y1-Y0;K.edge((X1,Y0),(X1,Y1),PH,'stone',f(ln,7));K.edge((X0,Y1),(X0,Y0),PH,'stone',f(ln,7));bk=f(X1-X0,9);bk[4]=dict(x=23,z=Z,w=3.4,h=3.6,depth=.4,back='!win',uvr=L.W8(5),reveal='gold',frame=('gold',.2,.12));K.edge((X1,Y1),(X0,Y1),PH,'stone',bk)
    pth=[(X1,Y0),(X1,Y1),(X0,Y1),(X0,Y0)];M.mould('gold',pth,[(0,-.9),(.5,-.5),(.5,-.2),(.25,-.1),(.25,.8),(-.4,.8),(-.4,0)],z=PH,closed=False);M.mould('trim',pth,[(0,0),(.25,0),(.25,1.1),(0,1.3)],z=0,closed=False)
    # 大厅里面：两侧多面体铜墙、分叉的柱子、后墙三道拱
    for x,r in((X0+.5,90),(X1-.5,-90)):
        with M.at(x,Y0 if r>0 else HY,Z,r):
            n=HY-Y0;M.panel('bronze',n,PH-Z);[K.card('facet',(i+.5)*n/4,-.14,1.,n/4-1.3,7.4) for i in range(4)];[M.box('gold',i*n/4,-.2,0,.5,.4,PH-Z) for i in range(5)];M.box('gold',n/2,-.2,8.8,n,.4,.3,bot=True);M.box('glow',n/2,-.36,8.6,n,.1,.12,bot=True)
    with M.at(X0+.5,HY,Z):
        n=X1-X0-1;M.panel('bronze',n,PH-Z,[dict(x=x,z=0 if i==2 else 1.2,w=4.4,h=7.4 if i==2 else 6.,depth=.7,arch='seg',back='glow',reveal='gold',frame=('gold',.3,.2)) for i,x in enumerate((5.5,14,22.5,31,39.5))]);[M.box('gold',x,-.25,0,.7,.5,PH-Z) for x in(1.2,9.75,18.2,26.8,35.25,43.8)]
        for x in(5.5,14,31,39.5):   # 拱里的折线灯饰
            p=[(x-1.4,.55,2.6),(x-.3,.5,5.6),(x+.3,.5,3.4),(x+1.4,.5,6.2),(x+.2,.5,4.6),(x-1.2,.5,5.2)];[M.beam('white',a,b,.1,caps=False) for a,b in zip(p,p[1:])] if 0 else [M.beam('bronze',(a[0],-.0,a[2]),(b[0],-.0,b[2]),.14,caps=False) for a,b in zip(p,p[1:])]
        M.box('stone',22.5,-1.2,0,7,2.2,.5);[M.box('stone',22.5,-2.6-i*.4,0,7,.42,.38-i*.13) for i in range(3)]
    for x in(-15.4,15.4):
        for y in(-12.4,-5.2,2.,HY-.9):
            M.box('gold',x,y,Z,1.5,1.5,.5);M.tube('bronze',[(x,y,Z+.5),(x,y,6.8)],[.52,.46],8);M.box('gold',x,y,6.7,1.3,1.3,.3,bot=True)
            for a,b in((-1,0),(1,0),(0,1),(0,-1)):M.beam('bronze',(x,y,6.9),(x+a*3.,y+b*3.,PH-.5),.34,.4)
        M.beam('gold',(x,Y0+.2,PH-.4),(x,HY,PH-.4),.5,.7)
    # 天窗只留骨架，从上面能看见大厅
    for y in np.linspace(Y0+.3,HY-.3,5):M.beam('bronze',(X0+.5,y,PH-.3),(-15.4,y,PH-.3),.3,.4);M.beam('bronze',(15.4,y,PH-.3),(X1-.5,y,PH-.3),.3,.4)
    for x in(-9.,0,9.):M.beam('bronze',(x,-1.6,PH+.4),(x,HY,PH+.4),.2,.3)
    for y in np.linspace(-1.6,HY-.4,4):M.beam('bronze',(-15.4,y,PH-.2),(15.4,y,PH-.2),.24,.5)
    K.slab('conc',X0+.3,TX0,HY,Y1-.3,PH,.4,'bronze');K.slab('conc',TX1,X1-.3,HY,Y1-.3,PH,.4,'bronze');K.slab('conc',TX0,TX1,HY-.0,TY0+.0 if TY0>HY else HY+.4,PH,.4,'bronze')
    for x in(-18.6,18.6):M.box('steel',x,15,PH,3.4,3,1.8);[M.tube('dark',[(x+q,15,PH+1.8),(x+q,15,PH+1.95)],.6,8,cap=True) for q in(-.8,.8)]
    # 门廊
    
    for x in(-8.4,8.4):        # 门廊只留柱子和灯，顶棚拿掉
        for y in(Y0-1.2,Y0-6.):M.mould('stone',M.reg(4,.62,PI/4,x,y),[(0,0),(.12,0),(.12,.8),(0,.9)],z=0);M.tube('gold',[(x,y,.8),(x,y,4.6)],[.3,.24],9);M.box('gold',x,y,4.6,.8,.8,.2);M.tube('glow',[(x,y,4.8),(x,y,5.1),(x,y,5.6),(x,y,5.8)],[.2,.4,.4,.1],8,cap=True)
        M.beam('gold',(x,Y0-1.2,4.4),(x,Y0-6.,4.4),.22,.3)
    [M.box('stone',0,Y0-.7-i*.42,-.1,14,.44,Z+.05-i*.16) for i in range(4)]
def lobby():
    """喷泉在正中（画面 1019），礼花、横幅、拍照的人和围在中间的主角。"""
    z=Z+.02;x,y=0.,3.4;o=M.reg(8,4.1,PI/8,x,y);M.mould('stone',o,[(0,0),(.0,.75),(-.5,.75),(-.5,.45)],z=z);M.poly('teal',M.reg(8,3.65,PI/8,x,y),z=z+.55);M.mould('gold',o,[(0,.1),(.06,.1),(.06,.24),(0,.24)],z=z)
    for i in range(18):a=i/18*2*PI;L.crown(M,x+2.7*C(a),y+2.7*S(a),z+.4,.8,.9,'hedge',rng,2,False)
    for a,b,h in((0,0,6.6),(-.8,.25,5.2),(.85,.1,4.6)):M.box('bronze',x+a,y+b,z+.4,.8,.8,h);M.quad('teal',(x+a-.28,y+b-.42,z+.5),(x+a+.28,y+b-.42,z+.5),(x+a+.28,y+b-.42,z+h),(x+a-.28,y+b-.42,z+h))
    for q in(6.6,9.6):[M.box('gold',a,b,z,w,d,.03) for a,b,w,d in((0,-13.4+(q-6.6)*.35,q*2,.12),(-q,-7.4,.12,12-(q-6.6)*.7),(q,-7.4,.12,12-(q-6.6)*.7))]
    M.quad('red',(-2.,Y0-9,.06),(2.,Y0-9,.06),(2.,Y0-2.2,.06),(-2.,Y0-2.2,.06));K.floor('red',-2.,2.,Y0,-3.6,z+.01)
    K.card('banner',0,1.2 if 0 else -.4,8.,12.6,2.1);[M.beam('gold',(e*6.4,-.36,8.),(e*6.4,-.36,PH-.2),.08) for e in(-1,1)];M.beam('gold',(-6.5,-.36,10.15),(6.5,-.36,10.15),.12)
    for y0 in(-10.6,-5.4,5.6):   # 各式礼花：拉花和彩球
        for s_ in range(4):
            a,b=-15.4+s_*7.7,-15.4+(s_+1)*7.7;c=('red','gold','teal','plum')[(s_+int(y0))%4];Q=[(a+(b-a)*t,y0,PH-.6-1.7*4*t*(1-t)) for t in np.linspace(0,1,7)]
            for p,q in zip(Q,Q[1:]):M.quad(c,(*p[:2],p[2]-.28),(*q[:2],q[2]-.28),q,p);M.quad(c,p,q,(*q[:2],q[2]-.28),(*p[:2],p[2]-.28))
            if s_ and abs(b)<16:M.rock(('gold','white','red')[s_%3],a,y0,PH-1.5,.55,rng,(1,1,1),1);[M.quad(c,(a+k*.16-.05,y0,PH-3.2),(a+k*.16+.05,y0,PH-3.2),(a+k*.16+.05,y0,PH-1.9),(a+k*.16-.05,y0,PH-1.9)) for k in(-2,-1,0,1,2)]
    for x in(-9.4,9.4):K.chandelier(x,-7.4,7.2,1.5,10,3.2,'gold',True)
    # 主角乔纳森和丹黛菈，围着的人；台前的签约桌
    K.man(-.55,-6.6,z,-80,'white','hair',1.84,.5);K.man(.45,-6.5,z,-95,'plum','hair2',1.68,.15);cs=['black','sheet','red','blue','black','coatb','white','teal']
    town.crowd(K,[(3.*C(t)*1.05,-6.8+2.7*S(t)) for t in np.linspace(.3,5.98,11) if not 4.3<t<5.1],cs,z,face=(0,-6.6));town.crowd(K,[(x+rng.normal(0,.5),y+rng.normal(0,.4)) for x,y in((-11,-11),(-10,-10),(-11.8,-9.4),(10.4,-10.8),(11.6,-10),(-11,-3.4),(-10,-2.6),(9.8,-3.4),(11,-2.6),(10.2,-1.8),(-7,6.6),(7.4,6.4),(8.4,7),(-18.6,-8),(-19,-1),(18.8,-6),(19,1.4))],cs[::-1],z)
    for x,y,r in((-5.4,-10.8,52),(5.6,-10.9,128),(-6.8,-7.6,12),(6.6,-5.2,195)):    # 摄影师和三脚架
        K.man(x,y,z,r,'black','dark',1.76,.95);a=math.radians(r);u,v=x+.7*C(a),y+.7*S(a);[M.beam('iron',(u,v,z+1.3),(u+.4*C(q),v+.4*S(q),z),.04,caps=False) for q in(0,2.1,4.2)]
        with M.at(u,v,z+1.3,r):M.box('black',0,0,0,.34,.24,.24);M.tube('dark',[(.16,0,.12),(.4,0,.12)],[.08,.1],7,cap=True);M.box('white',.02,0,.26,.1,.26,.14)
    for x,y in((-19,-12),(-19,-4.6),(19,-11),(19,-2)):     # 酒台
        M.box('white',x,y,z,1.3,4.,.9);[M.tube('gold',[(x+q,y+w,z+.9),(x+q,y+w,z+1.18)],[.04,.08],5,cap=True) for q in(-.3,.1,.4) for w in np.linspace(-1.6,1.6,6)]
    for x,y in((-13,-13.4),(13,-13.4),(-13,6.6),(13,6.6)):town.potted(K,x,y,z,'hedge','white',2.3,.9)
def tower():
    n=9;l=TX1-TX0;z0=PH;i0=6;zr=PH+2*FH;w=6.6;xr=5.4            # 客房：第三层偏东
    op=[dict(x=l/2+xr,z=zr+.15,w=w,h=FH-.35,depth=.3,back=None,reveal='gold',frame=('gold',.2,.12))]
    K.edge((TX0,TY0),(TX1,TY0),TH,'fhot',op,z0=z0,ov=-z0);d=TY1-TY0;K.edge((TX1,TY0),(TX1,TY1),TH,'fhot',z0=z0,ov=-z0);K.edge((TX1,TY1),(TX0,TY1),TH,'fhot',z0=z0,ov=-z0);K.edge((TX0,TY1),(TX0,TY0),TH,'fhot',z0=z0,ov=-z0)
    for x in np.linspace(TX0,TX1,n+1):
        for e,y in((-1,TY0-.2),(1,TY1+.2)):
            if e<0 and xr-w/2-.2<x<xr+w/2+.2:M.beam('trim',(x,y,z0),(x,y,zr-.1),.5,.45);M.beam('trim',(x,y,zr+FH+.1),(x,y,TH),.5,.45)
            else:M.beam('trim',(x,y,z0),(x,y,TH),.5,.45,caps=False)
    for y in np.linspace(TY0,TY1,5):[M.beam('trim',(e*(TX1+.2),y,z0),(e*(TX1+.2),y,TH),.45,.5,caps=False) for e in(-1,1)]
    q=[(TX0,TY0),(TX1,TY0),(TX1,TY1),(TX0,TY1)];[M.mould('gold',q,[(0,-.25),(.55,-.1),(.55,.25),(0,.35)],z=PH+k*FH) for k in(5,9)];M.mould('trim',q,[(0,-1.1),(.9,-.3),(.9,.3),(.5,.4),(.5,1.),(-.2,1.),(-.2,0)],z=TH);M.poly('deck',q,z=TH+.03)
    for x in(TX0,TX1):[M.box('gold',x+(-.1 if x<0 else .1),y,TH-7.4,.9,.9,9.4,taper=.6) for y in(TY0,TY1)]
    # 客房内景（画面 1197）
    a,b,yb=xr-w/2+.02,xr+w/2-.02,TY0+6.2;K.room(a,b,TY0+.3,yb,zr+.12,FH-.3,'sheet','wood');M.poly('white',[(a,TY0+.3),(b,TY0+.3),(b,yb),(a,yb)][::-1],z=zr+FH-.2);z=zr+.14
    M.add('!rug',[(a+.5,TY0+.5,z+.03),(b-.5,TY0+.5,z+.03),(b-.5,TY0+3.8,z+.03),(a+.5,TY0+3.8,z+.03)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)]);M.box('dwood',xr,yb-1.5,z,2.3,2.7,.5);M.box('white',xr,yb-1.4,z+.5,2.15,2.4,.24);M.box('blue',xr,yb-1.9,z+.55,2.25,1.5,.26);M.box('dwood',xr,yb-.12,z,2.6,.2,1.9);M.box('dwood',xr,yb-3.,z,2.4,.24,.95);[M.box('white',xr+e*.55,yb-.6,z+.74,.8,.5,.2) for e in(-1,1)];M.box('red',xr,yb-3.7,z,1.7,.55,.5);[(M.box('dwood',xr+e*1.9,yb-.5,z,.8,.6,.75),M.tube('glow',[(xr+e*1.9,yb-.5,z+.8),(xr+e*1.9,yb-.5,z+1.2)],[.2,.12],7,cap=True)) for e in(-1,1)];K.man(xr+.2,yb-1.9,z+.2,-90,'white','hair',1.55,.3)
def roof():
    """天台：护栏外沿坐着两个人（ZX05313BA:27–29），后面是楼梯间和机房。"""
    z=TH+.05;K.rail([(TX0+.6,TY0+1.6,z),(-3.4,TY0+1.6,z)],'gold',1.1,1.6);K.rail([(3.4,TY0+1.6,z),(TX1-.6,TY0+1.6,z)],'gold',1.1,1.6);K.rail([(TX0+.6,TY0+1.6,z),(TX0+.6,TY1-.5,z),(TX1-.6,TY1-.5,z),(TX1-.6,TY0+1.6,z)],'gold',1.1,2.)
    for x,c,h in((-.55,'blue','hair'),(.5,'black','hair2')):     # 坐在天台边缘
        y=TY0-.15;Q=z+.95;M.tube(c,[(x,y,Q),(x,y,Q+.3),(x,y,Q+.72),(x,y,Q+.82)],[.26,.2,.24,.09],8);M.tube('skin',[(x,y,Q+.8),(x,y,Q+.92),(x,y,Q+1.1)],[.07,.115,.09],7,cap=True);M.tube(h,[(x,y+.03,Q+.86),(x,y+.03,Q+1.06),(x,y+.02,Q+1.18)],[.13,.14,.05],7,cap=True)
        if c=='blue':M.tube(h,[(x,y+.12,Q+1.05),(x,y+.2,Q+.6),(x+.05,y+.26,Q+.2)],[.13,.16,.05],6)
        for e in(-.1,.1):M.tube(c,[(x+e,y,Q+.1),(x+e,y-.75,Q+.12),(x+e,y-.78,Q-.45)],[.1,.09,.07],5)
    M.box('trim',-6,TY0+9.4,z,5.4,4.6,3.4,top='conc');M.mould('gold',[(-8.7,TY0+7.1),(-3.3,TY0+7.1),(-3.3,TY0+11.7),(-8.7,TY0+11.7)],[(0,0),(.3,.1),(.3,.4),(0,.45)],z=z+3.);M.box('dark',-6,TY0+7.06,z,1.3,.1,2.4);M.box('glow',-6,TY0+7.,z+2.55,1.2,.12,.16)
    M.box('steel',4,TY0+10,z,3.6,2.6,1.8);[M.tube('dark',[(4+q,TY0+10,z+1.8),(4+q,TY0+10,z+1.95)],.7,9,cap=True) for q in(-.9,.9)];M.tube('steel',[(10,TY0+10,z+1),(10,TY0+10,z+3.8),(10,TY0+10,z+4.4)],[1.5,1.5,.2],12);[M.beam('iron',(10+1.1*C(a),TY0+10+1.1*S(a),z),(10+1.1*C(a),TY0+10+1.1*S(a),z+1.1),.16) for a in(.8,2.4,3.9,5.5)];M.tube('steel',[(-6,TY0+9.4,z+3.4),(-6,TY0+9.4,z+10)],[.16,.05],6)
    [town.potted(K,x,TY0+3.2,z,'hedge','white',1.6,.7) for x in(-12,-8.6,-5.2,5.2,8.6,12)];[town.bench(K,x,TY0+4.6,180,'wood',z) for x in(-9,9)]
    for m,x,y,zz,s_ in(('fwa',-15,17,58,13),('fwb',9,21,62,15),('fwc',24,14,51,10),('fwa',-31,18,48,8)):
        for r in(-14,76):
            with M.at(x,y,zz,r):M.add('!'+m,[(-s_/2,0,-s_/2),(s_/2,0,-s_/2),(s_/2,0,s_/2),(-s_/2,0,s_/2)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
def city():
    for a in((-42,14,90,17,14,9,'f1',0),(-44,-6,90,14,13,6,'f2',0),(43,12,-90,16,14,8,'f3',2),(43.5,-7,-90,14,13,7,'f1',0),(-27,38,180,15,12,10,'f3',2),(-8,43,180,14,11,8,'f2',0),(10,42.5,180,14,12,11,'f1',3),(29,37.5,180,14,12,7,'f2',0)):town.highrise(K,*a[:3],a[3],a[4],a[5],a[6],'trim' if a[6]=='f2' else 'steel','stone' if a[6]=='f2' else 'conc',step=a[7],mast=6 if a[7] else 0)
    for x,y,r,c in((-9,-24.6,0,'black'),(10,-25.4,180,'white'),(-20,-37.5,0,'red'),(16,-37.4,0,'black'),(3,-42,180,'sheet'),(-34,-41.8,180,'white'),(29,-30.6,40,'black') if 0 else (34,-37.6,0,'blue')):P.car(x,y,r,c,burnt=False,L=5.,B=1.95)
    for x in(-30,-15,15,30):K.streetlamp(x,-33.6,6.);K.streetlamp(x,-46.2,6.) if abs(x)<30 else None
    for x in(-31,-26,26,31):K.tree(x,-24 if abs(x)<30 else -17,rng.uniform(6.5,8),'leaf',6,.36)
    for x in(-20,-14,14,20):L.crown(M,x,-19.4,0,1.2,1.5,'hedge',rng,3,False);M.mould('stone',M.reg(4,1.7,PI/4,x,-19.4),[(0,0),(.2,0),(.2,.4),(0,.4)])
    for x in np.arange(-24,25,8):K.tree(x,-53.4,rng.uniform(4.4,5.4),'leaf',5,.36)
    for x in(-20,-12,-4,4,12,20):L.crown(M,x,-49.6,0,1.2,1.2,'hedge',rng,2,False);town.bench(K,x+4,-50,180,'wood')
    M.mould('stone',M.reg(16,5.6,0,0,-33),[(0,0),(0,.4),(-.3,.4),(-.3,.1)],z=0);[L.crown(M,3.8*C(a),-33+3.8*S(a),.1,1.1,1.1,'hedge',rng,2,False) for a in np.arange(0,6.2,.7)];M.tube('bronze',[(0,-33,0),(0,-33,.9)],[1.2,1.],10,cap=True);[M.tube('gold',[(q*.2,-33,.9),(q*.5,-33,2.),(q*.32,-33,3.4),(q*.75,-33,4.4)],[.2,.16,.12,.05],6,cap=True) for q in(-1,0,1)];[M.beam('gold',(-.7+i*.0-q*.0,-33,1.3+q*.35),(.7,-33,1.3+q*.35),.06) for i in(0,) for q in range(6)]
    town.crowd(K,[(-3.4,-19),(3.2,-20.4),(-4.6,-22.4),(6.2,-21.6),(-24,-30.6),(-12,-31.4),(8,-30.8),(22,-31),(12,-49),(-6,-50)],['black','white','red','blue','sheet','plum'])
def main():
    podium();lobby();tower();roof();city()
    asp,pv,gr=photo('worn_asphalt',4,8,mean=(96,98,104),sat=.1,flat=.4),photo('concrete_floor_worn_001',3,6,mean=(188,184,178),sat=.12,flat=.4),photo('leafy_grass',4,8,mean=(84,110,74),sat=.4,flat=.5);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        c=g(pv,6)*np.where((np.minimum(X%2,Y%2)<.06),.74,1)[...,None];q=np.minimum.reduce([np.abs(Y+40)-5.2,np.maximum(np.abs(np.abs(X)-31)-2.9,Y+40),np.maximum(np.abs(Y-28)-2.6,np.abs(X)-33),np.maximum(np.abs(hyp(X*.8,Y+33)-9.6)-2.3,-Y-40)]);c=mix(g(asp,8),c,smooth(q,-.05,.1));c=mix(c,rgb(X,(222,218,208)),(1-smooth(np.abs(q-.18),.13,.22))*.9)
        ln=((np.abs(Y+40)<.12)&((X/3)%1<.55)&(np.abs(X)<50))|((np.abs(np.abs(X)-31)<.1)&((Y/3)%1<.55)&(Y>-34)&(Y<25));c=mix(c,rgb(X,(236,226,190)),ln*.9);cw=(np.abs(X)<3.6)&(np.abs(Y+40)<4.8)&((X/1.0)%1<.5);c=mix(c,rgb(X,(232,230,224)),cw*.85);c=mix(g(gr,8),c,smooth(np.minimum(hyp(X,Y+33)-5.4,np.maximum(np.abs(Y+53)-2.6,np.abs(X)-26)),-.1,.1))
        return c*(.92+.16*g(n2,30))[...,None]
    K.done(col,skip=('leaf','hedge','fwa','fwb','fwc'),rad=8)
main()
