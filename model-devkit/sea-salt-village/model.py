# 半成品：第 2 批，没做完，没有接进地图
"""海盐小村（HG16205BA:169、HG16206BA:0–96）：海上栈道的尽头。栈道贴着海面，车能开上去；终点站牌快倒了。
运输车停在村口的路口前，两个人坐在前盖上看星星；收盐的车队占着卸货坪装车；村边是盐田，北面是密林，有人打着手电找走丢的小女孩。"""
import b4
from b4 import *
from kz import *
from tex import T
R=64.
n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),120)
CO=lambda x:-20+5*np.sin(x*.045+2.2)+1.5*np.sin(x*.15)          # 海在南边
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);d=y-CO(x);w=smooth(y,24,36)*(1-smooth(np.abs(x+4)-0,0,7)*0);return np.where(d<0,np.maximum(-1.,d*.25-.1),np.minimum(1.6,d*.2)+7*smooth(y,28,60)+(n0(x,y)-.4)*3.*smooth(y,24,40)+(n0(y,x)-.4)*2.*smooth(np.abs(x),46,60))
K=b4.Kit(T,R,-5.,seed=16206,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P
SITES=[]
PX0,PX1,PY0,PY1=16.,55.,-13.5,14.             # 盐田
def pans():
    """盐田：土埂隔开的一格格卤水，由深到浅，越往里盐越白；一堆堆收拢的盐。"""
    nx,ny=5,3;z=1.62;w,d=(PX1-PX0)/nx,(PY1-PY0)/ny
    for i in range(nx):
        for j in range(ny):
            x0,y0=PX0+i*w,PY0+j*d;c=np.array([x0+w/2,y0+d/2])
            if hyp(max(abs(x0),abs(x0+w)),max(abs(y0),abs(y0+d)))>R-2:continue
            m=('brineA','brineB','brineC','salt')[min(3,(j+i%2+ (1 if i<2 else 0)))];K.floor(m,x0+.5,x0+w-.5,y0+.5,y0+d-.5,z+.03)
            for a,b in(((x0,y0),(x0+w,y0)),((x0+w,y0),(x0+w,y0+d)),((x0+w,y0+d),(x0,y0+d)),((x0,y0+d),(x0,y0))):M.beam('mud',(*a,z+.08),(*b,z+.08),.9,.5)
            if m in('salt','brineC'):
                for k in range(3 if m=='salt' else 2):a,b=c+[(k-1)*2.2,rng.uniform(-2.,2.)];M.spire('salt',M.reg(10,rng.uniform(.8,1.15),0,a,b),[(1,0),(.62,.55),(.2,.95),(0,1.05)],z=z)
            if m=='brineB':[M.poly('salt',M.reg(9,rng.uniform(.4,1.),0,c[0]+rng.uniform(-2.6,2.6),c[1]+rng.uniform(-3,3)),z=z+.045) for _ in range(5)]
            if (i+j)%3==0:M.box('dwood',x0+w/2,y0+d,z,1.,.9,.7);M.beam('dwood',(x0+w/2-.4,y0+d,z+.5),(x0+w/2-.4,y0+d,z+1.3),.08);M.beam('dwood',(x0+w/2+.4,y0+d,z+.5),(x0+w/2+.4,y0+d,z+1.3),.08)
    for a,b,r in((27.5,.6,40),(33.2,8.8,200),(21.4,9.,-60)):K.man(a,b,z+.1,r,('olive','sheet','teal')[int(a)%3],'hair2',1.7,.9);M.beam('drift',(a+.5*C(math.radians(r)),b+.5*S(math.radians(r)),z+1.3),(a+1.7*C(math.radians(r)),b+1.7*S(math.radians(r)),z+.1),.05);M.beam('drift',(a+1.7*C(math.radians(r))-.4*S(math.radians(r)),b+1.7*S(math.radians(r))+.4*C(math.radians(r)),z+.1),(a+1.7*C(math.radians(r))+.4*S(math.radians(r)),b+1.7*S(math.radians(r))-.4*C(math.radians(r)),z+.1),.06,.16)
    for x,y in((38.8,-15.6),):     # 抽卤的风车
        z=K.gz(x,y);P.lattice((x,y,z-.4),(x,y,z+9),2.4,.7,5,'drift',.16,.09);M.tube('dwood',[(x,y-.9,z+9.2),(x,y+.4,z+9.2)],.26,8,cap=True)
        for i in range(6):a=i*PI/3;c,s=C(a),S(a);M.beam('dwood',(x,y-.9,z+9.2),(x+3.6*c,y-.9,z+9.2+3.6*s),.1);M.quad('canvas',(x+1.*c,y-.92,z+9.2+1.*s),(x+3.5*c,y-.92,z+9.2+3.5*s),(x+3.5*c-1.*s,y-1.1,z+9.2+3.5*s+1.*c),(x+1.*c-.5*s,y-1.1,z+9.2+1.*s+.5*c))
BW=[(-15.5,-15.),(-18,-27),(-22,-39),(-21.5,-52),(-19.5,-57)]
def boardwalk():
    """海上栈道：贴着海面的长桥，能走车；尽头立着歪了的站牌。"""
    Q=L.spline(BW,26);w=5.4;z=.55
    for i,(a,b) in enumerate(zip(Q,Q[1:])):
        d=b-a;l=float(np.linalg.norm(d));d/=l;n=np.array([-d[1],d[0]]);r=math.degrees(math.atan2(d[1],d[0]));za,zb=[z+max(0,(1.35-z)*(1-(k)/4)) for k in(i,i+1)]
        for k in range(4):c=a+d*l*(k+.5)/4;zz=za+(zb-za)*(k+.5)/4;M.box(('wood','drift')[(i*4+k)%3==0],c[0],c[1],zz-.12,l/4*.93,w,.14,rot=r)
        for e in(-1,1):
            M.beam('conc',(*(a+n*e*w*.5),za-.05),(*(b+n*e*w*.5),zb-.05),.34,.42);p=a+n*e*w*.52
            if i%2==0:M.tube('dwood',[(*p,-3.),(*p,za+.9)],.17,7,cap=True)
            q=a+n*e*w*.52;q2=b+n*e*w*.52;P.cable((*q,za+.8),(*q2,zb+.8),.12,3,.07,'sheet') if rng.random()<.9 else None
        if i%6==3:p=a+n*w*.5;M.tube('iron',[(*p,za),(*p,za+4.4)],[.09,.06],6);M.beam('iron',(*p,za+4.3),(*(p-n*.9),za+4.4),.07);M.tube('lampg',[(*(p-n*.9),za+3.95),(*(p-n*.9),za+4.3)],[.2,.12],6,cap=True)
    x,y=-11.4,-15.2;z=K.gz(x,y)
    with M.at(x,y,z-.1,-14,mat=np.array([[1,0,.17,0],[0,1,-.06,0],[0,0,1,0],[0,0,0,1.]])):[M.beam('rust',(e*1.,0,0),(e*1.,0,3.5),.12) for e in(-1,1)];K.card('sign',0,-.07,1.8,2.4,1.7);M.box('iron',0,.02,1.75,2.5,.1,1.8);M.box('rust',0,-.2,3.55,2.9,.9,.08,bot=True);M.box('drift',0,.9,.1,2.2,.5,.42)
    for i in range(5):   # 车尾掀起的浪痕留在水面
        pass
def pickup(x,y,r):
    """两人开来的运输车：前盖上并排坐着。"""
    z=K.gz(x,y);lorry(K,x,y,r,'navy','canvas',z);a=math.radians(r);c,s=C(a),S(a)
    for e,co,hr,H_ in((-.42,'coatd','hair2',1.76),(.42,'white','pink',1.66)):K.man(x+3.75*c-e*s,y+3.75*s+e*c,z+1.72-.62,r,co,hr,H_,.5)
def village():
    H=[(-14,6.5,0,8,6.4,3.1,2.6,'plast','roof','brick' if 0 else 'stone'),(-27,4,10,7.4,6,3.1,2.4,'plastb','roof2','stone'),(-39,-2,22,7,6,3.1,2.4,'plast','roof','stone'),(-22,18,6,8,6.4,6.,2.6,'plast','roof2','stone'),(-37,14,16,7.6,6.2,3.1,2.5,'plastb','roof','stone'),(-6,20,-4,7.6,6.4,3.1,2.6,'plastb','roof2','stone'),(8,23,-8,8.4,6.8,6.,2.6,'plast','roof','stone'),(-49,9,34,6.6,5.6,3.1,2.2,'plast','roof2','stone')]
    for i,(x,y,r,w,d,hh,rh,m,rf,ch) in enumerate(H):house(K,x,y,r,w,d,hh,rh,m,rf,'trim','stone',win=(0,3,4),chim=ch,shut='trim' if i%2==0 else 'dwood',porch=i in(1,4));SITES.append((x,y,max(w,d)*.72+1))
    # 盐仓：长木棚，敞着门，里面堆盐
    x,y=24.,23.;z=K.gz(x,y);SITES.append((x,y,9))
    with M.at(x,y,z,-6):
        q=[(-7,-4),(7,-4),(7,4),(-7,4)];M.box('stone',0,0,-1.,14.4,8.4,1.12);M.walls('drift',q,4.4,{0:[dict(x=4.,z=.12,w=3.6,h=3.4,depth=.3,reveal='dwood',frame=('dwood',.2,.08)),dict(x=10.2,z=.12,w=3.6,h=3.4,depth=.3,reveal='dwood',frame=('dwood',.2,.08))],1:[dict(x=4,z=2.2,w=1.6,h=1.2,depth=.1,back='!win',uvr=L.W8(3),reveal='dwood',frame=('dwood',.12,.05))],3:[dict(x=4,z=2.2,w=1.6,h=1.2,depth=.1,back='!win',uvr=L.W8(3),reveal='dwood',frame=('dwood',.12,.05))]},z0=0);M.gable('corr',-7,7,-4,4,4.4,2.4,wall='drift',over=.6,th=.16,fascia='dwood');P.heap(-3,.6,2.6,2.6,z=.1,m='salt',n=12);P.heap(3.2,.8,2.4,2.2,z=.1,m='salt',n=12);M.box('dwood',0,3.9,.1,13.6,.05,4.2)
def yard():
    """卸货坪：收盐的车队在装车。"""
    x0,x1,y0,y1=-6.,13.,-8.,8.;z=1.62;M.box('conc',(x0+x1)/2,(y0+y1)/2,z-1.4,x1-x0,y1-y0,1.44);z+=.05
    salt=lambda M:[M.box('sack',-3.3+i*.95,e*.55,.98+j*.42,.88,.95,.4) for i in range(5) for e in(-1,1) for j in range(2 if i<3 else 1)]
    lorry(K,2.4,4.6,180,'olive',None,z,salt);lorry(K,2.8,-.2,180,'teal',None,z,salt);lorry(K,3.4,-5.,180,'red','canvas',z)
    for x,y in((8.6,3.8),(9.8,3.8),(8.6,5.),(9.8,5.),(11.4,.2),(11.4,-1.)):M.box('dwood',x,y,z,1.15,1.05,.14);[M.box('sack',x+a,y+b,z+.14+j*.38,.55,.5,.36) for a in(-.28,.28) for b in(-.25,.25) for j in range(int(rng.integers(1,4)))]
    for x,y,r,c in((7.4,4.4,180,'olive'),(8.,.2,170,'sheet'),(7.6,-1.6,60,'olive'),(-3.4,2.,20,'teal'),(9.6,-4.8,200,'olive')):K.man(x,y,z,r,c,('hair2','dark')[int(x)%2],1.72,1.2);M.box('sack',x+.45*C(math.radians(r)),y+.45*S(math.radians(r)),z+1.,.55,.42,.3,rot=r) if x>5 else None
    [M.beam('iron',(-5,y,z),(-5,y,z+6.),.16) for y in(-7,7)];[M.tube('lampg',[(-5+.6,y,z+5.7),(-5+.6,y,z+5.95)],[.3,.16],8,cap=True) for y in(-7,7)];[M.beam('iron',(-5,y,z+5.95),(-4.3,y,z+5.98),.1) for y in(-7,7)]
def search():
    """密林里找孩子的人，和走丢的小姑娘（在哪找到，这里不定，放在林边一处花丛里）。"""
    for x,y,r in((-30,33,60),(-10,38,110),(13,36,40),(32,34,140)):
        z=K.gz(x,y);K.man(x,y,z,r,('olive','sheet','teal','olive')[int(abs(x))%4],'hair2',1.74,1.3);a=math.radians(r);M.tube('glow',[(x+.55*C(a),y+.55*S(a)-.2*C(a),z+1.35),(x+.85*C(a),y+.85*S(a)-.2*C(a),z+1.33)],[.05,.1],7,cap=True);SITES.append((x,y,2.6))
    x,y=2.,46.;z=K.gz(x,y);K.man(x,y,z-.25,-70,'red','hair2',1.12,.5);SITES.append((x,y,3.4));[K.bush(x+a,y+b,.55,.6,'flower') for a,b in((-1,.4),(1.1,.6),(.2,1.2),(-1.6,-.6),(1.8,-.4),(0,-1.3),(-.8,-1.1),(1.1,-1.2))]
def main():
    pans();boardwalk();village();yard();search();pickup(-14.6,-7.2,96)
    with M.at(-9.4,-9.6,K.gz(-9.4,-9.6),20):M.beam('drift',(0,0,-.3),(0,0,2.6),.16);[M.box('drift',q,-.05,zz,1.5,.08,.32,rot=0) for q,zz in((.5,2.1),(-.5,1.6))]     # 路口的木指路牌，空白
    skiff(K,-33,-26,-.3,70,5.4,1.8,'hull');skiff(K,-39,-22,-.3,110,5.,1.7,'hull2');skiff(K,-30,-15.4,K.gz(-30,-15.4),30,5.2,1.8,'hull2',roll=.18);skiff(K,12,-30,-.3,20,6.6,2.2,'hull','wood','drift',0,'canvas');jetty(K,[(-36,-13),(-36,-28)],2.,.9,'drift','dwood')
    for x,y in((-9,-2.6),(-20.6,-2.4),(-32,-5),(-14.4,13.6),(-29,10.4),(3,14.6),(17,16.4)):K.streetlamp(x,y,4.6)
    for a,b in(((-21,-.4),(-8.6,.8)),((-33.4,-2.6),(-22.6,-1)),((-30,23),(-14.4,24.4))):P.fence([a,b],1.,1.8,'drift',2,.08)
    [K.barrel(x,y,K.gz(x,y),.34,.9) for x,y in((-18.6,8.4),(-9.4,8),(13.6,10.4),(14.2,-9.4))];[K.crate(x,y,K.gz(x,y),.8,None,'drift','dwood') for x,y in((-32,-9.4),(-31,-10),(15.,9.4))]
    road=lambda x,y:min(float(seg_d(np.array([x]),np.array([y]),RD)[0]),float(seg_d(np.array([x]),np.array([y]),RD2)[0]))
    ok=lambda x,y:hyp(x,y)<R-6.5 and all(hyp(x-a,y-b)>c+1 for a,b,c in SITES) and road(x,y)>3.8 and not(PX0-2<x<PX1+3 and y<PY1+3) and not(-8<x<15 and -10<y<11)
    def deep(x,y):K.tree(x,y,rng.uniform(8,13),('leaf','leafb')[int(rng.integers(2))],4)
    print('密林',K.scatter(88,lambda x,y:ok(x,y) and y>28,deep,gap=3.7),'村里的树',K.scatter(9,lambda x,y:ok(x,y) and y<26 and y-CO(x)>12,lambda x,y:K.tree(x,y,rng.uniform(5,7),'leafb',4),gap=7),'草',K.scatter(150,lambda x,y:hyp(x,y)<R-3 and y-CO(x)>5 and road(x,y)>3 and all(hyp(x-a,y-b)>c-.6 for a,b,c in SITES) and not(PX0-1<x<PX1+1 and y<PY1+1) and not(-7<x<14 and -9<y<9),lambda x,y:K.bush(x,y,rng.uniform(.5,1.),rng.uniform(.5,.9),'grass' if y<28 or rng.random()<.4 else 'flower'),gap=2))
    for i in range(36):x=rng.uniform(-60,60);y=float(CO(x))+rng.uniform(-1.8,.8);M.rock('rock',x,y,-.1,rng.uniform(.4,1.5),rng,(1,1,.7),1) if hyp(x,y)<R-3 and not -24<x<-7 else None
    sd,gr,rd,fl=photo('coast_sand_05',4,8,mean=(214,204,182),sat=.3,flat=.5),photo('sparse_grass',4,8,mean=(146,154,114),sat=.4,flat=.4),photo('gravel_road',3,6,mean=(178,172,160),sat=.2,flat=.4),photo('forest_leaves_02',3,6,mean=(104,106,88),sat=.35,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1);W=L.Water((50,86,120),(84,132,158),(160,192,196),seed=7,scale=1.3,foam=.8,caps=.7)
    def col(X,Y,g):
        d=Y-CO(X);c=mix(g(sd,8),g(gr,8),smooth(d+(g(n1,24)-.5)*8,5,9));c=mix(c,g(fl,6),smooth(Y+(g(n1,20)-.5)*10,25,31));q=np.minimum(seg_d(X,Y,RD)-2.7,seg_d(X,Y,RD2)-2.4)+(g(n2,5)-.5)*.9;c=mix(g(rd,6),c,smooth(q,-.3,.4));return mix(W(X,Y,-d),c,smooth(d+(g(n2,9)-.5)*.6,-.2,.3))
    K.done(col,skip=('leaf','leafb','grass','flower'),water=lambda x,y:y-CO(x)<.2)
RD=[(-15.4,-16),(-14.6,-8),(-15,-2),(-24,-2.4),(-34,-7),(-46,-6),(-57,-3)];RD2=[(-15,-2),(-2,11.4),(16,16),(34,18.4),(58,20)]
main()
