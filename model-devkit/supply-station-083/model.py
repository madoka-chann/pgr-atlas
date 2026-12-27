# 半成品：第 2 批，没做完，没有接进地图
"""083 号保育区外的临时物资配给站（ZX07231BA:0–60）：旧仓库改的。卷帘门歪在半空，风沙往里灌；货架翻倒，十几个人抱头跪成一排，三支枪在背后，老板跪在柜台后装货。南墙右边和屋顶前半掀开看里面。"""
import b4
from b4 import *
from bx import *
from tex import T
R=40.
n0,n1_=st.noise(fbm(px=512,seed=41,lo=2,hi=20,beta=1.8),120),st.noise(fbm(px=512,seed=42,lo=4,hi=60,beta=1.5),40)
X0,X1,Y0,Y1=-17.,17.,-7.,15.;H=7.2;F=.3
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);d=box_d(x,y,X0-3,X1+3,Y0-9,Y1+2);return ((n0(x,y)-.4)*6*smooth(d,3,22)+(n1_(x,y)-.5)*.8)*smooth(d,0,6)
K=b4.Kit(T,R,-6.,seed=7231,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P
DX=-10.2;DW=6.4;DH=4.8               # 卷帘门
CX=-4.6                              # 南墙在这里断开
def shell():
    M.box('conc',0,4,-1.4,X1-X0+1.2,Y1-Y0+1.2,1.4+F-.02);K.floor('gfloor',X0,X1,Y0,Y1,F)
    wo=lambda l,n,z,w,hh:[dict(x=(i+.5)*l/n,z=z,w=w,h=hh,depth=.3,back=None,reveal='steel',frame=('steel',.14,.08)) for i in range(n)]
    # 北墙、东墙、西墙：内外两层；高处一排带斜撑的长窗（画面 458）
    for a,b,n in(((X1,Y1),(X0,Y1),5),((X1,Y0),(X1,Y1),3),((X0,Y1),(X0,Y0),3)):
        a,b=np.array(a),np.array(b);l=np.linalg.norm(b-a);t=(b-a)/l;nn=np.array([-t[1],t[0]])*.32;O=wo(l,n,F+3.4,l/n-1.2,2.2)
        if n==5:O=O+[dict(x=8.4,z=F,w=1.3,h=2.4,depth=.3,back='iron',reveal='steel',frame=('steel',.14,.08))]
        K.edge(a,b,H,'wallo',O,z0=-.2);K.edge(b+nn,a+nn,H,'wallin',[dict(o,x=l-o['x'],depth=.0,frame=None) for o in O],z0=F)
        for o in O[:n]:
            p=lambda u,v:(*(a+t*(o['x']-o['w']/2+u*o['w'])+nn*.5),o['z']+v*o['h']);[M.beam('steel',p(i/2,0),p((i+1)/2,1),.09,caps=False) or M.beam('steel',p(i/2,1),p((i+1)/2,0),.09,caps=False) for i in range(2)];[M.beam('steel',p(0,v),p(1,v),.07,caps=False) for v in(.5,)]
    # 南墙左段：门脸和卡在半空的卷帘门
    l=CX-X0;o=dict(x=DX-X0,z=F,w=DW,h=DH,depth=.32,back=None,reveal='steel');zg=lambda u:H if u<l-2.4 else H-(u-l+2.4)*1.35;K.edge((X0,Y0),(CX,Y0),H,'wallo',[o],z0=-.2,seg=(l-2.4,l-1.2),top=zg);K.edge((CX,Y0+.32),(X0,Y0+.32),H,'wallin',[dict(o,x=l-o['x'],depth=0)],z0=F,seg=(2.4,1.2),top=lambda u:zg(l-u));M.quad('steel',(CX,Y0,F),(CX,Y0+.32,F),(CX,Y0+.32,zg(l)),(CX,Y0,zg(l)))
    a,b=DX-DW/2,DX+DW/2
    for x in(a-.2,b+.2):M.box('steel',x,Y0-.12,F-.2,.4,.3,DH+.5)
    M.box('steel',DX,Y0-.4,F+DH-.05,DW+1.2,.9,1.);K.card('haz',DX,Y0-.86,F+DH+.28,DW+1.,.42)
    zl,zr=F+3.3,F+1.6;P0=[(a,Y0-.05,zl),(b,Y0-.22,zr),(b,Y0-.05,F+DH),(a,Y0-.05,F+DH)];sheet(K,'shut',*P0);M.beam('iron',(a-.06,Y0-.08,zl),(b+.04,Y0-.26,zr),.16,.22);K.card('haz',0,0,0,.01,.01)
    for q in(.25,.5,.75):M.beam('iron',(a+(b-a)*q,Y0-.16,zl+(zr-zl)*q+.1),(a+(b-a)*q,Y0-.1,F+DH),.05,caps=False)
    [M.box('conc',x,Y0-1.4,-.3,.7,.7,1.4) for x in(a-1.1,b+1.1)];K.card('haz',a-1.1,Y0-1.77,.45,.7,.5);K.card('haz',b+1.1,Y0-1.77,.45,.7,.5)
    M.box('conc',DX,Y0-2.4,-.5,DW+1.4,4.6,.5+F-.06)
    # 墙脚断口（南墙右段只剩矮墙）
    K.edge((CX,Y0),(X1,Y0),F+.55,'wallo',z0=-.2);K.edge((X1,Y0+.32),(CX,Y0+.32),F+.55,'wallin',z0=F);M.box('steel',(CX+X1)/2,Y0+.16,F+.55,X1-CX,.4,.08)
    # 柱子和屋架：后半有屋顶，前半只剩梁
    ym=6.2
    for x in(-8.5,0,8.5):
        for y in(0.,7.5):
            M.box('steel',x,y,F,.6,.6,H-F-.7);M.box('conc',x,y,F,1.1,1.1,.6);M.box('iron',x,y-.32,F+1.,.24,.06,3.4)
    for x in(-17,-8.5,0,8.5,17):M.beam('iron',(x*.985,Y0+.2,H-.2),(x*.985,Y1-.2,H-.2),.3,.5);[M.beam('iron',(x*.985,a_,H),(x*.985,a_+1.7,H+.9),.12,caps=False) or M.beam('iron',(x*.985,a_+1.7,H+.9),(x*.985,a_+3.4,H),.12,caps=False) for a_ in np.arange(Y0+.4,Y1-3,3.4)];M.beam('iron',(x*.985,Y0+.4,H+.9),(x*.985,Y1-.2,H+.9),.16)
    for y in(-6.6,-1.5,3.4):M.beam('iron',(X0+.2,y,H+.95),(X1-.2,y,H+.95),.12,.2)
    xs=np.linspace(X0-.6,X1+.6,13)
    for i,(a_,b_) in enumerate(zip(xs,xs[1:])):
        y0=ym+rng.uniform(-1.4,.9)-(6 if i<3 else 0);M.quad('wallo',(a_,y0,H+1.12),(b_,y0+rng.uniform(-.3,.3),H+1.12),(b_,Y1+.6,H+1.0),(a_,Y1+.6,H+1.0));M.quad('steel',(b_,y0,H+1.08),(a_,y0,H+1.08),(a_,Y1+.6,H+.96),(b_,Y1+.6,H+.96))
    M.mould('steel',[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)],[(0,0),(.3,.1),(.3,.6),(0,.6)],z=H-.1,closed=False) if 0 else [M.beam('steel',a_,b_,.36,.5) for a_,b_ in(((X1,Y0,H),(X1,Y1,H)),((X1,Y1,H),(X0,Y1,H)),((X0,Y1,H),(X0,Y0,H)),((X0,Y0,H),(CX-2.4,Y0,H)))]
    for x,y in((-6,10),(6,10),(-12,2)):M.tube('steel',[(x,y,H+1),(x,y,H+2.1)],.5,10);M.tube('iron',[(x,y,H+2.1),(x,y,H+2.4),(x,y,H+2.7)],[.85,.85,.1],10)
    [K.tubelamp(x,y,H-.75,3.2,0,'glow') for x in(-8.5,0,8.5) for y in(3.4,11)];K.pipe([(X0+.7,Y1-.7,F+6),(X1-.7,Y1-.7,F+6)],.2,'rust',7,6);[P.cable((x,1,H-.4),(x+4,4.5,H-.4),1.3,6,.05) for x in(-6,1,9)]
