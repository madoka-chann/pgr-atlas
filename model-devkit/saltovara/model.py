# 半成品：第 2 批，没做完，没有接进地图
"""索尔特瓦拉聚居区（SJ00102BA:4–60）：入冬前，居民在大门里的空地清点从航线联合运来的补给，发现少了很多。后面是这片区域最后一座还在运转的集中式能源站。"""
import b4
from b4 import *
from bx import *
from tex import T
R=64.
n0,n1_=st.noise(fbm(px=512,seed=61,lo=2,hi=20,beta=1.8),130),st.noise(fbm(px=512,seed=62,lo=4,hi=60,beta=1.5),40)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x,y);return np.maximum(-.8,((n0(x,y)-.38)*9)*smooth(q,46,62)+(n1_(x,y)-.5)*.5*smooth(q,16,30))
K=b4.Kit(T,R,-6.,seed=102,h=h,NT=4,step=2.6);M,rng,P=K.M,K.rng,K.P;OC=[]
def drift(x,y,r,hh):P.heap(x,y,r,hh,z=K.gz(x,y)-.1,m='snow',n=10)
def izba(x,y,r,m,w=8.6,d=6.6,two=False):
    """木屋：石头脚、木墙板、陡屋顶积雪、门廊、烟囱、窗框涂白。"""
    H=3.4+(2.7 if two else 0);z=hut(K,x,y,w,d,H,r,m,'sroof','gable',win=(2,2,2,2),fr='white',patch=0,pipe=False,rh=3.,over=.7);OC.append((x,y,w*.72))
    with M.at(x,y,z,r):
        M.box('brick',w*.24,.6,H+.6,.9,.9,3.1);M.box('snow',w*.24,.6,H+3.7,1.,1.,.14)
        if two:
            for i in range(3):K.M.panel('white',.1,.1) if 0 else None;u=-w*.3+i*w*.3;M.box('white',u,-d/2-.05,3.5,1.25,.12,1.35);M.box('dark',u,-d/2-.1,3.6,1.,.1,1.15);M.box('white',u,-d/2-.15,4.1,1.,.06,.08);M.box('white',u,-d/2-.15,3.6,.07,.06,1.15)
        # 门廊
        M.box('dwood',0,-d/2-.95,-.3,2.5,1.9,.5);[M.beam('white',(e*1.1,-d/2-1.8,.2),(e*1.1,-d/2-1.8,2.6),.13,caps=False) for e in(-1,1)];sheet(K,'sroof',(-1.5,-d/2-2.1,2.55),(1.5,-d/2-2.1,2.55),(1.5,-d/2,3.1),(-1.5,-d/2,3.1));M.box('snow',0,-d/2-2.35,-.3,2.2,.9,.34)
        P.gz=lambda a,b:0.;P.logs(w/2+.7,.3,90,5,2.6,.17,'bark',0) if rng.random()<.8 else None;P.gz=K.gz
    drift(x+rng.uniform(-3,3),y+d*.8,2.8,.7)
