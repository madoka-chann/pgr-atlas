# 半成品：第 2 批，没做完，没有接进地图
"""森林度假村（HG14805BA）：隐藏在森林深处的废弃度假村，有一间装着废弃发电机的小房间、藏在后面的温泉和一个商场。
商场切自游戏场景 Scene01705a（剧情画面 307 就是它），按 0.62 缩小；客房楼、温泉、发电机房和森林是自建。"""
import b4,game
from b4 import *
from tex import T
R=78.;MX,MY=0.,14.;k=.62
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x,y*.95);return smooth(q,50,78)*(2.6+1.4*np.sin(x*.09)+1.2*np.sin(y*.11+1))*smooth(np.hypot(x/16.,(y+66)/30.),.8,1.4)
K=b4.Kit(T,R,-6.,seed=14805,h=h,NT=4,step=2.8);M,rng,P=K.M,K.rng,K.P;BL=[]
def lodge(x,y,rot,w,d,fl,broken=False):
    """木头客房楼：石头底层、木板楼上、每层一排阳台、大坡顶。"""
    BL.append((x,y,hyp(w,d)/2+1.5));fh=3.3;H=fl*fh;q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];n=int(w/4.2);f=lambda l,m,z0,rows:[dict(x=(i+.5)*l/m,z=z0+j*fh,w=1.7,h=2.1,depth=.22,back='!win',uvr=L.W8(int(rng.choice((0,1,3)))),reveal='dwood',frame=('dwood',.14,.07)) for i in range(m) for j in range(rows)]
    with M.at(x,y,0,rot):
        g=f(w,n,.7,1);g[n//2]=dict(x=(n//2+.5)*w/n,z=.05,w=2.2,h=2.7,depth=.3,back='!win',uvr=L.W8(5),reveal='dwood',frame=('dwood',.2,.1));m=max(2,int(d/4))
        M.walls('stone',q,fh,{0:g,1:f(d,m,.7,1),2:f(w,n,.7,1),3:f(d,m,.7,1)},z0=-.8);M.walls('log',q,H,{0:f(w,n,fh+.35,fl-1),1:f(d,m,fh+.35,fl-1),2:f(w,n,fh+.35,fl-1),3:f(d,m,fh+.35,fl-1)},z0=fh)
        M.gable('roof',-w/2,w/2,-d/2,d/2,H,d*.42,wall='log',over=1.3,th=.22,fascia='dwood',sag=.25);M.box('dark',0,0,H-.05,w-.2,d-.2,.1)
        for j in range(1,fl):
            z=j*fh;M.box('dwood',0,-d/2-.8,z-.2,w,1.6,.2,top='wood',bot=True);K.rail([(-w/2,-d/2-1.55,z),(w/2*(.35 if broken and j==1 else 1),-d/2-1.55,z)],'dwood',1.,1.3,.09,2);[M.beam('dwood',(u,-d/2-1.5,-.2 if j==1 else z-fh),(u,-d/2-1.5,z),.2) for u in np.linspace(-w/2+.2,w/2-.2,n+1)]
        for u in(-w*.3,w*.28):M.box('stone',u,d*.12,H+d*.2,1.2,1.,d*.34,top='conc')
        for i in range(int(w/6)):u=-w/2+3+i*6;M.box('dwood',u,-d*.27,H+d*.12,2.2,1.6,1.7);M.box('dark',u,-d*.27-.82,H+d*.12+.35,1.5,.04,1.1);M.gable('roof',u-1.3,u+1.3,-d*.27-1.,-d*.27+1.8,H+d*.12+1.7,.8,over=.15,th=.1)
        K.vine(-w/2+3,-d/2,0,6,H*.95);K.vine(w/2-2.5,-d/2,0,4,H*.6)
        with M.at(w/2,0,0,90):K.vine(0,0,0,d*.7,H*.8)
def mall():
    game.put(M,'mall',MX,MY,.02,0,k,drop=(13,15,16,17,18,19));BL.append((0,14,42))
    z=.3   # 拾荒者把大量物资堆在里面，最多的发声装置也在这儿
    for x,y,r in((-5.6,-8,8),(-4.2,-8.6,30),(-5.,-6.4,0),(5.6,-7.4,14),(4.2,-8.4,-8),(7,-4,4),(-7,-2,20)):K.crate(x,y,z,1.25,r);rng.random()<.6 and K.crate(x,y,z+1.25,.95,r+17)
    [P.drum(x,y,z,'rust') for x,y in((6.6,-9),(7.4,-8.6),(-7.4,-5))];[speaker(x,y,z,r) for x,y,r in((-2.2,-7,0),(2.4,-6.4,0),(0,3.4,0),(-3.4,12,0))]
    M.box('conc',0,-19.2,-.3,18,8,.5);[M.box('conc',0,-23.4-i*.5,-.3,12,.5,.42-i*.1) for i in range(3)]
    for e in(-1,1):K.vine(e*13,-15.2,0,12,13);K.vine(e*20,-15.3,0,6,18)
def speaker(x,y,z=None,rot=0,pole=0):
    """拾荒者布置的发声装置：喇叭箱加一盏小红灯。"""
    z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,rot):
        if pole:M.beam('iron',(0,.2,-.2),(0,.2,pole+.7),.12)
        M.box('iron',0,0,pole,.8,.55,1.1);M.tube('steel',[(0,-.28,pole+.4),(0,-.5,pole+.4)],[.16,.32],9);M.box('glowr',.24,-.29,pole+.88,.14,.05,.12)
