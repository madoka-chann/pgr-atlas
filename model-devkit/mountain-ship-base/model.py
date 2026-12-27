# 半成品：第 2 批，没做完，没有接进地图
"""飞船据点（ZX05912BA:195–250、ZX05913BA:0–129）：一艘停泊在荒山间、功能齐备的飞船，返航后改成了地面情报机构。南面剖开三层：上层舰桥的星图，中层被隔板锁死的会议室，底层舱室。外面是自动防御炮、被裁成两半的军用车和满地感染体。"""
import b4
from b4 import *
from bx import *
from tex import T
R=74.
n0,n1_=st.noise(fbm(px=512,seed=91,lo=2,hi=20,beta=1.8),140),st.noise(fbm(px=512,seed=92,lo=4,hi=60,beta=1.5),45)
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);q=smooth(np.maximum(np.abs(x)-46,0)*.8+np.maximum(y-10,0)*1.+np.maximum(-y-34,0)*.7,2,30);return (n0(x,y)-.30)*16*q+(n1_(x,y)-.5)*1.*smooth(hyp(x,y),14,34)*(1-q*.4)+np.maximum(y-18,0)*.12
K=b4.Kit(T,R,-8.,seed=5912,h=h,NT=5,step=2.6);M,rng,P=K.M,K.rng,K.P;OC=[]
Y0=2.;CX0,CX1=-21.,17.                # 飞船中线，剖开的一段
KEY=[(-46,6.4,17.6,4.4),(-42,8.2,19.,3.),(-34,8.8,19.4,2.6),(-20,8.8,19.4,2.4),(18,8.8,19.4,2.4),(28,8.4,18.8,2.6),(38,6.6,16.6,3.6),(46,4.2,13.4,5.4),(51,1.6,10.4,7.6)]
def sec(x):return [float(np.interp(x,[k[0] for k in KEY],[k[i] for k in KEY])) for i in(1,2,3)]
PR=[(-.42,-1),(.42,-1),(.78,-.78),(1,-.28),(1,.3),(.84,.7),(.46,1),(-.46,1),(-.84,.7),(-1,.3),(-1,-.28),(-.78,-.78)]
def ring(x,g=0.):w,t,b=sec(x);c,e=(t+b)/2,(t-b)/2;return [(x,Y0+a*(w-g),c+q*(e-g)) for a,q in PR]
def hullship():
    XS=[-46,-42,-38,-34,-30,-25.5,CX0,-15,-9,-3,3,10,CX1,22,28,33,38,42,46,49,51];n=len(PR)
    for a,b in zip(XS,XS[1:]):
        A,B=ring(a),ring(b);cut=a>=CX0-.1 and b<=CX1+.1;u=0
        for i in range(n):
            j=(i+1)%n;l=math.dist(A[i][1:],A[j][1:])
            if cut and i in(7,8,9,10):continue
            m='plate2' if i in(11,0,1) or (i in(3,9)) else 'plate';M.add(m,[A[i],A[j],B[j],B[i]],[(0,u),(0,u+l),(b-a,u+l),(b-a,u)],[(3,2,1,0)]);u+=l
            if cut:G,H_=ring(a,.45),ring(b,.45);M.add('dwall',[G[i],G[j],H_[j],H_[i]],[(0,u),(0,u+l),(b-a,u+l),(b-a,u)],[(0,1,2,3)])
    # 剖口两侧的截面：外壳厚边和隔舱
    for x,s in((CX0,1),(CX1,-1)):
        A,G=ring(x),ring(x,.45)
        for i in range(n):j=(i+1)%n;q=[A[i],A[j],G[j],G[i]];M.quad('hull',*(q if s<0 else q[::-1])) if 0 else M.add('hull',q,[p[1:] for p in q],[(0,1,2,3) if s>0 else (3,2,1,0)])
        M.add('dwall',G,[p[1:] for p in G],[tuple(range(n)) if s>0 else tuple(range(n-1,-1,-1))])
    for i in(7,8,11):                              # 剖口上下边的厚度
        A0,A1,G0,G1=ring(CX0)[i],ring(CX1)[i],ring(CX0,.45)[i],ring(CX1,.45)[i];M.quad('hull',A0,A1,G1,G0) if i in(11,) else M.quad('hull',G0,G1,A1,A0) if i==7 else None
    A=ring(-46);M.add('plate2',A,[p[1:] for p in A],[tuple(range(n-1,-1,-1))])
    # 加强筋、舷窗、背脊、天线
    for x in(-40,-33,-25,22,29,36):A=ring(x);[M.beam('steel',A[i],A[(i+1)%n],.5,.34,caps=False) for i in range(n)]
    for x in(-15,-9,-3,3,10):A=ring(x);[M.beam('steel',A[i],A[(i+1)%n],.5,.3,caps=False) for i in range(1,7)]
    for x in range(-19,17,3):
        for zf,i in((.72,None),):pass
    for x in(-37.5,-35,-29.5,-27.2,24.5,26.5,31,33):
        for e in(-1,1):w=sec(x)[0];M.box('glowb' if int(abs(x))%2 else 'dark',x,Y0+e*(w+.02),12.6,1.3,.12,.7)
    for x in np.arange(-19,17,3.2):M.box('dark',x,Y0+8.82,12.6,1.3,.1,.7);M.box('orange',x,Y0+8.86,7.4,2.,.1,.24) if int(x)%2 else None
    M.box('plate2',-12,Y0+1,19.2,40,3.6,1.3,taper=.92);M.box('plate',-30,Y0,19.2,12,7,2.6,taper=.8);M.box('dark',-24.3,Y0,20.2,.5,4.8,1.);[M.box('steel',-26+i*6,Y0+1,20.4,2.6,2.4,.5) for i in range(5)];P.lattice((-33,Y0,21.8),(-33,Y0,28.6),1.3,.5,5,'steel',.12,.07);M.tube('hull',[(-29.4,Y0+1.4,21.8),(-29.4,Y0+1.4,23.),(-30.,Y0+.8,23.8),(-30.8,Y0,24.8)],[.24,.24,1.,1.9],14)
    # 舰桥风挡
    for e in(-1,1):A,B=ring(38),ring(45.4);i,j=(5,6) if e>0 else (8,7);f=lambda R_,k,t:np.array(R_[k])*(1-t)+np.array(R_[j])*t+[0,0,.1];q=[f(A,i,.18),f(B,i,.18),f(B,i,.86),f(A,i,.86)];M.add('teal',q,[(0,0),(6,0),(6,2),(0,2)],[(0,1,2,3) if e<0 else (3,2,1,0)])
    # 尾部四台主机和两片尾翼
    for a in(-1,1):
        for b in(-1,1):y,z=Y0+a*3.,11.+b*3.4;M.tube('iron',[(-45.6,y,z),(-48.4,y,z),(-51.4,y,z)],[1.8,2.1,2.9],16);M.tube('dark',[(-51.3,y,z),(-47.4,y,z)],[2.7,.9],16);M.tube('steel',[(-51.4,y,z),(-51.9,y,z)],3.,16);[M.tube('orange',[(-49.4,y,z),(-49.7,y,z)],2.42,16)]
        q=[(-44,Y0+a*8.,12),(-29,Y0+a*8.6,12),(-35,Y0+a*19,16),(-45,Y0+a*19,16)];M.add('plate',[*q],[p[:2] for p in q],[(0,1,2,3) if a>0 else (3,2,1,0)]);q2=[(x,y,z-.7) for x,y,z in q];M.add('plate2',q2,[p[:2] for p in q2],[(3,2,1,0) if a>0 else (0,1,2,3)]);[M.add('steel',[q[i],q[(i+1)%4],q2[(i+1)%4],q2[i]],[(0,0),(4,0),(4,.7),(0,.7)],[(0,1,2,3),(3,2,1,0)] if 0 else [(3,2,1,0) if a>0 else (0,1,2,3)]) for i in range(4)];M.tube('iron',[(-47,Y0+a*19.2,15.7),(-33,Y0+a*19.2,15.7)],[.9,.7],10,cap=True)
        M.add('plate',[(-46,Y0+a*2.2,20.6),(-33,Y0+a*2.2,20.6),(-41,Y0+a*4.4,28),(-46.6,Y0+a*4.4,28)],[(0,0),(13,0),(8,8),(1,8)],[(0,1,2,3) if a<0 else (3,2,1,0)]);M.add('plate2',[(-46,Y0+a*2.-a*.4,20.6),(-33,Y0+a*2.-a*.4,20.6),(-41,Y0+a*4.2-a*.4,28),(-46.6,Y0+a*4.2-a*.4,28)],[(0,0),(13,0),(8,8),(1,8)],[(3,2,1,0) if a<0 else (0,1,2,3)])
    # 起落架
    for x in(-36,-14,8,27,41):
        for e in(-1,1):
            w,t,b=sec(x);y=Y0+e*(w*.72);z=K.gz(x,y+e*2);M.beam('steel',(x,y,b+1.2),(x,y+e*2.4,z+.5),.9);M.beam('iron',(x-2.,y,b+1.6),(x,y+e*2.,z+1.6),.4);M.box('iron',x,y+e*2.5,z-.5,3.,2.2,1.1,taper=.8);M.rock('ash',x+1.6,y+e*3.3,z,.8,rng,(1.4,1,.5),1)
