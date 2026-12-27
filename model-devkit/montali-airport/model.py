# 半成品：第 2 批，没做完，没有接进地图
"""蒙塔利国际机场（ZX05308BA）：法斯特城的机场，建成十五年扩建过六次。航站楼朝南剖开：西边员工通道，中间候机大厅、服务中台和安检口，东边行李存放区；窗外的飞机和廊桥刚切成红灯。"""
import b4,town
from b4 import *
from tex import T
R=74.;K=b4.Kit(T,R,-6.,seed=5308,NT=4,step=3.);M,rng,P=K.M,K.rng,K.P
Z=.35;YS,YN=-9.,15.
def plane(x,y,rot,c='navy',L_=27.):
    """客机，机头朝本地 -y。"""
    with M.at(x,y,0,rot):
        z=3.3;q=[(-.5,-.35,.25),(-.47,-.25,.8),(-.42,-.08,1.35),(-.34,0,1.75),(.22,0,1.75),(.36,.25,1.3),(.5,.8,.35)];M.tube('white',[(0,a*L_,z+b) for a,b,_ in q],[r for *_,r in q],14,cap=True);M.tube('dark',[(0,-.485*L_,z-.0),(0,-.462*L_,z+.02),(0,-.43*L_,z+.12)],[.0,.0,.0],4) if 0 else None
        for e in(-1,1):
            V=[(e*1.76,-.33*L_,z+.25),(e*1.76,.22*L_,z+.25),(e*1.73,.22*L_,z+.72),(e*1.73,-.33*L_,z+.72)];M.add('!pwin',V,[(0,0),(2.4,0),(2.4,1),(0,1)],[(0,1,2,3) if e>0 else (3,2,1,0)]);V=[(e*1.79,-.40*L_,z-.35),(e*1.79,.24*L_,z-.35),(e*1.79,.24*L_,z-.1),(e*1.79,-.36*L_,z-.1)];M.add(c,V,[(0,0),(9,0),(9,.3),(0,.3)],[(0,1,2,3) if e>0 else (3,2,1,0)])
            for up,zz in((1,.0),(0,-.32)):
                V=[(e*1.5,-.10*L_,z-.9+zz),(e*1.5,.13*L_,z-.9+zz),(e*13.,.20*L_,z-.1+zz*.4),(e*13.,.15*L_,z-.1+zz*.4)];M.add('trim',V,[(v[0],v[1]) for v in V],[((0,3,2,1) if e<0 else (0,1,2,3))[::1 if up else -1]][:1]) ;M.add('trim',V,[(v[0],v[1]) for v in V],[((0,3,2,1) if e<0 else (0,1,2,3))[::-1 if up else 1]])
            M.quad('trim',(e*1.5,-.1*L_,z-.9),(e*13,.15*L_,z-.1),(e*13,.15*L_,z-.22),(e*1.5,-.1*L_,z-1.22));M.quad('trim',(e*1.5,-.1*L_,z-1.22),(e*13,.15*L_,z-.22),(e*13,.15*L_,z-.1),(e*1.5,-.1*L_,z-.9));M.box('glowr',e*12.9,.16*L_,z-.1,.3,.3,.2)
            M.tube(c,[(e*4.6,-.12*L_,z-1.75),(e*4.6,-.09*L_,z-1.75),(e*4.6,.0*L_,z-1.75)],[.95,1.,.65],10,cap=True);M.tube('dark',[(e*4.6,-.115*L_,z-1.75),(e*4.6,-.119*L_,z-1.75)],[.85,.85],10,cap=True);M.beam('trim',(e*4.6,-.06*L_,z-1.),(e*4.6,-.03*L_,z-.55),.3,.6)
            V=[(e*.6,.40*L_,z+.6),(e*.6,.48*L_,z+.8),(e*4.4,.52*L_,z+1.1),(e*4.4,.485*L_,z+1.1)];M.add('trim',V,[(v[0],v[1]) for v in V],[(0,1,2,3),(3,2,1,0)]);M.beam('iron',(e*2.,.03*L_,z-1.2),(e*2.,.03*L_,.6),.2);M.tube('dark',[(e*1.7,.03*L_,.55),(e*2.4,.03*L_,.55)],.55,9,cap=True)
        V=[(0,.36*L_,z+1.4),(0,.50*L_,z+1.),(0,.53*L_,z+6.),(0,.465*L_,z+6.)]
        for s_ in(-.1,.1):M.add(c,[(s_,b,d) for _,b,d in V],[(v[1],v[2]) for v in V],[(0,1,2,3) if s_>0 else (3,2,1,0)])
        M.quad(c,(-.1,.36*L_,z+1.4),(.1,.36*L_,z+1.4),(.1,.465*L_,z+6),(-.1,.465*L_,z+6));M.beam('iron',(0,-.38*L_,z-1),(0,-.38*L_,.5),.18);M.tube('dark',[(-.35,-.38*L_,.42),(.35,-.38*L_,.42)],.42,8,cap=True)
        V=[(-.75,-.462*L_,z+.05),(.75,-.462*L_,z+.05),(.62,-.425*L_,z+.95),(-.62,-.425*L_,z+.95)];M.quad('dark',*[(a,b-.24,d+.18) for a,b,d in V]);M.box('glowr',0,0,z+1.7,.3,.3,.2)