SX,SY=-53.,13.
def spring():
    """藏在后面的温泉：一条小路，路口挂着藤蔓。"""
    BL.append((SX,SY,11));z=.1;p=M.reg(18,1,0);W=[(SX+6.4*a*(1+.14*S(3*math.atan2(b,a))),SY+4.8*b) for a,b in p];M.poly('water',W,z=z+.22)
    for i,(x,y) in enumerate(W):
        for e in(0,.5):q=rng.uniform(.6,1.15);a=(i+e)/18*2*PI;M.rock('rock',SX+7.2*C(a),SY+5.5*S(a),z+.1,q,rng,(1.1,1.1,.75),2)
    M.box('wood',SX+1,SY-7.6,0,9,3.4,.4);M.box('wood',SX-3,SY+8.2,0,8,4,.4)
    with M.at(SX-3,SY+8.2,.4):[M.beam('dwood',(a,b,0),(a,b,2.9),.2) for a in(-3.6,3.6) for b in(-1.7,1.7)];M.gable('roof',-4,4,-2,2,2.9,1.5,over=.5,th=.14,fascia='dwood');M.box('wood',0,1.2,0,6,.7,.5)
    [M.tube('dwood',[(SX+q,SY-7.4,.4),(SX+q,SY-7.4,1.)],[.36,.42],9) for q in(3.6,4.6)]
    for i in range(7):a=rng.uniform(0,6.3);K.puff('steam',SX+3.4*C(a),SY+2.4*S(a),rng.uniform(1.,3.6),rng.uniform(.5,1.1),(1.3,1.,.7),2)
    x,y=-46.5,-1.5;[M.beam('dwood',(x+e*1.6,y,-.2),(x+e*1.6,y,3.2),.24) for e in(-1,1)];M.beam('dwood',(x-2.1,y,3.2),(x+2.1,y,3.2),.26);K.vine(x-1.2,y,1.2,1.6,2.2);K.vine(x+1.1,y,.3,1.4,3.)
