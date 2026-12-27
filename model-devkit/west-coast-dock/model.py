# 半成品：第 2 批，没做完，没有接进地图
"""西海岸废弃码头（HG11601BA:0–52、HG11604BA:0–13）：海风在低矮的房屋间穿行。半夜里来了一群人：守卫拦住查身份卡和信物，灰鸦四人被挡在路口。码头深处有一间半坍塌的狭窄房间。"""
import b4
from b4 import *
from bx import *
from tex import T
R=64.
n0,n1_=st.noise(fbm(px=512,seed=71,lo=2,hi=20,beta=1.8),120),st.noise(fbm(px=512,seed=72,lo=4,hi=60,beta=1.5),40)
QY=-20.;SEA=-3.4;JX0,JX1,JY=22.,34.,-54.         # 岸线，水面，伸进海里的突堤
def sea(x,y):return (y<QY) and not(JX0<=x<=JX1 and y>JY)
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);w=(y<QY)&~((x>=JX0)&(x<=JX1)&(y>JY));return np.where(w,SEA,(n0(x,y)-.3)*9*smooth(y,34,56)+(n1_(x,y)-.5)*.3*smooth(y,-8,10))
K=b4.Kit(T,R,-10.,seed=11601,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P;OC=[]
def quay():
    """岸壁：水泥面、黄黑防撞条、系缆桩、轮胎、铁梯（画面 148）。"""
    X=math.sqrt(R*R-QY*QY)-.4;q=[(-X,QY),(JX0,QY),(JX0,JY),(JX1,JY),(JX1,QY),(X,QY)]
    for a,b in zip(q,q[1:]):
        a,b=np.array(a),np.array(b);l=np.linalg.norm(b-a);t=(b-a)/l;o=np.array([t[1],-t[0]]);K.edge(a+o*.35,b+o*.35,.42,'conc',z0=SEA-2.5);M.quad('conc',(*(a+o*.35),.42),(*(b+o*.35),.42),(*(b-o*.7),.42),(*(a-o*.7),.42));M.quad('conc',(*(b-o*.7),-.1),(*(a-o*.7),-.1),(*(a-o*.7),.42),(*(b-o*.7),.42))
        n=int(l/4.4)
        for i in range(n):
            p=a+t*(i+.5)*l/n;c=p+o*.37;w=l/n*.46;M.add('!haz',[(*(c-t*w),.02),(*(c+t*w),.02),(*(c+t*w),.4),(*(c-t*w),.4)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
            if i%2==0:b_=p-o*.1;M.tube('iron',[(*b_,.42),(*b_,.95),(*b_,1.02),(*b_,1.2)],[.26,.22,.4,.36],9,cap=True)
            else:
                c=p+o*.55;tyre(K,*c,SEA+1.6,.62,.3,False,math.degrees(math.atan2(t[1],t[0])));P.wire((*c,SEA+2.7),(*(p+o*.4),.4),.05)
        for s in(.3,.72):c=a+t*l*s+o*.5;[M.beam('rust',(*(c+t*e),SEA-.4),(*(c+t*e),.8),.07,caps=False) for e in(-.3,.3)];[M.beam('rust',(*(c-t*.3),SEA+.2+k*.45),(*(c+t*.3),SEA+.2+k*.45),.05,caps=False) for k in range(8)]
def crane(x,y,r,luff=52,m='crane',H=11.,J=24.,dead=False):
    """门座起重机：四条腿的门架、转台、机房、格构吊臂和配重。"""
    z=K.gz(x,y);OC.append((x,y,6.5))
    with M.at(x,y,z,0):
        for a in(-1,1):
            for b in(-1,1):M.beam(m,(a*4.6,b*3.6,.7),(a*2.2,b*2.2,H-1.),.62);M.box('iron',a*4.6,b*3.6,0,1.9,.9,.8);[M.tube('iron',[(a*4.6+c,b*3.6-.2,.36),(a*4.6+c,b*3.6+.2,.36)],.36,8,cap=True) for c in(-.6,.6)]
            M.beam(m,(a*4.1,-3.2,2.9),(a*4.1,3.2,2.9),.4);M.beam(m,(a*3.2,-2.8,6.6),(a*3.2,2.8,6.6),.32);M.beam(m,(a*4.1,-3.2,2.9),(a*3.2,2.8,6.6),.2)
        for b in(-1,1):M.beam(m,(-4.1,b*3.3,2.9),(4.1,b*3.3,2.9),.4);M.beam(m,(-4.1,b*3.3,2.9),(2.9,b*2.6,7.6),.2)
        M.box(m,0,0,H-1.2,5.4,5.4,.7);M.tube('iron',[(0,0,H-.5),(0,0,H+.3)],1.9,14,cap=True);K.rail([(-2.6,-2.6,H-.5),(2.6,-2.6,H-.5),(2.6,2.6,H-.5),(-2.6,2.6,H-.5),(-2.6,-2.6,H-.5)],'rust')
        for i in range(6):M.beam('rust',(4.9,-1.4+i*.5,.3+i*1.6),(4.9,-1.+i*.5,1.9+i*1.6),.06) if 0 else None
    with M.at(x,y,z+H+.3,r):                      # 转台，吊臂朝本地 +x
        M.box('iron',-.8,0,0,7.6,3.2,.4);M.box(m,-2.6,0,.4,4.,3.1,2.9,top='rust');[M.quad('dark',(-4.+i*1.3,-1.56,1.6),(-3.2+i*1.3,-1.56,1.6),(-3.2+i*1.3,-1.56,2.6),(-4.+i*1.3,-1.56,2.6)) for i in range(3)];M.box('conc',-5.1,0,-.4,1.3,2.9,2.2);M.box('hull',2.2,-1.5,.4,1.5,1.3,2.1);M.box('dark',2.97,-1.5,1.,.05,1.1,1.2);M.box('dark',2.2,-2.17,1.,1.2,.05,1.2)
        a=math.radians(luff);B=np.array([1.6,0,.8]);T_=B+np.array([C(a),0,S(a)])*J;P.lattice(B,T_,1.7,.7,11,m,.2,.11);A_=np.array([-2.6,0,8.4]);[M.beam(m,(-1.,e*1.1,3.2),A_+[0,e*.3,0],.26) for e in(-1,1)];[M.beam(m,(-4.2,e*1.1,3.2),A_+[0,e*.3,0],.2) for e in(-1,1)];[P.wire(A_+[0,e*.3,0],T_+[0,e*.3,0],.1) for e in(-1,1)];P.wire(A_,(-5.,0,1.8),.1)
        hk=T_-[0,0,min(9,T_[2]+H-4)];[P.wire(T_+[0,e*.12,0],hk+[0,e*.12,.8],.06) for e in(-1,1)];M.box('iron',*hk,.5,.4,.8);M.tube('iron',[hk+[0,0,0],hk-[0,0,.4],hk-[-.3,0,.7],hk-[-.45,0,.4]],.08,5)
def house(x,y,w,d,H,r,m,**o):OC.append((x,y,w*.68));return hut(K,x,y,w,d,H,r,m,**o)
def houses():
    """低矮的房屋（:4）：砖的、抹灰的、铁皮的，中间留着窄巷。"""
    A=[(-43,-4,10,7,3.7,4,'brick',dict(kind='gable',rh=2.2,roof='corr2',win=(3,2,2,1))),(-30.5,-3,8.4,6.4,3.5,-3,'plas',dict(kind='flat',roof='conc',win=(2,1,2,1),fr='teal')),(-19,-4.6,8,6,3.6,3,'corr',dict(win=(2,1,1,1),awn=2.2)),(-38,9.6,9,6.6,3.6,-6,'plas',dict(kind='gable',rh=1.9,win=(2,2,2,2))),(-25,9,9.4,6.6,5.9,2,'brick',dict(kind='gable',rh=2.,roof='corr',win=(2,2,2,2))),(-12,8.6,8,6.4,3.4,-4,'wood',dict(win=(2,1,1,1))),(-33,23,10,6.6,3.6,8,'corr2',dict(win=(2,1,1,1))),(-19,22.6,9,6.6,3.7,-5,'plas',dict(kind='flat',roof='conc',win=(2,1,2,1),fr='rust')),(-4.6,23,9.4,7,3.9,3,'brick',dict(kind='gable',rh=2.1,roof='rust',win=(3,2,2,1))),(3.6,9.4,8.4,6.2,3.4,6,'corr',dict(win=(2,1,1,1),awn=-2.2))]
    for i,(x,y,w,d,H,r,m,o) in enumerate(A):
        z=house(x,y,w,d,H,r,m,lit=i in(2,4,9),**o)
        with M.at(x,y,z,r):
            M.box('steel',w/2+.25,-d*.2,1.4,.5,1.,.8);M.tube('rust',[(-w/2-.12,-d/2+.2,.1),(-w/2-.12,-d/2+.2,H-.2)],.08,6);[M.box('dwood',-w*.3+k*.12,-d/2-.35,0,.09,.7,1.9) for k in range(0)]
    with M.at(-25,9,K.gz(-25,9),2):                # 二层小楼的外楼梯和招风的雨棚
        P.gz=lambda a,b:0;K.stairs('rust',5.4,-3.,.0,1.,.3,.4,10,0,False);P.deck('rust',[(5.4,1.,3.),(5.4,3.2,3.)],1.2);P.gz=K.gz;[M.box('dark',a,-3.36,3.9,1.1,.06,1.1) for a in(-2.6,0,2.6)];[M.box('hull',a,-3.4,3.8,1.3,.05,.1) for a in(-2.6,0,2.6)]
def deep_room():
    """码头深处那间半坍塌的狭窄房间（HG11604BA:1–7）：掀掉了塌下来的屋顶，坍塌的石壁上并排坐着常羽和指挥官。"""
    x0,x1,y0,y1=22.,39.,14.,22.;z=.12;H=4.4;OC.append((30.5,18,11));M.box('conc',(x0+x1)/2,(y0+y1)/2,-1.,x1-x0+1,y1-y0+1,1.1);wl='stone'
    def seg(a,b,hs,O=()):
        a,b=np.array(a,float),np.array(b,float);l=np.linalg.norm(b-a);t=(b-a)/l;nn=np.array([-t[1],t[0]])*.5;n=len(hs)-1;top=lambda u:float(np.interp(u,np.linspace(0,l,n+1),hs))+z;sg=[l*i/n for i in range(1,n)];K.edge(a,b,9,wl,O,z0=-.4,top=top,seg=sg);K.edge(b+nn,a+nn,9,'plas',[dict(o,x=l-o['x'],depth=0,frame=None) for o in O],z0=z,top=lambda u:top(l-u),seg=[l-s for s in sg])
        for i in range(n):p,q=a+t*l*i/n,a+t*l*(i+1)/n;M.quad(wl,(*p,top(l*i/n)),(*q,top(l*(i+1)/n)),(*(q+nn),top(l*(i+1)/n)),(*(p+nn),top(l*i/n)))
        for e,s in((a,0),(b,l)):M.quad(wl,(*e,z),(*(e+nn),z),(*(e+nn),top(s)),(*e,top(s)));M.quad(wl,(*(e+nn),z),(*e,z),(*e,top(s)),(*(e+nn),top(s)))
    seg((x1,y1),(x0,y1),(4.4,4.4,3.6,4.2,4.4,4.4,4.4,3.8,4.4),[dict(x=4.4,z=z+1.7,w=1.3,h=1.2,depth=.5,back=None,reveal='conc')]);seg((x1,y0),(x1,y1),(1.2,2.6,3.4,4.4));seg((x0,y1),(x0,y0),(4.4,4.4,4.4,4.2),[dict(x=5.4,z=z,w=1.4,h=2.4,depth=.5,back=None,reveal='conc')]);seg((x0,y0),(27,y0),(4.2,2.8,1.6,.6));seg((34,y0),(x1,y0),(.4,.9,1.2))
    # 中间隔墙和门：前屋有守卫，里间坐着人
    seg((27.4,y0+1.2),(27.4,y1-.5),(1.2,3.,4.2,4.4),[dict(x=4.6,z=z,w=1.4,h=2.4,depth=.5,back=None,reveal='conc')]);M.box('dwood',28.3,18.7,z,.1,1.35,2.35,rot=-52)
    M.add('conc',[(x0+.2,y1-.3,4.5),(27.4,y1-.3,4.5),(27.6,18.6,4.4),(x0+.2,19.2,4.4)],[(0,0),(5,0),(5,3),(0,3)],[(0,1,2,3)]);M.add('conc',[(x0+.2,y1-.3,4.3),(27.4,y1-.3,4.3),(27.6,18.6,4.2),(x0+.2,19.2,4.2)],[(0,0),(5,0),(5,3),(0,3)],[(3,2,1,0)]);[M.beam('rust',(x,19.,4.3),(x+rng.uniform(-.2,.2),18.2,4.3-rng.uniform(.1,.8)),.05,caps=False) for x in np.arange(x0+.6,27.4,.8)]
    # 塌下来的石壁和平整的石面
    M.box(wl,32.4,19.4,z,5.,1.1,.62,rot=4);M.box(wl,31.6,20.4,z,3.8,.9,1.2,rot=-6);M.box(wl,35.4,18.8,z,2.2,1.3,.9,rot=30);P.rubble(34.6,16.4,3.4,26,z=z,m=('stone','conc'),size=(.2,.6));P.heap(37,16.2,2.4,1.4,z=z-.1,m='rub',n=9);M.add('conc',[(33.6,15.2,.4),(37.8,15.6,.5),(38.3,20.6,3.1),(34.4,21,2.9)],[(0,0),(4,0),(4,6),(0,6)],[(0,1,2,3)]);M.add('conc',[(33.6,15.2,.2),(37.8,15.6,.3),(38.3,20.6,2.9),(34.4,21,2.7)],[(0,0),(4,0),(4,6),(0,6)],[(3,2,1,0)])
    sit(K,31.6,19.1,z+.64,-90,'coatw','brown',.2);sit(K,32.6,19.15,z+.66,-100,'coatd','dark',.1);M.tube('mask',[(32.55,18.95,z+1.42),(32.52,18.9,z+1.42)],[.11,.05],8,cap=True);M.tube('brown',[(32.6,19.2,z+.62),(32.6,19.2,z+1.1),(32.6,19.2,z+1.32)],[.38,.3,.13],8)
    M.box('dwood',30.2,16.6,z,.8,.6,.6);M.tube('glow',[(30.2,16.6,z+.6),(30.2,16.6,z+.92)],.12,8,cap=True);K.shelf(24.6,y1-1.,z,3.2,2.2,.6,0,'rust',('wood','sheet','dark'),3);K.crate(23.4,15.6,z,.9,10);gunner(K,25.4,16.4,z,-60,'black','dark','mask');K.table(24.4,18.2,z,1.5,.8,'dwood');M.tube('glow',[(24.4,18.2,z+.76),(24.4,18.2,z+1.02)],.1,7,cap=True)
def boats():
    with M.at(-24,-29,0,3):                  # 靠在岸边的旧货船：船身、舱口、船楼
        L_=30;B=7.4;S_=[(-15,.36,1.7),(-12,.48,1.2),(0,.5,1.),(9,.46,1.2),(13,.28,1.7),(15.4,.02,2.3)]
        for (a,w0,h0),(b,w1,h1) in zip(S_,S_[1:]):
            for e in(-1,1):
                V=[(a,e*w0*B*.84,SEA-1.6),(b*.985,e*w1*B*.8,SEA-1.6),(b,e*w1*B,h1),(a,e*w0*B,h0)];M.add('shipb',V,[(v[0],v[2]) for v in V],[(0,1,2,3) if e<0 else (3,2,1,0)]);M.add('shipr',[V[0],V[1],[(V[1][k]*.72+V[2][k]*.28)+(e*.03 if k==1 else 0) for k in range(3)],[(V[0][k]*.72+V[3][k]*.28)+(e*.03 if k==1 else 0) for k in range(3)]],[(a,0),(b,0),(b,1.4),(a,1.4)],[(0,1,2,3) if e<0 else (3,2,1,0)])
            M.quad('shipr',(a,-w0*B,h0-.5),(b,-w1*B,h1-.5),(b,w1*B,h1-.5),(a,w0*B,h0-.5))
        M.quad('shipb',(-15,.36*B,1.7),(-15,-.36*B,1.7),(-15,-.3*B,SEA-1.6),(-15,.3*B,SEA-1.6))
        for x in(-3.6,4.2):M.box('rust',x,0,.4,6.2,4.6,1.1,top='shipr');[M.beam('rust',(x-3+i*1.5,-2.2,1.56),(x-3+i*1.5,2.2,1.56),.1) for i in range(5)]
        M.box('hull',-10.6,0,.6,5.4,5.6,2.7,top='rust');M.box('hull',-10.2,0,3.3,4.,4.6,2.4,top='rust');[M.box('dark',-8.17,-1.6+i*1.06,4.3,.05,.8,.9) for i in range(4)];[M.box('dark',-11.6+i*1.2,e*2.32,4.3,.8,.05,.9) for i in range(3) for e in(-1,1)];M.tube('shipr',[(-12.2,0,5.7),(-12.4,0,8.)],[.8,.7],10,cap=True);P.gz=lambda a,b:0;P.mast(.4,0,8.,'rust',.6,.16,2);P.gz=K.gz;M.beam('rust',(.4,0,2.6),(6.6,0,6.4),.16);P.wire((.4,0,8.2),(6.6,0,6.4),.05)
        K.rail([(-8,-3.5,.8),(9,-3.3,.9),(13,-1.9,1.3)],'rust',.9,2.4)
    [P.cable(a,b,1.,5,.07) for a,b in(((-38,-28.5,1.6),(-42,QY+.2,.8)),((-10.6,-28,1.6),(-6,QY+.2,.8)))]
    M.beam('dwood',(-20,-25.2,.9),(-20,QY+.6,.5),1.1,.1)      # 跳板
    with M.at(8,-37,SEA-.9,40):                # 半沉的小船
        m=np.eye(4);a=.34;m[1:3,1:3]=[[C(a),-S(a)],[S(a),C(a)]]
        with M.at(0,0,0,0,mat=m):L.boat(M,0,0,0,9,2.8,.6,'shipr','wood','hull')
    for x,y in((-2,-26),(14,-24),(43,-30),(40,-46),(16,-46)):[M.tube('dwood',[(x+q*1.4,y,SEA-1.2),(x+q*1.4+.1,y,rng.uniform(-2.2,-.4))],.2,6,cap=True) for q in range(3)]
def people():
    x,y=6.4,-3.2
    # 路口：横杆、灯、守卫
    M.box('conc',3.2,y,0,.8,.8,1.1);M.beam('red',(3.2,y,1.15),(11.6,y,1.15),.12);[M.beam('white',(4.4+i*2,y-.01,1.15),(5.3+i*2,y-.01,1.15),.13) for i in range(4)];M.box('conc',11.8,y,0,.5,.5,1.);hut(K,.4,-6.4,2.6,2.4,2.7,-60,'corr','rust','flat',win=(1,1,0,1),patch=1,pipe=False,lit=True);OC.append((.4,-6.4,2.6))
    gunner(K,6.2,-5.4,None,-85,'coatd','dark');K.man(7.6,-5.3,None,-95,'black','hair2',1.84,.7);gunner(K,10.4,-1.8,None,-60,'coatd','brown')
    for a,b,r,c,hr in((6.6,-8.,95,'black','dark'),(7.9,-8.6,100,'coatd','hair2'),(9.1,-8.2,110,'coatw','red'),(5.4,-9.,70,'white','hair')):K.man(a,b,None,r,c,hr,1.72,.35 if a==6.6 else .05)      # 灰鸦四人
    K.man(12.6,-7.,None,170,'brown','brown',1.66,.3);M.tube('sheet',[(12.6,-7.,.5),(12.6,-7,1.3),(12.6,-7,1.5)],[.36,.27,.12],8);K.man(13.7,-6.5,None,200,'coatr','dark',1.82,.6)       # 常羽和那个男人
    for a,b,r in((-13,2,40),(-6,15.6,-60),(-31,3.6,10),(-9,-9.6,200),(16.6,2.4,-20),(20.4,12,-60),(18,20.6,-90),(30,8,-100)):gunner(K,a,b,None,r,'coatd','dark') if rng.random()<.6 else K.man(a,b,None,r,'brown','hair2',1.75,.1)
    for a,b in((-1.6,3.),(-2.6,2.4),(-1.2,1.6)):K.man(a,b,None,math.degrees(math.atan2(2.4-b,-1.8-a)),'brown','dark',1.75,.3)
    fire(K,-15.6,-10.6,0,.5,False);M.tube('rust',[(-15.6,-10.6,0),(-15.6,-10.6,.85)],.38,9)
def goods():
    for x,y,r,c,k in((43,-2,88,1,0),(46,-1.6,92,0,0),(44.6,-1.8,90,3,1),(17,-15.6,4,2,0),(43.4,9,70,0,0),(-49,-15,8,1,0),(-7.6,-16.,-3,3,0),(50,8,96,2,0)):P.container(x,y,K.gz(x,y)+k*2.6,r,c);OC.append((x,y,3.4))
    for x,y in((27,-26),(30,-34),(25.4,-45)):K.crate(x,y,0,1.3);K.crate(x+1.5,y+.5,0,1.);K.barrel(x+.4,y-1.6,0,.34,.95,'teal','iron')
    for _ in range(24):x,y=rng.uniform(-50,18),rng.uniform(-17,-9.4);P.drum(x,y,0,str(rng.choice(['rust','teal','red'])),rng.random()<.3) if all(hyp(x-a,y-b)>c for a,b,c in OC) and not 2<x<15 else None
    for x,y,r in((-34,-13.6,10),(18.6,-7,80),(15,28,-20)):P.car(x,y,r,'rust',z=K.gz(x,y)-.1);OC.append((x,y,3))
    for i in range(4):[M.beam('rust',(-56+i*0+0,-18,0),(-56,-18,0),.01) for _ in()]
    for x,e in((-27.5,1),(-6.,-1),(16.4,1),(36,-1)):       # 码头灯：斜杆长灯头（画面 148）
        z=0;M.box('conc',x,-17.4,-.2,.7,.7,.9);M.tube('steel',[(x,-17.4,.6),(x,-17.4,7.)],[.12,.08],7);M.beam('steel',(x,-17.4,6.9),(x+e*2.,-17.8,7.9),.14);M.beam('lampg',(x+e*.7,-17.5,7.15),(x+e*2.,-17.8,7.8),.24,.1)
    poles(K,[((-48,3),90),((-31,3.6),90),((-7.4,2.6),90),((15,3.6),90),((19.6,26),30)],7.,sag=.8)
    for y in(-12.6,-15.8):M.beam('rust',(-55,y,.06),(55 if y>-13 else 54,y,.06),.12,.14)       # 吊机的轨道
    K.rail([(JX0+.6,-21,.42),(JX0+.6,-38,.42)],'rust',1.05,3.);M.tube('steel',[(28,-51,0),(28,-51,4.6)],[.5,.36],9);M.tube('glowr',[(28,-51,4.6),(28,-51,5.2)],.4,9,cap=True)
def main():
    quay();crane(-36.5 if 0 else -14.5,-14.2,-112,50);crane(38,-14.2,-60,34,'steel');houses();deep_room();boats();people();goods()
    ok=lambda x,y:y>-8 and hyp(x,y)<R-3 and all(hyp(x-a,y-b)>c+.6 for a,b,c in OC)
    K.scatter(110,lambda x,y:ok(x,y) and (y>28 or rng.random()<.3),lambda x,y:L.crown(M,x,y,K.gz(x,y)-.05,rng.uniform(.4,.9),rng.uniform(.5,1.2),'weed',rng,3,False),gap=1.3);K.scatter(50,lambda x,y:ok(x,y) and y>34,lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.2,rng.uniform(.5,2.),rng,(1.2,1,.7),2),gap=3);P.rubble(-10,10,34,90,m=('rub','brick'),size=(.08,.26)) if 0 else None
    for x,y,r in((-56,-23,2.2),(-53,-26,1.6),(52,-24,2.4),(56,-23,1.6),(49,-27,1.4)):M.rock('rock',x,y,SEA+.3,r,rng,(1.2,1,.7),2) if hyp(x,y)+r<R else None
    cc,rd,gv=ground(('concrete_floor_worn_001',4,(164,166,164),.12),('road_damaged_2',4,(132,134,136),.12),('rocks_ground_06',4,(130,128,114),.25));gr=photo('sparse_grass',4,8,mean=(118,122,94),sat=.35,flat=.4);m1,m2=N1(),N2();W=L.Water((38,60,72),(66,98,110),(112,138,140),seed=7,scale=1.2,foam=.9,caps=.6);A_=np.array
    def col(X,Y,g):
        w=(g(m2,8)-.5);c=mix(g(cc,8),g(rd,8),smooth(Y+9.5+w*2,-1,1)*(1-smooth(Y-30+w*6,-3,3)));c=mix(c,g(gr,8),smooth(g(m1,26)*.6+g(m2,7)*.4+.5*smooth(Y,20,44),.56,.72)*.8*smooth(Y,-8,2));c=mix(c,g(gv,8),smooth(Y-40+w*8,-3,4)*.6);c=c*mix(.8,1.1,g(m1,40))[...,None];c=mix(c,c*srgb(150,146,140),smooth(g(m2,16),.6,.72)*.5*(1-smooth(Y,0,20)))
        jt=np.minimum(np.abs(((X+200)%6)-3),np.abs(((Y+200)%6)-3));c=c*(1-.28*(1-smooth(jt,.03,.09))*(1-smooth(Y,-10,-9)))[...,None]
        d=np.minimum(QY-Y,np.where(Y>JY,np.maximum(JX0-X,X-JX1),np.hypot(np.maximum(np.maximum(JX0-X,X-JX1),0),JY-Y)));return mix(c,W(X,Y,np.maximum(d,.01)),smooth(d,-.1,.1))
    ex=[(x,QY+e) for x in np.arange(-60,60,1.2) for e in(-.15,.15)]+[(x+e,y) for x in(JX0,JX1) for y in np.arange(JY,QY,1.2) for e in(-.15,.15)]+[(x,JY+e) for x in np.arange(JX0,JX1,1.2) for e in(-.15,.15)]
    K.done(col,skip=('weed',),water=sea,extra=ex)
main()
