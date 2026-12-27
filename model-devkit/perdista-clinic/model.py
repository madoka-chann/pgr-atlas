# 半成品：第 2 批，没做完，没有接进地图
"""珀迪斯塔诊疗中心（ZX06710BA、ZX06712BA）：港城珀迪斯塔的医院，质点异动的那十六分钟。西边还是完整的门面，中间剖开看办公室和病房，东头被炸开：瓦砾和人漂在半空，蓝色泡沫伸出脐带般的触手缠住他们。"""
import b4,town
from b4 import *
from tex import T
R=53.;SH=33.
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);return np.where(y>SH+1.2*np.sin(x*.0),-1.6,0.)
K=b4.Kit(T,R,-7.,seed=6712,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-22.,22.,0.,16.;A,B=-7.,8.;FH=4.4;Z=.5;H=Z+3*FH;TP=H+1.1
F=[Z+i*FH for i in range(3)]
def rot3(a,b,c):
    ca,sa,cb,sb,cc,sc=C(a),S(a),C(b),S(b),C(c),S(c);m=np.eye(4);m[:3,:3]=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])@np.array([[1,0,0],[0,cc,-sc],[0,sc,cc]]);return m
def shell():
    M.box('conc',0,8,-.4,X1-X0+.8,Y1-Y0+.8,Z+.38)
    sw=dict(depth=.3,back='!win',uvr=L.W8(7),reveal='trim',frame=('steel',.12,.08));W=A-X0
    fr=[dict(x=x,z=F[f]+1.3,w=3.9,h=1.9,**sw) for f in(1,2) for x in(2.6,7.5,12.4)]+[dict(x=7.5,z=Z,w=4.6,h=3.2,depth=.8,back='!win',uvr=L.W8(6),reveal='white',frame=('white',.35,.3))]+[dict(x=x,z=Z+1.2,w=2.6,h=1.9,**sw) for x in(2.4,12.6)]
    K.edge((X0,Y0),(A,Y0),TP,'wall',fr)
    K.edge((X0,Y1),(X0,Y0),TP,'wall',[dict(x=x,z=F[f]+1.3,w=3.6,h=1.9,**sw) for f in range(3) for x in(3,8,13)])
    bk=[dict(x=x,z=F[f]+1.3,w=3.6,h=1.9,**sw) for f in range(3) for x in(17,22,27,32,37,41.6)];K.edge((9.5,Y1),(X0,Y1),TP,'wall',[dict(q,x=q['x']-12.5) for q in bk if q['x']>15])
    for z in F[1:]:M.mould('trim',[(9.5,Y1),(X0,Y1),(X0,Y0),(A,Y0)],[(0,-.2),(.28,-.1),(.28,.25),(0,.35)],z=z,closed=False)
    M.mould('white',[(9.5,Y1),(X0,Y1),(X0,Y0),(A,Y0)],[(0,-.6),(.5,-.2),(.5,.3),(-.3,.3),(-.3,-.2)],z=TP,closed=False)
    for x in(X0+.5,X0+5.05,X0+9.95,A-.5):M.box('white',x,Y0-.16,Z,.5,.34,TP-Z-.3)
    x=X0+7.5;M.box('white',x,Y0-1.7,3.95,7.6,3.4,.35,bot=True);[M.tube('steel',[(x+e*3.3,Y0-3.1,0),(x+e*3.3,Y0-3.1,3.95)],.12,7) for e in(-1,1)];M.box('sun' if 0 else 'glowb',x,Y0-3.42,4.0,7.4,.05,.2);K.card('ekg',x,Y0-.42,4.75,5.6,1.64);M.box('conc',x,Y0-1.6,0,6.4,3.2,.25);M.box('conc',x,Y0-3.4,0,6.4,.5,.12)
    K.slab('conc',X0+.1,B,Y0+.1 if 0 else Y0+.1,Y1-.1,H+.02,.4,'white') if 0 else K.slab('conc',X0+.1,A+.1,Y0+.1,Y1-.1,H+.02,.4,'white');K.slab('conc',A+.1,B,Y0+9.,Y1-.1,H+.02,.4,'white')
    with M.at(X0+8,8.6,H):M.box('steel',-2,2,0,5,4,1.9);[M.tube('dark',[(-2+e*1.3,2,1.9),(-2+e*1.3,2,2.05)],1.,10,cap=True) for e in(-1,1)];M.box('white',4,-3.,0,3.4,3,2.6);M.box('dark',4,-4.52,0,1.2,.06,2.1);K.pipe([(-5,-4,.5),(1.6,-4,.5),(1.6,1,.5)],.24,'steel');M.tube('steel',[(5.4,4,0),(5.4,4,6)],[.12,.04],5)
    # 剖开的中段：左右隔墙、后墙、楼板
    for f in range(3):
        z=F[f];m=('wall','white','nwall')[f];wo=[dict(x=7.6,z=z+(1.5 if f==1 else 1.2),w=8.6 if f==1 else 3.2,h=1.5 if f==1 else 2.3,depth=.1,back='teal' if f==1 else '!blind',uvr=(0,0,1,1),reveal='steel',frame=('iron' if f==1 else 'navy',.2,.1))]
        if f==0:wo=[dict(x=x,z=Z,w=1.5,h=2.6,depth=.1,back='!win',uvr=L.W8(5),reveal='steel',frame=('steel',.14,.08)) for x in(4,11.6)]
        K.room(A,B,Y0,Y1-.3,z,FH-.4,m,('floor','dfloor','dfloor')[f],back=wo)
        if f:K.slab('conc',A,B,Y0,Y1-.2,z,.4,'steel');M.box('white',(A+B)/2,Y0-.02,z-.42,B-A,.1,.44,bot=True)
        [M.box('glowb' if f!=2 else 'navy',(A+B)/2+q,10,z+FH-.52,.24,7,.1,bot=True) for q in(-3.6,3.6)]
    [M.box('conc',x,Y0+8,Z,.3,Y1-Y0,TP-Z) for x in(A-.1,B+.1)]