def rack(x,y,r,fallen=False,l=4.2):
    """仓库货架：四层，摆着罐头、药箱、水桶。fallen 往前倒，货撒一地。"""
    z=F+.02;mt=np.eye(4)
    if fallen:a=1.28;mt[1:3,1:3]=[[C(a),-S(a)],[S(a),C(a)]];mt[2,3]=.62;mt[1,3]=1.2;mt[1:3,1:3]=mt[1:3,1:3].T
    with M.at(x,y,z,r,mat=mt):
        for e in(-1,1):[M.beam('blue',(e*l/2,b,0),(e*l/2,b,3.),.09,caps=False) for b in(-.4,.4)];M.beam('blue',(e*l/2,-.4,.3),(e*l/2,.4,1.5),.05,caps=False);M.beam('blue',(e*l/2,.4,1.5),(e*l/2,-.4,2.8),.05,caps=False)
        for k in range(4):
            zz=.15+k*.85;M.box('steel',0,0,zz,l,.85,.06,bot=True)
            if not fallen or k<2:
                u=-l/2+.35
                while u<l/2-.3:
                    w=rng.uniform(.3,.62);c=str(rng.choice(['wood','white','green','red','sheet','teal']))
                    if rng.random()<.25:M.tube('teal',[(u,0,zz+.06),(u,0,zz+.5)],.17,8,cap=True)
                    elif rng.random()<.8:M.box(c,u,rng.uniform(-.08,.08),zz+.06,w*.9,.6,rng.uniform(.25,.6))
                    u+=w+.05
