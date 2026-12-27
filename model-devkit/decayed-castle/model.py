# 半成品：第 2 批，没做完，没有接进地图
"""颓败古堡（RG01101BA:100–230）：部落民占着的废城堡。庭院外插着一圈白骨；大门刚被踹开，前厅里教徒围坐着，壁炉烧着药草，暗门后爬出一个少女。
院子前面掀开看地下：散着骨头的过道、活死人、点着火的祭坛。"""
import b4
from b4 import *
from kz import *
from tex import T
R=60.
n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),110)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x,y);return -4.5*smooth(q,49,60)+(n0(x,y)-.45)*2.4*smooth(q,44,54)
K=b4.Kit(T,R,-13.,seed=1101,h=h,NT=5,step=2.4);M,rng,P=K.M,K.rng,K.P
HX0,HX1,HY0,HY1=-17.,17.,8.,26.;Z=.6;H=12.;t=1.
def win(x,z,w=1.6,h=4.2,g=True,**k):return dict(x=x,z=z,w=w,h=h,arch='point',n=8,reveal='trim',frame=('trim',.22,.12),**(dict(back='!win',uvr=L.W8(3)) if g else {}),**k)
def bone(p,q,r=.1):
    """一根大腿骨：骨干两头粗，各有两个骨节。"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;s=np.cross(d,[.3,1.,.2]);s/=np.linalg.norm(s);M.tube('bone',[p,p+d*.12,p+d*.5,p+d*.88,q],[r*1.3,r*.85,r*.7,r*.85,r*1.4],7,cap=True)
    for c,k in((p,1.),(q,1.25)):[M.rock('bone',*(c+s*e*r*1.15),r*1.25*k,rng,(1,1,.9),1) for e in(-1,1)]
def skull(x,y,z,r=.14):M.rock('bone',x,y,z+r,r,rng,(1,1.15,1),2);M.box('dark',x,y-r*1.02,z+r*.9,r*.9,r*.3,r*.35)
def fire(x,y,z,r=.5,H_=1.4):
    flame(K,x,y,z,r*2.9,H_*1.25,4)
def keep():
    """前厅：南墙东半边塌了，看得见里面。"""
    l=HX1-HX0;q=[(HX0,HY0),(HX1,HY0),(HX1,HY1),(HX0,HY1)];M.box('stoneb',0,(HY0+HY1)/2,-1.5,l+2.4,HY1-HY0+2.4,1.5+Z-.03,top='pave');K.floor('hall',HX0,HX1,HY0,HY1,Z)
    dr=dict(x=11.5,z=Z,w=4.2,h=6.2,arch='point',n=8,reveal='trim',frame=('trim',.6,.3));pts=[(0,13.2),(6,12.6),(9.4,13.4),(13.6,12.8),(16,10.2),(16.3,8.4),(18.4,6.),(18.7,4.2),(21,2.4),(24,1.5),(27.5,1.2),(28.4,3.4),(30.6,6.2),(31,9.4),(33,11.2),(34,12.4)]
    rwall(K,q[0],q[1],'stone',pts=pts,t=t,inner='stoneb',cap='rub',opens=[win(3.4,3.2),win(3.4,8.6,1.3,2.8,False),dr,win(11.5,8.2,1.8,3.2,False),win(7.2,3.2)],z0=-1.4)
    rwall(K,q[1],q[2],'stone',pts=[(0,12.4),(4,13.),(18,13.)],t=t,inner='stoneb',cap='rub',opens=[win(5,3.4),win(13,3.4),win(9,8.6,1.4,2.8)],z0=-1.4);rwall(K,q[2],q[3],'stone',pts=[(0,13),(34,13)],t=t,inner='stoneb',cap='trim',opens=[win(3+i*5.6,4.,g=i%3!=1) for i in range(6) if i!=3],z0=-1.4);rwall(K,q[3],q[0],'stone',pts=[(0,13),(7,13),(9,10.6),(11,12.),(18,13.2)],t=t,inner='stoneb',cap='rub',opens=[win(5,3.4),win(13,3.4),win(5,8.6,1.4,2.8)],z0=-1.4)
    for z in(7.4,):M.mould('trim',q,[(0,0),(.3,.1),(.3,.45),(0,.6)],z=z,closed=False) if 0 else [M.box('trim',a,b,z,w,d,.5) for a,b,w,d in((HX0+7.6,HY0-.12,15,.4),(0,HY1+.12,34,.4),(HX0-.12,17,.4,18),(HX1+.12,17,.4,18))]
    for i in range(5):y=HY1+1.;x=HX0+3+i*7;M.box('stone',x,y,-1.5,1.5,2.2,9.,top='trim');M.box('stone',x,y-.4,7.5,1.3,1.2,4.6,top='trim',taper=.8);M.spire('trim',M.reg(4,.7,PI/4,x,y-.4),[(1,0),(0,2.6)],z=12.1)
    for x in(HX0+1.6,-9.7,-1.2):M.box('stone',x,HY0-.7,-1.4,1.3,1.4,8.6+1.4,top='trim');M.spire('trim',M.reg(4,.65,PI/4,x,HY0-.7),[(1,0),(0,3.4)],z=8.6)
    # 柱列、断掉的拱肋、残屋顶
    for i,x in enumerate((-12,-4.5,3,10.5)):
        for y,s_ in((HY0+4.6,-1),(HY1-4.6,1)):
            hh=10. if s_>0 or i<2 else (2.8,4.6)[i-2];[M.tube('stone',[(x,y,Z),(x,y,Z+.5),(x,y,Z+.6),(x,y,Z+hh)],[.95,.95,.62,.56],12)];M.tube('trim',[(x,y,Z+hh-.6),(x,y,Z+hh)],[.6,.95],12,cap=True) if hh>5 else M.poly('rub',M.reg(12,.6,0,x,y),z=Z+hh)
            if hh>5:[M.beam('trim',a,b,.42,.5) for a,b in(((x,y,Z+hh),(x,y+s_*2.4,Z+hh+2.)),)]
        if i<4:P_=[(x,HY1-4.6+(HY0-HY1+9.2)*k,Z+10+3.*math.sin(PI*k)) for k in np.linspace(0,1 if i<2 else .42,9 if i<2 else 5)];[M.beam('trim',a,b,.45,.55) for a,b in zip(P_,P_[1:])]
    for x0,x1,y0,y1 in((HX0+.4,-8.2,HY0+1,HY1-.6),(-8.2,HX1-.6,HY1-6.4,HY1-.6)):M.quad('roof',(x0,y1,13.),(x1,y1,13.),(x1,(y0+y1)/2 if x0<-10 else y0,16. if x0<-10 else 14.6),(x0,(y0+y1)/2 if x0<-10 else y0,16. if x0<-10 else 14.6))
    M.quad('roof',(HX0+.4,HY0+1,13.),(-8.2,HY0+1,13.),(-8.2,(HY0+HY1)/2+.2,16.),(HX0+.4,(HY0+HY1)/2+.2,16.));[M.beam('dwood',(x,HY0+.6,12.9),(x,(HY0+HY1)/2,15.9),.3) for x in(-16,-12,-8.2)];[M.beam('dwood',(x,HY1-.6,12.9),(x,HY1-7+rng.uniform(-1.6,.4),14.6),.3) for x in(-4,0,4,8,12,16)]
    # 踹开的门：一扇歪在地上，一扇开着
    x=HX0+11.5
    with M.at(x-2.05,HY0+.6,Z,70):M.box('dwood',1.,0,0,2.,.2,4.6,bot=True);[M.box('iron',1.,0,q_,2.04,.28,.16) for q_ in(.7,2.4,4.)]
    with M.at(x+1.6,HY0+3.6,Z+.12,64,mat=np.array([[1,0,0,0],[0,.18,-.98,0],[0,.98,.18,0],[0,0,0,1.]])):M.box('dwood',0,0,-2.3,2.,.2,4.6,bot=True);[M.box('iron',0,0,q_,2.04,.28,.16) for q_ in(-1.6,0,1.6)]
    [M.box('pave',x,HY0-.9-i*.6,-.6,7.4+i*.8,.62,.6+Z*(4-i)/5) for i in range(4)];K.man(x+.1,HY0-1.2,Z-.1,90,'leather','dark',1.85,.9);M.tube('sheet',[(x+.1,HY0-1.04,Z+1.48),(x+.1,HY0-.7,Z+1.36)],[.09,.02],6);M.box('dark',x+.1,HY0-1.2,Z+1.68,.62,.62,.04);M.tube('dark',[(x+.1,HY0-1.2,Z+1.7),(x+.1,HY0-1.2,Z+1.94)],.16,8,cap=True);M.beam('iron',(x+.34,HY0-.9,Z+1.2),(x+.34,HY0-.5,Z+1.24),.08)
def inside():
    z=Z+.02;fx=6.5;y=HY1-t
    M.box('stoneb',fx,y-.7,z,6.2,1.4,3.4,top='trim');M.box('trim',fx,y-.85,z+3.1,7.,1.9,.45);M.box('soot',fx,y-1.42,z+.1,3.4,.06,2.3);M.box('stoneb',fx,y-.5,z+3.5,4.4,1.,9.);fire(fx,y-1.5,z+.15,.8,1.5);[P.rod('dwood',(fx-1.,y-1.5+e*.25,z+.2),(fx+1.,y-1.4+e*.25,z+.26),.13) for e in(-1,0,1)];M.box('stone',fx,y-2.4,z-.02,5.6,2.,.14)
    for i in range(5):K.puff('gsmoke',fx-1.2+i*.3+math.sin(i*2)*.4,y-2.9-i*.3,z+2.4+i*1.,.42+.16*i,(1,1,1),3)
    # 围坐的教徒：两个冲向门口，几个还坐着
    c=(4.,16.);n=6
    for i in range(n):a=i/n*2*PI+.4;K.man(c[0]+2.6*C(a),c[1]+2.6*S(a),z-.62,math.degrees(a)+180,'robe',('hair2','dark')[i%2],1.7,.7);
    M.poly('stain',M.reg(16,1.5,0,*c),z=z+.02);M.poly('hall',M.reg(16,1.2,0,*c),z=z+.03);[bone((c[0]+.9*C(a),c[1]+.9*S(a),z+.12),(c[0]-.6*C(a+.3),c[1]-.6*S(a+.3),z+.15),.07) for a in(0,2.1,4.2)];skull(*c,z+.1,.2)
    K.man(-3.2,12.4,z,215,'robe','dark',1.72,1.4);M.beam('dwood',(-3.6,12.,z+1.1),(-4.4,11.4,z+2.1),.13);K.man(-1.8,13.8,z,225,'robe','hair2',1.68,1.2);M.beam('dwood',(-2.2,13.4,z+1.1),(-2.8,12.8,z+2.),.13);K.lie(-6.6,14.2,z,30,'robe','hair2')
    # 暗门：石门转开一条缝，戴山羊骨的白发少女
    M.box('dark',13.6,y-.03,z,1.5,.08,2.5)
    with M.at(14.3,y-.05,z,-118):M.box('stoneb',.7,0,0,1.5,.35,2.5,top='trim')
    gx,gy=12.6,y-2.;M.tube('cloth',[(gx,gy,z),(gx,gy-.1,z+.4),(gx,gy-.3,z+.72)],[.4,.32,.14],9);M.rock('hair',gx,gy-.4,z+.86,.17,rng,(1,1,1),2);M.rock('bone',gx,gy-.5,z+1.02,.13,rng,(.8,1.5,.8),2);[M.tube('bone',[(gx+e*.08,gy-.36,z+1.1),(gx+e*.26,gy-.2,z+1.4),(gx+e*.5,gy-.16,z+1.34),(gx+e*.52,gy-.3,z+1.18)],[.055,.05,.035,.015],6) for e in(-1,1)];M.tube('dwood',[(gx-.2,gy-.62,z+.42),(gx+.2,gy-.62,z+.42)],.05,6)
    for x_,y_ in((-14,HY1-2),(-6,HY1-1.7),(0,HY1-1.8)):K.shelf(x_,y_,z,2.6,2.6,.6,0,'dwood',('herb','robe','bone','cloth'),4)
    P.heap(9.6,9.2,4.,1.7,z=z-.1,m='rub');P.rubble(8,10,7,44,z=z,m=('rub','stone','roof'),size=(.2,.7));P.heap(-14,13,2.,.9,z=z-.1,m='rub');[M.beam('dwood',a,b,.35,.4) for a,b in(((5,8.6,z+.3),(11.6,12,z+4.2)),((13,9.4,z+.2),(8,13.,z+1.4)))]
def towers():
    for x,y,r_,hh,ch,br in((-19.5,8.5,4.2,19,11,0),(19.5,8.8,4.2,15.5,0,1),(-18.8,27.5,3.8,23,11,0),(18.8,27.5,4.2,26,12,0)):
        K.tower(x,y,-1.,r_,hh,'stone',14,'roof',ch,not br,3,.5,(3,),'trim')
        if br:   # 塌了头的塔
            Q=M.reg(14,r_,PI/14,x,y)
            for i in range(14):
                q=3.6*(.5+.5*C(i/14*2*PI-1.2))+rng.uniform(0,.8);a,b=Q[i],Q[(i+1)%14];M.quad('stone',(*a,hh-1),(*b,hh-1),(*b,hh-1+q),(*a,hh-1+q));k=.8;a2,b2=[(x+(p[0]-x)*k,y+(p[1]-y)*k) for p in(a,b)];M.quad('stoneb',(*b2,hh-1.5),(*a2,hh-1.5),(*a2,hh-1+q),(*b2,hh-1+q));M.quad('rub',(*a,hh-1+q),(*b,hh-1+q),(*b2,hh-1+q),(*a2,hh-1+q));[M.quad('rub',(*p,hh-1),(*p2,hh-1),(*p2,hh-1+q),(*p,hh-1+q)) for p,p2 in((a,a2),(b,b2))]
            M.poly('rub',M.reg(14,r_*.82,0,x,y),z=hh-1.2)
        for zz in(6.,12.):M.mould('trim',M.reg(14,r_,PI/14,x,y),[(0,0),(.2,.08),(.2,.4),(0,.5)],z=zz)
    # 后面的大圆顶（511）：八角鼓座、断掉的穹顶肋、飞扶壁
    cx,cy,r_=0.,35.,9.2;Q=M.reg(8,r_,PI/8,cx,cy);l=math.dist(Q[0],Q[1]);zt=23.;M.walls('stone',Q,zt,{i:[win(l/2,13.4,2.4,6.4,i in(1,2,3))]+([win(l/2,3.4,2.,5.)] if 1<=i<=3 else []) for i in range(8)},z0=-3.);M.mould('trim',Q,[(0,-.8),(.8,-.2),(.8,.5),(-.4,.6)],z=zt);M.mould('trim',Q,[(0,0),(.35,.1),(.35,.5),(0,.6)],z=11.6);M.poly('rub',M.reg(8,r_-.2,PI/8,cx,cy),z=zt-1.)
    pr=lambda k:(math.cos(k*1.4)*r_*.96,zt+.5+math.sin(k*1.4)*9.)
    for i,(p,q) in enumerate(zip(Q,Q[1:]+Q[:1])):
        a=PI/8+i*PI/4;e=1. if i not in(5,6) else .6;ks=np.linspace(0,e,8);V=[(cx+pr(k)[0]*C(a),cy+pr(k)[0]*S(a),pr(k)[1]) for k in ks];[M.beam('trim',u,v,.5,.6) for u,v in zip(V,V[1:])]
        if i in(0,1,2,3):   # 北面穹顶还铺着瓦
            for k0,k1 in zip(ks,ks[1:]):f=lambda k,b:(cx+pr(k)[0]*C(b),cy+pr(k)[0]*S(b),pr(k)[1]);b=a+PI/4;M.quad('roof',f(k0,a),f(k0,b),f(k1,b),f(k1,a)) if (i,round(k0,2)) not in((1,.71),(2,.43)) else None
        # 塔尖
        M.box('stone',p[0]+.7*C(a),p[1]+.7*S(a),-3.,1.6,1.6,zt+3.6,rot=math.degrees(a),top='trim');M.spire('trim',M.reg(4,1.,PI/4+a,p[0]+.7*C(a),p[1]+.7*S(a)),[(1,0),(.7,.4),(0,5.2)],z=zt+.6)
        if 0<=i<=3 or i==7:
            X,Y_=cx+(r_+7.)*C(a),cy+(r_+7.)*S(a)
            if hyp(X,Y_)<R-2:M.box('stone',X,Y_,-5,2.,1.6,17.,rot=math.degrees(a),top='trim');M.spire('trim',M.reg(4,.95,PI/4+a,X,Y_),[(1,0),(0,3.6)],z=12.);V=[(cx+(r_+7.-6.6*k)*C(a),cy+(r_+7.-6.6*k)*S(a),10.5+9.5*k**.7) for k in np.linspace(0,1,6)];[M.beam('stone',u,v,.8,1.1) for u,v in zip(V,V[1:])]
    M.beam('trim',(cx,cy,zt+9),(cx,cy,zt+14),.3)
def court():
    """庭院：断开的围墙、白骨栅栏、长青苔的石桥（511）、火盆。"""
    A=[(-24,6),(-38,-4),(-42,-20),(-30,-36),(-7.5,-41)];B=[(7.5,-41),(39.5,-35.4),(46,-14),(41,2),(24,6)]
    for G in(A,B):
        for i,(a,b) in enumerate(zip(G,G[1:])):l=math.dist(a,b);hs=[(4.6,5,3.2,1.2),(1.4,3.6,4.8,4.4),(3.8,1.,.8,2.4),(2.6,2.4,1.6,3.4)][(i+(G is B))%4] if not(G is B and i<1) else (3.6,.8,.5,.6,1.6);rwall(K,b,a,'stone',pts=jag(rng,l,hs[::-1],1.6,.5),t=1.1,inner='stoneb',cap='rub',z0=-4) if G is B and 0 else rwall(K,a,b,'stone',pts=jag(rng,l,hs,1.6,.5),t=1.1,inner='stoneb',cap='rub',z0=-4)
    for e in(-1,1):x,y=e*7.4,-41.;M.box('stone',x,y,-4,3.2,3.2,11,top='trim');M.box('trim',x,y,7,3.8,3.8,.5);M.spire('roof',[(x-1.7,y-1.7),(x+1.7,y-1.7),(x+1.7,y+1.7),(x-1.7,y+1.7)],[(1,0),(0,4.4 if e<0 else 2.)],z=7.5)
    # 桥
    M.box('stoneb',0,-49.5,-5.5,11,17.,5.56,top='pave');[M.box('dark',e*5.52,-50.5,-5.4,.06,6.,3.8) for e in(-1,1)]
    for e in(-1,1):
        for i in range(7):
            y=-42.8-i*2.2;M.box('stone',e*5.2,y,0,.6,.6,1.3,top='trim')
            if (i,e) not in((2,1),(3,1),(5,-1)):M.box('trim',e*5.2,y-1.1,.95,.4,1.7,.22,bot=True);[M.box('stone',e*5.2,y-1.1+q,0,.22,.22,.95) for q in(-.45,.1,.6)]
        for y in(-43,-54):M.tube('iron',[(e*4.2,y,0),(e*4.2,y,1.2),(e*4.2,y,1.6)],[.3,.12,.55],9,cap=True);fire(e*4.2,y,1.55,.35,.9)
    # 白骨栅栏：正文说是人的大腿骨，按真实大小看不见，这里放大了
    B_=[(-22,-2),(-25,-9),(-24.5,-17),(-19,-24.5),(-11,-28.5),(-4.6,-30)];B2=[(4.6,-10.5),(4.4,-3),(12,.6),(22,.4),(29,-4)]
    for G in(B_,B2):
        for a,b in zip(G,G[1:]):
            n=max(2,int(math.dist(a,b)/1.5));
            for i in range(n):
                if rng.random()<.1:continue
                f=i/n;x,y=a[0]+(b[0]-a[0])*f+rng.normal(0,.2),a[1]+(b[1]-a[1])*f+rng.normal(0,.2);l=rng.normal(0,.42,2);bone((x,y,-.25),(x+l[0],y+l[1],rng.uniform(2.1,3.3)),.17)
    for x,y in((-22.3,-3.4),(-19.6,-23.2),(-5.,-28.6),(12.4,2.)):skull(x,y,.02,.34)
    for x,y in((-14,-6),(-9,-17),(-17,-14)):M.tube('stone',[(x,y,-.1),(x,y,.5),(x,y,rng.uniform(1.6,3.4))],[.8,.55,.5],10,cap=True)
    M.tube('stone',[(-13,-10.6,.45),(-10.2,-11.2,.45)],.5,10,cap=True);M.tube('stone',[(-12,3,-.1),(-12,3,1.),(-12,3,1.05)],[1.5,1.5,1.2],14,cap=True);M.beam('dwood',(-13.4,3,0),(-13.4,3,2.8),.2);M.beam('dwood',(-10.6,3,0),(-10.6,3,2.8),.2);M.beam('dwood',(-13.6,3,2.7),(-10.4,3,2.7),.2);M.beam('canvas',(-12,3,1.),(-12,3,2.6),.05)
    heapwall(K,(17,3),(24,7),40,('rub','stone'),(.3,1.1),5);heapwall(K,(0,5.6),(15,4.6),46,('rub','stone','rub'),(.3,1.),3);P.heap(20,3.6,4.2,2.,m='rub')
AX0,AX1,AY0,AY1=7.,37.,-32.,-13.;ZB=-9.
def under():
    """掀开的地下：西边是散着骨头的过道，东边是祭坛。"""
    K.pit(AX0,AX1,AY0,AY1,ZB,'stoneb','soot','trim');xm=17.
    M.box('stoneb',xm,AY1-7.,ZB,.9,14,5.);M.box('trim',xm,AY1-7.,ZB+5,1.1,14.2,.3);[M.box('stoneb',x,AY1-9.4,ZB,2.4,.8,4.4,top='trim') for x in(AX0+1.4,xm-1.6)];M.beam('stoneb',(AX0,AY1-9.4,ZB+4.6),(xm,AY1-9.4,ZB+4.6),.9,.9)
    K.stairs('pave',AX0+2.2,AY0+1.,ZB,3.2,9./18,.8,18,0) if 0 else K.stairs('pave',AX0+1.7,AY1-15.6,ZB,2.6,9./20,.76,20,0)
    for x,y,r in((11.8,-18,-70),(13.6,-16.4,-100),(12.6,-20.6,-85),(14.8,-19.4,-60)):K.man(x,y,ZB,r,'cloth','dark',1.72,1.6)
    K.lie(14.2,-23.4,ZB,70,'cloth','dark');K.lie(11.8,-24.8,ZB,-30,'cloth','hair2')
    for _ in range(22):x,y=rng.uniform(AX0+3.6,xm-.8),rng.uniform(AY0+1,AY1-1);a=rng.uniform(0,PI);bone((x,y,ZB+.1),(x+.7*C(a),y+.7*S(a),ZB+.12),.06)
    [skull(rng.uniform(AX0+4,xm-1),rng.uniform(AY0+1,AY1-1),ZB+.02,.17) for _ in range(9)];[K.barrel(*q) for q in((15.6,-14,ZB),(15.8,-15.,ZB))]
    # 祭坛
    x,y=28.,-19.5;[M.box('pave',x,y,ZB+i*.4,11-i*2.2,8-i*1.7,.42,top='pave') for i in range(3)];z=ZB+1.22;M.box('trim',x,y+.6,z,5.4,1.7,1.,top='stain');M.box('stoneb',x,y+.6,z+.86,5.8,2.,.16,top='stain')
    for e in(-1,1):M.tube('cloth',[(x+e*1.6-.9,y+.6,z+1.2),(x+e*1.6,y+.6,z+1.3),(x+e*1.6+.8,y+.6,z+1.22)],[.16,.3,.14],8,cap=True)
    with M.at(x,y+.7,z+1.02):   # 山羊木雕：四肢跪伏
        M.box('dwood',0,0,0,1.1,.6,.12);M.tube('wood',[(.35,0,.36),(-.1,0,.42),(-.42,0,.42)],[.2,.24,.16],8,cap=True);M.tube('wood',[(-.4,0,.48),(-.62,0,.34),(-.78,0,.22)],[.13,.12,.07],7,cap=True);[M.tube('wood',[(-.5,e*.06,.52),(-.4,e*.18,.74),(-.2,e*.24,.7)],[.05,.04,.015],5) for e in(-1,1)];[M.beam('wood',(a,e*.18,.16),(a-.3,e*.18,.16),.1) for a in(.4,-.15) for e in(-1,1)]
    for e in(-1,1):M.tube('iron',[(x+e*3.9,y+1.2,z-.4),(x+e*3.9,y+1.2,z+.9),(x+e*3.9,y+1.2,z+1.3)],[.4,.14,.7],10,cap=True);fire(x+e*3.9,y+1.2,z+1.2,.55,2.2)
    fire(x-.0,y+1.5,z+.6,1.1,4.2)          # 骤然升高、卷向壁顶的火
    K.man(x,y-1.9,z-.4,-90,'black','black',1.9,.9);M.tube('black',[(x,y-1.9,z-.4),(x,y-1.9,z+.3),(x,y-1.9,z+.9)],[.5,.4,.26],9);M.beam('steel',(x+.3,y-2.3,z+.5),(x+.6,y-3.1,z+.9),.06,.12)
    X,Y=x-2.4,y-6.;M.tube('leather',[(X,Y,ZB),(X,Y+.1,ZB+.5),(X,Y+.24,ZB+1.)],[.42,.3,.2],8);M.rock('hair',X,Y+.32,ZB+1.2,.17,rng,(1,1,1),2);M.box('dark',X-.7,Y-.2,ZB+.02,.6,.6,.05);M.poly('stain',M.reg(9,.8,.3,X+.2,Y+.3),z=ZB+.04);M.tube('brass',[(X-1.1,Y+.7,ZB),(X-1.1,Y+.7,ZB+.4)],.16,7,cap=True);M.tube('glow',[(X-1.1,Y+.7,ZB+.1),(X-1.1,Y+.7,ZB+.32)],.17,7)
    K.man(x+2.6,y-7.2,ZB,150,'dark','dark',1.8,1.)      # 阴影里窜出来的人影
    for i in range(12):a=i/12*2*PI;M.tube('sheet',[(x+5.8*C(a),y-1+4.9*S(a)*.98,ZB),(x+5.8*C(a),y-1+4.9*S(a)*.98,ZB+.3)],.09,6,cap=True) if y-1+4.9*S(a)<AY1-.5 else None
    for i in range(5):x_=AX0+13+i*3.9;M.box('stoneb',x_,AY1-.5,ZB,1.1,1.,8.8);K.vine(x_+1.9,AY1-.1,-5,2.4,5,0) if i%2 else None
    for x_ in(20.5,35.4):M.box('dark',x_,AY1-.06,ZB+.02,1.7,.1,3.);M.beam('trim',(x_-1,AY1-.15,ZB+3.1),(x_+1,AY1-.15,ZB+3.1),.3,.4)
def main():
    keep();inside();towers();court();under()
    for a,b,w,h_,r in((-12,HY0-.15,4,9,0),(-19,4.2,4,11,0),(-9,HY1+.2,6,9,180),(9,HY1+.2,6,10,180),(HX0-.2,17,6,9,-90),(HX1+.2,18,7,9,90),(-7.4,-42.7,2.6,6,0),(-36,-12,5,4,120)):K.vine(a,b,-.2,w,h_,r)
    def tree(x,y):
        H_=rng.uniform(12,19);z=K.gz(x,y)-.3;M.tube('bark',[(x,y,z),(x+.2,y,z+H_*.5),(x,y+.3,z+H_*.95)],[H_*.024,H_*.017,.06],6)
        for i in range(5):a=i*2.4;f=.5+.1*i;L.crown(M,x+1.4*C(a),y+1.4*S(a),z+H_*f,H_*.15,H_*.2,'leaf',rng,2,i%2==0)
    ok=lambda x,y:hyp(x,y)<R-3 and hyp(x,y)>46.5 and (y>-26 or (abs(x)>27 and x<0) or rng.random()<.02) and abs(x)>12 if y<0 else hyp(x,y)<R-3 and hyp(x,y)>45 and not(abs(x)<19 and y>20)
    print('树',K.scatter(70,ok,tree,gap=3.8),'草',K.scatter(150,lambda x,y:hyp(x,y)<R-3 and not(-24<x<24 and 3<y<48) and not(AX0-2<x<AX1+2 and AY0-2<y<AY1+2) and abs(x)>6,lambda x,y:K.bush(x,y,rng.uniform(.5,1.),rng.uniform(.5,1.),'grass'),gap=1.8))
    a_,b_,c_=photo('leafy_grass',4,8,mean=(112,128,86),sat=.45,flat=.4),photo('brown_mud_02',3,6,mean=(120,112,98),sat=.3,flat=.4),photo('mossy_cobblestone',3,6,mean=(148,154,140),sat=.4,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        c=mix(g(a_,8),g(b_,6),smooth(g(n1,34)+.25*(g(n2,9)-.5),.46,.66));q=np.minimum(np.abs(X)-5,box_d(X,Y,-23,23,2,30))+(g(n1,12)-.5)*7;q=np.where(Y>32,9,q);c=mix(g(c_,6),c,smooth(q+(g(n2,5)-.5)*3,-.8,.8));q=box_d(X,Y,-16,21,0,7);return mix(c,rgb(X,(140,138,132)),(1-smooth(q+(g(n1,9)-.5)*4,0,3.4))*.45)
    K.done(col,skip=('ivy','leaf','grass','gsmoke','ember'),rad=7)
main()