def bridge(x,y0,px,py):
    """登机廊桥，外置灯光刚切成红灯（ZX05308BA:119）。"""
    a,b=np.array([x,y0,0.]),np.array([px,py,0.]);z=3.6
    M.tube('conc',[(x,y0+1.8,0),(x,y0+1.8,z-.4)],.8,8);M.beam('trim',a+[0,0,z+.9],b+[0,0,z+.7],2.6,2.6);d=(b-a)/np.linalg.norm(b-a);o=np.array([d[1],-d[0],0]);[M.beam('teal',a+o*s*1.32+[0,0,z+1.1],b+o*s*1.32+[0,0,z+.9],.05,1.) for s in(-1,1)];[M.beam('glowr',a+o*s*1.36+[0,0,z+q],b+o*s*1.36+[0,0,z+q-.2],.1,.18) for s in(-1,1) for q in(2.05,-.2)]
    m=a+(b-a)*.72;[M.beam('iron',m+o*s*1.2+[0,0,z-.3],m+o*s*1.2+[0,0,.4],.3) for s in(-1,1)];M.box('iron',m[0],m[1],.1,3.2,.9,.6);M.box('trim',*(b-d*.2)[:2],z-.7,3.4,3.,3.2,rot=math.degrees(math.atan2(d[1],d[0])))