def rooms():
    z=F[0]+.03       # 一层大厅：挂号台、长椅
    M.box('white',0,10.4,z,7,1.1,1.1);M.box('glowb',0,9.82,z+.25,6.6,.05,.1);M.box('steel',0,10.4,z+1.1,7.2,1.3,.08);K.man(-1.4,11.6,z,-90,'white','hair2',1.68,.7);K.man(1.6,11.6,z,-90,'teal','dark',1.75,.7);[K.screen(x,10.6,z+1.2,.9,.5,180) for x in(-1.4,1.6)];K.card('ekg',0,Y1-.4,z+2.6,4.2,1.1)
    for x in(-4.9,5.6):
        for y in(3.,6.):M.box('steel',x,y,z+.36,2.6,.14,.1,bot=True);[M.box('teal',x-.9+i*.9,y,z+.46,.8,.6,.1) for i in range(3)];[M.box('teal',x-.9+i*.9,y+.3,z+.54,.8,.1,.55) for i in range(3)]
    town.crowd(K,[(-.6,4.),(1.4,6.6),(-2.6,7.6)],['sheet','red','navy'],z);[town.potted(K,x,13.6,z,'hedge','white',1.7,.7) for x in(-6,7)]
    z=F[1]+.03       # 二层：塔维斯的办公室（画面 1381）
    K.card('lines',A+.1,3.,z+.1,4.4,3.4,90) if 0 else M.add('!lines',[(A+.12,10.4,z),(A+.12,4.6,z),(A+.12,4.6,z+3.5),(A+.12,10.4,z+3.5)],[(0,0),(1,0),(1,1),(0,1)],[(3,2,1,0)]);K.shelf(A+1.4,Y1-.7,z,2.,3.2,.5,0,'steel',('navy','sheet','teal'),5)
    M.box('iron',1.2,10.2,z+.82,6.6,1.5,.14,bot=True);[M.box('iron',1.2+e*3.2,10.2,z,.2,1.5,.84) for e in(-1,1)];M.box('steel',.6,10.2,z+.1,4.4,1.1,.12,bot=True);[M.box(('sheet','navy','blue')[i%3],-1.+i*.7,10.1,z+.22,.6,.8,.1+.06*(i%3)) for i in range(6)];[M.box('sheet',x,10.2,z+.96,.5,.36,.04+.05*i) for i,x in enumerate((-1.6,-.9,.2,3.6))];M.box('steel',2.,10.4,z+.96,.8,.4,.1);M.box('glowb',2.,10.62,z+1.,.8,.04,.5);M.box('gold',-.2,9.8,z+.96,.44,.06,.34)       # 桌前的合影
    K.chair(1.4,11.6,z,0,'iron','steel',1.25);K.man(1.4,11.5,z-.3,-90,'white','hair',1.8,.8);K.chair(1.,7.6,z,180,'steel','steel',1.15);K.man(1.,7.7,z-.3,90,'blue','hair2',1.68,.4);K.floor('steel',-2.,5.,4.6,8.4,z+.01)
    z=F[2]+.03       # 三层：病房（画面 1264）
    K.bed(-.4,11.6,z,0,'white','white','sheet',2.5,1.4);[M.box('blue',7.6+A+e*2.05,Y1-.55,z+.1,.6,.2,3.4) for e in(-1,1)];M.box('navy',2.2,12.4,z,.9,.8,.9);M.box('iron',-2.6,11.8,z,.8,.7,1.3);M.box('glowb',-2.6,11.42,z+.75,.6,.05,.42);[M.box('glowr',-2.8+i*.16,11.4,z+.62,.08,.05,.08) for i in range(4)];M.tube('steel',[(-1.7,12.8,z),(-1.7,12.8,z+2.3)],.04,5);M.box('foam2',-1.7,12.8,z+1.9,.28,.12,.4);K.lie(-.4,11.2,z+.45,90,'sheet','hair2',1.68);K.man(1.4,9.6,z,130,'white','hair',1.82,.5);M.box('sheet',1.1,9.9,z+1.05,.3,.05,.4);K.chair(3.6,8.6,z,40,'blue','iron');K.sofa(5.4,13.4,z,-20,2.2,'blue');M.box('white',-6.8+.4,8,z+.6,.1,1.6,1.8)
