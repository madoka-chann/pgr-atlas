# 半成品：第 2 批，没做完，没有接进地图
"""废弃旧天文台（HD05707BA）：日暮时分，涅缇娅约指挥官在这里碰面，空地正中央用粉笔画了法阵，摆着蜡烛、草药、干花和一本手抄笔记。
露台、两边的铁塔、矮楼和缆线照剧情画面 106；圆顶和楼体是补的。"""
import b4
from b4 import *
from tex import T
R=48.
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x/1.12,(y-3)*1.0);return 6*(1-smooth(q,27,47))+.7*np.sin(x*.16)*np.cos(y*.13)*smooth(q,27,34)
K=b4.Kit(T,R,-6.,seed=5707,h=h,NT=4,step=1.8);M,rng,P=K.M,K.rng,K.P;G=6.;H=5.2;TP=G+H
X0,X1,Y0,Y1=-23.,23.,-13.,13.
def base():
    """底下一层的老楼，屋顶就是画面里那片空旷的露台。"""
    q=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)];f=lambda l,n:[dict(x=(i+.5)*l/n,z=G+1.1,w=2.,h=2.4,depth=.3,back='!win',uvr=L.W8(int(rng.choice((0,1,3)))),reveal='trim',frame=('trim',.16,.08),sill=('trim',.12,.14,.2)) for i in range(n)]
    a=f(46,10);a[2]=dict(x=11.5,z=G+.1,w=2.4,h=3.2,depth=.4,back='!win',uvr=L.W8(5),reveal='trim',frame=('trim',.24,.12));a=[o for i,o in enumerate(a) if i not in(7,8)];M.walls('plast',q,TP,{0:a,1:f(26,6),2:f(46,10),3:f(26,6)},z0=G-1.6);M.mould('conc',q,[(0,-.7),(.45,-.3),(.45,.0),(.45,.95),(-.35,.95),(-.35,0)],z=TP);K.floor('floor',X0,X1,Y0,Y1,TP+.02);M.mould('trim',q,[(0,-.1),(.16,0),(.16,.3),(0,.4)],z=G+.5)
    for x in np.linspace(X0,X1,8):M.box('trim',x,Y0-.12,G-.4,.8,.4,H-.3)
    K.stairs('conc',13.2,Y0-9.6,G,2.4,H/15,.64,15,0,True);K.rail([(12,Y0-9.6,G+.4),(12,Y0,TP+.2)],'rust');K.rail([(14.4,Y0-9.6,G+.4),(14.4,Y0,TP+.2)],'rust')
    for x,w,hh in((-17,5,4.4),(4,6,4.6),(20,3,3.6)):K.vine(x,Y0,G,w,hh)
    with M.at(X0,0,0,-90):K.vine(0,0,G,9,4.4)
def dome():
    """圆顶：半边铁皮掉了，露着骨架，里面的旧望远镜还架着。"""
    x,y,r=-8.,5.4,6.6;n=24;p=M.reg(n,r,PI/n,x,y);l=math.dist(p[0],p[1]);z=TP
    ops={i:[dict(x=l/2,z=z+1.2,w=1.,h=1.6,depth=.25,back='!win',uvr=L.W8(1),reveal='trim',frame=('trim',.12,.06))] for i in range(0,n,3)};ops[17]=[];M.walls('brick',p,z+3.4,ops,z0=z);M.mould('trim',p,[(0,-.3),(.4,0),(.4,.35),(-.4,.35)],z=z+3.4);z0=z+3.75;m=8;pt=lambda i,j,k=1.:(x+r*k*C(2*PI*i/n+PI/n)*C(j/m*PI/2),y+r*k*S(2*PI*i/n+PI/n)*C(j/m*PI/2),z0+r*k*S(j/m*PI/2))
    slit=(16,17,18)
    for i in range(n):
        for j in range(m):
            if i in slit and j<7:continue
            if (i in(19,20,21) and j<5 and (i+j)%4) or rng.random()<.05:continue
            a,b,c,d=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1);M.quad('dome',a,b,c,d);M.quad('rust',*[pt(u,v,.975) for u,v in((i,j+1),(i+1,j+1),(i+1,j),(i,j))])
    for i in range(0,n,2):[M.beam('iron',pt(i,j,.96),pt(i,j+1,.96),.16,caps=False) for j in range(m-1)]
    for i in(16,19):[M.beam('steel',pt(i,j,1.02),pt(i,j+1,1.02),.34,caps=False) for j in range(m-1)]
    for j in(2,5):[M.beam('iron',pt(i,j,.955),pt(i+1,j,.955),.12,caps=False) for i in range(n)]
    M.tube('conc',[(x,y,z),(x,y,z+2.6)],[1.4,1.],12,cap=True);d=np.array([0,-.72,.69]);c=np.array([x,y,z+4.4]);M.box('iron',x-.95,y,z+2.4,.3,.9,2.4);M.box('iron',x+.95,y,z+2.4,.3,.9,2.4);M.tube('white',[c-d*2.8,c-d*1.9,c+d*3.6,c+d*3.6+d*.3],[.55,.72,.8,.95],14,cap=True);M.tube('steel',[c-d*3.5,c-d*2.8],[.22,.3],8,cap=True);M.tube('red',[c+d*.2,c+d*.7],.83,14);M.tube('steel',[c-d*2.2+[.9,0,.3],c+d*.6+[.95,0,.3]],.16,7,cap=True)
    M.box('dark',x+0,y-r-.02,z,1.4,.3,2.3);M.box('trim',x,y-r-.05,z+2.3,1.8,.4,.25)