def shell():
    SG=[(-59,-47,8.2,'f1'),(-47,-35,10.6,'f2'),(-35,-20,9.6,None),(-20,20,13.5,None),(20,35,9.6,None),(35,47,10.8,'f2'),(47,58,7.6,'f1')]
    for i,(a,b,H,f) in enumerate(SG):
        ys=YS+(3 if i in(0,6) else 1.2 if i in(1,5) else 0);w=b-a;M.box('conc',(a+b)/2,(ys+YN)/2,-.3,w,YN-ys,.3+Z-.02)
        if f:      # 后来扩建的几段，完整外墙
            q=[(a+.1,ys),(b-.1,ys),(b-.1,YN),(a+.1,YN)];O={0:K.wins(w-.2,3,.8,2.8,2.7,(7,6),'trim'),2:K.wins(w-.2,3,.8,2.8,2.7,(7,6),'trim')};O[0][1].update(z=.3,h=3.2,uvr=L.W8(6));M.walls('trim',q,4.2,O,z0=0);M.walls(f,q,H,z0=4.2,ov=-4.2);M.mould('white',q,[(0,-.4),(.5,-.1),(.5,.5),(-.3,.5),(-.3,0)],z=H);M.mould('steel',q,[(0,-.2),(.3,0),(.3,.3),(0,.4)],z=4.2);M.poly('conc',q,z=H+.04)
            with M.at((a+b)/2,(ys+YN)/2,H):
                M.box('steel',-2,3,0,4,5,1.8);[M.tube('dark',[(-2,3+e*1.3,1.8),(-2,3+e*1.3,1.95)],1.,10,cap=True) for e in(-1,1)];[M.box('white',2.8,y,0,2.4,1.5,.9) for y in(-6,-3,0)];[M.box('teal',2.8,y,.9,2.,1.1,.06) for y in(-6,-3,0)]
            [M.beam('white',(a+w*t,ys-.2,.2),(a+w*t,ys-.2,H),.4,.6) for t in(.02,.34,.66,.98)]
        else:
            K.floor('floor' if i==3 else 'dfloor' if i==4 else 'white',a+.1,b-.1,YS,YN,Z)
    # 三段剖开的：后墙。中间是巨大的落地窗
    for a,b,H in((-35,-20,9.6),(20,35,9.6)):
        with M.at(a,YN-.3,0):M.panel('white',b-a,H,[],z0=Z)
        K.edge((b,YN),(a,YN),H,'f1',z0=0,ov=-Z);M.box('trim',(a+b)/2,YN-.15,H,b-a,.8,.5);K.slab('white',a,b,YN-6,YN,H,.35,'trim');M.box('steel',(a+b)/2,YN-3,H,5,3,1.5);[M.box('sun',(a+b)/2+q,YN-3,H-.42,.5,4.6,.08,bot=True) for q in(-4,0,4)]
    for x in np.linspace(-20,20,11):M.beam('white',(x,YN,Z),(x,YN+1.9,13.5),.34,.7);M.beam('white',(x,YN+1.9,13.5),(x,YN-5.5,14.9),.34,.8);M.beam('white',(x,YN-5.5,14.9),(x,YN-12.,14.2),.34,.7)
    for t in(.02,.27,.52,.77):M.beam('steel',(-20,YN+1.9*t,Z+13.2*t),(20,YN+1.9*t,Z+13.2*t),.2)
    M.quad('white',(-20.4,YN+2.1,13.6),(-20.4,YN-5.5,15.2),(20.4,YN-5.5,15.2),(20.4,YN+2.1,13.6));M.quad('white',(20.4,YN+2.1,13.6),(20.4,YN-5.5,15.2),(-20.4,YN-5.5,15.2),(-20.4,YN+2.1,13.6));M.quad('trim',(-20.4,YN+2.1,13.),(20.4,YN+2.1,13.),(20.4,YN+2.1,13.6),(-20.4,YN+2.1,13.6)) if 0 else M.beam('trim',(20.4,YN+2.1,13.4),(-20.4,YN+2.1,13.4),.3,.7)
    for x,s_ in((-20,1),(20,-1)):
        with M.at(x,(YS if s_>0 else YN),0,90*s_):M.panel('white',YN-YS,9.4,[dict(x=12 if s_>0 else 12,z=Z,w=4,h=4.4,depth=.3,back=None,reveal='trim',frame=('teal',.2,.1))],z0=Z)
        with M.at(x-.3*s_*1,(YN if s_>0 else YS),0,-90*s_):M.panel('white',YN-YS,9.4,[dict(x=12,z=Z,w=4,h=4.4,depth=.0,back=None,reveal='trim')],z0=Z)
        M.box('trim',x-.15*s_,(YS+YN)/2,9.4,.5,YN-YS,.3)
    # 顶上的大圆环灯（画面 417、418），用细柱吊在后半边
    cx,cy=0,6.5;town.lathe(M,'white',[(6.2,10.6),(7.6,10.2),(8.6,10.8),(8.6,11.8),(6.2,11.8),(6.2,10.6)],28,cx,cy);town.lathe(M,'sun',[(6.6,10.42),(7.3,10.24)],28,cx,cy,inside=True);[M.beam('steel',(cx+8*C(a),cy+8*S(a),11.6),(cx+8*C(a),min(cy+8*S(a),YN),14.4),.14,caps=False) for a in(.2,1.1,2.,2.95)]
