# 半成品：第 2 批，没做完，没有接进地图
"""流浪者宅邸（HG16802BA:59、87–106，HG16804BA:81–130，HG16806BA:18）：克索斯收容外来者的集体建筑。投影关掉以后只是一座危墙，人们盘踞在上面。
做成一堵往前歪的旧石墙，木头和铁皮的小屋挂在墙上；底层照画面 731 剖开：长桌、折叠椅、粗管子、小灯串。"""
import b4
from b4 import *
from kz import *
from tex import T
R=42.;n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),80)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);return (n0(x,y)-.4)*2.2*smooth(hyp(x,y),27,40)
K=b4.Kit(T,R,-4.,seed=16806,h=h,NT=4,step=1.8);M,rng,P=K.M,K.rng,K.P
WY=9.;LEAN=.085            # 墙脚 y，墙往南歪：每高一米前倾这么多
wy=lambda z:WY-LEAN*z
SH=np.array([[1,0,0,0],[0,1,-LEAN,WY],[0,0,1,0],[0,0,0,1.]])
def wall():
    pts=[(0,3.),(1.6,4.2),(1.7,7.4),(4,8.8),(4.1,12.6),(7,14.2),(7.1,17.4),(9.6,18.6),(12,18.2),(12.2,20.4),(15,21.2),(18,20.2),(18.2,18.4),(22,18.8),(22.2,15.),(25,13.6),(25.2,10.2),(28,9.),(28.2,5.8),(31,4.6),(31.2,2.2),(34,1.)]
    ar=lambda x,z,w=1.7,h_=3.,k=None:dict(x=x,z=z,w=w,h=h_,arch='round',n=8,reveal='trim',frame=('trim',.22,.12),**(dict(back='!win',uvr=L.W8(k)) if k is not None else {}))
    with M.at(mat=SH):
        rwall(K,(-17,0),(17,0),'stone',pts=pts,t=1.5,inner='brick',cap='rub',z0=-1.,opens=[ar(5.6,6.2),ar(9.6,11.6),ar(14.6,14.6,2.2,3.8),ar(19.6,11.4),ar(24,6.4),ar(9.8,5.8,1.7,3.,3),ar(19.8,5.8,1.7,3.,4),ar(28,3.2,1.5,2.6)])
        for z,a,b in((5.1,-15.,14.),(10.6,-12.6,8.),(17.,-9.6,4.8)):M.box('trim',(a+b)/2,-.15,z,b-a,.34,.42,bot=True)
        # 墙后面还挂着一截楼板和断梁
        for z,a,b in((5.2,-13,9),(10.8,-9,5)):M.box('wood',(a+b)/2,2.9,z,b-a,2.9,.25,bot=True);[M.beam('dwood',(x,1.5,z-.2),(x,4.6+rng.uniform(0,.8),z-.2),.26) for x in np.arange(a+.6,b,2.4)]
        [K.vine(x,-.05,z,w,h_,0) for x,z,w,h_ in((-14.4,0,3,6),(14.6,0,3.2,5))];[K.vine(x,1.6,z,w,h_,180) for x,z,w,h_ in((-6,0,6,12),(7,0,5,9),(-12,0,4,7))]
    # 裂缝和撑墙的木头
    for x,z in((-13,8.6),(-8.6,13),(8.6,13.4),(12.4,8.4)):
        M.beam('dwood',(x,wy(z)-.1,z),(x+rng.uniform(-.8,.8),-3.6-z*.12,0),.42,.42);M.box('rub',x,-3.9-z*.12,-.3,1.4,1.4,.7,rot=20)
    for x,z in((-11,9.4),(0,14),(9,9.8)):M.beam('dwood',(x,wy(z)+1.6,z),(x,wy(z)+9,0),.36,.36);M.beam('dwood',(x,wy(z*.5)+1.6,z*.5),(x,wy(z)+5.2,z*.5),.24)