def terrace():
    """画面 106：右边的矮楼、两边的铁塔、垂下来的缆线、从砖缝里长出来的草。"""
    z=TP
    q=[(12.5,3.5),(21.5,3.5),(21.5,11.5),(12.5,11.5)];o=lambda l,n,s=():[dict(x=(i+.5)*l/n,z=z+.9+j*2.7,w=1.1,h=1.3,depth=.2,back='!win',uvr=L.W8(int(rng.choice((0,1)))),reveal='trim',frame=('trim',.1,.06)) for i in range(n) for j in range(2) if (i,j) not in s];M.walls('conc',q,z+5.8,{0:o(9,4,((0,0),))+[K.door(1.1,z+.05,1.2,2.2,'iron',6)],1:o(8,3),2:o(9,4),3:o(8,3)},z0=z);M.mould('trim',q,[(0,-.2),(.3,0),(.3,.5),(-.25,.5)],z=z+5.8);M.poly('floor',q,z=z+5.85)
    for x,y,H_,w in((18.,9.2,11,1.8),(-20.4,-9.6,14.5,2.)):b=z+5.8 if x>0 else z;P.lattice((x,y,b),(x,y,b+H_),w,w*.62,6,'rust',.2,.1);M.box('iron',x,y,b+H_,w,w,.16,bot=True);[M.box('steel',x+a,y-w*.3,b+H_+.16,.42,.4,.9) for a in(-.5,.2)];M.tube('iron',[(x,y,b+H_),(x,y,b+H_+3.4)],[.08,.04],5);[M.beam('iron',(x-1.1+.2*i,y,b+H_+1.2+i*.6),(x+1.1-.2*i,y,b+H_+1.2+i*.6),.05) for i in range(4)];M.tube('white',[(x+(-1 if x>0 else 1)*w*.4,y-.5,b+H_*.7),(x+(-1 if x>0 else 1)*(w*.4+.35),y-.7,b+H_*.7)],[.2,.8],10)
    a,b=(18,9.2,z+5.8+10),(-20.4,-9.6,z+13.6);P.cable(a,b,4.4,10,.07);P.cable((18,9.2,z+13),(-8,5.4,z+10.4),1.6,6,.07);P.cable((-20.4,-9.6,z+12),(-8,5.4,z+10.4),1.4,6,.07);P.cable((18.6,9.2,z+14),(40,-6,9),3,6,.07)
    for x,y,w,d,hh in((5.6,10.6,3,1.8,1.3),(-20.6,10,2.4,2.6,1.6),(-19.6,3.2,1.6,1.6,1.1)):M.box('steel',x,y,z,w,d,hh);[M.box('dark',x+q*w*.3,y-d/2-.02,z+.3,w*.22,.04,hh*.55) for q in(-1,0,1)];M.tube('iron',[(x,y,z+hh),(x,y,z+hh+.3)],.5,9,cap=True)
    K.pipe([(-22.4,-4,z+.3),(-22.4,8,z+.3)],.14,'rust');K.pipe([(8,12.4,z+.3),(-1,12.4,z+.3)],.14,'rust')
    for _ in range(46):
        x,y=rng.uniform(X0+1,X1-1),rng.uniform(Y0+1,Y1-1)
        if hyp(x-3,y+5.2)>5.6 and hyp(x+8,y-5.4)>7.4 and not(11.6<x<22.5 and y>2.6):L.crown(M,x,y,z-.05,rng.uniform(.3,.6),rng.uniform(.4,.9),'hedge',rng,2,False)
    for x,y in((-15,-10),(16,-4),(20,-10)):P.rubble(x,y,1.6,7,z,('conc','brick'),(.12,.35))