F1,F2,F3=4.5,9.5,14.3
def deck(m,z,H,th=.35):
    y1=Y0+7.9 if z>6 else Y0+6.6;K.slab(m,CX0+.1,CX1-.1,Y0-(8.6 if z>6 else 6.6),y1,z,th,'steel');M.beam('orange',(CX0,Y0-(8.6 if z>6 else 6.6)-.02,z-.16),(CX1,Y0-(8.6 if z>6 else 6.6)-.02,z-.16),.1,.16)
def bulk(x,z,H,m,y0=None,y1=None,o=(),m2=None):
    y0=Y0-8. if y0 is None else y0;y1=Y0+8 if y1 is None else y1;l=y1-y0
    with M.at(x-.18,y1,z,-90):M.panel(m,l,H,o)
    with M.at(x+.18,y0,z,90):M.panel(m2 or m,l,H,[dict(e,x=l-e['x'],depth=0,frame=None) for e in o])
    M.quad('steel',(x-.18,y0,z),(x+.18,y0,z),(x+.18,y0,z+H),(x-.18,y0,z+H))
def inside_():
    deck('dfloor',F1,5);deck('dfloor',F2,4.6);deck('dfloor',F3,4.6);yb=Y0+7.7
    # 底层：幽暗的长舱，圆形肋架，尽头发光的圆门；灰发升格者拿着镰刀（画面 983）
    z=F1+.02;yy=Y0+6.4
    M.box('dwall',-2,yy,z,37.6,.2,4.6)
    for x in(-17.5,-11.5,-5.5,.5,6.5,12.5):
        ar=[(x,Y0+.4+5.9*C(t),z+.1+4.5*S(t)) for t in np.linspace(0,PI*.62,8)];[M.beam('steel',p,q,.55,.4,caps=False) for p,q in zip(ar,ar[1:])];M.box('steel',x,yy-.2,z,.6,.5,4.4)
    for x in(-14.5,3.5,9.5):M.tube('iron',[(x,yy-.12,z+2.2),(x,yy-.4,z+2.2)],1.5,18);M.tube('glowb',[(x,yy-.3,z+2.2),(x,yy-.36,z+2.2)],1.22,18,cap=True);M.tube('dwall',[(x,yy-.38,z+2.2),(x,yy-.42,z+2.2)],.9,18,cap=True)
    [M.box('glowb',x,Y0+.4,F2-.5,2.2,1.,.1,bot=True) for x in(-14.5,-2.5,9.5)];K.pipe([(CX0+.4,Y0-5.6,z+.3),(CX1-.4,Y0-5.6,z+.3)],.24,'iron',7,8);M.box('iron',-2,Y0-.2,z,37.4,1.6,.08);[M.box('glowb',CX0+2+i*4.4,Y0-.2,z+.08,.3,.3,.03) for i in range(9)]
    for a,b,q in((-8.6,Y0-3,20),(-7.4,Y0-2.4,50),(6.8,Y0+3,10),(8,Y0+3.6,60),(14.6,Y0-3.,0)):K.crate(a,b,z,1.1,q,'plate2','iron',.8)
    x,y=-1.4,Y0-2.4;K.man(x,y,z,200,'black','hair',1.84,.6)
    with M.at(x,y,z,200):M.beam('black',(.55,.1,.1),(.75,.1,2.7),.08);[M.quad('glowr' if k%2 else 'black',*(q if k%2 else q[::-1])) for k,q in enumerate([[(.7,.05,2.7),(.2,-.6,2.85),(-.5,-1.5,2.3),(.6,-.2,2.35)],[(.7,.06,2.7),(.2,-.59,2.85),(-.5,-1.49,2.3),(.6,-.19,2.35)]])];M.tube('hair',[(-.08,0,1.6),(-.2,0,1.2),(-.22,0,.8)],[.13,.16,.05],7)
    K.man(-6.2,Y0-3.4,z,10,'coatd','hairb',1.7,.6);M.beam('steel',(-5.7,Y0-3.5,z+1.),(-3.9,Y0-3.2,z+1.7),.12,.05);M.beam('steel',(-5.7,Y0-3.3,z+1.),(-4.,Y0-3.7,z+1.2),.12,.05);M.box('glowb',2.6,Y0-4.6,z+.02,.22,.16,.06)      # 斜奏和剪刀；扔在远处的芯片
    # 中层：白色会议室，两头合金隔板落下；隔板另一边是八咫（画面 519）
    z=F2+.02;H=4.4;a,b=-10.,7.;yy=Y0+7.4
    for x in(CX0+.5,a,b,CX1-.5):bulk(x,z,H,'plate2',m2='plate2')
    M.box('wroom',(a+b)/2,yy,z,b-a-.4,.2,H);K.floor('wroom',a+.2,b-.2,Y0-8.5,yy,z+.02);[M.quad('wroom',*q) for q in([(a+.2,yy,z),(a+.2,Y0-7.9,z),(a+.2,Y0-7.9,z+H),(a+.2,yy,z+H)][::-1],[(b-.2,yy,z),(b-.2,Y0-7.9,z),(b-.2,Y0-7.9,z+H),(b-.2,yy,z+H)])]
    x=2.4;M.tube('iron',[(x,yy-.1,z+2.1),(x,yy-.24,z+2.1)],1.75,20);M.tube('hull',[(x,yy-.2,z+2.1),(x,yy-.32,z+2.1)],1.6,20,cap=True);[M.tube('dark',[(x+p,yy-.32,z+2.1+q),(x+p,yy-.37,z+2.1+q)],r,10,cap=True) for p,q,r in((0,.7,.3),(-.8,0,.12),(.8,-.3,.12),(0,-.8,.16))];M.tube('dark',[(-.6,yy-.1,z+3.1),(-.6,yy-.18,z+3.1)],.42,12,cap=True)
    for i in range(3):M.box('hull',-8.4+i*2.,yy-.3,z,1.9,.5,H-.6);M.box('dark',-8.4+i*2.,yy-.57,z+.5,1.5,.04,.6);[M.box('steel',-8.8+i*2.+q*.36,yy-.58,z+2.,.2,.05,.3) for q in range(3)]
    K.table(-1.6,Y0+1.4,z,5.6,2.,'hull',0,.8,.2);[K.chair(-3.6+i*1.4,Y0+3.2,z,0,'steel','iron') for i in range(4)];M.box('holo',-1.6,Y0+1.4,z+.82,4.2,1.2,.04)
    [K.tubelamp((a+b)/2+q,Y0+1,z+H-.35,3.,0,'glow') for q in(-4,4)]
    for i,(x,y,r) in enumerate(((-6.9,Y0-4.7,-14),(-2.4,Y0-5.1,8),(-4.6,Y0-1.4,0))):K.card('face',x,y+1.,z+1.45+.5*(i%2),3.9,1.25,r)
    sit(K,-4.6,Y0-3.6,z+.18,-90,'coatd','hairb',.5,1.,'coatw',False);K.man(-1.,Y0-3.2,z,180,'coatw','hair2',1.76,.6)      # 斜奏抱膝坐着，人类向她伸手
    # 两边被锁死的过道，红灯
    for x0,x1 in((CX0+.7,a-.2),(b+.2,CX1-.7)):
        xm=(x0+x1)/2;w=x1-x0;M.box('dwall',xm,yy,z,w,.2,H);[M.box('plate2',x0+.8+i*(w-1.6)/2,yy-.3,z,.9,.5,H) for i in range(3)];[M.box('glowr',x0+.8+(i+.5)*(w-1.6)/2,yy-.14,z+1.1,.16,.1,1.6) for i in range(2)];M.box('glowr',xm,Y0+1,z+H-.3,w-1.6,.36,.12,bot=True);M.box('iron',xm,Y0+1.4,z,1.1,13,.06)
        for i in range(2):K.screen(x0+1.6+i*(w-3.2),yy-.25,z+2.9,1.1,.7,0,'glowr')
    K.man(b+2.2,Y0-3.6,z,180,'coatr','hair',1.62,.9);M.beam('glowb',(b+1.7,Y0-3.6,z+1.4),(b+.7,Y0-3.7,z+2.3),.12);[M.beam('orange',(x+s*.24,Y0-7.4+q*1.6,z+.2),(x+s*.24,Y0-6.6+q*1.6,z+1.),.1,.16) for x in(a,b) for s in(-1,1) for q in range(0)]
    # 上层：舰桥，环形光带和全息星图（:0–1）
    z=F3+.02;yy=Y0+6.6;M.box('dwall',-2,yy,z,37.6,.2,4.2);cx=-2.
    for q in np.linspace(0,2*PI,25)[:-1]:p=lambda t:(cx+4.6*C(t),Y0+.6+3.6*S(t),z+4.05);M.beam('glow',p(q),p(q+2*PI/24),.3,.12,caps=False)
    M.tube('iron',[(cx,Y0+.6,z),(cx,Y0+.6,z+.7),(cx,Y0+.6,z+.8)],[2.3,2.3,2.],18,cap=True);M.tube('holo',[(cx,Y0+.6,z+.8),(cx,Y0+.6,z+.84)],1.8,18,cap=True)
    for r in(.7,1.3,1.9):[M.beam('holo',(cx+r*C(t),Y0+.6+r*S(t),z+1.9+.2*r*C(t)),(cx+r*C(t+.35),Y0+.6+r*S(t+.35),z+1.9+.2*r*C(t+.35)),.05,caps=False) for t in np.arange(0,6.28,.35)]
    for a_,s in((0,.36),(1.1,.14),(2.6,.18),(4.4,.12)):r=0 if s>.3 else .7+.6*(a_>2)+.6*(a_>4);M.rock('holo',cx+r*C(a_),Y0+.6+r*S(a_),z+1.95,s,rng,(1,1,1),2)
    for x in(-12.6,8.6):M.box('iron',x,yy-.14,z+.8,8.2,.1,3.);M.add('!star',[(x-4,yy-.22,z+.95),(x+4,yy-.22,z+.95),(x+4,yy-.22,z+3.6),(x-4,yy-.22,z+3.6)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    [K.console(x,Y0+(4.6 if abs(x+2)>6 else 5.2),z,3.4,0,'plate2') for x in(-14.6,-10.4,6.6,10.8)];[K.chair(x,Y0+3.2,z,180,'iron','iron',1.2) for x in(-14.6,-10.4,6.6,10.8)];[M.box('steel',CX0+1.2+i*(CX1-CX0-2.4)/4,yy-.4,z,.6,.6,4.) for i in(0,4)];M.box('iron',-19.2,Y0-1.4,z,1.6,3,3.6);M.box('glowb',-18.36,Y0-1.4,z+1.6,.05,2,.5)
def door_():
    """入口舱门（画面 1265）和放下的跳板，在南面靠船头。"""
    x=26.;w=8.4;y=Y0-sec(x)[0]-.45;b=6.;M.box('iron',x,y+.9,b-.6,w+1.6,2.2,6.2);K.card('gate',x,y-.24,b,w,4.8);[M.box('steel',x+e*(w/2+.5),y-.3,b-.6,.7,.7,6.2) for e in(-1,1)];M.box('steel',x,y-.3,b+5.,w+1.7,.8,.7);[M.box('glowr',x+e*(w/2+.5),y-.68,b+3.4,.3,.06,.8) for e in(-1,1)]
    z=K.gz(x,y-12);M.add('dfloor',[(x-3.6,y-.2,b-.1),(x+3.6,y-.2,b-.1),(x+3.6,y-11.6,z+.1),(x-3.6,y-11.6,z+.1)],[(0,0),(7,0),(7,12),(0,12)],[(3,2,1,0)]);M.add('plate2',[(x-3.6,y-.2,b-.5),(x+3.6,y-.2,b-.5),(x+3.6,y-11.6,z-.2),(x-3.6,y-11.6,z-.2)],[(0,0),(7,0),(7,12),(0,12)],[(0,1,2,3)]);[M.beam('steel',(x+e*3.6,y-.2,b-.2),(x+e*3.6,y-11.6,z+.05),.24,.5) for e in(-1,1)];[M.beam('steel',(x-3.4,y-1-i*1.3,b-.1-(b-z-.2)*(1+i*1.3-.2)/11.4),(x+3.4,y-1-i*1.3,b-.1-(b-z-.2)*(1+i*1.3-.2)/11.4),.12,.1) for i in range(8)];OC.append((x,y-6,8))
    K.man(x-1.2,y-10,z+.8,90,'coatw','hair2',1.76,.6);K.man(x+.8,y-13,z,100,'coatd','hairb',1.7,.3);K.man(x+2.4,y-12,z,80,'coatr','hair',1.62,.6)
def turret(x,y,r,s=1.,live=True):
    """外围自动防御系统的电磁轨道炮。"""
    z=K.gz(x,y);OC.append((x,y,4*s));M.box('conc',x,y,z-1.,5*s,5*s,1.7,taper=.9)
    with M.at(x,y,z+.7,r,scale=s):
        M.tube('plate2',[(0,0,0),(0,0,1.),(0,0,1.3)],[1.7,1.6,1.2],14,cap=True);M.box('plate',-.4,0,1.2,3.,2.4,1.7,taper=.8);M.box('iron',-2.,0,1.5,1.,1.7,1.1);t=.22 if live else -.12;d=np.array([C(t),0,S(t)]);o=np.array([.8,0,2.2])
        for e in(-1,1):M.beam('steel',o+[0,e*.34,0],o+[0,e*.34,0]+d*6.4,.24,.6);[M.beam('iron',o+[0,e*.34,.0]+d*q,o+[0,e*.34,0]+d*(q+.4),.44,.8) for q in(.8,2.4,4.,5.6)]
        M.beam('glowb' if live else 'dark',o+d*.4,o+d*6.2,.16);M.box('glowr',1.12,0,2.4,.06,.5,.16) if live else None
def outside():
    turret(-24,-28,-62);turret(42,-29,-110);turret(-53,-19,-140,.9);turret(56,14,-20,.9);turret(4,30,80,.9)
    # 被裁成两半的军用车（ZX05912BA:239）
    for x,y,r,s in((-4.4,-31,24,1),(4.6,-28,62,-1)):
        z=K.gz(x,y);OC.append((x,y,3.6))
        with M.at(x,y,z,r):
            mt=np.eye(4);a=.24*s;mt[:3,:3]=[[C(a),0,S(a)],[0,1,0],[-S(a),0,C(a)]];mt[2,3]=.3
            with M.at(0,0,0,0,mat=mt):
                M.box('coatd',0,0,.6,3.2,2.5,1.1);M.box('coatd',-.2*s,0,1.7,2.6,2.3,1.,taper=.88);[tyre(K,s*.6,e*1.2,0,.6,.44,False) for e in(-1,1)];[M.quad('dark',(s*(-.9),e*1.12,1.85),(s*.5,e*1.12,1.85),(s*.45,e*1.02,2.5),(s*(-.85),e*1.02,2.5)) if e*s<0 else M.quad('dark',(s*.5,e*1.12,1.85),(s*(-.9),e*1.12,1.85),(s*(-.85),e*1.02,2.5),(s*.45,e*1.02,2.5)) for e in(-1,1)];M.box('steel',s*1.7,0,.7,.16,2.3,.4);M.box('dark',-s*1.62,0,.7,.05,2.2,1.6);[M.beam('rust',(-s*1.6,rng.uniform(-1,1),rng.uniform(.7,2.4)),(-s*rng.uniform(1.9,2.5),rng.uniform(-1,1),rng.uniform(.5,2.2)),.07) for _ in range(7)]
    P.rubble(0,-30,7,40,m=('iron','rust','dark'),size=(.12,.4));x,y=.4,-29.4;fire(K,x,y,K.gz(x,y),.9,False);[K.puff('ash',x+i*.9,y+.3*i,K.gz(x,y)+1.6+i*1.5,.7+.4*i,(1.1,1,1),2) for i in range(4)]
    for _ in range(46):                 # 机械断肢和倒下的感染体
        x,y=rng.uniform(-34,24),rng.uniform(-50,-20);z=K.gz(x,y)
        if any(hyp(x-a,y-b)<c for a,b,c in OC) or y<-60:continue
        a=rng.uniform(0,6.28);d=np.array([C(a),S(a),0]);p=np.array([x,y,z+.18])
        if rng.random()<.45:M.beam('steel',p,p+d*.8,.42,.3);M.rock('iron',*(p+d*1.05),.2,rng,(1,1,1),1);[M.beam('iron',p+d*(.1+.6*(k>1))+np.cross(d,[0,0,1])*(.2 if k%2 else -.2),p+d*(.1+.6*(k>1))+np.cross(d,[0,0,1])*(.9 if k%2 else -.8)+d*rng.uniform(-.4,.4),.12) for k in range(4)];M.box('glowr',*(p+d*1.2+[0,0,.02]),.12,.12,.06)
        else:M.beam('iron',p,p+d*rng.uniform(.5,1.1),.13);M.rock('steel',*p,.16,rng,(1,1,1),1)
    for x,y,s in((-13,-38,6),(12,-40,7),(-2,-44,5)):                # 十字闪光留下的切痕
        z=K.gz(x,y)+.12;[M.beam('purple',(x-s*C(a),y-s*S(a),K.gz(x-s*C(a),y-s*S(a))+.12),(x+s*C(a),y+s*S(a),K.gz(x+s*C(a),y+s*S(a))+.12),.16,.06) for a in(.5,.5+PI/2)]
    for x,y,r in((-40,-28,0),(-41.6,-26,1),(36,-18,2)):K.crate(x,y,K.gz(x,y),1.4,None,'plate2','orange');OC.append((x,y,1.4))
def hills():
    rockmass(K,[(-60,20),(-44,22),(-34,30),(-26,42),(-32,56),(-46,54),(-62,36)],lambda x,y:20+4*math.sin(x*.2),seed=5,amp=1.8,step=2.4,capn=4);rockmass(K,[(-24,38),(-8,34),(10,36),(24,40),(26,60),(6,72),(-18,68),(-26,54)],lambda x,y:24+5*math.sin(x*.18),seed=6,amp=1.9,step=2.6,capn=4);rockmass(K,[(30,30),(44,26),(58,28),(60,40),(46,56),(32,56)],lambda x,y:19+3*math.sin(x*.3),seed=7,amp=1.7,step=2.4,capn=4)
    rockmass(K,[(52,-26),(60,-30),(66,-16),(66,-2),(58,-4),(54,-14)],11,seed=8,amp=1.2,step=2.2,capn=4);rockmass(K,[(-66,-6),(-58,-8),(-55,4),(-58,14),(-68,14)],12,seed=9,amp=1.2,step=2.2,capn=4);rockmass(K,[(-50,-42),(-42,-46),(-36,-42),(-40,-34),(-49,-34)],7,seed=10,amp=1.,step=2.,capn=4)
    OC.extend([(-43,-40,8),(-61,4,10),(60,-15,11),(-46,38,18),(0,54,26),(46,42,17)]);K.man(-43,-39.6,K.gz(-43,-39)+6.9,40,'coatb','hair',1.6,.4)      # 希瓦留在高处侦察
def main():
    hullship();inside_();door_();outside();hills()
    ok=lambda x,y,g=0:all(hyp(x-a,y-b)>c+g for a,b,c in OC) and not(-50<x<52 and -10<y<14)
    K.scatter(110,lambda x,y:ok(x,y,1),lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.4,2.1),rng,(1.2,1,.7),1),gap=3);K.scatter(60,ok,lambda x,y:L.crown(M,x,y,K.gz(x,y)-.05,rng.uniform(.4,.8),rng.uniform(.5,1.),'weed',rng,3,False),gap=2)
    dr,ash,rk=ground(('rocks_ground_06',5,(150,134,118),.3),('burned_ground_01',4,(98,90,84),.2),('aerial_rocks_02',8,(146,134,122),.2));m1,m2=N1(),N2();RD=L.spline([(-18,-72),(-14,-56),(-6,-42),(4,-32),(18,-26),(26,-20)],50)
    def col(X,Y,g):
        w=g(m2,9)-.5;c=mix(g(dr,10),g(rk,16),smooth(g(m1,40)*.6+Y/90+w*.3,.35,.75)*.8);b=1-smooth(np.maximum(np.abs(X)-40,0)*.7+np.maximum(np.abs(Y+14)-17,0)+w*16,2,14);c=mix(c,g(ash,8),b*.8*smooth(g(m1,22),.3,.55));c=c*mix(.85,1.1,g(m1,70))[...,None]
        for x,y,s in((0,-30,8),(-24,-16,6),(30,-34,7),(10,-46,6),(-34,-46,7)):q=hyp(X-x,Y-y)+w*4;c=mix(c,rgb(X,(66,60,58)),(1-smooth(q,s*.3,s))*.75)
        return np.clip(tracks(g,m1,seg_d(X,Y,RD[::3]),c,X,(84,76,70),((.9,.45),),.6),0,1)
    K.done(col,skip=('weed','face'),rad=9)
main()
