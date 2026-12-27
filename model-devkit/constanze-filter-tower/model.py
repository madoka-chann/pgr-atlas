# 半成品：第 2 批，没做完，没有接进地图
"""康斯塔雷耶附近的过滤塔（ZX05804BA:55–107）：重灾区外围一座废城的中央，立着一座雕琢得像艺术品的过滤塔。底层朝南剖开，虹莺小队正围着塔芯换上新核心。"""
import b4,town
from b4 import *
from tex import T
R=58.;n0=st.noise(fbm(px=512,seed=31,lo=3,hi=30,beta=1.6),90)
TX,TY=0.,7.
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x-TX,y-TY);return (n0(x,y)-.4)*2.2*smooth(q,18,34)*smooth(np.abs(x),4,9)
K=b4.Kit(T,R,-7.,seed=5804,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P
G=1.2;south=lambda t,w=1.12:abs((t-1.5*PI+PI)%(2*PI)-PI)<w
def ring(m,r,z,w,t,n=32,skip=None):
    """一圈箍。"""
    town.lathe(M,m,[(r-w,z),(r,z),(r,z+t),(r-w,z+t),(r-w,z)],n,TX,TY,skip=skip)
def tower():
    # 三级台基，边上刻花
    for r,z0,z1 in((16.,-.6,.4),(14.4,.4,.8),(12.8,.8,G)):M.walls('stone',M.reg(32,r,0,TX,TY),z1,z0=z0);M.poly('stone',M.reg(32,r,0,TX,TY),z=z1);ring('gold',r+.03,z1-.16,.1,.1)
    cut=lambda t,z:z<10.2 and south(t)
    body=[(9.,G),(9.2,G+1.),(8.7,G+1.3),(8.4,5.4),(7.7,8.6),(6.7,10.2),(6.1,12.),(5.0,16.),(4.3,22.),(4.0,28.),(4.1,33.),(4.7,36.),(5.8,38.4),(6.7,39.4)]
    town.lathe(M,'orn',body,32,TX,TY,.035,8,.035,cut);town.lathe(M,'stone',[(8.5,G+.02),(8.1,5.4),(7.3,8.6),(6.3,10.2)],32,TX,TY,inside=True,skip=cut)
    for t in(1.5*PI-1.1,1.5*PI+1.1):      # 剖面厚度
        p=[(9.05,G),(8.4,5.4),(7.7,8.6),(6.7,10.2)];q=[(8.5,G),(8.1,5.4),(7.3,8.6),(6.3,10.2)]
        for i in range(3):V=[(TX+r*C(t),TY+r*S(t),z) for r,z in(q[i],p[i],p[i+1],q[i+1])];M.quad('gold',*(V if t<1.5*PI else V[::-1]));M.quad('gold',*(V[::-1] if t<1.5*PI else V))
    M.poly('stone',M.reg(32,6.3,0,TX,TY)[::-1],z=10.15);[ring('gold',r,z,.4,t) for r,z,t in((6.95,10.2,.4),(5.45,15.6,.3),(4.65,21.8,.25),(4.35,28.,.25),(4.5,33.,.3))]
    ring('stone',10.4,G,1.2,.34,skip=lambda t,z:south(t,1.2));
    # 八根扭转着往上收的飞扶壁，从台基一直绕到塔冠
    for i in range(8):
        a=i/8*2*PI+PI/8;Q=[]
        for u in np.linspace(0,1,15):z=G+u*37.4;r=np.interp(z,[G,4,8,12,18,26,34,38.6],[12.6,11.9,10.,7.9,5.9,4.95,5.0,7.2]);t=a+1.5*u**1.6;Q.append((TX+r*C(t),TY+r*S(t),z))
        w=np.interp(np.linspace(0,1,15),[0,.25,.6,1],[.8,.55,.36,.30]);M.tube('stone',Q,w,6,cap=True)
        for (p,q),(u,v) in zip(zip(Q,Q[1:]),zip(w,w[1:])):c=np.array([TX,TY]);f=lambda s,k:(*(c+(np.array(s[:2])-c)*(1+(k+.03)/math.dist(s[:2],c))),s[2]);A,B=f(p,u),f(q,v);d=np.array([-(p[1]-TY),p[0]-TX,0]);d/=np.linalg.norm(d);M.quad('gold',A-d*.1,A+d*.1,B+d*.1,B-d*.1)
        x,y=TX+12.6*C(a),TY+12.6*S(a);M.mould('stone',M.reg(8,1.35,0,x,y),[(.15,0),(.15,.3),(0,.45),(0,1.1),(.2,1.3),(.2,1.5),(-.6,1.5)],z=G-.4)
    # 塔身的长拱窗，窗里是滤芯
    for i in range(8):
        a=i/8*2*PI
        for z,hh,r,w in((17.,3.6,4.82,1.),(23.4,3.4,4.32,.9),(29.2,3.,4.22,.9)):
            with M.at(TX+r*C(a),TY+r*S(a),z,math.degrees(a)+90):M.panel('stone',w+.5,hh+.4,[dict(x=(w+.5)/2,z=.2,w=w,h=hh,arch='point',depth=.35,back='glowb' if (i+int(z))%3 else 'teal',reveal='gold',frame=('gold',.12,.1))],f=lambda u,d,v,w=w:(u-(w+.5)/2,-d-.12,v))
    # 塔冠：两圈莲瓣托着滤网球
    def petals(n,r0,z0,H,out,w,m,off=0):
        for i in range(n):
            a=(i+off)/n*2*PI;c,s_=C(a),S(a);k=9;L_=[]
            for j in range(k+1):u=j/k;r=r0+out*math.sin(u*PI*.62);z=z0+H*u;b=w*math.sin(PI*(.12+.88*u)**.8)*(1 if j<k else 0)+.02;L_.append([(TX+(r+.28*abs(e))*c-e*b*s_,TY+(r+.28*abs(e))*s_+e*b*c,z) for e in(-1,0,1)])
            for A,B in zip(L_,L_[1:]):
                for e in(0,1):M.quad(m,A[e],A[e+1],B[e+1],B[e]);M.quad('stone',A[e+1],A[e],B[e],B[e+1])
            M.tube('gold',[q[1] for q in L_],[.12]*(k)+[.03],4)
    petals(8,6.2,38.8,6.4,3.2,2.1,'orn');petals(8,5.0,39.2,8.6,1.9,1.6,'stone',.5)
    M.poly('stone',M.reg(32,6.7,0,TX,TY),z=39.4);town.lathe(M,'glowb',[(2.9,40.),(3.3,41.6),(3.3,45.),(2.4,47.4),(.9,48.6)],12,TX,TY)
    for i in range(12):a=i/12*2*PI;M.tube('steel',[(TX+r*C(a),TY+r*S(a),z) for r,z in((3.1,39.8),(3.5,41.6),(3.5,45.),(2.6,47.5),(.9,48.8))],.12,4)
    [ring('gold',3.62,z,.3,.22,24) for z in(41.4,43.2,45.)];M.tube('gold',[(TX,TY,48.4),(TX,TY,49.2),(TX,TY,50.),(TX,TY,51.2),(TX,TY,54.6)],[1.1,.5,.7,.22,.04],10)
    # 登塔的旋梯，扶手镂花（:84）
    N=104;z0,z1=10.35,38.;r_=lambda z:np.interp(z,[10,12,16,22,28,33,36,38.4],[6.9,6.35,5.35,4.6,4.3,4.4,5.,6.])
    for i in range(N):
        u=i/N;z=z0+(z1-z0)*u;t=PI*.5+u*5.2*PI;r=r_(z)+.05;dt=1.35/(r+.7);p=lambda q,s,zz:(TX+q*C(s),TY+q*S(s),zz);a,b=t,t+5.2*PI/N*1.12;o=r+1.25;zz=z+.27
        M.quad('stone',p(r,a,zz),p(o,a,zz),p(o,b,zz),p(r,b,zz));M.quad('stone',p(o,a,zz-.3),p(o,b,zz-.3),p(o,b,zz),p(o,a,zz));M.quad('stone',p(r,a,zz-.3),p(o,a,zz-.3),p(o,a,zz),p(r,a,zz));M.quad('stone',p(o,a,zz-.3),p(r,a,zz-.3),p(r,b,zz-.3),p(o,b,zz-.3))
        if i%2==0:
            b2=t+5.2*PI/N*2;zb=zz+(z1-z0)/N*2;V=[p(o,a,zz),p(o,b2,zb),p(o,b2,zb+1.05),p(o,a,zz+1.05)];U=[((i%8)/8,0),((i%8)/8+.25,0),((i%8)/8+.25,1),((i%8)/8,1)];M.add('!railp',V,U,[(0,1,2,3),(3,2,1,0)]);M.beam('gold',p(o,a,zz+1.07),p(o,b2,zb+1.07),.11,caps=False)
    # 藤
    for a,z in((.4,G),(2.2,G),(2.9,G+3)):K.vine(TX+9.3*C(a),TY+9.3*S(a),z,4,6,math.degrees(a)+90,'ivy',4)
def core():
    """底层：塔芯、中控屏、连接线，四个人蹲在旁边（:91–98）；拆下来的旧核心。"""
    z=G+.03;M.poly('conc',M.reg(32,8.4,0,TX,TY),z=z);ring('gold',5.2,z,.2,.03);x,y=TX,TY+1.6
    M.mould('stone',M.reg(8,1.9,PI/8,x,y),[(.3,0),(.3,.3),(0,.5),(0,.9),(.2,1.),(.2,1.15),(-1.,1.15)],z=z);town.lathe(M,'glowb',[(1.,z+1.1),(1.1,z+1.6),(1.1,z+3.4),(1.,z+3.9)],12,x,y);[M.beam('steel',(x+1.3*C(a),y+1.3*S(a),z+1.1),(x+1.3*C(a),y+1.3*S(a),z+4.),.16) for a in np.arange(0,6.2,PI/3)];M.mould('stone',M.reg(12,1.4,0,x,y),[(0,0),(.3,.15),(.3,.45),(0,.6),(-.5,.6)],z=z+3.9);M.tube('steel',[(x,y,z+4.4),(x,y,10.1)],[.7,.6],12);[M.tube('gold',[(x,y,q),(x,y,q+.2)],.78,12) for q in(6.4,8.2)]
    [M.box('glowg',x+1.98*C(a),y+1.98*S(a),z+1.02,.16,.16,.1,rot=math.degrees(a)) for a in np.arange(PI,2*PI+.1,PI/8)]
    K.console(TX-4.6,TY+2.2,z,2.8,40,'steel','glowb');K.console(TX+5.,TY+2.6,z,2.,-44,'steel','glowb')
    for a,b in(((-3.8,1.4),(-1.6,1.)),((-4.4,.8),(-1.4,.4)),((4.2,1.8),(1.7,1.3))):M.tube('dark',[(TX+a[0],TY+a[1],z+.08),(TX+(a[0]+b[0])/2,TY+a[1]-1.2,z+.06),(TX+b[0],TY+b[1],z+.5)],.07,5)
    # 蹲着的四个人：艾拉、希卡、特洛伊、莱娜（浅紫色短发）
    for a,c,hr in((-2.75,'pink','red'),(-1.95,'white','hair2'),(-1.2,'olive','dark'),(-.42,'navy','lilac')):
        X,Y=x+3.2*C(a),y+3.2*S(a);f=np.array([-C(a),-S(a)]);g=lambda d,s,zz:(X+f[0]*d-f[1]*s,Y+f[1]*d+f[0]*s,z+zz)
        M.tube(c,[g(-.12,0,.3),g(-.08,0,.55),g(.08,0,.9),g(.12,0,1.)],[.26,.22,.24,.1],8);M.tube('skin',[g(.14,0,.98),g(.17,0,1.1),g(.17,0,1.27)],[.07,.12,.08],7,cap=True);M.tube(hr,[g(.09,0,1.02),g(.11,0,1.22),g(.14,0,1.34)],[.14,.15,.06],7,cap=True)
        for e in(-1,1):M.tube('dark',[g(-.1,e*.13,.28),g(.38,e*.17,.52),g(.24,e*.17,.0)],[.11,.09,.07],5);M.tube(c,[g(.08,e*.24,.86),g(.3,e*.28,.62),g(.66,e*.12,.66)],[.08,.065,.05],5)
    X,Y=TX+3.6,TY-3.6;M.tube('rust',[(X,Y,z+.34),(X+1.3,Y+.4,z+.34)],.34,10,cap=True);M.tube('rust',[(X+1.3,Y+.4,z+.34),(X,Y,z+.34)],.34,10,cap=True);[M.tube('iron',[(X+q,Y+q*.3,z+.34),(X+q+.14,Y+q*.3+.04,z+.34)],.4,10) for q in(.2,.95)];K.crate(TX-4.2,TY-3.8,z,.9,18,'steel','gold');K.crate(TX-5.3,TY-2.6,z,.7,50,'steel','gold');P.rubble(TX+5.6,TY-.6,1.5,8,z=z,m=('rub',),size=(.12,.35))
    n=26      # 里面沿北墙上去的楼梯
    for i in range(n):
        a=.12*PI+i/n*.76*PI;b=a+.76*PI/n*1.05;zz=G+(i+1)*(9.)/n;p=lambda r,t,q:(TX+r*C(t),TY+r*S(t),q);r0,r1=np.interp(zz,[G,10],[6.7,4.9]),np.interp(zz,[G,10],[8.1,6.3]);M.quad('stone',p(r0,a,zz),p(r1,a,zz),p(r1,b,zz),p(r0,b,zz));M.quad('stone',p(r0,b,zz-.36),p(r0,a,zz-.36),p(r0,a,zz),p(r0,b,zz));M.quad('stone',p(r0,a,zz-.36),p(r1,a,zz-.36),p(r1,a,zz),p(r0,a,zz));V=[p(r0,b,zz),p(r0,a,zz),p(r0,a,zz+1.),p(r0,b,zz+1.)];u=(i%4)/4;M.add('!railp',V,[(u,0),(u+.25,0),(u+.25,1),(u,1)],[(0,1,2,3),(3,2,1,0)])
def ruins():
    for a in((-33,17,96,17,12,5,'f1',.5),(-36,-7,80,14,11,4,'f2',.6),(-19,40,170,16,12,6,'f2',.55),(3,45,184,15,10,4,'f1',.6),(38,2,-84,15,12,5,'f1',.55),(34,-20,-70,13,10,3,'f2',.5),(-31,-30,60,13,10,3,'f1',.55)):town.ruin(K,*a[:3],a[3],a[4],a[5],a[6],cut=a[7])
    # 倒塌的大天线（画面 542）
    x,y=29.,29.;z=K.gz(x,y);M.tube('conc',[(x,y,z-1),(x,y,z+2),(x,y,z+7)],[4.4,3.,2.2],10,cap=True);a=np.eye(4);t=math.radians(24);a[:3,:3]=[[C(t),0,S(t)],[0,1,0],[-S(t),0,C(t)]]
    with M.at(x,y,z+7.4,205,mat=a):
        pr=[(.6,0),(3.6,.7),(6.4,2.1),(8.6,4.)];sk=lambda t_,z_:z_>1.2 and (2.4<t_<3.1 or (5.1<t_<5.5 and z_>2.6));town.lathe(M,'steel',pr,18,amp=0,skip=sk);town.lathe(M,'conc',pr,18,inside=True,skip=sk);[M.beam('iron',(8.4*C(q),8.4*S(q),3.9),(0,0,8.4),.18) for q in(.3,2.3,4.4)];M.tube('iron',[(0,0,7.8),(0,0,9.6)],[.6,.2],7,cap=True);[M.beam('iron',(.6*C(q),.6*S(q),-.4),(7.*C(q),7.*S(q),2.3),.3) for q in np.arange(0,6.2,PI/4)]
    # 警戒线：歪斜的杆子和黄黑带（画面 541）
    for e in(-1,1):
        p0=None
        for i in range(8):
            x=e*(7.2+.35*i)+rng.uniform(-.5,.5);y=-14.5-i*5.2;z=K.gz(x,y);l=(rng.uniform(-1.4,1.4),rng.uniform(-.8,.8));t=(x+l[0],y+l[1],z+rng.uniform(4.2,5.4));M.tube('wood',[(x,y,z-.4),(x+l[0]*.3,y+l[1]*.3,z+2),t],[.24,.2,.14],6,cap=True);M.box('glowr',x+l[0]*.25,y+l[1]*.25-.24,z+1.,.07,.05,1.)
            if p0:
                for q in(.62,.86):a=np.array([*p0[0],K.gz(*p0[0])])*(1-q)+np.array(p0[1])*q;b=np.array([x,y,z])*(1-q)+np.array(t)*q;m_=(a+b)/2-[0,0,.5];[M.add('!stripe',[c,d,d+[0,0,.26],c+[0,0,.26]],[(0,0),(2,0),(2,1),(0,1)],[(0,1,2,3),(3,2,1,0)]) for c,d in((a,m_),(m_,b))]
            p0=((x,y),t)
    for x,y,r,q in((-3.4,-27,70,0),(4.8,-40,100,.2),(-13,-20,20,0),(17,-9,-30,1.57)):P.car(x,y,r,'rust',roll=q)
    # 清理掉的两处敌人：机械残骸
    for x,y in((-19,-17),(19,-24)):
        z=K.gz(x,y);P.heap(x,y,3.4,1.5,m='iron',n=8);P.rubble(x,y,4.4,16,m=('iron','rust','rub'),size=(.3,.9));[M.tube('steel',[(x+rng.uniform(-2,2),y+rng.uniform(-2,2),z+.6),(x+rng.uniform(-3,3),y+rng.uniform(-3,3),z+rng.uniform(1.2,2.8)),(x+rng.uniform(-4,4),y+rng.uniform(-4,4),z+.3)],[.2,.16,.08],5) for _ in range(5)];M.rock('steel',x+.6,y-.6,z+1.7,1.,rng,(1,1,.8),1);M.box('glowr',x+.5,y-1.5,z+1.7,.5,.1,.14)
    x,y=-11.,-31.;z=float(max(K.gz(x+a,y+b) for a in(-2,2) for b in(-2,2)))+.06;M.add('!mapd',[(x-2,y-2,z),(x+2,y-2,z),(x+2,y+2,z),(x-2,y+2,z)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)]);M.tube('bark',[(x+1.7,y-1.9,z+.05),(x+3.2,y-1.2,z+.08)],[.06,.03],4)
    # 无人机升到塔外
    x,y,z=15.,-6.,25.;M.box('white',x,y,z,1.3,1.,.4,bot=True);[(M.beam('dark',(x,y,z+.3),(x+p*1.3,y+q*1.1,z+.45),.1),M.tube('steel',[(x+p*1.3,y+q*1.1,z+.45),(x+p*1.3,y+q*1.1,z+.55)],.62,12,cap=True)) for p in(-1,1) for q in(-1,1)];M.box('glowb',x-.2,y-.55,z+.08,.4,.1,.2,bot=True)
