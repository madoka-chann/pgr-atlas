# 半成品：第 2 批，没做完，没有接进地图
"""废弃游乐园（HG14403BA）：刚下过小雨的夜里，露娜把指挥官带到这里。旧沙发、生过火的铁桶、台阶、水洼里的月亮。
摩天轮、旋转木马、过山车车厢切自游戏场景 Scene03903；马戏棚、电线杆、铁架、人偶堆照剧情画面 291 自建。"""
import b4,game
from b4 import *
from tex import T
R=64.;PU=[(9.,-39.,6.2,3.6),(-8,-50,4.2,2.4),(24,-22,3.4,2.),(-26,-12,3.2,2.2)]
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);r=.7*np.sin(x*.07+.4)*np.cos(y*.08)+.7
    r=r*smooth(hyp(x,y),14,50)*smooth(y,-34,10)
    for a,b,p,q in PU:r=r*smooth(hyp((x-a)/p,(y-b)/q),1.,1.8)-.3*(1-smooth(hyp((x-a)/p,(y-b)/q),.75,1.05))
    return r
K=b4.Kit(T,R,-6.,seed=14403,h=h,NT=5,step=2.2);M,rng,P=K.M,K.rng,K.P;BL=[(a,b,p+.5) for a,b,p,_ in PU]
def wheel():
    x,y,z=-24.,33.,3.;_,V,_,F,_=game.load('w3903');c=V-V.mean(0);w,E=np.linalg.eigh((c[:,:2].T@c[:,:2]));n=E[:,0];rot=-90-math.degrees(math.atan2(n[1],n[0]));game.put(M,'w3903',x,y,z,rot,1.0)
    m=V.mean(0);t=math.radians(rot);cx,cy=x+m[0]*C(t)-m[1]*S(t),y+m[0]*S(t)+m[1]*C(t);cz=z+(V[:,2].min()+V[:,2].max())/2;BL.append((cx,cy,14))
    for e in(-1,1):   # 支架：两边各一副人字腿
        for s in(-1,1):M.beam('rust',(cx+s*10,cy+e*7,K.gz(cx,cy)-1),(cx,cy+e*3.4,cz),1.1,1.1);M.box('conc',cx+s*10,cy+e*7,-.6,3,3,2)
        M.beam('rust',(cx-5.4,cy+e*5.4,cz*.45),(cx+5.4,cy+e*5.4,cz*.45),.5);M.beam('rust',(cx-3,cy+e*4.5,cz*.7),(cx+3,cy+e*4.5,cz*.7),.4)
    M.tube('iron',[(cx,cy-3.8,cz),(cx,cy+3.8,cz)],1.1,10,cap=True);M.box('conc',cx,cy-7,-.4,12,5,1.6);K.rail([(cx-6,cy-9.4,1.2),(cx+6,cy-9.4,1.2)],'rust');M.box('corr',cx+8.6,cy-9.6,-.3,2.6,2.4,3.2,top='roof');M.box('dark',cx+8.6,cy-10.82,1.3,1.6,.05,1.1)
def circus():
    """画面 291 右边那座圆棚：铁皮墙、伞形屋顶、尖顶上一根长长的装饰。"""
    x,y=27.,24.;r=13.;BL.append((x,y,r+2.4));z=K.gz(x,y)-.6;n=20;p=M.reg(n,r,PI/n,x,y);l=math.dist(p[0],p[1])
    ops={i:[dict(x=l/2,z=z+1.6,w=2.,h=3.,depth=.3,back='!win',uvr=L.W8(1),reveal='trim',frame=('trim',.2,.1))] for i in range(0,n,2)};ops[14]=[dict(x=l/2,z=z+.6,w=3.,h=4.6,depth=.5,back='dark',reveal='trim',frame=('trim',.3,.15))]
    M.walls('corr',p,z+8,ops,z0=z);M.mould('trim',p,[(0,-.6),(.6,-.1),(.6,.5),(0,.6)],z=z+8);q=M.reg(n,r+1.8,PI/n,x,y);M.spire('stripe',q,[(1,0),(.62,2.8),(.3,5.),(.2,5.6)],z=z+7.7);M.mould('red',q,[(0,-1.2),(.12,-1.2),(.12,.1),(0,.1)],z=z+7.8)
    p2=M.reg(12,3.,PI/12,x,y);M.walls('corr',p2,z+15.4,z0=z+12.6);M.spire('roof',M.reg(12,3.7,PI/12,x,y),[(1,0),(.5,1.7),(.16,3.2)],z=z+15.3);M.tube('iron',[(x,y,z+18),(x,y,z+19.4),(x,y,z+20),(x,y,z+20.6),(x,y,z+25)],[.5,.3,.95,.3,.05],8)
    for i in range(n):a=PI/n+(i+.5)/n*2*PI;M.beam('trim',(x+(r+.1)*C(a),y+(r+.1)*S(a),z),(x+(r+.1)*C(a),y+(r+.1)*S(a),z+8),.3) if i%2 else None
    a=-PI/2;M.box('conc',x,y-r-1.6,-.4,7,3.4,1.);[M.box('conc',x,y-r-3.6-i*.5,-.4,7,.5,.85-i*.2) for i in range(4)]