def genroom():
    """不大的房间，装着废弃的发电机。朝南开着。"""
    x,y=52.,4.;BL.append((x,y,7));q=[(x-4.5,y-3.5),(x+4.5,y-3.5),(x+4.5,y+3.5),(x-4.5,y+3.5)]
    M.box('conc',x,y,-.6,10,8,.8);K.room(x-4.2,x+4.2,y-3.4,y+3.3,.2,3.4,'plast','conc')
    K.edge(q[1],q[2],3.6,'plast',z0=0);K.edge(q[2],q[3],3.6,'plast',z0=0);K.edge(q[3],q[0],3.6,'plast',z0=0);M.mould('trim',[q[0],q[3],q[2],q[1]],[(-.2,0),(.2,0),(.2,.3),(-.2,.3)],z=3.5,closed=False)
    for u in(-2.1,1.7):
        with M.at(x+u,y+.6,.25):M.box('iron',0,0,0,2.8,1.5,.3);M.box('teal',-.4,0,.3,1.7,1.2,1.2);M.tube('rust',[(.5,0,.95),(1.35,0,.95)],.55,10,cap=True);[M.box('dark',-.95+i*.28,-.62,.5,.14,.04,.8) for i in range(5)];K.pipe([(-.8,.2,1.5),(-.8,.2,2.6),(-.8,2.6,2.6)],.12,'rust')
    M.box('steel',x+3.6,y+2.6,.25,.9,.5,1.9);M.box('dark',x+3.6,y+2.32,1.1,.6,.05,.6);P.drum(x-3.5,y-2.2,.25,'rust');P.drum(x-2.7,y-2.7,.25,'iron',True);P.car(43,-1,75,burnt=True)
def camp():
    """巡逻队的临时营地：帐篷、垃圾桶和浣熊、排骨；露西亚和指挥官在简易加热装置旁边。"""
    P.tent(-14,-40,12,6,4,2.5,'canvas');P.tent(-22,-46,40,5,3.6,2.3,'canvas');BL.extend([(-14,-40,4),(-22,-46,4),(0,-38,10),(12,-40,6)])
    x,y=-7.,-44.5;M.tube('steel',[(x,y,0),(x,y,.9)],[.36,.42],9);M.box('steel',x+.6,y-.2,0,.7,.7,.06,rot=20);M.rock('brown',x+.1,y,1.02,.28,rng,(1.3,.9,.8),2);M.rock('iron',x+.42,y-.05,1.2,.15,rng,(1,1,.9),2);M.tube('dark',[(x-.25,y,1.),(x-.7,y,1.25)],[.09,.05],5)   # 浣熊
    x,y=2.,-41.;M.box('brown',x,y,.42,.75,.24,.28);M.box('brown',x+.45,y,.62,.28,.22,.26);M.box('dark',x+.63,y,.64,.14,.12,.11);[M.beam('brown',(x+a,y+b,0),(x+a,y+b,.45),.08) for a in(-.3,.28) for b in(-.08,.08)];M.beam('brown',(x-.36,y,.64),(x-.6,y,.95),.06);[M.box('dark',x+.4,y+e*.09,.86,.08,.05,.12) for e in(-1,1)]
    K.man(4.2,-42,None,170,'teal','hair2',1.8,.9);K.man(4.8,-39.8,None,200,'coatd','hair2',1.78,.3)
    x,y=13.,-40.;K.crate(x+2.6,y+1,0,.9,10);K.crate(x-2.4,y+1.2,0,.8,-14);M.box('steel',x,y-.2,0,.6,.5,.35);M.box('glowr',x,y-.47,.08,.4,.04,.12);M.tube('iron',[(x,y-.2,.35),(x,y-.2,.62)],.2,8,cap=True);K.puff('steam',x,y-.2,1.2,.26,(1,1,1.2),2)
    K.man(x-1.2,y+.3,-.42,-20,'red','hair2',1.7,.6);K.man(x+1.1,y+.4,-.42,-160,'coatw','hair2',1.76,.6)