E0=(15.,7.,6.8)       # 泡沫的中心
def burst():
    """东头：外墙没了，楼板断在半空，手术室露出来（画面 1544）；瓦砾、人和蓝色泡沫。"""
    for f in range(1,3):
        z=F[f];r=np.random.default_rng(f);n=8;ed=[(B+(9.6 if f==1 else 5.4)+r.uniform(-1.3,1.3)-1.8*S(i/n*PI),Y0+1.4*(f)+(Y1-Y0-1.4*f)*i/n) for i in range(n+1)];p=[(B+.2,Y0+1.4*f)]+ed+[(B+.2,Y1)];M.poly('dfloor',p,z=z);M.add('conc',[(*q,z-.4) for q in p],[q for q in p],[tuple(range(len(p)))[::-1]]);[M.quad('conc',(*a,z-.4),(*b,z-.4),(*b,z),(*a,z)) for a,b in zip(p[:-1],p[1:])]
        for a in ed[::1]:[M.beam('rust',(a[0]-.2,a[1]+q,z-.2),(a[0]+r.uniform(.5,1.6),a[1]+q+r.uniform(-.3,.3),z-r.uniform(-.3,.9)),.06,caps=False) for q in(-.4,.4)]
    ht=lambda P_:(lambda u:float(np.interp(u,*P_)))
    K.edge((X1,Y1),(9.5,Y1),TP,'wall',[dict(x=x,z=F[0]+1.3,w=2.6,h=1.9,depth=.3,back=None,reveal='trim',frame=('steel',.12,.08)) for x in(3.4,8.4)],seg=[1.6,3,4.4,6,7.6,9,10.6],top=ht(([0,1.6,3,4.4,6,7.6,9,10.6,12.5],[3.2,2.2,4.6,3.9,6.6,5.8,9.4,10.6,TP])));K.edge((X1,Y0),(X1,Y1),6,'wall',seg=[2,4,6,8,10,12,14],top=ht(([0,2,4,6,8,10,12,14,16],[.7,1.4,.8,2.,1.3,2.8,2.1,4.2,3.2])));K.edge((X1-.35,Y1),(X1-.35,Y0),6,'conc',seg=[2,4,6,8,10,12,14],top=ht(([0,2,4,6,8,10,12,14,16],[3.2,4.2,2.1,2.8,1.3,2.,.8,1.4,.7])))
    with M.at(9.5,Y1-.35,0):M.panel('white',12.5,TP,[],seg=[1.9,3.5,4.9,6.5,8.1,9.5,10.9],top=ht(([0,1.9,3.5,4.9,6.5,8.1,9.5,10.9,12.5],[TP,10.6,9.4,5.8,6.6,3.9,4.6,2.2,3.2])))
    [M.box('conc',x,y,Z,.6,.6,hh) for x,y,hh in((14,14.6,7.6),(14.6,1.6,3.4),(20,14.4,3.),(20.6,2.,1.2))]
    # 手术室：手术台、三角无影灯、机械臂、屏幕
    z=Z+.03;K.floor('dfloor',B+.3,X1-.4,Y0+.2,Y1-.4,z-.01);x,y=12.6,6.4
    with M.at(x,y,z,-14):
        M.box('iron',0,0,0,1.,.9,.7,taper=.7);M.box('white',0,0,.7,3.,1.1,.2,bot=True);M.box('teal',0,0,.9,2.8,.9,.1);M.box('glowb',0,-.57,.74,2.8,.05,.08);M.box('white',-1.75,0,.8,.5,1.,.2);K.lie(-.1,0,1.02,180,'sheet','hair2',1.68)
        M.tube('steel',[(-2.2,1.2,0),(-2.2,1.2,1.7),(-1.6,.9,2.5),(-.8,.5,2.2)],.12,6);M.box('white',-.8,.5,1.7,.3,.3,.5,bot=True)
        tr=[(.4,-1.1,3.5),(1.5,.5,3.5),(-.9,.6,3.5)];M.add('white',tr+[(a*1.0,b,c+.35) for a,b,c in tr],[(p_[0],p_[1]) for p_ in tr*2],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]);[M.tube('glowb',[(a*.6+.13,b*.6,3.5),(a*.6+.13,b*.6,3.44)],.3,8,cap=True) for a,b,_ in tr];M.tube('steel',[(.3,0,3.85),(.3,.8,4.3)],.1,6);M.box('glowb',2.1,1.2,2.1,1.3,.08,.8);M.beam('steel',(2.1,1.25,2.9),(2.1,1.25,4.2),.1)
    K.console(11.2,14.6,z,3.4,0,'iron');K.shelf(17.6,14.8,z,2.4,2.4,.6,0,'steel',('white','teal','foam2'),4);K.man(10.4,7.6,z,-20,'white','hair',1.82,.9);K.man(11.8,3.6,z,70,'teal','hair2',1.7,.6);M.box('steel',9.8,3.4,z,1.2,.7,.9);[M.box('white',9.4+i*.2,3.4,z+.9,.05,.4,.03) for i in range(5)]
    # 泡沫
    ex,ey,ez=E0
    for i in range(20):
        a=i*2.4;q=.6+3.4*math.sqrt(i/20);K.puff(('foam','foam2','foam3')[i%3],ex+q*C(a)*1.05,ey+q*S(a)*.9,ez+rng.uniform(-2.4,2.8)*(1-i/40),rng.uniform(.7,1.7)*(1.25-.6*i/20),n=2)
    for i in range(44):a=rng.uniform(0,6.28);q=rng.uniform(4,12);M.rock(('foam2','foam')[i%2],ex+q*C(a),ey+q*S(a)*.8,ez+rng.uniform(-3,9),rng.uniform(.1,.42),rng,(1,1,1),1)
    # 漂浮的瓦砾：断墙、楼板、柱子、床、椅子
    for i in range(44):
        a=rng.uniform(-1.9,2.4);q=rng.uniform(4.,14.5);X,Y,Zz=ex+q*C(a),ey-1+q*S(a)*.85,rng.uniform(3.,19.)
        if X<B+1.6 and Zz<TP+2:X=B+2+rng.uniform(0,3)
        if hyp(X,Y)>R-4:continue
        with M.at(X,Y,Zz,0,mat=rot3(*rng.uniform(0,6.28,3))):
            k=i%6;w=rng.uniform(.8,2.6)
            if k<3:M.box(('wall','conc','white')[k],0,0,-.15,w,w*rng.uniform(.5,.9),.34,top='rub',bot=True,taper=rng.uniform(.75,1));[M.beam('rust',(w/2-.1,e*.2,0),(w/2+rng.uniform(.3,.8),e*.3,rng.uniform(-.2,.2)),.05,caps=False) for e in(-1,1)] if k==1 else None
            elif k==3:M.rock('rub',0,0,0,w*.42,rng,(1,1,.8),1)
            elif k==4:K.chair(0,0,-.4,0,'teal','steel',1.1)
            else:M.box('steel',0,0,-.1,w*1.1,.16,.2,bot=True);M.box('teal',0,.3,-.3,.8,.06,.6,bot=True)
    with M.at(ex+4.6,ey-6.4,9.4,30,mat=rot3(.3,.5,.4)):K.bed(0,0,-.5,0,'white','white','blue',2.2,1.1)
    # 漂着的人，触手像脐带一样缠着
    cs=('sheet','navy','red','white','teal','blue','sheet','white','navy');hs=('hair2','hair','dark')
    for i,(X,Y,Zz) in enumerate(((9.6,-3.4,8.6),(14.6,-5.6,11.),(20.6,-3.,8.4),(22.6,3.2,12.2),(19.6,10.4,14.6),(12.2,3.,15.2),(16.4,-1.2,16.8),(24.6,-1.8,5.6),(11.,-6.6,5.2))):
        m=rot3(rng.uniform(0,6.28),rng.uniform(.5,1.5),rng.uniform(-.6,.6))
        with M.at(X,Y,Zz,0,mat=m):K.man(0,0,-.95,0,cs[i],hs[i%3],1.75,rng.uniform(.3,1.4));t=np.linspace(0,1,11);M.tube('foam3',[(.36*C(u*11),.36*S(u*11),-.55+u*.9) for u in t],.075,5)
        e=(m@np.array([.36,0,-.55,1]))[:3]+np.array([X,Y,Zz]);s0=np.array([ex,ey,ez])+(e-np.array([ex,ey,ez]))*.25;w1=np.cross(e-s0,[0,0,1.]);w1/=np.linalg.norm(w1);Q=[s0+(e-s0)*u+w1*math.sin(u*PI*2)*.9+np.array([0,0,1.2*math.sin(u*PI)]) for u in np.linspace(0,1,12)];M.tube('foam',Q,list(np.linspace(.34,.09,12)),6)
    P.heap(17.6,3.,3.6,1.6,z=Z-.1,m='rub',n=9);P.heap(20.5,-3.4,3.,1.2,z=0,m='rub',n=8);P.rubble(17,-3.6,7,36,z=0,m=('rub','conc'),size=(.2,.8))