def slab_(x,y,r,w=20,d=9,nf=4):
    """板楼：四层，阳台，平顶积雪，窗口透着冷。"""
    z=K.gz(x,y);fh=2.9;H=nf*fh+.9;q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];OC.append((x,y,w*.6))
    with M.at(x,y,z,r):
        n=int(w/3.2);O={i:[dict(x=(j+.5)*(w if i%2==0 else d)/(n if i%2==0 else 2),z=.9+f*fh+.75,w=1.45,h=1.4,depth=.22,back='!win',uvr=L.W8(int(rng.choice([1,3,3]))),reveal='conc') for f in range(nf) for j in range(n if i%2==0 else 2)] for i in range(4)}
        O[0][n//2].update(z=.1,h=2.4,w=1.5,uvr=L.W8(5));M.walls('panelw',q,H,O,z0=-1.);M.mould('conc',q,[(0,0),(.25,.1),(.25,.8),(-.3,.8)],z=H);M.poly('snow',q,z=H+.55);M.mould('conc',q,[(.12,-1.),(.12,.7),(0,.8)])
        for f in range(1,nf):
            for j in range(0,n,2):
                if j==n//2:continue
                u=-w/2+(j+.5)*w/n;zz=.9+f*fh;M.box('conc',u,-d/2-.6,zz-.05,2.6,1.2,.16,bot=True);M.box(('teal','sheet','rust')[(j+f)%3],u,-d/2-1.18,zz+.1,2.6,.05,.95);[M.box('conc',u+e*1.28,-d/2-.6,zz+.1,.05,1.2,.95) for e in(-1,1)];M.box('snow',u,-d/2-1.18,zz+1.05,2.6,.16,.1)
        M.box('conc',0,-d/2-1.,2.7,3.,2.,.16,bot=True);M.box('snow',0,-d/2-1.,2.86,3.,2.,.14);[M.tube('steel',[(a,1,H+.5),(a,1,H+1.8)],.22,7,cap=True) for a in(-6,-1,5)];P.lattice((3,2,H+.4),(3,2,H+5),.5,.3,4,'steel',.06,.04);[M.quad('dark',(-w/2+a,-d/2-.01,b),(-w/2+a+.05,-d/2-.01,b),(-w/2+a+.05,-d/2-.01,b),(-w/2+a,-d/2-.01,b)) for a,b in()]
def energy():
    """集中式能源站：砖砌锅炉房、两根高烟囱、冷却塔、煤堆和架空的热力管。外形是补的。"""
    x0,x1,y0,y1=-16.,13.,27.,42.;z=K.gz(0,34)-.3;H=11.;OC.append((-2,35,19));q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    f=lambda l,n:[dict(x=(i+.5)*l/n,z=z+2.6,w=2.3,h=5.6,arch='seg',depth=.4,back='!win',uvr=L.W8(6),reveal='conc',frame=('conc',.2,.1)) for i in range(n)];O=[f(29,7),f(15,3),f(29,7),f(15,3)];O[0][3].update(z=z+.1,w=3.4,h=4.4,arch=None,uvr=L.W8(5))
    for i in range(4):K.edge(q[i],q[(i+1)%4],z+H,'brick',O[i],z0=z-1.5)
    for i in range(8):M.box('brick',x0+i*29/7,y0-.18,z-.5,.8,.5,H+.4);M.box('brick',x0+i*29/7,y1+.18,z-.5,.8,.5,H+.4)
    M.mould('conc',q,[(0,-.5),(.5,-.1),(.5,.5),(-.2,.6)],z=z+H);M.gable('scorr',x0,x1,y0,y1,z+H+.5,3.4,wall='brick',over=.5,th=.2);M.box('brick',-1.5,34.5,z+H+2.4,12,4.,2.4,top='snow');[M.box('dark',-6.4+i*2.,32.46,z+H+3.2,1.5,.06,1.1) for i in range(6)]
    for x,hh in((-21.5,31.),(-27.,27.)):
        y=37.;zz=K.gz(x,y);M.box('brick',x,y,zz-1.,5,5,4.4,top='snow');M.tube('brick',[(x,y,zz+3),(x,y,zz+hh)],[1.75,1.05],14);[M.tube('white' if k%2 else 'red',[(x,y,zz+hh-1.6-k*1.9),(x,y,zz+hh-.7-k*1.9)],1.12+.055*k,14) for k in range(4)];M.tube('conc',[(x,y,zz+hh-.3),(x,y,zz+hh+.4)],1.25,14);M.tube('dark',[(x,y,zz+hh+.4),(x,y,zz+hh+.3)],[1.2,.1],14);[M.tube('iron',[(x,y,zz+hh*q),(x,y,zz+hh*q+.14)],1.75-.7*q+.06,14) for q in(.25,.45,.65)]
    for i in range(6):t=i/5;K.puff('smoke',-21.5+5.5*t**1.3+.3*math.sin(i*2),37+1.8*t,K.gz(-21.5,37)+32.6+7*t,1.2+1.5*t,(1.15,1,.95),2)
    x,y=25.5,35.;zz=K.gz(x,y);OC.append((x,y,9));pr=[(7.2,0),(6.,3.4),(4.9,8),(4.5,12),(4.7,15.4)];M.tube('conc',[(x,y,zz+1.4+b) for a,b in pr],[a for a,b in pr],22);M.tube('dark',[(x,y,zz+16.6),(x,y,zz+14.6)],[4.4,4.],22);[M.beam('conc',(x+7.8*C(a),y+7.8*S(a),zz-.8),(x+7.1*C(a+.14),y+7.1*S(a+.14),zz+1.6),.4) for a in np.arange(0,6.28,.285)];M.tube('red',[(x,y,zz+14.6),(x,y,zz+15.9)],4.75,22);[K.puff('smoke',x+i*.9,y+.4*i,zz+17.6+i*2.1,2.8-.25*i,(1.1,1.1,.7),2) for i in range(3)]
    K.pipe([(x1,37,z+6),(19.,36,z+6),(19.6,35.6,z+1.6)],.55,'steel',9,3)
    P.heap(-34,24.5,5.6,3.,m='coal',n=13);P.heap(-29.4,21.6,3.8,1.7,m='coal',n=11);P.rubble(-31,22,7,30,m=('coal',),size=(.12,.4));OC.append((-33,24,7));P.lattice((-31,27,K.gz(-31,27)+1),(x0,33,z+9.4),1.3,1.3,8,'rust',.14,.09);M.beam('dark',(-31,27,K.gz(-31,27)+1.),(x0,33,z+9.4),.9,.12)
    # 架空热力管，隔一段拱起来过路
    PP=[(-13,27,1.6),(-13,15,1.6),(-22,9,1.6),(-22,-6,1.6)];Q=[(9,27,1.6),(12,16,1.6),(23,11,1.6),(23,-7,1.6)]
    for L_ in(PP,Q):
        for e in(0,.7):K.pipe([(a+e,b,c) for a,b,c in L_],.26,('steel','sheet')[e>0],8)
        for a,b in zip(L_,L_[1:]):n=max(2,int(math.dist(a,b)/4));[M.box('conc',a[0]+(b[0]-a[0])*(i+.5)/n+.35,a[1]+(b[1]-a[1])*(i+.5)/n,-.4,1.3,.4,1.72) for i in range(n)]
    for a,b in((-8,24.5),(3,24.3),(6.4,24.6)):K.crate(a,b,K.gz(a,b),1.2,None)
def square():
    """清点补给：货车、比清单少的箱子、围着争吵的人。"""
    truck(K,7.4,-3.4,164,'hull','canvas',z=0.);OC.append((7,-3,5))
    B=[(-3.4,-6.2),(-2.2,-6.),(-1.,-6.3),(-2.8,-5.),(-1.6,-4.9),(.4,-5.6)]
    for i,(a,b) in enumerate(B):K.crate(a,b,0,1.05,rng.uniform(-8,8),('wood','green','wood')[i%3],'dwood',.8)
    K.crate(-2.6,-5.9,.8,1.,6,'wood','dwood',.75);M.box('wood',.5,-7.2,0,1.,1.,.08);M.box('wood',1.2,-7.6,0,1.,.7,.08,rot=20);[M.tube('red' if i%2 else 'sheet',[(-4.3+i*.22,-7.3,0),(-4.3+i*.22,-7.3,.24)],.09,7,cap=True) for i in range(4)];[K.barrel(-5.2,-5.6+i*.9,0,.33,.95,'teal','iron') for i in range(2)]
    for i in range(3):M.tube('brown',[(2.2+i*.9,-7.9,.02),(2.2+i*.9,-7.9,.4),(2.2+i*.9,-7.9,.62)],[.38,.42,.15],8,cap=True)
    # 雅科夫揪住叶夫根尼的衣领；安博莉亚被拦在身后；伊万；拿清单的人
    K.man(-2.9,-9.2,0,0,'coatr','dark',1.86,.95);K.man(-2.1,-9.2,0,180,'brown','hair2',1.8,-.1);K.man(-1.2,-8.9,0,190,'red','brown',1.12,.1);M.tube('white',[(-1.2,-8.9,1.02),(-1.2,-8.9,1.18)],[.13,.09],7,cap=True);K.man(-3.8,-10.2,0,30,'green','hair2',1.76,.5);M.box('white',-2.5,-9.9,.02,.34,.26,.02,rot=20)
    cs=['coatd','brown','green','coatb','sheet','teal','coatr','black'];hs=['hair2','dark','hair','brown','red']
    for i in range(24):
        a=math.radians(150+i*11.5+rng.uniform(-4,4));q=5.4+(i%3)*1.35;x,y=-2.4+q*C(a)*1.12,-8.+q*S(a)
        if y>-3.4 or (abs(x-7.4)<4.6 and y>-5.6) or (abs(x+2.4)<2.2 and y<-11):continue
        kid=i%6==4;K.man(x,y,K.gz(x,y),math.degrees(math.atan2(-8.6-y,-2.4-x))+rng.uniform(-15,15),cs[i%8],hs[i%5],1.2 if kid else rng.uniform(1.6,1.85),rng.uniform(0,.3))
    K.man(11.8,-1.,0,170,'coatd','dark',1.8,.5);K.man(4.6,-14.6,0,120,'sheet','hair',1.62,.6);M.box('white',4.35,-14.2,1.05,.3,.26,.3)      # 抱着孩子的母亲
    x,y=-10.,-3;[M.beam('dwood',(x+e,y,-.3),(x+e,y,2.4),.12,caps=False) for e in(-1,1)];M.box('dwood',x,y,1.1,2.4,.1,1.3);[M.box('sheet',x-.8+i*.55,y-.07,1.3+.1*(i%2),.42,.02,.6) for i in range(4)];M.box('snow',x,y,2.4,2.6,.3,.12);fire(K,-13.,-12.,0,.55,False);M.tube('rust',[(-13,-12,0),(-13,-12,.85)],.42,9);K.man(-14.2,-12.4,0,10,'coatd','dark',1.74,.6);K.man(-13.,-13.4,0,85,'brown','hair',1.66,.6)
def wall_():
    """水泥板围墙和南边的大门。"""
    Rw=49.;A=np.radians(np.linspace(-72,252,53))
    for i,(a,b) in enumerate(zip(A,A[1:])):
        p,q=(Rw*C(a),Rw*S(a)*.97),(Rw*C(b),Rw*S(b)*.97);z=min(K.gz(*p),K.gz(*q));l=math.dist(p,q);m=((p[0]+q[0])/2,(p[1]+q[1])/2);r=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]));M.box('panelw',*m,z-.6,l-.1,.2,3.2,rot=r);M.box('snow',*m,z+2.6,l-.1,.34,.13,rot=r);M.box('conc',*p,z-.6,.36,.36,3.5,rot=r)
        if i%2==0:M.beam('iron',(*p,z+2.9),(*q,z+2.9),.05,caps=False);M.beam('iron',(*p,z+3.2),(*q,z+3.2),.05,caps=False)
    y=-46.6;w=7.
    for e in(-1,1):
        x=e*(w/2+1.1);z=K.gz(x,y)-.3;M.box('conc',x,y,z-.5,2.,2.,6.6);M.box('snow',x,y,z+6.1,2.2,2.2,.22);M.box('conc',e*9.5,y+.2,z-.5,8.6,.5,3.8);M.box('snow',e*9.5,y+.2,z+3.3,8.6,.6,.14);K.tubelamp(x,y-1.1,z+5.2,1.2,0,'lampg')
        with M.at(e*w/2,y,z+.4,(-68 if e<0 else 248)):  # 打开的铁门扇
            M.box('steel',w/4,0,0,w/2-.1,.14,4.2);[M.beam('rust',(.1,s*.1,q),(w/2-.1,s*.1,q),.14) for q in(.5,2.1,3.8) for s in(-1,1)];[M.beam('rust',(.1,s*.1,.5),(w/2-.1,s*.1,3.8),.12) for s in(-1,1)]
    z=K.gz(0,y);M.box('conc',0,y,z+5.6,w+4.2,1.2,.9,bot=True);M.box('snow',0,y,z+6.5,w+4.2,1.3,.18);hut(K,11.6,-41.6,3.6,3.,2.7,-90,'sidey','scorr','flat',win=(1,1,0,1),patch=0,pipe=True,fr='white');OC.append((11.6,-41.6,3.6));gunner(K,5.4,-44.4,None,-90,'coatd','brown');M.beam('red',(-3.2,-43.4,K.gz(0,-43)+1.1),(3.4,-43.4,K.gz(0,-43)+1.1),.14)
    P.lattice((-33,-24,K.gz(-33,-24)-.3),(-33,-24,8.),2.6,1.8,4,'dwood',.2,.12);z=8.;M.box('dwood',-33,-24,z,3.,3.,.16,bot=True);[M.beam('dwood',(-33+a*1.4,-24+b*1.4,z),(-33+a*1.4,-24+b*1.4,z+2.3),.12) for a in(-1,1) for b in(-1,1)];[M.box('wood',-33+a*1.4,-24+b*1.4,z+.1,2.8 if b else .06,.06 if b else 2.8,.9) for a,b in((0,-1),(0,1),(1,0),(-1,0))];M.spire('sroof',[(-34.8,-25.8),(-31.2,-25.8),(-31.2,-22.2),(-34.8,-22.2)],[(1,0),(0,1.3)],z=z+2.3);gunner(K,-33,-24,z+.16,-120,'coatd','brown');OC.append((-33,-24,3))