def inside_():
    z=F+.02
    for x in(-13,-8.4,-3.8,.8,5.4):rack(x,Y1-1.4,0)
    rack(X1-1.3,8,-90);rack(X1-1.3,3.4,-90);rack(-3.6,8.6,14,True);rack(2.8,9.4,-9,True);rack(-10.6,6.8,38,True)
    for x,y in((-5,6.6),(-2.4,6.4),(1.4,7),(4.4,7.2),(-9,4.6),(-12,5)):
        for _ in range(9):a,b=x+rng.normal(0,1.),y+rng.normal(0,.7);c=str(rng.choice(['red','green','white','sheet','steel']));M.tube(c,[(a,b,z),(a,b,z+.2)],.1,7,cap=True) if rng.random()<.6 else M.box(c,a,b,z,.42,.3,.26,rot=rng.uniform(0,90))
    # 十几个人抱头跪成一排；一个老人刚被赶进来，旁边的人扶着
    cs=['coatb','sheet','teal','coatr','green','coatd','wood','coatw'];hs=['hair2','hair','dark'];n=13
    for i in range(n):x=-6.4+i*1.18;K_=.92+.14*rng.random();kneel(K,x,1.5+.12*math.sin(i*2),z,-90+rng.uniform(-14,14),cs[i%8],hs[i%3],K_)
    K.man(9.3,1.1,z,175,'sheet','hair',1.62,.2);K.man(10.2,1.35,z,185,'teal','hair2',1.72,.5)
    # 三个劫匪：两个在人排后面，一个发抖的看守正对着站起来的女人
    gunner(K,-3.2,4.2,z,-80,'black','dark','red');gunner(K,4.4,4.3,z,-105,'black','hair2','coatd');gunner(K,.9,-2.6,z,30,'coatd','hair2')
    x,y=3.5,-1.1;K.man(x,y,z,206,'coatr','hair',1.7,.35);M.tube('hair',[(x-.02,y,z+1.72),(x-.06,y,z+1.4),(x-.1,y+.02,z+1.02)],[.13,.19,.1],8);M.tube('sheet',[(x,y,z+.55),(x,y,z+.9)],[.34,.24],8)
    # 柜台：老板跪在后面往帆布袋里装药瓶
    M.box('wood',11.6,-1.6,z,5.4,.9,1.05,top='dwood');M.box('wood',14.0,.1,z,.9,2.6,1.05,top='dwood');M.box('steel',10.4,-1.6,z+1.05,.6,.45,.4);M.box('dark',10.4,-1.85,z+1.1,.42,.05,.2);[M.tube(('pill','white','red')[i%3],[(11.6+i*.21,-1.5+.13*(i%2),z+1.05),(11.6+i*.21,-1.5+.13*(i%2),z+1.27)],.075,7,cap=True) for i in range(9)]
    kneel(K,12.3,-.25,z,-90,'green','hair2',1.);M.tube('canvas',[(12.3,-1.0,z),(12.3,-1.0,z+.35),(12.3,-1.0,z+.72)],[.42,.46,.3],10);[M.tube('pill',[(11.5+i*.3,-.7,z+.03),(11.6+i*.3,-.6,z+.1)],.06,6,cap=True) for i in range(6)]
    M.tube('canvas',[(6.6,-2.4,z),(6.6,-2.4,z+.3),(6.6,-2.4,z+.56)],[.42,.44,.12],10);[M.tube('red',[(6.2+i*.22,-3.+.12*(i%2),z),(6.2+i*.22,-3.+.12*(i%2),z+.2)],.09,7,cap=True) for i in range(4)]     # 头目脚边的袋子
    K.table(-13.6,10.4,z,2.2,1.,'steel');K.chair(-13.6,11.4,z);[K.crate(-14.6+i*1.1,-3.4+(i%2)*.5,z,1.,10*i,('wood','teal','wood')[i%3]) for i in range(3)];K.crate(-13.8,-3.,z+1.,.9,24);[P.drum(-15.6,1+i*.8,z,('teal','red','rust')[i%3]) for i in range(4)]
    # 从门缝灌进来的沙
    P.heap(DX+.4,Y0+1.4,4.6,.62,z=z-.12,m='sand',n=12);P.heap(DX-1.4,Y0+4.6,3.4,.34,z=z-.08,m='sand',n=10);P.heap(DX+3.4,Y0+3.,2.4,.3,z=z-.06,m='sand',n=9);P.heap(DX-.6,Y0-2.6,5.2,.8,z=F-.25,m='sand',n=12)
    for i in range(5):a=DX-2+i*.9;sheet(K,'sand',(a,Y0-1.2+i*.2,F+.9+i*.12),(a+.12,Y0-1.2+i*.2,F+.98+i*.12),(a+.7,Y0+3.4,F+.62+i*.1),(a+.5,Y0+3.2,F+.55+i*.1)) if 0 else None