def poles():
    Q=[(-44,-6,-6),(-14,6,3),(6,2,-9),(40,-6,5)];tops=[]
    for x,y,t in Q:
        z=K.gz(x,y);d=math.radians(t);tx=x+9*S(d);tz=z+9*C(d);M.beam('dwood',(x,y,z-.6),(tx,y,tz),.34);BL.append((x,y,1.4))
        for f,w in((.94,3.2),(.8,2.4)):a=(x+(tx-x)*f,y,z+(tz-z)*f);M.beam('dwood',(a[0]-w/2,y,a[2]),(a[0]+w/2,y,a[2]+.1),.2);[M.tube('white',[(a[0]+q*w,y,a[2]+.1),(a[0]+q*w,y,a[2]+.45)],.1,6,cap=True) for q in(-.42,-.2,.2,.42)]
        M.box('iron',tx-.4,y-.3,tz-3.2,.7,.6,1.1);tops.append((tx,y,tz-.4))
    for a,b in zip(tops,tops[1:]):
        for e in(-1.2,1.2):P.cable((a[0]+e,a[1],a[2]),(b[0]+e,b[1],b[2]),2.6,6)
    a=tops[-1];P.cable(a,(52,-14,.5),1.,4)
def frame():
    """画面右边那座带爬梯的铁架。"""
    x,y=44.,-8.;BL.append((x,y,4));z=K.gz(x,y);P.lattice((x,y,z-.5),(x,y,z+19),5,4.4,6,'iron',.42,.22)
    for i in range(1,5):zz=z+i*4.2;M.box('rust',x,y,zz,5,4.8,.18,bot=True);K.rail([(x-2.4,y-2.4,zz+.18),(x+2.4,y-2.4,zz+.18)],'iron')
    K.stairs('rust',x-1.4,y-2.0,z,1.3,.35,.36,12,0,False);[M.beam('iron',(x+1.2+e,y-2.5,z),(x+1.2+e,y-2.5,z+17.5),.09) for e in(-.3,.3)];[M.beam('iron',(x+.9,y-2.5,z+i*.55),(x+1.5,y-2.5,z+i*.55),.05) for i in range(31)]
def dolls():
    """画面前景的人偶堆和积水。"""
    x,y=-19.,-37.;BL.append((x,y,8));z=K.gz(x,y);P.heap(x,y,5.6,1.1,z-.15,'rock',11)
    for i in range(26):
        a=rng.uniform(0,2*PI);q=5.2*math.sqrt(rng.random());u,v=x+q*C(a),y+q*S(a);zz=z+1.2*(1-q/6)+rng.uniform(0,.35);t=rng.uniform(0,360)
        with M.at(u,v,zz,t):
            M.tube('doll',[(-.35,0,.12),(0,0,.2),(.38,0,.16)],[.16,.2,.23],7,cap=True);M.rock('doll',.62,0,.22,.17,rng,(1,.9,1),2)
            for e in(-1,1):b=rng.uniform(-.3,.5);c=rng.uniform(-.2,.6);M.tube('doll',[(.32,e*.24,.2),(.1,e*(.5+b*.4),.35+b*.3),(-.2+c,e*(.72+b*.3),.1+c*.3)],[.08,.07,.05],5);rng.random()<.8 and M.tube('doll',[(-.36,e*.1,.12),(-.8,e*(.2+c*.3),.3+c*.3),(-1.2,e*(.2+b*.4),.06)],[.1,.09,.06],5)
    [M.beam('dwood',(x+rng.uniform(-5,5),y+rng.uniform(-4,4),z+.3),(x+rng.uniform(-5,5),y+rng.uniform(-4,4),z+1.7),.22) for _ in range(9)]