def shack(x,z,w,d,hh,m,r='corr',lit=False,rot=0,door=True):
    """挂在墙面上的小屋：地台、托梁、斜撑、斜顶、门窗。z 是地板高。"""
    y0=wy(z)-.05
    with M.at(x,y0,z,rot):
        M.box('wood',0,-d/2-.4,-.16,w+.7,d+1.7,.16,bot=True)
        for e in(-1,1):M.beam('dwood',(e*w*.42,.6,-.3),(e*w*.42,-d-1.1,-.3),.24);M.beam('dwood',(e*w*.42,.3,-d*.9-.6),(e*w*.42,-d*.85,-.36),.2)
        q=[(-w/2,-d),(w/2,-d),(w/2,.5),(-w/2,.5)];kk=lambda:L.W8(4 if rng.random()<.6 else 1);o=[dict(x=w*.72,z=.9,w=.95,h=1.,depth=.1,back='!win',uvr=kk(),reveal='trim',frame=('dwood',.09,.05),sill=('dwood',.06,.06,.1))]
        if door:o.append(dict(x=w*.27,z=.02,w=.9,h=1.95,depth=.08,back='!win',uvr=L.W8(5),reveal='dwood',frame=('dwood',.1,.05)))
        M.walls(m,q,hh,{0:o,1:[dict(o[0],x=d*.5,uvr=kk())],3:[dict(o[0],x=d*.5,uvr=kk())]},z0=0);M.add(r,[(-w/2-.35,-d-.6,hh-.05),(w/2+.35,-d-.6,hh-.05),(w/2+.35,.7,hh+.8),(-w/2-.35,.7,hh+.8)],[(0,0),(w,0),(w,d+1),(0,d+1)],[(0,1,2,3)]);M.box('dwood',0,-d-.58,hh-.2,w+.7,.08,.16)
        for e in(-1,1):M.add(m,[(e*w/2,-d,hh),(e*w/2,.5,hh),(e*w/2,.5,hh+.72)],[(0,0),(d,0),(d,.7)],[(0,1,2)]);M.box('dwood',e*w/2,-d,0,.13,.13,hh)
        K.rail([(-w/2-.3,-d-1.15,0),(w/2+.3,-d-1.15,0)],'dwood',.85,1.1,.06);[M.box('rust',rng.uniform(-w*.3,w*.3),rng.uniform(-d*.6,-.4),hh+.42,.5,.35,.2,rot=rng.uniform(0,90)) for _ in range(2)]
    return y0
def ladder(x,y0,z0,y1,z1,w=.6):
    n=int(math.dist((y0,z0),(y1,z1))/.38)
    for e in(-1,1):M.beam('drift',(x+e*w/2,y0,z0),(x+e*w/2,y1,z1+.7),.09)
    for i in range(1,n+1):f=i/n;M.beam('drift',(x-w/2,y0+(y1-y0)*f,z0+(z1-z0)*f),(x+w/2,y0+(y1-y0)*f,z0+(z1-z0)*f),.06,caps=False)