def main():
    energy()
    for a in((-30,12,62,'sideg',8.6,6.6,True),(-17,-20,40,'sidey'),(-30.,-9.5,74,'sideb'),(18,-21,-38,'sideg'),(31,-10,-72,'sidey',8.6,6.6,True),(-26,-33,24,'wood'),(26.5,-31,-30,'sideb')):izba(*a)
    slab_(30.5,14,-58);slab_(-40,-.0,86,14,8,3) if 0 else None
    square();wall_()
    poles(K,[((-9,-40),0),((-9.6,-24),0),((-8,-2),0),((-7,14),0),((-6,24),0)],7.4,sag=.6);poles(K,[((14,-34),0),((12.6,-14),0),((16.4,2),0)],7.4,sag=.6)
    for x,y in((9.4,-20),(-9.4,-14.6)):K.streetlamp(x,y,5.4)
    P.car(20,-5.6,80,'teal',z=0);[drift(20,-5.6+q,1.5,.5) for q in(-1,1.4)]
    ok=lambda x,y:all(hyp(x-a,y-b)>c+1.4 for a,b,c in OC)
    path=[[(0,-60),(0,-45),(0,-30),(0,-14),(0,6),(-2,24)],[(0,-22),(-14,-14),(-26,-2),(-24,12)],[(0,-22),(16,-14),(26,-2),(20,8)]]
    pd=lambda x,y:min(float(seg_d(np.array(x*1.),np.array(y*1.),p)) for p in path)
    K.scatter(40,lambda x,y:ok(x,y) and pd(x,y)>4 and hyp(x,y+6)>13 and hyp(x,y)<46,lambda x,y:drift(x,y,rng.uniform(1.2,3.),rng.uniform(.3,.9)),gap=4)
    print('树',K.scatter(80,lambda x,y:(hyp(x,y)>51.5 or(hyp(x,y)>38 and rng.random()<.2)) and hyp(x,y)<R-3 and ok(x,y) and pd(x,y)>5.5 and not(abs(x)<17 and y<-40),lambda x,y:fir(K,x,y,rng.uniform(7,14)),gap=3.));K.scatter(20,lambda x,y:hyp(x,y)>52 and pd(x,y)>5,lambda x,y:(M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.6,1.6),rng,(1.2,1,.7),1),M.rock('snow',x,y,K.gz(x,y)+.7,rng.uniform(.6,1.2),rng,(1.2,1.1,.4),1)),gap=4)
    sn,md,cb=ground(('snow_02',4,(228,236,244),.2),('brown_mud_02',3,(134,124,116),.3),('gravel_road',3,(150,148,144),.15));m1,m2=N1(),N2()
    def col(X,Y,g):
        c=g(sn,8);d=np.minimum.reduce([seg_d(X,Y,p) for p in path]);s=hyp((X-1)/1.5,(Y+7)/1.);w=(g(m2,7)-.5);t=np.maximum(1-smooth(d+w*2.4,2.,4.4),1-smooth(s+w*5,8,13));c=mix(c,mix(g(md,6),g(cb,6),g(m1,20)),t*(.45+.45*smooth(g(m2,11),.35,.65)));c=tracks(g,m1,seg_d(X,Y,path[0]),c,X,(112,104,98),((.95,.4),),.55)
        k=1-smooth(hyp(X+32,Y-23)+w*6,6,12);c=mix(c,c*srgb(110,110,112)*1.4,k*.7);return np.clip(c,0,1)
    K.done(col,skip=('fir','smoke'),rad=8)
main()
