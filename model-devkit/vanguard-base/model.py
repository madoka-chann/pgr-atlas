# 半成品：第 2 批，没做完，没有接进地图
"""先遣队基地（ZX06610BA、06611BA、06612BA、06613BA）：红雾里最后一座基地。力场罩被打出过洞，外面全是废墟和猩红的结晶。南面剖开：一层大门、吊床、医务室、仓库；二层实验室、走廊和种蒲公英的花圃；三层力场发生器和操作台。"""
import b4
from b4 import *
from bx import *
from tex import T
R=62.
n0,n1_=st.noise(fbm(px=512,seed=51,lo=2,hi=20,beta=1.8),130),st.noise(fbm(px=512,seed=52,lo=4,hi=60,beta=1.5),40)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x,y);return ((n0(x,y)-.4)*8+(n1_(x,y)-.5)*2.2)*smooth(q,33,48)
K=b4.Kit(T,R,-7.,seed=6611,h=h,NT=4,step=2.6);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-19.,19.,-5.,12.;FH=5.2;Z=[.5,.5+FH,.5+2*FH];RF=34.
def chamfer(x0,x1,y0,y1,c):return [(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)]
def rwin(l,n,z,w=3.4,hh=1.7):return [dict(x=(i+.5)*l/n,z=z,w=w,h=hh,depth=.35,back='teal' if (i+int(z))%3 else 'glowb',reveal='iron',frame=('hull',.2,.12)) for i in range(n)]
def shell():
    M.box('conc',0,3.5,-1.5,X1-X0+5,Y1-Y0+5,1.75);M.mould('steel',chamfer(X0-1.2,X1+1.2,Y0-1.2,Y1+1.2,2.4),[(.3,0),(.3,.3),(0,.55)],z=0)
    for f in range(3):
        x0,x1,y1=(X0,X1,Y1) if f<2 else (-12.,12.,Y1-1.5);z=Z[f];H=FH;c=1.6
        out=[(x1,Y0),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,Y0)]
        for a,b in zip(out,out[1:]):
            l=math.dist(a,b);n=int(l//6.2);K.edge(a,b,z+H,'panel',rwin(l,n,z+1.5) if n else (),z0=z-.3)
        ins=[(x0+.35,Y0),(x0+.35,y1-.35),(x1-.35,y1-.35),(x1-.35,Y0)]
        for a,b in zip(ins,ins[1:]):K.edge(a,b,z+H-.35,'inwall',z0=z)
        K.slab('mfloor',x0,x1,Y0,y1,z+.02,.42,'steel');M.beam('hull',(x0,Y0-.02,z-.2),(x1,Y0-.02,z-.2),.24,.46)
        for x in(x0,x1):M.box('hull',x,Y0+.2,z,.8,.8,H)
        M.mould('hull',[(x0-.1,Y0),(x0-.1,y1-c),(x0+c,y1+.1),(x1-c,y1+.1),(x1+.1,y1-c),(x1+.1,Y0)][::-1],[(0,0),(.35,.15),(.35,.5),(0,.65)],z=z+H-.55,closed=False)
        [M.box('orange',s*x1*1.0 if 0 else s*(x1+.02),2,z+.4,.08,7,.22) for s in(-1,1)]
    # 顶：二层露台、三层屋顶后半
    K.slab('steel',X0,-12.35,Y0,Y1,Z[2]+.02,.42);K.slab('steel',12.35,X1,Y0,Y1,Z[2]+.02,.42);K.rail([(-12.6,Y0+.2,Z[2]),(X0+.2,Y0+.2,Z[2]),(X0+.2,Y1-1.6,Z[2])],'hull');K.rail([(12.6,Y0+.2,Z[2]),(X1-.2,Y0+.2,Z[2]),(X1-.2,Y1-1.6,Z[2])],'hull')
    zt=Z[2]+FH;K.slab('panel',-12.4,12.4,3.4,Y1-1.1,zt+.4,.5,'steel')
    for x,r,q in((-7.5,1.5,1.5),(7.4,1.1,2.2)):M.tube('hull',[(x,7,zt+.4),(x,7,zt+.4+q),(x,7,zt+.7+q)],[r,r,r*.6],12,cap=True)
    P.mast(10.6,8.6,8,'steel',zt+.3,.12,2);P.lattice((-11,8.6,zt+.3),(-11,8.6,zt+7),1.1,.5,5,'steel',.1,.06);M.tube('hull',[(-11,8.6,zt+7),(-11.5,8.,zt+7.5),(-11.9,7.5,zt+8.)],[.2,.9,1.2],12)
    for x,y in((-15.8,3),(15.8,6)):M.box('iron',x,y,Z[2],3.2,2.4,1.5);M.tube('steel',[(x,y,Z[2]+1.5),(x,y,Z[2]+1.8)],.9,12,cap=True);M.box('steel',x,y-1.25,Z[2]+.3,2.6,.06,.9)
def ceil(x0,x1,y,z,n=2,m='glowb'):
    for i in range(n):K.tubelamp(x0+(i+.5)*(x1-x0)/n,y,z+FH-.75,2.6,0,m)
def wall(x,z,y0=None,door=True):
    y0=Y0+.4 if y0 is None else y0;l=Y1-.3-y0;o=[dict(x=1.9,z=.02,w=1.5,h=2.5,depth=.12,back=None,reveal='hull')] if door else []
    with M.at(x-.1,Y1-.3,z,-90):M.panel('inwall',l,FH-.4,o)
    with M.at(x+.1,y0,z,90):M.panel('inwall',l,FH-.4,[dict(e,x=l-e['x'],depth=0) for e in o])
    M.quad('hull',(x-.1,y0,z),(x+.1,y0,z),(x+.1,y0,z+FH-.4),(x-.1,y0,z+FH-.4))
def medbed(x,y,z,r,who=None,c='coatb',hr='hair2'):
    with M.at(x,y,z,r):
        M.box('hull',0,0,0,.9,1.2,.5,taper=.7);M.box('steel',0,0,.5,1.1,2.4,.12);M.box('teal',0,0,.62,1.,2.3,.14)
        M.beam('steel',(.9,.8,0),(.9,.8,2.6),.1);M.beam('steel',(.9,.8,2.6),(.2,.3,2.4),.1);M.tube('hull',[(.1,.2,2.45),(.1,.2,2.25)],[.3,.62],10,cap=True);M.tube('glowb',[(.1,.2,2.24),(.1,.2,2.2)],.5,10,cap=True)
        if who:K.lie(0,0,.55,90,c,hr,1.65)
def ground_floor():
    z=Z[0]+.03;a,b=-5.4,9.;wall(a,z);wall(b,z)
    # 左：大门和克里斯的吊床
    ceil(X0,a,5,z,2);x=-12.4;M.box('iron',x,Y1-.5,z,5.2,.3,4.2)
    for e in(-1,1):M.box('steel',x+e*1.25,Y1-.72,z+.1,2.3,.2,3.8);M.beam('hull',(x+e*2.3,Y1-.86,z+.4),(x+e*.3,Y1-.86,z+1.9),.18,.1);M.beam('hull',(x+e*.3,Y1-.86,z+1.9),(x+e*2.3,Y1-.86,z+3.5),.18,.1);M.box('glowr',x+e*.3,Y1-.88,z+2.6,.1,.05,.5)
    P0,P1=np.array([-17.6,1.2,z+1.9]),np.array([-13.,1.2,z+1.9]);[M.beam('steel',(q[0],q[1],z),(q[0],q[1],z+2.2),.12) for q in(P0,P1)];n=6
    for i in range(n):
        t0,t1=i/n,(i+1)/n;f=lambda t,e:(P0+(P1-P0)*t)-[0,e*.55*math.sin(PI*t),1.35*math.sin(PI*t)-.12*abs(e)*math.sin(PI*t)];sheet(K,'canvas',f(t0,-1),f(t1,-1),f(t1,1),f(t0,1))
    for i in range(9):M.tube('green' if i%3 else 'brass',[(-17+i*.38,-.5+.3*(i%3),z),(-17+i*.38,-.5+.3*(i%3),z+.24),(-17+i*.38,-.5+.3*(i%3),z+.36)],[.06,.06,.025],6,cap=True)
    for i in range(3):K.crate(-9.4+i*1.1,.2,z,.8,0,'steel','iron',.5);[M.box(('iron','orange','brass')[i],-9.6+i*1.1+q*.18,.2,z+.5,.12,.5,.14) for q in range(4)]
    K.man(-10.4,5.2,z,-90,'red','hair2',1.86,.3);K.man(-13.6,6.,z,-60,'coatd','dark',1.78,.1);K.man(-15.6,5.6,z,-80,'coatw','hair',1.74,.1)
    # 中：医务室，三张床，几乎空了的储物格
    ceil(a,b,4,z,3,'glow');medbed(-3.2,6.4,z,0,True,'red','hair2');medbed(1.2,6.4,z,0,True,'coatd','dark');medbed(5.6,6.4,z,0,True,'teal','hair')
    x=2.;M.box('hull',x,Y1-.75,z+.9,9.6,.6,2.4);[M.box('dark',x-4.2+i*1.4,Y1-1.07,z+1.02+k*.76,1.2,.05,.62) for i in range(7) for k in range(3)];[M.box('white',x-4.4+i*1.4,Y1-1.1,z+1.04+k*.76,.22,.1,.34) for i,k in((0,2),(4,1),(5,0))]
    M.box('hull',1.4,.4,z,4.4,1.,.95,top='steel');[M.beam('steel',(-.4+i*.45,.2,z+.98),(-.3+i*.45,.62,z+.98),.05) for i in range(8)];K.man(2.,1.45,z,-90,'coatw','red',1.72,.6);K.man(-1.6,.6,z,0,'white','hair',1.12,.4);K.console(7.6,1.2,z,1.8,20,'hull')
    # 右：仓库
    ceil(b,X1,4,z,1);
    for i in range(3):K.shelf(10.6+i*2.9,Y1-1.,z,2.6,3.2,.8,0,'iron',('hull','teal','orange') if i<2 else ('hull',),4)
    M.box('iron',17.9,3.4,z+.8,.2,5.4,2.4);[M.beam('black',(17.6,1.2+i*.9,z+1.),(17.6,1.4+i*.9,z+2.9),.16,.12) for i in range(3)];[K.crate(11.+(i%3)*1.3,1.+(i//3)*1.4,z,1.1,rng.uniform(0,20),'hull','orange',.9) for i in range(5)];K.crate(11.3,1.2,z+.9,1.,12,'hull','orange',.8)
def second_floor():
    z=Z[1]+.03;a,b=-4.,8.6;wall(a,z);wall(b,z)
    # 左：莉奥拉的实验室，五枚“钥匙”，冷蓝光
    ceil(X0,a,4,z,3);
    with M.at(-11.6,Y1-.42,z+1.4):M.box('iron',0,.02,0,7.6,.1,2.6);K.card('scr',-1.6,-.06,.15,4.,2.3) if 0 else M.add('!scr',[(-3.6,-.06,.15),(.6,-.06,.15),(.6,-.06,2.45),(-3.6,-.06,2.45)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)]);[M.add('!scr',[(1.,-.06,.15+k*1.2),(3.6,-.06,.15+k*1.2),(3.6,-.06,1.2+k*1.2),(1.,-.06,1.2+k*1.2)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)]) for k in(0,1)]
    M.box('hull',-11.6,Y1-1.6,z,8,1.2,.85,top='steel');[M.box('sheet',-14.8+i*1.05,Y1-1.7+.2*(i%2),z+.86,.42,.3,.03+.05*(i%3),rot=i*17) for i in range(7)];[M.tube('white',[(-8.6+i*.28,Y1-1.9,z+.86),(-8.6+i*.28,Y1-1.9,z+1.02)],.075,8) for i in range(4)]
    K.chair(-11.4,Y1-3.,z,180,'hull','iron');K.man(-9.4,Y1-3.6,z,120,'white','hair2',1.68,.4)
    for i in range(5):x=-16.6+i*2.5;M.tube('hull',[(x,2,z),(x,2,z+.9),(x,2,z+1.)],[.62,.5,.62],10,cap=True);M.tube('glowb',[(x,2,z+1.),(x,2,z+1.3),(x,2,z+2.),(x,2,z+2.4)],[.02,.24,.24,.02],6);M.tube('hull',[(x,2,z+2.7),(x,2,z+2.95)],[.62,.5],10,cap=True);[M.beam('steel',(x+e*.55,2,z+1),(x+e*.55,2,z+2.8),.06,caps=False) for e in(-1,1)]
    # 中：走廊、长椅、花圃，日光灯下五只咖啡杯
    ceil(a,b,7.6,z,2);M.box('hull',2.4,2.2,z,7.4,2.6,.62);M.box('soil',2.4,2.2,z+.6,7.,2.2,.08);[M.beam('steel',(2.4+e*3.4,2.2,z+.6),(2.4+e*3.4,2.2,z+2.9),.1) for e in(-1,1)];M.box('steel',2.4,2.2,z+2.9,7.2,.7,.14,bot=True);M.box('glow',2.4,2.2,z+2.8,6.8,.5,.1,bot=True)
    for i in range(5):
        x=-.2+i*1.3;y=1.8+.3*(i%2);M.tube('white',[(x,y,z+.66),(x,y,z+1.)],[.17,.22],9);M.poly('soil',M.reg(8,.19,0,x,y),z=z+.96)
        for k in range(4):q=k*1.57+i;M.beam('green',(x,y,z+.96),(x+.24*C(q),y+.24*S(q),z+1.14),.07,.02)
        M.beam('green',(x,y,z+.96),(x+.03,y,z+1.6),.035);M.rock('yellow',x+.03,y,z+1.64,.12,rng,(1,1,.7),2)
    M.box('steel',5.2,Y1-1.1,z+.4,3.6,.6,.12);[M.box('iron',5.2+e*1.5,Y1-1.1,z,.12,.5,.4) for e in(-1,1)];K.man(-1.6,4.6,z,-35,'white','hair',1.12,.15);M.box('green',-1.42,4.5,z+.62,.2,.24,.26);[K.door(0,0) for _ in()];[M.box('hull',-1.+i*3.2,Y1-.42,z,1.5,.1,2.6) for i in range(2)]
    # 右：起居间，隔热毯床铺（画面 1449）、尤里安的终端
    ceil(b,X1,4,z,1,'glow');M.box('hull',13.8,Y1-1.4,z,5.6,1.9,3.4);M.box('dark',13.8,Y1-2.36,z+.8,3.9,.06,1.7);M.box('glow',13.8,Y1-2.41,z+1.9,3.4,.04,.5);M.box('sheet',13.8,Y1-2.5,z+.86,3.4,.3,.45);M.beam('orange',(11.7,Y1-2.42,z+.7),(15.9,Y1-2.42,z+.7),.12);M.beam('orange',(11.9,Y1-2.42,z+2.6),(15.7,Y1-2.42,z+2.6),.12)
    K.console(16.2,1.6,z,3.,-40,'iron');[P.cable((16.2,1.4,z+.6),(12+i*.8,.2+i*.7,z+.06),.1,4,.05) for i in range(4)];K.crate(11,4.6,z,.8,10,'hull','iron');K.table(11.4,1.4,z,1.6,1.,'steel');M.tube('glowb',[(11.4,1.4,z+.78),(11.4,1.4,z+.98)],.05,6)
def top_floor():
    z=Z[2]+.03;ceil(-12,12,8.4,z,3)
    # 力场发生器：竖着的亮柱、线圈、四条支臂
    x,y=0,3.4;M.tube('hull',[(x,y,z),(x,y,z+.6),(x,y,z+.9)],[3.1,3.1,2.2],16,cap=True);M.tube('glowb',[(x,y,z+.9),(x,y,z+8.4)],.8,12,cap=True)
    for q in(1.4,2.6,3.8,5.6,6.8):M.tube('steel',[(x,y,z+q),(x,y,z+q+.4)],1.35,16);M.poly('steel',M.reg(16,1.35,0,x,y),z=z+q+.4);M.poly('steel',M.reg(16,1.35,0,x,y)[::-1],z=z+q)
    for i in range(4):a=PI/4+i*PI/2;p=lambda r,zz:(x+r*C(a),y+r*S(a),z+zz);M.beam('hull',p(2.7,.6),p(1.9,4.4),.4);M.beam('hull',p(1.9,4.4),p(1.5,8.),.34)
    M.tube('hull',[(x,y,z+8.4),(x,y,z+9.),(x,y,z+9.3)],[1.7,1.7,.7],16,cap=True);M.tube('glowb',[(x,y,z+9.3),(x,y,z+11.4)],[.4,.04],8)
    # 操作台，右边那个旋钮
    K.console(6.8,1.,z,4.,18,'hull');M.tube('orange',[(8.9,.2,z+.95),(8.9,.1,z+1.2)],[.24,.24],10,cap=True);M.box('glowr',5.,Y1-1.95,z+3.4,.5,.1,.3);K.shelf(-8.6,Y1-2.4,z,3.,2.4,.6,0,'iron',('hull','teal'),3)
    for i in range(3):M.box('iron',-9.6+i*1.7,1.6,z,1.3,1.6,2.2);M.box('glowb',-9.6+i*1.7,.78,z+1.4,.8,.04,.3)
    K.pipe([(-1.8,3.4,z+.3),(-8,3.4,z+.3)],.24,'orange',8,3);K.stairs('steel',10.6,-3.4,z-FH,1.3,FH/15,.62,15,0,False) if 0 else None
def dome():
    """力场：地上一圈发射桩，后半个罩子是六角格亮线，西北有个被打穿的洞。"""
    HR=30.;c=(0,2.);f=lambda a,e:(c[0]+RF*C(e)*C(a),c[1]+RF*C(e)*S(a),HR*S(e)*.86+.1);na,ne=20,6;A=np.linspace(-.06*PI,1.06*PI,na+1);E=np.linspace(0,PI/2*.98,ne+1)
    for i in range(na):
        for j in range(ne):
            if (i in(13,14) and j in(1,2)):continue
            q=[f(A[i],E[j]),f(A[i+1],E[j]),f(A[i+1],E[j+1]),f(A[i],E[j+1])];u=RF*(A[1]-A[0])/7.;v=RF*(E[1]-E[0])*.9/7.;M.add('!hexa',q,[(i*u,j*v),(i*u+u,j*v),(i*u+u,j*v+v),(i*u,j*v+v)],[(0,1,2,3),(3,2,1,0)])
    for i in range(24):
        a=i/24*2*PI;x,y=c[0]+RF*C(a),c[1]+RF*S(a);b=(i+1)/24*2*PI;z=K.gz(x,y);M.box('hull',x,y,z-.4,1.,1.,1.6,rot=math.degrees(a),taper=.8);M.box('field',x,y,z+1.2,.42,.42,.8,rot=math.degrees(a));M.beam('field',(x,y,z+.18),(c[0]+RF*C(b),c[1]+RF*S(b),K.gz(c[0]+RF*C(b),c[1]+RF*S(b))+.18),.3,.1)
    for a in(-.06*PI,1.06*PI):[M.beam('field',f(a,p),f(a,q),.16,caps=False) for p,q in zip(np.linspace(0,PI/2,13),np.linspace(0,PI/2,13)[1:])]
def crystal(x,y,s=1.):
    z=K.gz(x,y)-.3
    for i in range(int(rng.integers(4,8))):a=rng.uniform(0,6.28);t=rng.uniform(.1,.55);l=s*rng.uniform(1.6,4.6);q=np.array([C(a)*S(t),S(a)*S(t),C(t)])*l;p=np.array([x+C(a)*s*.5,y+S(a)*s*.5,z]);m='crys' if i%2 else 'crysd';M.tube(m,[p,p+q*.72,p+q],[l*.13,l*.10,.01],5)
def outside():
    ruin(K,-38,30,24,3,3,4,4.2,3.4,seed=1,keep=1.);ruin(K,40,27,-34,3,2,5,4.2,3.4,seed=2,keep=1.);ruin(K,6,50,4,5,2,3,4.2,3.4,seed=3,keep=.95);ruin(K,-49,-8,78,3,2,3,4.,3.3,seed=4,keep=.9);ruin(K,48,-14,-76,3,2,2,4.,3.3,seed=5,keep=.95)
    out=lambda x,y:hyp(x,y-2)>RF+3.5 and hyp(x,y)<R-5
    K.scatter(34,out,lambda x,y:crystal(x,y,rng.uniform(.7,1.7)),gap=4.5)
    def fog(x,y):
        r=rng.uniform(1.6,3.4);[K.puff(('mist','mist2')[int(rng.integers(2))],x+rng.uniform(-3,3),y+rng.uniform(-2,2),K.gz(x,y)+.3,r*rng.uniform(.6,1),(1.7,1.4,.42),2) for _ in range(2)]
    K.scatter(26,lambda x,y:out(x,y) and hyp(x,y)<R-10 and y>-34,fog,gap=6)
    for i in range(9):a=PI*(.04+.92*i/8);r=R-9;x,y=r*C(a),r*S(a);K.puff('mist' if i%2 else 'mist2',x*.98,y*.98,K.gz(x,y)+rng.uniform(3,9),rng.uniform(3,4.6),(1.2,1.2,.5),3) if hyp(x,y)<R-7 else None
    for x,y,r in((-24,-34,30),(20,-41,-50),(38,-26,10)):P.car(x,y,r,'rust',z=K.gz(x,y)-.1)
    # 罩里：出口前的路、车辆、箱子、废弃零件
    truck(K,-24,-10,70,'hull','box');jeep(K,24.5,-7,118,'teal',False,None,False)
    for i in range(8):x,y=22+rng.uniform(-3,3),4+rng.uniform(-5,8);K.crate(x,y,0,rng.uniform(.8,1.3),None,('hull','iron','steel')[i%3],'orange')
    for x,y in((-23,10),(-25.4,7)):M.tube('hull',[(x,y,-.2),(x,y,3.4),(x,y,4.2)],[1.5,1.5,.4],14);M.tube('orange',[(x,y,2.6),(x,y,2.9)],1.53,14)
    K.pipe([(-21.8,9.6,.6),(X0,8,.6)],.22,'steel',8,3);[K.streetlamp(x,-12,5,'steel') for x in(-15,0,15)];P.sandbags([(-12,-20),(-5,-22),(5,-22),(12,-20)],1.1)
    for x,y in((-4.4,-14),(8.6,-16)):K.crate(x,y,0,.9,None,'iron','steel');P.drum(x+1.4,y,0,'teal')
def main():
    shell();ground_floor();second_floor();top_floor();dome();outside();K.scatter(70,lambda x,y:hyp(x,y-2)>RF+2,lambda x,y:M.rock(('rock','rub')[int(rng.integers(2))],x,y,K.gz(x,y)+.1,rng.uniform(.3,1.2),rng,(1.2,1,.7),1),gap=1.5)
    gr,cc,pv=ground(('rocks_ground_06',4,(126,98,96),.3),('concrete_floor_worn_001',4,(170,174,178),.1),('brown_mud_03',4,(150,120,112),.3));m1,m2=N1(),N2()
    def col(X,Y,g):
        q=hyp(X,Y-2);c=mix(g(gr,8),rgb(X,(158,40,44))*mix(.7,1.15,g(m2,9))[...,None],smooth(g(m1,36)*.65+g(m2,10)*.35,.46,.62)*smooth(q,RF-1,RF+5)*.8);e=mix(g(pv,8),g(cc,8),smooth(g(m1,30)*.6+g(m2,9)*.4,.36,.5));c=mix(e*mix(.9,1.06,g(m1,40))[...,None],c,smooth(q,RF-.6,RF+.6))
        return np.clip(c,0,1)
    K.done(col,skip=('hexa','mist','mist2'),rad=7)
main()