def upper():
    S_=[(-11.6,6.,3.8,2.7,2.4,'drift','corr'),(-6.4,6.6,4.2,3.,2.5,'wood','corrb'),(-.4,6.2,4.6,2.8,2.6,'plast','roof'),(5.6,6.8,4.,2.9,2.4,'corr','canvas'),(10.8,6.,3.6,2.6,2.3,'drift','corr'),(-6.8,11.4,3.8,2.6,2.3,'corrb','corr'),(-1.4,11.8,4.2,2.8,2.4,'wood','canvas'),(4.4,11.6,3.8,2.6,2.4,'drift','corrb'),(-2.8,16.9,3.4,2.4,2.2,'corr','corr'),(2.4,16.6,3.2,2.3,2.2,'wood','corrb')]
    for i,(x,z,w,d,hh,m,r) in enumerate(S_):shack(x,z,w,d,hh,m,r,rot=rng.normal(0,1.6))
    for x,a,b,za,zb in((-9.1,-4.4,None,.1,6.),(-9.2,None,None,6.2,11.4),(1.4,None,None,6.4,11.8),(-4.7,None,None,11.6,16.9),(8.1,-4.6,None,.1,6.6)):
        ya=a if a is not None else wy(za)-4.3;yb=wy(zb)-3.5;ladder(x,ya,za,yb,zb)
    # 走道、栏杆、站在上面的人
    for x0,x1,z in((-9.8,-8.4,6.2),(-3.9,-2.8,6.3),(2.1,3.4,6.4),(7.8,8.9,6.3),(-4.8,-3.6,11.5),(.9,2.4,11.6)):y=wy(z)-2.6;M.box('wood',(x0+x1)/2,y,z-.14,x1-x0+.8,1.1,.12,bot=True,rot=rng.normal(0,3));K.rail([(x0-.3,y-.55,z),(x1+.3,y-.55,z)],'drift',.8,1.1,.05)
    for x,z,d,r,c in((-12.4,6.02,3.3,-80,'teal'),(-5.4,6.62,3.6,-95,'sheet'),(1.2,6.22,3.4,-110,'green'),(6.6,6.82,3.5,-70,'coatd'),(-7.8,11.42,3.2,-90,'sheet'),(-.4,11.82,3.4,-120,'coatb'),(5.,11.62,3.2,-60,'teal'),(-3.6,16.92,3.,-90,'green'),(3.,16.62,2.9,-90,'sheet')):K.man(x,wy(z)-d,z,r,c,('hair2','dark','hair')[int(rng.integers(3))],1.68,.4)
    [K.man(x,wy(z)+.5,z-.35,-90,c,'hair2',1.66,.9) for x,z,c in((4.2,18.8,'coatd'),(-11.2,14.2-.0,'sheet'))]      # 坐在墙头上
    # 晾衣绳、小灯串、管子
    for a,b,n in(((-12,wy(9)-3.6,9.4),(-5,wy(11)-3.4,10.6),6),((2,wy(10)-3.5,10),(10.6,wy(9)-3.4,9),7),((-3.6,wy(15)-3.,15.4),(5.,wy(15)-3,15),6)):
        P.cable(a,b,.12,6,.04)
        for i in range(1,n):f=i/n;c=np.array(a)*(1-f)+np.array(b)*f;M.quad(('sheet','teal','red','navy','white')[i%5],c+[-.28,0,-1.15],c+[.28,0,-1.15],c+[.28,0,-.35],c+[-.28,0,-.35])
    for a,b in(((-13,wy(6)-3.8,8.2),(12.6,wy(6)-3.8,8.6)),((-8.6,wy(12)-3.6,14),(6.4,wy(12)-3.6,14.2))):
        P.cable(a,b,.05,10,.03);[M.rock('sun',a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f-.2*4*f*(1-f)*1.2,.09,rng) for f in np.linspace(.03,.97,26)]
    K.pipe([(-15.2,wy(2)-.6,0),(-15.2,wy(5)-.6,5.),(-13.6,wy(8)-.4,8.4)],.3,'rust',8,3);K.pipe([(13.4,wy(1)-.5,.2),(13.2,wy(6)-.5,5.4),(12.8,wy(9)-.4,9.)],.24,'steel',8,3);M.tube('steel',[(8.6,wy(17)+.7,16.4),(8.6,wy(17)+.7,18.4),(8.6,wy(17)+.7,18.7)],[1.,1.,.3],12)