def hall():
    z=Z+.02;cx,cy=0.,6.5        # 地上的弧形黑白带
    for r0,r1,m in((8.6,10.2,'blk'),(12.4,13.,'steel')):
        n=30
        for i in range(n):
            a,b=PI*1.02+i/n*PI*.96,PI*1.02+(i+1)/n*PI*.96;p=lambda r,t:(cx+r*C(t)*1.25,max(YS+.1,cy+r*S(t)),z+.012);M.quad(m,p(r0,a),p(r1,a),p(r1,b),p(r0,b))
    # 服务中台：圆台、空姐、外设接口；伊利斯和指挥官曾在这里（:45–59）
    town.lathe(M,'white',[(3.3,z),(3.5,z+.3),(3.5,z+1.1),(2.7,z+1.1),(2.7,z)],24,cx,cy);town.lathe(M,'glowb',[(3.52,z+.18),(3.52,z+.3)],24,cx,cy);town.lathe(M,'blk',[(3.54,z+.95),(3.54,z+1.12),(2.68,z+1.12)],24,cx,cy);M.tube('white',[(cx,cy,z),(cx,cy,z+3.2)],[.7,.6],12);[K.screen(cx+1.*C(a),cy+1.*S(a),z+1.9,1.4,.8,math.degrees(a)+90,'glowb','iron') for a in(-1.57,-.3,-2.84)]
    [K.man(cx+2.1*C(a),cy+2.1*S(a),z,math.degrees(a),'navy','hair2',1.68,.6) for a in(-1.9,-1.2,.4)];[M.box('glowb',cx+3.05*C(a),cy+3.05*S(a),z+1.13,.5,.08,.36,rot=math.degrees(a)+90) for a in np.arange(-2.9,.2,.6)]
    K.screen(-13.5,YN-1.4,3.6,8.,4.,0,'blk','iron');K.card('board',-13.5,YN-1.6,3.75,7.8,3.8);K.screen(13.5,YN-1.4,3.6,8.,4.,0,'blk','iron');K.card('board',13.5,YN-1.6,3.75,7.8,3.8);[M.beam('iron',(x,YN-1.2,Z),(x,YN-1.2,3.6),.2) for x in(-16.5,-10.5,10.5,16.5)]
    for x,y in((-15.5,8.6),(-15.5,5.4),(15.5,8.6),(15.5,5.4),(-10.6,2.) if 0 else (-9.8,11.6),(9.8,11.6)):      # 候机座椅
        M.box('iron',x,y,z+.3,5.,.16,.12,bot=True);[M.box('navy',x-2.1+i*.7,y,z+.42,.62,.6,.1) for i in range(7)];[M.box('navy',x-2.1+i*.7,y+.3,z+.5,.62,.1,.55) for i in range(7)]
        [K.man(x-2.1+i*.7,y-.05,z-.35,-90,('sheet','red','green','coatw')[i%4],'hair2',1.7,.6) for i in range(7) if rng.random()<.3]
    # 安检口：六道门框、传送带、警卫
    y=-5.4
    for i in range(6):
        x=-15.6+i*4.1
        for e in(-.62,.62):M.box('white',x+e,y,z,.24,.8,2.4)
        M.box('white',x,y,z+2.4,1.5,.8,.3,bot=True);M.box('glowr' if i%2 else 'glowg',x,y-.43,z+2.46,.6,.05,.16);M.box('steel',x+1.95,y,z,1.,3.6,.8,top='blk');M.box('iron',x+1.95,y,z+.8,1.1,1.3,.8);[M.box(('brown','red','navy','teal')[(i+q)%4],x+1.95,y-1.3+q*2.5,z+.8,.6,.8,.34) for q in(0,1)]
    M.box('trim',12.4,y,z,1.6,.24,2.6);K.console(15.6,y,z,3.,180,'steel');K.man(15.6,y+.9,z,-90,'blk','dark',1.8,.7)
    # 人群涌向安检口；推翻东西往里跑的男子；追过去的安保；挽着手走出去的两个人（:120–146）
    town.crowd(K,[(rng.uniform(-17,8),rng.uniform(-3.4,1.6)) for _ in range(34)],['sheet','red','navy','green','coatw','brown','coatb','coatd'],z,face=(-4,-9))
    K.man(12.6,2.6,z,62,'brown','dark',1.8,1.);P.rubble(11.4,.9,1.2,7,z=z,m=('red','navy','sheet'),size=(.2,.36));M.box('steel',11.2,1.4,z,1.6,.8,.5,rot=30);[K.man(x,y_,z,60,'blk','dark',1.84,.9) for x,y_ in((9.6,-2.2),(11.2,-3.),(13.4,-2.4))]
    x,y=-1.6,-11.6;K.man(x,y,.0,-85,'blk','hair2',1.8,.15);K.man(x+.62,y+.1,.0,-95,'teal','hair',1.7,.2);M.box('brown',x+1.25,y+.1,.05,.36,.5,1.75,taper=.62);M.box('brown',x+1.25,y+.1,.9,.26,.34,.9)      # 伊利斯和高大的琴箱
    [town.potted(K,x,yy_,z,'hedge','white',1.7,.7) for x,yy_ in((-19,2),(19,2),(-19,13),(19,13),(-6.4,13.4),(6.4,13.4))]