def port():
    for a in((-38,8,90,15,10,3,'plast'),(-36,-13,90,13,10,3,'brick'),(38.4,10,-90,14,9.6,3,'brick'),(38,-9,-90,12,10,2,'plast'),(-24,26.6,180,13,8,2,'brick')):L.block(M,rng,a[0],a[1],0,a[2],a[3],a[4],a[5],a[6],'trim','roof','stone',2.6,down=.6)
    with M.at(-31.,-13,0,90):       # 面包店的橱窗
        M.box('wood',0,-.14,0,12,.3,3.6);K.card('bread',-3.4,-.36,.8,3.8,2.2);K.card('bread',3.4,-.36,.8,3.8,2.2);M.box('dark',0,-.32,0,1.3,.08,2.7);[M.quad('red' if i%2 else 'sheet',(-6+i*1.5,-1.7,2.7),(-4.5+i*1.5,-1.7,2.7),(-4.5+i*1.5,-.2,3.5),(-6+i*1.5,-.2,3.5)) for i in range(8)]
    for x,y in((-20,-8.4),(-4,-8.4),(12,-10.4),(27,-8.4),(-27,-24),(-9,-24),(9,-24),(27,-24)):K.streetlamp(x,y,5.)
    town.van(K,-7.6,-12.6,8,'white',0,5.8,2.2,2.6,'red','glowb');P.car(-22,-19.6,0,'navy',burnt=False);P.car(17,-13,24,'steel',burnt=False);P.car(2,-19.8,180,'red',burnt=False)
    town.crowd(K,[(-17,-5.6),(-12.6,-6),(-24,-9.4),(3,-7.6)],['navy','white','sheet','red'],face=(16,0));[K.lie(x,y,.02,r,c,'hair2') for x,y,r,c in((6,-9.4,40,'sheet'),(26,-12.6,130,'navy'))]
    # 往下走的石阶和护栏；北边是港口
    for i in range(4):M.box('stone',-4,-27.6-i*.7,-.02,12,.72,.6-i*.15)
    M.box('stone',0,SH-.4,-3.,2*math.sqrt(R*R-(SH)**2)-1.6,1.6,3.3);K.rail([(-38,SH-.6,.3),(38,SH-.6,.3)],'iron',1.05,2.6,.08);[M.tube('iron',[(x,SH-.3,.3),(x,SH-.3,.75),(x,SH-.3,.85)],[.2,.2,.3],7,cap=True) for x in np.arange(-32,33,8)]
    L.boat(M,10,39.6,4,17,4.2,-1.4,'navy','wood','white');L.boat(M,-14,40.4,176,14,3.8,-1.4,'red','wood','white');[L.lamp(M,x,SH-1.6,0,4.6) for x in(-30,-10,10,30)];[K.crate(x,29.8,0,1.1,None,'wood','iron') for x in(20,21.6,24)];[P.container(x,29.,0,0,0) if 0 else M.box(c,x,28.6,0,6,2.4,2.5) for x,c in((29.6,'blue'),)]
    for x,y in((-28,1.),(-28,14.6),(27.6,17),(28,-2.6),(-3,22),(6,21.4),(-13,21.6)):K.tree(x,y,rng.uniform(5.6,7.4),'leaf',5,.36);M.mould('stone',M.reg(4,1.2,PI/4,x,y),[(0,0),(.16,0),(.16,.25),(0,.25)])
    [L.crown(M,x,-5.4 if x<-19 else -5.2,0,1.2,1.1,'hedge',rng,2,False) for x in(-21,-9.4,-8 if 0 else -6.4)]
