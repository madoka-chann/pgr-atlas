# 半成品：第 2 批，没做完，没有接进地图
"""难民集会的废弃教堂（RG00210BA:1–17、RG00210EA:0–9、RG00209EA:2–14）：山脚下的“石头房子”，没了一面半墙。
南墙整面没了，东墙只剩半截；一屋子难民面朝同一面石碑，自顾自念着听不懂的话。感染体拦在路上，灰鸦小队在远处拿望远镜看。"""
import b4
from b4 import *
from kz import *
from tex import T
R=50.
n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),100);n1_=st.noise(fbm(px=512,seed=43,lo=3,hi=50,beta=1.3),60)
PATH=L.spline([(-7,-50),(-3,-38),(3,-26),(1,-12),(1,-4)],50);UP=L.spline([(11,0),(17,10),(16,22),(23,28),(21,36),(14,40),(15,47)],60)
pd=st.sampler(L.line_map(PATH,R,600)[0],R);ud=st.sampler(L.line_map(UP,R,600)[0],R)
def raw(x,y):
    a=smooth(y-.12*np.abs(x),20,42);kn=5.4*np.exp(-(((x+27)/9)**2+((y+25)/8)**2));return a*17+a*(n1_(x,y)-.5)*11+(n0(x,y)-.4)*4*smooth(np.maximum(np.abs(x)-11,np.abs(y-8)-13),0,12)+kn
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);z=raw(x,y);k=1-smooth(pd(x,y),2,6);z=z*(1-k);f=18.*smooth(y,8,47);k=1-smooth(ud(x,y),1.6,4.4);return z*(1-k)+f*k
K=b4.Kit(T,R,-6.,seed=210,h=h,NT=4,step=1.9);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-8.5,8.5,-1.,19.;Z=.45;H=6.6;t=1.1
ar=lambda x,z=2.4,w=1.15,h=2.5,g=False:dict(x=x,z=Z+z,w=w,h=h,arch='round',n=10,reveal='trim',frame=('trim',.26,.08),**(dict(back='!win',uvr=L.W8(3)) if g else {}))
def chapel():
    M.box('stone',0,(Y0+Y1)/2,-1.4,X1-X0+3,Y1-Y0+2.4,1.4+Z-.04,top='floor');K.floor('floor',X0,X1,Y0,Y1,Z);ln=Y1-Y0
    # 西墙完整、北山墙带钟架；东墙只剩后半；南墙没了，留一圈墙根
    rwall(K,(X0-t,Y1+t),(X0-t,Y0),'stone',pts=[(0,H),(15,H),(17,6.),(17.2,5.),(19.2,4.6),(19.4,3.),(21.1,2.4)],t=t,inner='inner',cap='cap',z0=-1.4,opens=[ar(4.4),ar(9.2),ar(14)])
    rwall(K,(X1+t,Y0),(X1+t,Y1+t),'stone',pts=[(0,.5),(3,.8),(6,.5),(9.4,.9),(9.7,2.6),(11.4,3.2),(11.6,5.4),(13.4,6.2),(14,H),(21.1,H)],t=t,inner='inner',cap='cap',z0=-1.4,opens=[ar(17)])
    w=X1-X0+2*t;gb=[(0,H),(w/2-2.2,H+5.),(w/2-2.1,H+8.4),(w/2-1.2,H+9.2),(w/2+1.2,H+9.2),(w/2+2.1,H+8.4),(w/2+2.2,H+5.),(w,H)];rwall(K,(X1+t,Y1+t),(X0-t,Y1+t),'stone',pts=gb,t=t,inner='inner',cap='trim',z0=-1.4,opens=[ar(w/2-3.9,2.8,1.2,3.),ar(w/2+3.9,2.8,1.2,3.),dict(x=w/2,z=H+2.6-Z*0,w=1.4,h=1.4,arch='round',n=10,reveal='trim',frame=('trim',.2,.08)),ar(w/2,H+5.3,1.9,2.6)])
    M.beam('dwood',(-1.4,Y1+t*.5,H+8.),(1.4,Y1+t*.5,H+8.),.22);M.tube('iron',[(0,Y1+t*.5,H+7.8),(0,Y1+t*.5,H+7.4),(0,Y1+t*.5,H+6.7),(0,Y1+t*.5,H+6.5)],[.12,.36,.46,.62],12)
    rwall(K,(X0-t,Y0-t),(-3.2,Y0-t),'stone',pts=jag(rng,6.4,(2.4,1.4,.7,.3),.8,.2),t=t,inner='inner',cap='cap',z0=-1.4);rwall(K,(3.6,Y0-t),(X1+t,Y0-t),'stone',pts=jag(rng,6.,(.3,.5,.9,.5),.8,.2),t=t,inner='inner',cap='cap',z0=-1.4)
    for y in(Y0+4,Y0+10.4,Y0+17):M.box('stone',X0-t-.6,y,-1.4,1.3,1.5,5.4,top='trim',taper=.86);M.box('stone',X1+t+.6,y,-1.4,1.3,1.5,(1.6,3.,5.4)[int((y-Y0)/7)],top='trim',taper=.86)
    [M.box('stone',x,Y1+t+.6,-1.4,1.5,1.3,6.4,top='trim',taper=.86) for x in(-5.4,5.4)]
    # 屋架：后面三榀还在，石板瓦只剩西北一片
    hh=5.;zy=lambda x:H+hh*(1-abs(x)/(X1+t))
    for i,y in enumerate((17.6,13.8,10.,6.2)):
        M.beam('dwood',(X0-t,y,H),(X1+t,y,H),.32,.36) if i<3 else M.beam('dwood',(X0-t,y,H),(1.,y,2.4),.32,.36);M.beam('dwood',(X0-t,y,H),(0,y,H+hh),.3,.34)
        if i<3:M.beam('dwood',(X1+t,y,H),(0,y,H+hh),.3,.34);M.beam('dwood',(0,y,H),(0,y,H+hh),.24)
    for x in(-6.4,-3.2,0,3.2,6.4):M.beam('dwood',(x,Y1+.4,zy(x)+.2),(x,(5.4,5.4,8.6,9.4,12.6)[int((x+6.5)/3.2)],zy(x)+.2),.18)
    for i in range(6):
        for j in range(8):
            u0,u1=-(X1+t+.6)*(1-i/6),-(X1+t+.6)*(1-(i+1)/6);y1,y0=Y1+.6-j*1.7,Y1+.6-(j+1)*1.7
            if j>7-i*.8-rng.uniform(0,2) or rng.random()<.06:continue
            M.quad('roof',(u0,y1,zy(u0)+.32),(u0,y0,zy(u0)+.32),(u1,y0,zy(u1)+.32),(u1,y1,zy(u1)+.32))
    for i in range(6):
        for j in range(3-i//2):u0,u1=(X1+t+.6)*(1-i/6),(X1+t+.6)*(1-(i+1)/6);y1,y0=Y1+.6-j*1.7,Y1+.6-(j+1)*1.7;M.quad('roof',(u0,y0,zy(u0)+.32),(u0,y1,zy(u0)+.32),(u1,y1,zy(u1)+.32),(u1,y0,zy(u1)+.32))
    [M.box('snow',X0-t+.55,y,H-.02,1.2,1.7,.18,taper=.8) for y in(8.4,11.6)];P.heap(X1-1.,5.,2.8,1.5,z=Z-.1,m='rub');P.heap(X1+3.2,3.,3.4,1.6,m='rub');P.heap(-7.,1.,1.8,.9,z=Z-.1,m='rub')
    heapwall(K,(X1+3,-2),(X1+3.4,9),36,('stone','rub','stone'),(.3,1.),3);heapwall(K,(-7,-4),(8,-4.2),30,('stone','rub'),(.25,.8),2.2);M.beam('dwood',(4.8,2.6,Z+.2),(8.6,8.4,Z+1.9),.32,.36);M.beam('dwood',(6.6,1.6,Z+.2),(3.6,3.8,Z+.4),.3)
def stele():
    """石碑：整屋人面朝着它。"""
    z=Z;y=17.;M.box('trim',0,y,z,5.4,2.2,.4);M.box('stone',0,y,z+.4,4.4,1.6,.4,top='trim')
    q=[(-1.75,0),(1.75,0),(1.7,3.9),(1.15,4.7),(.2,4.95),(-.8,4.75),(-1.6,4.1)];f,b=y-.38,y+.34;zz=z+.8
    M.add('slab',[(a,f,zz+c) for a,c in q],q,[tuple(range(7))]);M.add('slab',[(a,b,zz+c) for a,c in q],q,[tuple(range(6,-1,-1))]);[M.quad('slab',(*(q[i][0],f),zz+q[i][1]),(q[i][0],b,zz+q[i][1]),(q[(i+1)%7][0],b,zz+q[(i+1)%7][1]),(q[(i+1)%7][0],f,zz+q[(i+1)%7][1])) for i in range(7)];M.add('!script',[(-1.5,f-.02,zz+.3),(1.5,f-.02,zz+.3),(1.45,f-.02,zz+3.9),(-1.4,f-.02,zz+3.9)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    for x in(-2.5,-2.1,2.2,2.6,-1.7,1.5):M.tube('sheet',[(x,y-1.2,z+.0),(x,y-1.2,z+.5+.1*math.sin(x*9))],.07,6,cap=True)
    for x in(-3.6,3.6):M.tube('iron',[(x,y-.6,z),(x,y-.6,z+.9),(x,y-.6,z+1.2)],[.32,.1,.42],9,cap=True);flame(K,x,y-.6,z+1.1,.75,1.)
    for i in range(6):M.tube('sheet',[(-1.4+i*.5,y-1.5,z),(-1.4+i*.5,y-1.5,z+.1)],[.12,.17],8,cap=True);M.rock('bun',-1.4+i*.5,y-1.5,z+.12,.11,rng,(1,1,.5))
def crowd():
    """难民：前排跪着，后排站着，都朝北；灰鸦四人后来挤到了碑前。"""
    k=0;rg=('rag1','rag2','rag3','rag4','rag5','rag6','canvas')
    for row in range(8):
        y=14.-row*1.65;n=8 if row<6 else 6
        for i in range(n):
            x=-5.9+i*(11.8/(n-1))+rng.normal(0,.22);yy=y+rng.normal(0,.2)
            if (x>4.6 and yy<8) or rng.random()<.07:continue
            c=rg[int(rng.integers(7))];kn=row<4;H_=rng.uniform(1.5,1.76)*(.7 if rng.random()<.1 else 1);r=90+rng.normal(0,7);z=Z-(.52 if kn else 0);K.man(x,yy,z,r,c,('hair2','dark','hair')[int(rng.integers(3))],H_,.9 if kn else rng.uniform(.1,.8));M.tube(c,[(x,yy-(.1 if kn else 0),Z),(x,yy,z+H_*.36),(x,yy,z+H_*.6)],[.46 if kn else .3,.32,.2],7);k+=1
            if rng.random()<.35:M.tube(rg[int(rng.integers(7))],[(x,yy-.03,z+H_*.82),(x,yy-.04,z+H_*.95),(x,yy,z+H_*1.04)],[.2,.17,.06],7,cap=True)      # 头巾
    print('难民',k)
def bot(x,y,r,s=1.):
    """感染体：拦在路上的人形机械，眼睛发红。"""
    z=K.gz(x,y)
    with M.at(x,y,z,r,scale=s):
        for e in(-1,1):M.beam('iron',(-.06,e*.24,.06),(.1,e*.22,.62),.15);M.beam('steel',(.1,e*.22,.6),(0,e*.18,1.1),.18);M.box('iron',.06,e*.25,0,.42,.2,.1);M.beam('steel',(.02,e*.42,1.75),(.1,e*.58,1.25),.15);M.beam('iron',(.1,e*.58,1.27),(.46,e*.5,.95),.12);[M.beam('rust',(.46,e*.5+q,.95),(.72,e*.46+q*1.4,.86),.04) for q in(-.06,0,.06)]
        M.box('rust',0,0,1.05,.32,.5,.3);M.tube('steel',[(0,0,1.3),(.03,0,1.6),(.05,0,1.86)],[.22,.36,.26],8,cap=True);M.box('glowr',.32,0,1.56,.08,.16,.1);M.box('iron',.1,0,1.92,.34,.28,.28,taper=.8);M.box('glowr',.275,0,2.04,.03,.2,.05);[M.tube('dark',[(-.2,e*.1,1.7),(-.4,e*.16,1.4),(-.24,e*.1,1.1)],.035,5) for e in(-1,1)]
def outside():
    x,y=PATH[23];bot(1.4,-24,-100,1.35);bot(4.,-28.4,-120);bot(-3.4,-27.,-80)
    # 观察点：石堆后面，三脚架望远镜
    x,y=-27.,-25.;z=K.gz(x,y);[M.rock('rock',x+a,y+b,z+.3,r_,rng,(1,1,.8),2) for a,b,r_ in((2.4,1.6,1.),(3.2,-.4,.8),(1.,3.,1.1),(4.,-1.8,.9))]
    K.man(x+.4,y+.6,z,40,'coatd','hair2',1.78,1.2);K.man(x-.7,y+1.6,z,45,'red','dark',1.7,.3);K.man(x+.3,y-1.2,z,40,'navy','brass',1.8,.3);K.man(x-1.4,y,z,38,'white','sheet',1.64,.3);p=np.array([x+1.,y+1.1]);[M.beam('iron',(p[0]+.4*C(a),p[1]+.4*S(a),z),(*p,z+1.35),.04) for a in(0,2.1,4.2)];M.tube('dark',[(p[0]-.3,p[1]-.25,z+1.44),(p[0]+.35,p[1]+.3,z+1.4)],[.07,.11],8,cap=True)
    # 难民停在外面的板车、包袱、羊
    for x,y,r in((-13.6,-4.4,20),(-15.8,3.,70)):
        z=K.gz(x,y)
        with M.at(x,y,z,r):M.box('wood',0,0,.62,2.6,1.3,.1,bot=True);[M.tube('dwood',[(-.3,e*.74,.52),(-.3,e*.82,.52)],.52,12,cap=True) for e in(-1,1)];[M.beam('wood',(1.2,e*.5,.66),(2.9,e*.42,.2),.07) for e in(-1,1)];[M.box(c,a,b,.72,.75,.55,.45,taper=.8) for c,a,b in(('rag1',-.8,.2),('rag5',.1,-.2),('rag6',.7,.25),('canvas',-.2,.3))]
    for x,y,r in((-17,-10,-20),(-20,9,40)):P.tent(x,y,r,4.4,3.2,2.2,'canvas',K.gz(x,y))
    x,y=-13.2,-10.4;z=K.gz(x,y);[M.rock('rock',x+.7*C(a),y+.7*S(a),z+.08,.18,rng) for a in np.linspace(0,5.6,8)];flame(K,x,y,z+.04,.9,.9);K.man(x+1.3,y+.3,z-.42,190,'rag3','hair2',1.6,1.);M.tube('iron',[(x-1.2,y,z),(x-1.2,y,z+.4)],[.24,.28],9,cap=True)
    for x,y,r in((-16.4,-15,20),(-18,-14.2,160),(-15.2,-16.6,80)):
        z=K.gz(x,y)
        with M.at(x,y,z,r):M.tube('sheet',[(-.42,0,.56),(-.3,0,.6),(.25,0,.6),(.4,0,.62)],[.16,.27,.25,.14],8,cap=True);M.tube('sheet',[(.38,0,.7),(.52,0,.86),(.74,0,.8)],[.11,.12,.06],7,cap=True);[M.beam('rag2',(a,e*.13,0),(a,e*.13,.45),.06) for a in(-.28,.25) for e in(-1,1)]
    # 上山的石阶路，两边堆石堆
    for i in range(3,58,2):
        a=UP[i];z=K.gz(*a);d=UP[min(59,i+1)]-UP[i-1];M.box('floor',a[0],a[1],z-.3,.9,2.,.42,rot=math.degrees(math.atan2(d[1],d[0]))) if hyp(*a)<R-2 else None
    for i in(8,20,33,46):a=UP[i]+[2.4,0];z=K.gz(*a);[M.rock('rock',a[0],a[1],z+.2+.42*k,.5-.1*k,rng,(1,1,.55),1) for k in range(4)]
    for x,y,r in((-20,-3,0),(22,-14,50)):P.fence([(x,y),(x+6*C(math.radians(r)),y+6*S(math.radians(r)))],1.,1.8,'dwood',2,.25)
    P.car(22,-22,30,'rust');P.logs(12.6,-6.6,20,4,2.6,.18)
def main():
    chapel();stele();crowd();outside()
    ok=lambda x,y:hyp(x,y)<R-4 and pd(x,y)>4 and ud(x,y)>3 and not(-14<x<16 and -7<y<25) and hyp(x+27,y+25)>6 and not(-23<x<-11 and -18<y<12)
    def fir(x,y):
        H_=rng.uniform(6,10);z=K.gz(x,y)-.3;M.tube('bark',[(x,y,z),(x,y,z+H_*.95)],[H_*.024,.03],5)
        for i in range(5):f=i/4;a=x+i*1.1;zz=z+H_*(.22+.62*f);r=H_*.2*(1.08-f);V=[(x+r*C(a+k*2*PI/5),y+r*S(a+k*2*PI/5),zz-H_*.05) for k in range(5)];[M.add('!pine',[V[k],V[(k+1)%5],(x,y,zz+H_*.17)],[(0,0),(1,0),(.5,1)],[(0,1,2)]) for k in range(5)]
    print('树',K.scatter(34,lambda x,y:ok(x,y) and (x<-14 or x>14),fir,gap=4.),'石',K.scatter(56,lambda x,y:ok(x,y) and (y>14 or rng.random()<.3),lambda x,y:M.rock('cliff' if y>20 else 'rock',x,y,K.gz(x,y)+.1,rng.uniform(.6,2.4),rng,(1,1,.85),2 if rng.random()<.4 else 1),gap=2.6),'草',K.scatter(70,lambda x,y:ok(x,y) and y<22,lambda x,y:K.bush(x,y,rng.uniform(.4,.8),rng.uniform(.35,.7),'grass'),gap=2))
    gd,rk,sn,gv=photo('withered_grass',4,8,mean=(150,142,114),sat=.3,flat=.4),photo('rock_face_03',6,12,mean=(140,140,142),sat=.15,flat=.4),photo('snow_02',4,8,mean=(230,236,242),sat=.2,flat=.4),photo('gravel_road',3,6,mean=(164,158,148),sat=.2,flat=.4);m1,m2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        z=np.asarray(h(X,Y));e=.6;s=hyp(np.asarray(h(X+e,Y))-z,np.asarray(h(X,Y+e))-z)/e;c=mix(g(gd,8),g(gv,6),smooth(g(m1,26),.5,.7)*.7);c=mix(c,g(rk,12),smooth(s+(g(m2,9)-.5)*.3,.34,.62));c=mix(c,g(sn,8),smooth(g(m1,30)*.7+g(m2,8)*.3+z*.012-s*.22,.52,.62));q=np.minimum(pd(X,Y)-2.2,ud(X,Y)-1.5)+(g(m2,5)-.5)*1.4;return mix(g(gv,6),c,smooth(q,-.4,.6))
    K.done(col,skip=('grass','pine','ember'),rad=6)
main()