def staff():
    """西段：员工通道（画面 419、420）。白色圆角框、发光边、弯着往里走；门锁上接着破解器，拐角站着警卫。"""
    z=Z+.02;Q=L.spline([(-29.6,-9),(-30,-4),(-28,1),(-24.4,3.2),(-20.2,3.)],22);n=len(Q)
    for i,(p,q) in enumerate(zip(Q,Q[1:])):
        d=np.array(q)-p;d=d/np.linalg.norm(d);o=np.array([d[1],-d[0]])
        for a,b,m,h0 in((-1.1,1.1,'blk',.03),(1.1,1.7,'white',.12),(-1.7,-1.1,'white',.12)):M.quad(m,(*(p+o*a),z+h0),(*(p+o*b),z+h0),(*(q+o*b),z+h0),(*(q+o*a),z+h0))
        for s_ in(-1,1):
            hh=3.5 if s_*1>0 and False else (1.1 if s_>0 else 3.6);A,B=p+o*s_*1.8,q+o*s_*1.8;V=((*A,z),(*B,z),(*B,z+hh),(*A,z+hh));M.quad('white',*V);M.quad('white',*V[::-1]);M.quad('sun',(*(p+o*s_*1.72),z+.13),(*(p+o*s_*1.6),z+.13),(*(q+o*s_*1.6),z+.13),(*(q+o*s_*1.72),z+.13))
        if i%4==1 and i<18:       # 一道道门框
            c=np.array(p);w=2.1;P_=[(*(c+o*w),z),(*(c+o*w),z+3.4),(*(c+o*(w-.7)),z+4.1),(*(c-o*(w-.7)),z+4.1),(*(c-o*w),z+3.4),(*(c-o*w),z)]
            for a,b in zip(P_,P_[1:]):M.beam('trim',a,b,.55,.4)
            for a,b in zip(P_,P_[1:]):s1=lambda v:(c[0]+(v[0]-c[0])*.86-d[0]*.3,c[1]+(v[1]-c[1])*.86-d[1]*.3,z+(v[2]-z)*.95);M.beam('sun',s1(a),s1(b),.08,caps=False)
    M.box('iron',-31.9,-8.9,z,.4,.5,3.2);M.box('iron',-27.4,-8.9,z,.4,.5,3.2);M.box('blk',-29.6,-8.9,3.4,5,.5,.6,bot=True);M.box('yel',-27.4,-9.2,z+1.7,.16,.1,.5);M.box('yel',-31.9,-9.2,z+1.7,.16,.1,.5);M.box('glowb',-27.4,-9.2,z+1.15,.22,.1,.3)
    K.man(-29.2,-7.2,z,92,'orange','dark',1.8,.8);K.man(-30.2,-6.9,z,88,'orange','hair',1.68,.3);K.man(-28.6,-1.2,z,-70,'blk','dark',1.86,.2)       # 黄红工装背心、文件板
    for x,y in((-33.6,3.),(-33.6,6.),(-33.6,9.)):M.box('steel',x,y,z,1.,2.2,2.2);[M.box('iron',x+.52,y+q,z+.1,.04,.9,2.) for q in(-.5,.5)]
    K.table(-27.6,9.4,z,3.4,1.4,'white');[K.chair(x,y,z,r,'orange','steel') for x,y,r in((-28.6,10.6,0),(-26.6,10.6,0),(-28.6,8.2,180),(-26.6,8.2,180))];K.man(-28.6,10.5,z-.3,-90,'orange','hair2',1.75,.7);K.console(-23.4,13.4,z,3.4,0,'steel');K.man(-23.4,12.2,z,90,'navy','dark',1.75,.7)