def green():
    for x,y in((-24,28),(22,16),(-24,3),(-26,-22),(26,-34),(12,-47),(-14,-46),(40,19),(-46,2),(16,38)):K.tree(x,y,rng.uniform(6,9.5),'leaf',5,.36)
    ok=lambda x,y:hyp(x-TX,y-TY)>17 and abs(x)>5
    print(K.scatter(170,ok,lambda x,y:town.tuft(K,x,y,'redg' if n0(x+30,y)>.52 else 'tuft',rng.uniform(1,1.8),rng.uniform(.6,1.2)),gap=1.6));P.rubble(0,-4,50,90,m=('rub','conc'),size=(.2,.8))
    for i in range(6):a=.35+i*.5;x,y=TX+18.4*C(a),TY+18.4*S(a);M.mould('stone',M.reg(8,1.6,0,x,y),[(.1,0),(.1,.5),(-.3,.5),(-.3,.3)],z=K.gz(x,y)-.1);L.crown(M,x,y,K.gz(x,y)+.2,1.4,1.5,'ivy',rng,3,False)
def main():
    tower();core();ruins();green()
    asp,du,pv=photo('road_damaged_2',4,8,mean=(128,124,118),sat=.15,flat=.4),photo('sparse_grass',4,8,mean=(136,126,100),sat=.4,flat=.4),photo('concrete_floor_worn_001',3,6,mean=(180,172,160),sat=.2,flat=.4);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        q=hyp(X-TX,Y-TY);c=g(du,8);u=(g(n2,14)-.5)*3;d=np.minimum(np.where(Y<TY,np.abs(X)-5.4,99),np.abs(q-24)-3.2);c=mix(g(asp,8),c,smooth(d+u,-.6,1.2));c=mix(g(pv,6)*np.where(np.minimum(np.arctan2(Y-TY,X-TX)*16/PI%1,q/2%1)<.05,.7,1)[...,None],c,smooth(q+u*.6,19,21));ln=(np.abs(X)<.12)&((Y/3)%1<.5)&(Y<-16);return mix(c,rgb(X,(210,200,170)),ln*.5)
    K.done(col,skip=('leaf','ivy','tuft','redg','railp','mapd'),rad=8)
main()