def outside():
    truck(K,-27,-12,64,'teal','canvas');truck(K,24.5,-20,152,'hull',None);K.crate(22.6,-19.2,1.2+K.gz(23,-19),1.,20)
    P.sandbags([(-21,-19),(-15,-21.5),(-11.5,-21.6)],1.15);P.sandbags([(-4,-21.6),(3,-21),(8,-18.6)],1.15)
    for i in range(6):x=-6.6+i*1.9;y=-13.+.2*i;M.box('steel',x,y,K.gz(x,y),.08,.08,1.05);M.beam('red' if i%2 else 'white',(x,y,K.gz(x,y)+1.),(x+1.9 if i<5 else x,y+.2,K.gz(x,y)+1.),.07) if i<5 else None     # 排队的栏杆
    for a,b,c in((9,-13,0),(11.4,-13.6,1),(10.2,-12,2)):P.container(a+12,b+16,K.gz(a+12,b+16),88,c) if c==1 else None
    P.container(25,3.4,K.gz(25,3.4)-.05,92,1);P.container(28.2,5.,K.gz(28,5)-.05,86,3);P.container(26.4,4.,K.gz(25,3.4)+2.55,80,0);P.container(-24,8,K.gz(-24,8)-.05,84,2)
    # 发电机、水箱、铁丝网、灯杆
    M.box('hull',20,12,K.gz(20,12)-.2,2.6,1.6,1.9);M.box('iron',20,11.18,K.gz(20,12)+.5,1.6,.05,.8);M.tube('rust',[(20.8,12,K.gz(20,12)+1.6),(20.8,12,K.gz(20,12)+3.2)],.12,6);P.cable((20,12.4,K.gz(20,12)+1.6),(X1,13,H-1),.5,5,.06)
    x,y=-21.6,15.;z=K.gz(x,y);[M.beam('steel',(x+a,y+b,z-.3),(x+a,y+b,z+3.),.2) for a in(-1.4,1.4) for b in(-1.4,1.4)];M.box('steel',x,y,z+3.,3.4,3.4,.2,bot=True);M.tube('hull',[(x,y,z+3.2),(x,y,z+6.2),(x,y,z+6.9)],[1.6,1.6,.2],14)
    P_=[(R*.88*C(a),R*.88*S(a)) for a in np.radians(np.linspace(-8,188,30))]
    for a,b in zip(P_,P_[1:]):za,zb=K.gz(*a),K.gz(*b);M.beam('steel',(*a,za-.3),(*a,za+2.7),.12,caps=False);[M.beam('iron',(*a,za+q),(*b,zb+q),.05,caps=False) for q in(.5,1.2,1.9,2.6)]
    poles(K,[((-32,-22),30),((-20,-10),30),((-18.6,17.6),0)],7.);K.streetlamp(-3,-12.6,5.4);K.streetlamp(18.8,-9,5.4)
    for x,y in((-20,-3),(-19,-4.4),(19.4,-3),(19.6,-4.4),(20.8,-3.6),(8,-10.2)):P.drum(x,y,K.gz(x,y),str(rng.choice(['rust','teal','red'])),rng.random()<.2)
    for i in range(5):tyre(K,-19.2,-7.2,K.gz(-19.2,-7.2)+i*.27,.48)