def ritual():
    """正中央的法阵、七根蜡烛、草药、干花和笔记；涅缇娅和指挥官。"""
    x,y,z=3.,-5.2,TP+.05;r=4.4;M.add('!circle',[(x-r,y-r,z),(x+r,y-r,z),(x+r,y+r,z),(x-r,y+r,z)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    for i in range(7):
        a=i*2*PI/7+PI/14*0;q=r*.86+rng.uniform(-.18,.18);u,v=x+q*C(a),y+q*S(a);hh=rng.uniform(.3,.62);M.tube('wax',[(u,v,z),(u,v,z+.05),(u,v,z+.06),(u,v,z+hh)],[.3,.26,.14,.12],8,cap=True);M.tube('glow',[(u,v,z+hh),(u,v,z+hh+.13),(u,v,z+hh+.32)],[.04,.09,.01],6)
    for i in range(26):
        a=rng.uniform(0,2*PI);q=rng.uniform(r*1.02,r*1.3);u,v=x+q*C(a),y+q*S(a);t=rng.uniform(0,360)
        with M.at(u,v,z,t):
            if i%2:M.beam('herb',(-.35,0,.05),(.3,0,.07),.05);[M.quad('herb',(k*.12,0,.07),(k*.12+.1,.14,.12),(k*.12+.2,.02,.1),(k*.12+.1,-.12,.12)) for k in(-2,-1,0,1)]
            else:M.beam('dwood',(-.3,0,.05),(.12,0,.07),.03);M.rock('petal',.2,0,.1,.12,rng,(1,1,.7),1);M.rock('petal',.06,.12,.09,.08,rng,(1,1,.7),1)
    with M.at(x+3.,y-3.9,z,24):M.box('dwood',0,0,0,.95,.66,.05);M.add('!book',[(-.45,-.3,.07),(.45,-.3,.07),(.45,.3,.07),(-.45,.3,.07)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    K.man(x-.75,y+.3,z,-10,'coat','hairn',1.74,.9);K.man(x+.75,y+.3,z,190,'coatw','hair2',1.8,.9)
def grounds():
    for x,y,r,s in((-12,-24,8,1),(31,-6,70,1)):P.car(x,y,r,z=K.gz(x,y),burnt=True)
    P.fence([(-30,-20),(-20,-29),(-6,-33)],1.3,2.2,'rust',3,.25);P.fence([(20,-31),(31,-20),(37,-6)],1.3,2.2,'rust',3,.25);[K.streetlamp(x,y,4.2) for x,y in((-4,-20),(18,-23))];M.box('wood',-6,-18,K.gz(-6,-18)+.42,2.2,.5,.1,bot=True);[M.box('iron',-6+e*.8,-18,K.gz(-6,-18),.1,.45,.42) for e in(-1,1)]
    with M.at(6.4,-17.2,K.gz(6.4,-17.2),14):M.tube('dome',[(0,0,.1),(0,0,.9)],[1.7,.4],9);M.quad('dome',(-3,-.6,.05),(-1.6,-.9,.3),(-1.5,.7,.2),(-2.8,.8,.05));M.beam('iron',(1.4,-.6,.1),(3.4,.2,.5),.16)     # 掉下来的圆顶铁皮
    pth=[(2,-48),(3,-34),(10,-27),(13.2,-22)];ok=lambda x,y:hyp(x,y)<R-3 and not(X0-3<x<X1+3 and Y0-3<y<Y1+3) and float(seg_d(np.array([x]),np.array([y]),pth)[0])>2.4 and hyp(x+12,y+24)>4 and hyp(x-31,y+6)>4 and hyp(x-6,y+17)>4 and not(10<x<16 and y<-12)
    print('树',K.scatter(24,lambda x,y:ok(x,y) and y>-12,lambda x,y:K.tree(x,y,rng.uniform(5,8.5)),gap=4.2),'草',K.scatter(80,ok,lambda x,y:K.bush(x,y,rng.uniform(.5,1.1),rng.uniform(.5,1.1)),gap=2),'石',K.scatter(34,ok,lambda x,y:M.rock('rock',x,y,K.gz(x,y),rng.uniform(.4,1.5),rng,(1,1,.75),2),gap=3));return pth
def main():
    base();dome();terrace();ritual();pth=grounds()
    gr,rk,pv,lf=photo('withered_grass',4,8,mean=(148,136,96),sat=.5,flat=.5),photo('rocky_trail',4,8,mean=(146,134,114),sat=.35,flat=.4),photo('gravel_road',3,6,mean=(168,156,138),sat=.25,flat=.4),photo('sparse_grass',4,8,mean=(126,124,86),sat=.5,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):n=(g(n2,8)-.5)*2;c=mix(mix(g(gr,8),g(lf,8),smooth(g(n1,26),.42,.6)),g(rk,8),smooth(hyp(X,Y)+n*4,33,42)*.8);return mix(g(pv,6),c,smooth(np.minimum(seg_d(X,Y,pth)-1.8,box_d(X,Y,-16,20,-20,-13))+n*.6,-.3,.6))
    K.done(col,skip=('leaf','hedge','ivy','glow'),rad=5)
main()