def bags():
    """东段：托运行李存放区和员工区（:77、93–108）：环形传送带、行李架、内网机柜。"""
    z=Z+.02;P_=[(22.6,-6.6),(32.4,-6.6),(33.2,-5.8),(33.2,-1.4),(32.4,-.6),(22.6,-.6),(21.8,-1.4),(21.8,-5.8)]
    M.mould('steel',P_,[(-.75,0),(-.75,.0),(.75,.0),(.75,.75),(-.75,.75),(-.75,0)][2:] ,z=z);M.mould('blk',P_,[(.6,.77),(-.6,.77)],z=z);cs=('brown','red','navy','teal','sheet','green','blk')
    for i in range(22):
        t=i/22*len(P_);k=int(t);a,b=np.array(P_[k%8]),np.array(P_[(k+1)%8]);p=a+(b-a)*(t-k);M.box(cs[i%7],*p,z+.8,rng.uniform(.6,.95),rng.uniform(.4,.55),rng.uniform(.35,.6),rot=rng.uniform(0,90))
    M.beam('steel',(27.5,.2,z+.9),(27.5,YN-1,z+4.4),1.3,.3);M.beam('blk',(27.5,.2,z+1.08),(27.5,YN-1,z+4.58),1.1,.04);[M.beam('iron',(27.5+e*.5,y,z),(27.5+e*.5,y,z+.9+(y-.2)*.25),.14) for e in(-1,1) for y in(4.,8.,12.)];[M.box(cs[i],27.5,1.6+i*2.3,z+1.4+i*.57,.6,.8,.4) for i in range(5)]
    for x in(22.2,24.6):[K.shelf(x-.2,y,z,2.6,2.8,.9,90,'steel',cs[:6],3) for y in(6.4,9.4,12.4)]
    for i in range(4):x=30.4+i*1.1;M.box('blk',x,12.8,z,1.,1.,2.6);[M.box(('glowb','glowg')[(i+j)%2],x,12.28,z+.3+j*.36,.7,.03,.08) for j in range(6)]
    K.man(31.6,11.2,z,90,'orange','dark',1.8,.9);K.man(30.4,-3.6,z,180,'orange','hair2',1.75,.6);K.man(24.6,-3.4,z,0,'orange','hair',1.75,.6);K.man(33.6,4.2,z,-120,'blk','dark',1.86,.2)
    x,y=31.6,6.4;M.box('yel',x,y,z+.3,2.6,1.4,.2);[M.tube('dark',[(x+a,y+b*.6,z+.24),(x+a,y+b*.76,z+.24)],.24,8,cap=True) for a in(-.9,.9) for b in(-1,1)];[M.box(cs[i],x-.8+(i%3)*.8,y,z+.5+(i//3)*.45,.7,1.,.42) for i in range(6)];M.box('stripe'.replace('stripe','orange'),x+1.8,y,z+.25,1.,1.2,.9)
def apron():
    for x,c in((-34,'red'),(0,'navy'),(34,'teal')):plane(x,38,0,c)
    for x0,px in((-38,-36.2),(-5,-2.2),(30.5,31.8)):bridge(x0,YN+.6,px,29.6)
    plane(-30,61.5,90,'orange',22) if 0 else None
    for x,y,r,c in((-20,30,20,'yel'),(-22.6,36,95,'white'),(14,31,-20,'yel'),(17,42,80,'white'),(48,34,10,'orange'),(-50,33,0,'white')):town.van(K,x,y,r,c,0,5.,2.,2.2,'red',None,'dark')
    for i in range(3):M.box('steel',11.6-i*2.6,25.6,.3,2.2,1.5,.2);[M.box(('brown','navy','red','sheet')[(i+q)%4],11.6-i*2.6-.6+q*.6,25.6,.5,.5,1.1,.7) for q in range(3)]
    # 塔台
    x,y=52.,22.;M.tube('conc',[(x,y,-.3),(x,y,4),(x,y,18.6)],[4.,2.4,2.1],12);town.lathe(M,'white',[(2.1,18.),(4.6,20.4),(4.8,21.2),(4.3,21.4)],12,x,y);town.lathe(M,'teal',[(4.3,21.4),(5.,24.2)],12,x,y);[M.beam('white',(x+4.35*C(a),y+4.35*S(a),21.4),(x+5.05*C(a),y+5.05*S(a),24.2),.2) for a in np.arange(0,6.2,PI/6)];town.lathe(M,'white',[(5.,24.2),(5.5,24.5),(5.3,25.1),(1.,25.8),(.01,25.8)],12,x,y);M.tube('steel',[(x,y,25.6),(x,y,31)],[.2,.05],6);M.tube('steel',[(x+1.6,y,25.5),(x+1.6,y,26.4)],.1,5);M.beam('red',(x+.6,y,26.5),(x+2.6,y,26.5),.5,.8);[town.lathe(M,'glowb',[(r,z),(r,z+.2)],12,x,y) for r,z in((2.36,8.),(2.24,13.))];M.box('trim',x-4.6,y-1.,0,5.,6.,3.6,top='conc');M.box('dark',x-4.6,y-4.03,0,1.4,.06,2.4)
    for x in(-48,-18,18,44):M.tube('steel',[(x,50.4,0),(x,50.4,13)],[.3,.16],6);M.box('sun',x,50.2,12.6,3.2,.4,.6,bot=True)
def command():
    """停车场里的指挥车：外面是普通大型轿车，车顶掀开看里面，四个人、一块白板、一台笔记本（:1–24）。"""
    x,y=22.,-46.;L_,B=9.2,3.
    with M.at(x,y,0,8):
        pr=[(-L_/2,.5),(-L_/2,1.35),(-L_*.40,1.45)];M.box('blk',0,0,.45,L_*.98,B*.96,.12,top='dfloor');M.box('blk',-L_*.44,0,.45,L_*.12,B,1.);M.box('blk',L_*.40,0,.45,L_*.2,B,.85);M.quad('dark',(L_*.31,B*.46,1.25),(L_*.31,-B*.46,1.25),(L_*.24,-B*.42,2.0),(L_*.24,B*.42,2.0));M.quad('dark',(L_*.24,B*.42,2.0),(L_*.24,-B*.42,2.0),(L_*.31,-B*.46,1.25),(L_*.31,B*.46,1.25))
        for e in(-1,1):
            hh=2.2 if e>0 else 1.15;M.box('blk',-L_*.04,e*(B/2-.06),.45,L_*.68,.12,hh-.45)
            if e>0:[M.box('dark',-L_*.04+q,e*(B/2-.06),1.3,1.7,.14,.75) for q in(-2,0,2)]
            for X in(-L_*.33,L_*.33):M.tube('dark',[(X,e*B*.36,.48),(X,e*(B/2+.05),.48)],.48,12,cap=True);M.tube('steel',[(X,e*B*.4,.48),(X,e*(B/2+.07),.48)],.26,8,cap=True)
            M.box('glow',L_/2,e*B*.36,.85,.08,.5,.2);M.box('glowr',-L_/2,e*B*.36,.95,.08,.5,.2)
        K.card('plan',-1.4,B/2-.2,1.05,1.9,1.15);M.box('white',.9,.5,.57,1.5,.8,.7);M.box('iron',.9,.4,1.27,.5,.36,.03);M.box('glowb',.9,.58,1.28,.5,.03,.34);[K.console(-3.,B/2-.55,.57,1.2,0,'iron')]
        for X,Y,r,c,hr in((-.5,-.1,70,'plum' if 0 else 'red','hair2'),(1.,-.4,90,'white','hair'),(-2.3,-.5,10,'blk','hair2'),(-1.4,-.55,170,'teal','hair')):K.man(X,Y,.5 if hr=='hair2' and c=='red' else .2,r,c,hr,1.72,.6)
def carpark():
    cs=('white','navy','red','blk','steel','teal','sheet','green');k=0
    for j,(y,xs) in enumerate(((-30.5,range(9,46,3)),(-38.4,range(9,43,3)),(-55.,range(9,31,3)),(-30.5,range(-45,-8,3)),(-38.4,range(-42,-8,3)),(-48.6,range(-36,-8,3)))):
        for x in xs:
            k+=1
            if rng.random()<.62 and hyp(x,y)<R-5 and not(14<x<31 and -52<y<-41):P.car(x+1.5,y,90 if rng.random()<.7 else -90,cs[int(rng.integers(8))],burnt=False)
    for x,y in((-26,-34.4),(26,-34.4),(-22,-52),(34,-46) if 0 else (40,-42.5)):M.tube('steel',[(x,y,0),(x,y,7)],[.18,.12],6);M.box('sun',x,y,6.9,2.6,.4,.16,bot=True)
    for x in(-6,-2,2,6):M.box('trim',x,-13.4,0,.5,.5,4.6);
    M.box('white',0,-13.6,4.6,17,4.4,.4,bot=True);M.box('teal',0,-13.6,5.,15,3.4,.06);M.box('glowb',0,-15.85,4.7,16,.06,.16)
    for x,r in((-13,0),(-5,0),(9,0),(17,0)):town.van(K,x,-19.4,r,('yel','white','yel','navy')[(x+13)//8%4],0,4.8,1.9,1.7,None,'glow' if x<0 else None)
    for x in list(range(-52,-36,5))+list(range(38,54,5)):K.tree(x,-17.4,rng.uniform(5,6.4),'leaf',5,.36)
    for x in range(-34,36,6):L.crown(M,x,-24.6,0,1.5,1.1,'hedge',rng,2,False)
    town.crowd(K,[(-8,-12),(4,-12.6),(7,-17),(-12,-16.8),(14,-16.6),(-20,-26.6),(16,-26.8)],['sheet','red','navy','white','green'])
def main():
    shell();hall();staff();bags();apron();command();carpark()
    asp,ap,gr=photo('worn_asphalt',4,8,mean=(112,114,120),sat=.08,flat=.4),photo('concrete_floor_worn_001',4,8,mean=(170,172,174),sat=.08,flat=.4),photo('leafy_grass',4,8,mean=(108,128,86),sat=.4,flat=.5);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        c=g(gr,8);ap_=box_d(X,Y,-60,60,14,51);c=mix(g(ap,8)*np.where(np.minimum(X%6,Y%6)<.09,.78,1)[...,None],c,smooth(ap_,-.1,.2));rw=np.abs(Y-60)-6.;c=mix(g(asp,8),c,smooth(rw,-.1,.2));tx=np.maximum(np.abs(X+46)-4,np.abs(Y-52)-4);c=mix(g(asp,8),c,smooth(tx,-.1,.2))
        rd=np.abs(Y+20)-3.6;pk=np.minimum.reduce([box_d(X,Y,7,47,-59,-26.6),box_d(X,Y,-47,-7,-54,-26.6),np.maximum(np.abs(X)-4.4,Y+20)]);fr=box_d(X,Y,-60,60,-17,-8);c=mix(g(ap,8)*1.06,c,smooth(fr,-.1,.1));q=np.minimum(rd,pk);c=mix(c,rgb(X,(214,216,214)),(1-smooth(np.abs(q-.2),.14,.24))*.9);c=mix(g(asp,8),c,smooth(q,-.05,.1))
        w=rgb(X,(240,240,236));yl=rgb(X,(244,204,84));ln=((np.abs(Y-60)<.25)&((X/6)%1<.6))|((np.abs(np.abs(Y-60)-5.4)<.14))|((np.abs(Y+20)<.12)&((X/3)%1<.55))|((np.abs(X)<.12)&((Y/3)%1<.55)&(Y<-24));c=mix(c,w,(ln*.9))
        for y in(-30.5,-38.4,-55.,-48.6):
            s_=(np.abs(Y-y)<2.5)&(((X)%3<.1)|((X)%3>2.9))&(np.abs(X)>8.6)&(np.abs(X)<46)&(pk<-.3)&(((X>0)&(y!=-48.6))|((X<0)&(y!=-55.)));c=mix(c,w,s_*.85)
        for x in(-34,0,34):c=mix(c,yl,(((np.abs(X-x)<.16)&(Y>18)&(Y<50))|(np.abs(hyp(X-x,Y-38)-15.6)<.12)&(Y>16))*.9)
        th=(np.abs(Y-60)<4.6)&(np.abs(np.abs(X)-26)<2.6)&((Y/1.4)%1<.55);return mix(c,w,th*.9)*(.93+.14*g(n2,30))[...,None]
    K.done(col,skip=('leaf','hedge'),rad=8)
main()