def hall():
    """底层的大屋，南面剖开（画面 731）。"""
    x0,x1,y0,y1=-7.6,7.6,-1.6,8.4;z=.75;H=3.9;M.box('stone',0,(y0+y1)/2,-.8,x1-x0+.8,y1-y0+.6,.8+z-.03);K.floor('floor',x0,x1,y0,y1,z)
    K.room(x0,x1,y0,y1,z,H,'plast',None,[dict(x=11.6,z=1.1,w=1.3,h=1.6,depth=.1,back='lit',reveal='dwood',frame=('dwood',.1,.05)),dict(x=6.,z=1.1,w=1.3,h=1.6,depth=.1,back='lit',reveal='dwood',frame=('dwood',.1,.05))],[K.door(3.,.02,1.5,2.5,'dwood',5)],[dict(x=5.2,z=1.,w=1.6,h=1.7,depth=.1,back='lit',reveal='dwood',frame=('dwood',.1,.05))])
    q=[(x0-.3,y0),(x0-.3,y1)];K.edge((x0-.25,y1),(x0-.25,y0),H+z,'drift',[dict(x=7.,z=z+.02,w=1.6,h=2.6,depth=.06,back='!win',uvr=L.W8(5),reveal='dwood',frame=('dwood',.16,.07))],z0=-.6);K.edge((x1+.25,y0),(x1+.25,y1),H+z,'corr',[dict(x=4.8,z=z+1.,w=1.6,h=1.7,depth=.1,back='!win',uvr=L.W8(4),reveal='dwood',frame=('dwood',.1,.05))],z0=-.6)
    for x in(x0-.12,x1+.12):M.quad('dwood',(x-.14,y0,0),(x+.14,y0,0),(x+.14,y0,H+z),(x-.14,y0,H+z));M.quad('dwood',(x-.14,y0,H+z),(x+.14,y0,H+z),(x+.14,y1,H+z),(x-.14,y1,H+z))
    # 帆布顶只铺后半，前面露出屋架
    for i in range(5):x=x0+.2+i*(x1-x0-.4)/4;M.beam('dwood',(x,y0,z+H),(x,y1,z+H+.5),.2,.26);M.box('dwood',x,y0+.1,z,.2,.2,H) if i in(0,4) else None
    M.beam('dwood',(x0,y0+.05,z+H),(x1,y0+.05,z+H),.24,.3);M.quad('canvas',(x0-.4,5.2,z+H+.42),(x1+.4,5.2,z+H+.42),(x1+.4,y1,z+H+.72),(x0-.4,y1,z+H+.72))
    for x,r_,m in((-6.4,.34,'steel'),(6.2,.42,'steel'),(6.9,.2,'rust')):
        p=[(x,y1-.4,z),(x,y1-.4,z+2.4),(x*.86,y1-1.4,z+3.3),(x*.6,2.4,z+3.35),(x*.75,y0+.6,z+3.2)] if m=='steel' else [(x,y1-.4,z),(x,y1-.4,z+3.6)];M.tube(m,p,r_,10);[M.tube('iron',[np.array(p[2])*(1-f)+np.array(p[3])*f-[0,.06,0],np.array(p[2])*(1-f)+np.array(p[3])*f+[0,.06,0]],r_*1.12,10) for f in(0,.25,.5,.75,1)] if m=='steel' else None
    for k,(a,b) in enumerate((((x0,1.,z+3.5),(x1,2.2,z+3.4)),((x0,4.,z+3.5),(x1,3.2,z+3.5)))):P.cable(a,b,.1,8,.03);[M.rock('sun',a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f-.4*f*(1-f)*1.1,.065,rng) for f in np.linspace(.04,.96,20)]
    M.beam('iron',(-.4,2.6,z+H+.2),(-.4,2.6,z+2.95),.03);M.tube('iron',[(-.4,2.6,z+2.95),(-.4,2.6,z+2.7)],[.08,.42],12);M.rock('sun',-.4,2.6,z+2.68,.16,rng,(1,1,1),2)
    zf=z+.02;[K.table(-3.+i*2.5,2.4+.08*(i%2),zf,2.44,1.35,'wood') for i in range(3)];t=zf+.76
    M.tube('steel',[(-.6,2.6,t),(-.6,2.6,t+.42)],[.3,.3],14,cap=True);M.tube('steel',[(-.6,2.6,t+.42),(-.6,2.6,t+.5)],[.32,.05],14);M.tube('iron',[(1.6,2.3,t),(1.6,2.3,t+.3)],[.24,.26],12,cap=True);M.tube('brass',[(-2.4,2.5,t),(-2.4,2.5,t+.12),(-2.4,2.5,t+.34)],[.14,.16,.08],10,cap=True)     # 咖啡壶
    for i in range(9):x,y=-3.8+i*.86,2.4+rng.choice((-.38,.4));M.tube('white',[(x,y,t),(x,y,t+.03)],[.13,.17],10,cap=True) if i%3 else M.tube('sheet',[(x,y,t),(x,y,t+.13)],[.05,.06],8,cap=True)
    for i,(x,y,r) in enumerate(((-4.1,1.05,-6),(-2.8,1.,12),(-1.3,.95,0),(.4,1.,-10),(1.8,1.,8),(-3.6,3.9,176),(-.2,3.95,190),(1.4,3.9,172),(3.4,2.5,95))):K.chair(x,y,zf,r+180 if y<2 else r+180 if 0 else r,('steel','teal','wood')[i%3],'iron')
    # 裹着毯子、帽子盖住脸的卡列尼娜；忙着吃的卡卡；倒咖啡的指挥官；趴在肩上的两只小东西
    a=(3.35,2.5);K.man(*a,zf-.35,178,'canvas','sun' if 0 else 'kare',1.62,.8);M.tube('canvas',[(*a,zf+.3),(*a,zf+.7),(*a,zf+1.05)],[.46,.4,.22],9);M.tube('kare',[(a[0]-.08,a[1],zf+1.12),(a[0]-.1,a[1],zf+1.34),(a[0]-.1,a[1],zf+1.44)],[.24,.2,.08],9,cap=True)
    for e,m in((-1,'fur'),(1,'sea')):M.rock(m,a[0],a[1]+e*.34,zf+1.22,.12,rng,(1,1,1.1),2);[M.beam('dwood',(a[0],a[1]-.34+q*.06,zf+1.32),(a[0],a[1]-.34+q*.16,zf+1.5),.025) for q in(-1,1)] if e<0 else M.rock('white',a[0]-.02,a[1]+.34,zf+1.36,.05,rng)
    K.man(-1.3,1.05,zf-.33,85,'lab','hair2',1.55,1.2);M.box('fur',-1.25,1.7,t,.2,.14,.09);K.man(-2.5,3.7,zf,-90,'coatd','hair2',1.78,1.)
    K.bed(-6.3,1.4,zf,0,'iron','sheet','green',2.,1.,False);[M.quad('wood',(5.6,.1+i*.3,zf+.02),(6.9,.1+i*.3+.0,zf+1.3),(6.9,.32+i*.3,zf+1.3),(5.6,.32+i*.3,zf+.02)) for i in range(5)];K.shelf(-3.2,y1-.45,zf,2.4,2.2,.5,0,'dwood',('red','teal','sheet','brass'),4);K.shelf(3.8,y1-.45,zf,2.6,2.,.5,0,'iron',('canvas','sheet','navy'),3);M.tube('iron',[(1.2,y1-.9,zf),(1.2,y1-.9,zf+1.)],[.42,.36],10,cap=True);M.box('ember2' if 0 else 'lit',1.2,y1-1.28,zf+.25,.3,.08,.25);K.pipe([(1.2,y1-.9,zf+1),(1.2,y1-.9,z+H+1.4)],.1,'iron',7);[K.crate(x,y,zf,.7) for x,y in((6.6,6.6),(5.8,7.2),(-6.8,4.6))];[K.barrel(-6.9,y,zf,.3,.85) for y in(6.4,5.7)]