def rest():
    """旧沙发、铁桶、台阶；露娜坐在台阶上，指挥官躺在沙发上看月亮。"""
    x,y=8.,-27.;BL.append((x,y+2,9));z=K.gz(x,y);M.box('conc',x+1,y+6.4,-.4,15,6,1.6);[M.box('conc',x+5,y+3.2-i*.55,-.4,5,.56,1.3-i*.32) for i in range(4)]
    M.box('brick',x+1,y+9.2,1.2,15,.4,3.2,top='trim');M.box('brick',x-6.3,y+7.4,1.2,.4,3.6,2.2,top='trim');K.vine(x-3,y+9,1.2,6,3)
    K.sofa(x-2.6,y,z,0,3.,'sofa');K.lie(x-2.6,y-.1,z+.42,0,'coatd','hair2',1.76)
    u,v=x-1.6,y-3.4;M.tube('rust',[(u,v,z),(u,v,z+1.)],[.42,.44],10);M.poly('ember',M.reg(10,.4,0,u,v),z=z+.7);[M.beam('dwood',(u-.2,v,z+.6),(u+.3*C(a),v+.3*S(a),z+1.3),.07) for a in(.3,2.2,4.1)]
    # 露娜坐在台阶上
    a,b=x+5.6,y+2.5;c=z+.55;M.tube('white',[(a,b,c),(a,b,c+.3),(a,b,c+.62),(a,b,c+.72)],[.32,.2,.22,.08],8);M.tube('white',[(a,b-.1,c+.12),(a,b-.62,c+.16),(a,b-.66,c-.45)],[.2,.17,.1],6);M.rock('skin',a,b-.02,c+.88,.15,rng,(1,1,1.1),2);M.tube('hair',[(a,b+.05,c+1.05),(a,b+.12,c+.7),(a,b+.22,c+.1)],[.12,.21,.1],7,cap=True);M.quad('red',(a-.3,b+.3,c+.6),(a+.3,b+.3,c+.6),(a+.5,b+.5,c-.2),(a-.5,b+.5,c-.2))
    for p,q,rx,ry in PU:M.poly('water',[(p+rx*1.12*C(t),q+ry*1.12*S(t)) for t in np.linspace(0,2*PI,25)[:-1]],z=-.1)
    M.poly('moon',M.reg(20,1.1,0,9.6,-39.2),z=-.07)      # 水洼里的月亮
def rides():
    game.put(M,'m3903',2.,11.,K.gz(2,11)-.1,0,1.);BL.append((2,11,13))
    # 塌了一段的过山车轨道：自建，照借来的车厢放
    Q=[(-58,4,4),(-52,-6,8.5),(-43,-14,11),(-36,-20,8),(-33,-26,3.4)];S_=L.spline(Q,8) if hasattr(L,'spline') else Q;S_=np.array(S_)
    for e in(-.7,.7):M.tube('rust',[(p[0]+e*.7,p[1]+e*.7,p[2]) for p in S_],.16,5)
    for i,p in enumerate(S_):
        if i%2==0:M.beam('iron',(p[0]-.6,p[1]-.6,p[2]-.1),(p[0]+.6,p[1]+.6,p[2]-.1),.14)
        if i%6==3 and hyp(p[0],p[1])<R-2:z=K.gz(p[0],p[1]);[M.beam('rust',(p[0]+e*1.8,p[1]-e*1.2,z-.4),(p[0],p[1],p[2]-.2),.3) for e in(-1,1)];BL.append((p[0],p[1],2.4))
    for i in range(3):   # 掉在地上的车厢
        x,y,r=[(-27,-24,30),(-23.6,-22,58),(-32,-30,-10)][i];z=K.gz(x,y);BL.append((x,y,2.4))
        with M.at(x,y,z,r):M.box('red',0,0,.3,2.6,1.4,.7,taper=.94);M.box('dark',.1,0,1.01,1.9,1.1,.02);M.box('sofa',-.8,0,.9,.3,1.2,.8);M.box('sofa',.3,0,.9,.25,1.2,.6);[M.tube('iron',[(a,e*.75,.25),(a,e*.9,.25)],.25,8,cap=True) for a in(-.8,.8) for e in(-1,1)]