def front():
    for e in(-1,1):M.box('stone',e*6.5,-66,-.4,1.8,1.8,5.2,top='conc');M.gable('roof',e*6.5-1.3,e*6.5+1.3,-67.3,-64.7,4.8,.9,over=.2,th=.12)
    M.beam('dwood',(-7,-66,5.2),(7,-66,5.0),.6,.5);M.box('wood',0,-66.2,3.4,7.4,.2,1.4,bot=True);[M.beam('iron',(u,-66.1,4.7),(u,-66.1,5.2),.07) for u in(-3,3)];K.vine(4.6,-66.4,2.4,4,3)
    x,y=0.,-30.;M.tube('stone',[(x,y,-.2),(x,y,.8),(x,y,.82)],[4.2,4.2,3.6],18);M.poly('dark',M.reg(18,3.7,0,x,y),z=.35);M.tube('stone',[(x,y,.2),(x,y,1.8),(x,y,2.),(x,y,2.1)],[.6,.4,1.5,1.4],10,cap=True);[K.bush(x+2.6*C(a),y+2.6*S(a),.7,.8) for a in(.4,2.3,4.4)]
    for x,y,r in((24,-46,30),(29,-42,24)):P.car(x,y,r,burnt=True);BL.append((x,y,3))
    [K.streetlamp(x,y,4.4) for x,y in((-9,-28),(9,-28),(-5.4,-54),(5.4,-54))]
    for x,y,r,p in((-30,-36,20,1.6),(34,-34,-30,1.8),(-62,-14,60,2),(60,-10,-60,1.6),(12,-58,10,0),(-14,-56,-20,1.7),(38,-52,0,1.9),(-40,-48,10,1.5)):speaker(x,y,None,r,p);BL.append((x,y,1.4))
def forest():
    pth=[(0,-78),(0,-20)];p2=[(-20,-26),(-40,-12),(-47,-2),(-50,6)];p3=[(20,-26),(44,-10),(50,0)];D=lambda x,y:min(float(seg_d(np.array([x]),np.array([y]),q)[0])-w for q,w in((pth,5),(p2,2.),(p3,2.)))
    ok=lambda x,y:hyp(x,y)<R-3.5 and D(x,y)>1.4 and all(hyp(x-a,y-b)>c+1.2 for a,b,c in BL)
    front_=lambda x,y:ok(x,y) and not(abs(x)<34 and y<-14)
    print('杉',K.scatter(118,front_,lambda x,y:P.spruce(x,y,rng.uniform(11,21)),gap=3.6),'阔叶',K.scatter(20,lambda x,y:front_(x,y) and y>-50,lambda x,y:K.tree(x,y,rng.uniform(8,12)),gap=6),'草丛',K.scatter(80,ok,lambda x,y:K.bush(x,y,rng.uniform(.6,1.2),rng.uniform(.6,1.2)),gap=2.4),'石',K.scatter(24,ok,lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.4,1.2),rng,(1,1,.7),2),gap=4))
    return D
def main():
    mall();lodge(-45,-25,16,22,10,3,True);lodge(47,-25,-16,20,10,3);spring();genroom();camp();front();D=forest()
    gd,lf,pv,md=photo('forrest_ground_01',4,8,mean=(112,112,78),sat=.5,flat=.5),photo('forest_leaves_02',3,6,mean=(130,108,78),sat=.5,flat=.4),photo('mossy_cobblestone',3,6,mean=(150,152,138),sat=.3,flat=.4),photo('brown_mud_leaves_01',3,6,mean=(136,118,92),sat=.4,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        n=(g(n2,8)-.5)*2;c=mix(g(gd,8),g(lf,6),smooth(g(n1,34),.45,.62));c=mix(g(md,6),c,smooth(np.minimum(seg_d(X,Y,[(-20,-26),(-40,-12),(-47,-2),(-50,6)]),seg_d(X,Y,[(20,-26),(44,-10),(50,0)]))+n,1.6,2.8));q=np.minimum(np.abs(X)-4.8,hyp(X/1.8,Y+30)-12);return mix(mix(g(pv,6),g(gd,8),smooth(g(n1,12),.56,.7)*.7),c,smooth(q+n*.8,-.3,.8))
    K.done(col,skip=('leaf','hedge','ivy','spruce','steam'))
main()