def door_scene():
    """门口：台阶下，被丢出来的卡卡，提着长柄镰刀追出来的圣歌团（HG16802BA:89–106）。"""
    x=-8.2;[M.box('stone',x-1.2-i*.5,.4,-.4,.52,3.2,.4+.75*(4-i)/4.) for i in range(4)]
    K.lie(-12.4,-.6,.0,160,'lab','hair2',1.55)
    for a,b,r in((-10.9,1.4,215),(-9.9,-.8,200),(-9.3,1.6,205)):
        z=0. if a<-10.7 else .35;K.man(a,b,z,r,'priest','priest2',1.86,.9);M.tube('priest',[(a,b,z),(a,b,z+.6),(a,b,z+1.1)],[.42,.3,.2],8);M.tube('priest2',[(a,b,z+1.5),(a,b,z+1.8),(a,b,z+2.2)],[.2,.17,.03],7);p=np.array([a-.4,b-.3]);M.beam('dwood',(*p,z),(p[0]-.1,p[1],z+2.7),.06);V=[(p[0]-.1-.95*S(k*1.5),p[1],z+2.7+.25*C(k*1.5)-.55*k) for k in np.linspace(0,1,5)];[M.quad('steel',u,v,(v[0]+.04,v[1],v[2]-.16*(1-k*.2)),(u[0]+.04,u[1],u[2]-.16*(1-k*.2))) for k,(u,v) in enumerate(zip(V,V[1:]))]
    K.man(-13.9,-2.2,None,25,'kare','sun' if 0 else 'brass',1.6,.5);K.man(-15.1,-3.2,None,30,'coatd','hair2',1.78,.3);M.rock('fur',-12.6,.6,1.7,.15,rng,(1,1,1.1),2);M.tube('red',[(-12.45,.45,1.5),(-12.45,.45,1.66)],.1,8,cap=True);M.rock('sea',-13.2,.9,2.1,.16,rng,(1.3,.8,1),2)