def camp():
    """门外排队领物资的地方：布棚、桌子、行李、净水车（补的）。"""
    for x,y,w,d in((1.6,-26.4,7.,4.4),(11.4,-24.6,5.6,4.2)):
        z=K.gz(x,y);Z=[z+2.9,z+2.8,z+2.3,z+2.35];Q=[(x-w/2,y+d/2),(x+w/2,y+d/2),(x+w/2,y-d/2),(x-w/2,y-d/2)];sheet(K,'canvas',(*Q[3],Z[3]),(*Q[2],Z[2]),(*Q[1],Z[1]),(*Q[0],Z[0]));[M.beam('dwood',(*q,z-.4),(*q,Z[i]),.12,caps=False) for i,q in enumerate(Q)];[P.wire((*q,Z[i]),(q[0]*1.0+(q[0]-x)*.35,q[1]+(q[1]-y)*.5,K.gz(*q)),.04,'dwood') for i,q in enumerate(Q)]
        K.table(x,y,z,w*.6,1.,'wood');[M.box(str(rng.choice(['white','green','sheet','red'])),x-w*.22+i*.55,y,z+.77,.38,.4,rng.uniform(.2,.42)) for i in range(int(w*.6/.6))];[K.crate(x-w*.35+i*1.2,y+d*.25,z,.8,None) for i in range(3)]
    for i in range(8):x,y=-9+i*2.2+rng.uniform(-.4,.4),-17.4+rng.uniform(-.6,.6);M.tube(str(rng.choice(['canvas','teal','coatr','green'])),[(x,y,K.gz(x,y)),(x,y,K.gz(x,y)+.3),(x,y,K.gz(x,y)+.62)],[.32,.38,.16],8,cap=True)
    for x,y in((-34,3),(-31,18),(31,16),(-10,28),(14,29)):P.lattice((x,y,K.gz(x,y)-.4),(x*.985,y*.985,K.gz(x,y)+5.5),.7,.4,5,'rust',.09,.05) if 0 else None
    P.car(-29,6,70,'rust',z=K.gz(-29,6)-.25);P.heap(-29.8,7.6,3.,.9,m='sand',n=11);P.tent(30.5,-6,96,6,4,2.7,'canvas',K.gz(30.5,-6),True,'dwood')
def main():
    shell();camp();inside_();outside();free=lambda x,y:box_d(x,y,X0-3,X1+3,Y0-8,Y1+2)>0 and hyp(x+27,y+12)>6 and hyp(x-24.5,y+20)>6 and hyp(x-26,y-4)>6
    def weed(x,y):r=rng.uniform(.35,.8);L.crown(M,x,y,K.gz(x,y)-.05,r,r*1.3,'weed',rng,3,False)
    K.scatter(70,free,weed,gap=1.4);K.scatter(46,lambda x,y:free(x,y) and hyp(x,y)>25,lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.25,1.3),rng,(1.2,1,.65),2),gap=2.5);K.scatter(9,lambda x,y:free(x,y) and hyp(x,y)>25 and hyp(x,y)<34,lambda x,y:P.heap(x,y,rng.uniform(3,5),rng.uniform(.5,1.1),m='sand',n=11),gap=6)
    sd,gr,cc=ground(('coast_sand_05',4,(204,172,134),.42),('rocks_ground_08',4,(172,146,118),.3),('concrete_floor_worn_001',4,(168,164,156),.15));m1,m2=N1(),N2();RD=L.spline([(-46,-34),(-30,-26),(-10,-17),(10,-16),(30,-26),(40,-34)],60)
    def col(X,Y,g):
        c=mix(g(sd,8),g(gr,8),smooth(g(m1,30)*.7+g(m2,9)*.3,.45,.65)*.6)*mix(.86,1.1,g(m1,60))[...,None];d=box_d(X,Y,X0-3,X1+4,Y0-8.5,Y1+3);c=mix(c,g(cc,8),(1-smooth(d+(g(m2,7)-.5)*4,-1,1))*(.35+.5*smooth(g(m2,12),.4,.6)));r=seg_d(X,Y,RD[::3]);return np.clip(tracks(g,m1,r,c,X,(134,108,82),((.9,.45),(2.6,.4)),.45),0,1)
    K.done(col,skip=('weed',),rad=7)
main()