def yard():
    for i,(x,y,r,w,d,H) in enumerate(((-45,16,12,10,6,5),(-46,5 if 0 else 24,-8,7,5,7.4),(-9,41 if 0 else 47,4,9,6,5.4))):   # 画面左边的旧棚屋
        z=K.gz(x,y);BL.append((x,y,6.4))
        with M.at(x,y,z,r):M.box('corr',0,0,-.5,w,d,H+.5,top='roof');M.box('trim',0,0,H,w+.6,d+.6,.3);M.box('dark',-w*.2,-d/2-.02,0,2.4,.08,3.2);[M.box('trim',w*.22+q,-d/2-.02,1.4,.1,.1,1.8) for q in(-.8,.8)];K.vine(w*.25,-d/2,0,4,H*.9)
    for x,y in((16,-6),(-2,-9)):   # 售票亭和小吃车
        z=K.gz(x,y);BL.append((x,y,3));M.box('cream',x,y,z-.2,3,2.6,1.3);[M.beam('trim',(x+a*1.4,y+b*1.2,z+1),(x+a*1.4,y+b*1.2,z+3),.14) for a in(-1,1) for b in(-1,1)];M.spire('stripe',M.reg(8,2.3,PI/8,x,y),[(1,0),(0,1.4)],z=z+2.9);M.box('dark',x,y,z+1.1,2.6,2.2,.05)
    for e in(-1,1):M.box('brick',e*6+0,-58,-.6,1.7,1.7,5.4,top='trim')
    pts=[(-6*C(t),-58,4.8+3*S(t)) for t in np.linspace(0,PI,11)];M.tube('rust',pts,.22,6);M.tube('rust',[(p[0],p[1],p[2]+1.1) for p in pts],.16,6);[M.beam('rust',p,(p[0],p[1],p[2]+1.1),.12) for p in pts[1:-1]]
    P.fence([(7,-58),(20,-55),(32,-49),(42,-41)],1.7,2.,'rust',3,.25);P.fence([(-7,-58),(-20,-55),(-32,-49),(-42,-41)],1.7,2.,'rust',3,.25)
    for x,y,r in((-3,-32,20),(17,-46,-30),(33,-30,60)):M.box('wood',x,y,K.gz(x,y)+.45,2.2,.6,.1,rot=r,bot=True);[M.box('iron',x+e*.8*C(math.radians(r)),y+e*.8*S(math.radians(r)),K.gz(x,y),.1,.5,.45,rot=r) for e in(-1,1)]
    [K.streetlamp(x,y,4.6) for x,y in((-12,-22),(20,-14),(-6,-54),(34,8))];[K.crate(x,y,K.gz(x,y),1.3,r) for x,y,r in((-13,-6,10),(-12,-7.6,40),(38,-20,5))]
    ok=lambda x,y:hyp(x,y)<R-3 and all(hyp(x-a,y-b)>c+1.2 for a,b,c in BL);far=lambda x,y:ok(x,y) and(hyp(x,y)>42 and y>-34) and not(-38<x<-10 and y<30)
    print('杉',K.scatter(58,far,lambda x,y:P.spruce(x,y,rng.uniform(8,15)),gap=3.6),'树',K.scatter(9,far,lambda x,y:K.tree(x,y,rng.uniform(6,9)),gap=6),'草丛',K.scatter(120,lambda x,y:ok(x,y) and not(abs(x)<4 and y<-20),lambda x,y:K.bush(x,y,rng.uniform(.5,1.2),rng.uniform(.5,1.1)),gap=2.2),'碎石',K.scatter(26,ok,lambda x,y:M.rock('rock',x,y,K.gz(x,y),rng.uniform(.3,.9),rng,(1,1,.7),1),gap=3))
def main():
    wheel();circus();rides();frame();dolls();rest();poles();yard()
    gr,pv,md,lf=photo('withered_grass',4,8,mean=(106,112,84),sat=.45,flat=.5),photo('cobblestone_floor_04',3,6,mean=(142,144,140),sat=.15,flat=.4),photo('muddy_tracks',3,6,mean=(112,104,92),sat=.3,flat=.4),photo('leafy_grass',4,8,mean=(90,106,72),sat=.5,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        n=(g(n2,8)-.5)*2;c=mix(g(gr,8),g(lf,8),smooth(g(n1,30),.42,.6));q=np.minimum.reduce([np.abs(X)-3.6+np.where(Y>-4,99,0),np.abs(hyp(X-2,Y-11)-16)-2.6,seg_d(X,Y,[(12,2),(27,8)])-2.6,seg_d(X,Y,[(-12,14),(-24,22)])-2.6,hyp((X-8)/1.4,Y+27)-6]);c=mix(mix(g(pv,6),c,smooth(g(n1,9),.55,.68)*.75),c,smooth(q+n*.9,-.4,.8))
        w=np.min([hyp((X-a)/p,(Y-b)/r_) for a,b,p,r_ in PU],0);c=mix(g(md,6)*.8,c,smooth(w+n*.08,1.,1.7));return c
    K.done(col,skip=('leaf','hedge','ivy','spruce','water','moon'),extra=[(a+p*f*C(t),b+q*f*S(t)) for a,b,p,q in PU for f in(.8,1.05,1.3) for t in np.linspace(0,2*PI,20)[:-1]])
main()