def street():
    """墙四周是投影底下的残垣断壁（HG16806BA:16），几截中世纪样子的街。"""
    for a,b,hs,o in(((-34,-6),(-22,-10),(4.6,5.4,3.,1.4),1),((-37,6),(-28,14),(2,4.6,5.6,3.6),1),((-26,20),(-12,25),(5,6.4,3,1.2),1),((4,26),(18,22),(1.4,4.6,6.2,5.),1),((24,15),(35,6),(5.4,3.,4.6,1.6),1),((36,-4),(27,-14),(1.2,3.4,2.2,4.4),1)):
        l=math.dist(a,b);rwall(K,a,b,'stone',pts=jag(rng,l,hs,1.1,.45),t=.9,inner='brick',cap='rub',z0=-1.2,opens=[dict(x=l*q,z=.9 if i else .0,w=1.3 if i else 1.8,h=1.9 if i else 2.8,arch='round',n=8,reveal='trim',frame=('trim',.18,.08)) for i,q in enumerate((.22,.5))]);m=((a[0]+b[0])/2,(a[1]+b[1])/2);P.heap(m[0]*.92,m[1]*.92,2.6,1.1,m='rub');heapwall(K,(a[0]*.95,a[1]*.95),(b[0]*.95,b[1]*.95),16,('rub','stone'),(.3,.8),2.6)
    for x,y,r,w,d,hh in((-24,-22,30,7,5.4,4.6),(20,-24,-26,7.4,5.6,5.)):
        z=K.gz(x,y)
        with M.at(x,y,z,r):
            q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
            for i,hs in enumerate(((1.2,2.6,1.),(2.,hh,hh),(hh,hh+.8,hh-1),(hh-1,3.,1.4))):a,b=q[i],q[(i+1)%4];l=math.dist(a,b);rwall(K,a,b,'brick',pts=jag(rng,l,hs,1.,.35),t=.6,inner='plast',cap='rub',z0=-1.,opens=[dict(x=l*.5,z=0 if i==0 else 1.,w=1.3,h=2.2 if i==0 else 1.7,arch='round',n=6,reveal='trim',frame=('trim',.14,.06))])
            P.heap(0,0,2.2,.9,z=.0,m='rub');M.beam('dwood',(-w*.3,-1,.3),(w*.3,d*.45,hh-.4),.26)
    for x,y in((-17,-9),(16.4,-7.6),(-6,-19),(9,-20)):
        z=K.gz(x,y);M.tube('iron',[(x,y,z),(x,y,z+.5),(x,y,z+3.7)],[.2,.1,.07],6);M.beam('iron',(x,y,z+3.6),(x+.7,y,z+3.6),.07);M.tube('glowg',[(x+.7,y,z+3.0),(x+.7,y,z+3.4)],[.14,.2],6,cap=True);M.tube('iron',[(x+.7,y,z+3.4),(x+.7,y,z+3.62)],[.24,.04],6)      # 幽绿的灯：“森然鬼火”
    M.tube('iron',[(9.6,-6.4,0),(9.6,-6.4,.9)],[.4,.46],10);flame(K,9.6,-6.4,.7,.95,1.2);[K.man(x,y,-.42 if s_ else 0,r,c,'hair2',1.7,.7) for x,y,r,c,s_ in((11.,-6.8,170,'sheet',1),(8.6,-7.6,55,'teal',1),(10.2,-5.,-80,'coatd',0))];[M.box('dwood',x,y,0,.6,.5,.4) for x,y in((11.1,-6.8),(8.5,-7.7))]
    [K.crate(x,y,0,.8) for x,y in((12.6,-1.6),(13.4,-.8),(12.9,.4),(-16.4,2.4))];[K.barrel(x,y,0,.34,.95) for x,y in((14.2,.8),(-16.6,3.8))];P.rubble(0,-10,22,70,m=('rub','stone'),size=(.12,.4))
    with M.at(4.6,-8.8,0,18):M.box('wood',0,0,.7,2.4,1.2,.1,bot=True);[M.tube('dwood',[(-.4,e*.7,.55),(-.4,e*.78,.55)],.55,12,cap=True) for e in(-1,1)];[M.beam('wood',(1.1,e*.45,.74),(2.8,e*.4,.3),.07) for e in(-1,1)];[M.box(c,a,b,.8,.7,.5,.4) for c,a,b in(('canvas',-.6,.1),('sheet',.4,-.2),('teal',.3,.35))]
def main():
    wall();upper();hall();door_scene();street()
    print('草',K.scatter(90,lambda x,y:hyp(x,y)<R-2.5 and not(-19<x<18 and -8<y<18) and abs(y+15+.1*x)>2.6,lambda x,y:K.bush(x,y,rng.uniform(.4,.9),rng.uniform(.4,.8),'grass'),gap=1.8))
    a_,b_,c_=photo('cobblestone_floor_08',3,6,mean=(168,164,160),sat=.2,flat=.4),photo('brown_mud_02',3,6,mean=(142,132,120),sat=.3,flat=.4),photo('sparse_grass',4,8,mean=(122,128,102),sat=.35,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        c=mix(g(a_,6),g(b_,6),smooth(g(n1,20)+.3*(g(n2,6)-.5),.5,.68)*.85);q=hyp(X,Y)-28+(g(n1,16)-.5)*14;q=np.where(np.abs(Y+15+.1*X)<3.4,-3,q);return mix(c,g(c_,8),smooth(q,-1,3))
    K.done(col,skip=('ivy','grass','ember','sun'),rad=6)
main()