def main():
    shell();rooms();burst();port()
    cb,pv=photo('cobblestone_floor_04',3,6,mean=(132,138,146),sat=.12,flat=.4),photo('concrete_floor_worn_001',3,6,mean=(180,184,188),sat=.1,flat=.4);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1);W=L.Water((40,60,78),(72,100,120),(116,142,154),seed=7,scale=1.2,foam=.3,caps=.6)
    def col(X,Y,g):
        rd=np.minimum(np.abs(Y+16)-6.,np.maximum(np.abs(X+4)-5.4,Y+16));c=g(pv,6)*np.where((np.minimum(X%1.8,Y%1.8)<.06),.76,1)[...,None];c=mix(g(cb,6),c,smooth(rd,-.05,.1));c=mix(c,rgb(X,(212,216,218)),(1-smooth(np.abs(rd-.18),.12,.22))*.9)
        pd=smooth(g(n2,16),.62,.70)*(rd<-.4);c=mix(c,rgb(X,(150,176,196)),pd*.6);q=hyp(X-15,(Y-3)*1.1)+(g(n2,9)-.5)*4;c=mix(c,rgb(X,(150,206,236)),(1-smooth(q,6,17))*.45);return mix(c,W(X,Y,Y-SH),smooth(Y-SH,-.1,.1))
    K.done(col,skip=('leaf','hedge','foam','foam2','foam3'),water=lambda x,y:y>SH,rad=8)
main()
