# 半成品：第 2 批，没做完，没有接进地图
"""永恒餐厅（ZX06206BA:172–227）：伊利希恩橡木街末尾的餐厅。黑色门脸、手写体招牌、橙色灯。左边留着完整门面，右边剖开：楼下大堂和吧台，楼上经理办公室。"""
import b4,town
from b4 import *
from tex import T
R=41.;K=b4.Kit(T,R,-4.,seed=6206,NT=4,step=2.);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-16.,16.,1.,18.;XC=-3.;YM=10.4;Z=.4;F2=5.2;H=10.4;TP=11.6
def rtable(x,y,z,r=.62,n=3,a0=0,who=()):
    """铺白桌布的小圆桌，一盏橙色烛灯。"""
    M.tube('white',[(x,y,z+.12),(x,y,z+.72),(x,y,z+.75)],[r*1.16,r*1.02,r],12,cap=True);M.tube('brass',[(x,y,z+.75),(x,y,z+.8)],.12,6,cap=True);M.tube('ember',[(x,y,z+.8),(x,y,z+1.05)],[.08,.05],6,cap=True)
    for i in range(n):
        a=a0+i/n*2*PI;q=r+.52;K.chair(x+q*C(a),y+q*S(a),z,math.degrees(a)-90,'red','dwood',1.)
        if i<len(who):K.man(x+q*C(a),y+q*S(a),z-.32,math.degrees(a)+180,who[i],('hair2','dark')[i%2],1.7,.8)
def pend(x,y,z,l=1.6):M.beam('iron',(x,y,z),(x,y,z+l),.04,caps=False);M.tube('brass',[(x,y,z+.12),(x,y,z-.08),(x,y,z-.24)],[.1,.34,.42],9);M.tube('ember',[(x,y,z-.24),(x,y,z-.06)],[.3,.24],8,cap=True);M.poly('ember',M.reg(8,.3,0,x,y)[::-1],z=z-.24)
def deco(x,y,z,h,w=.5,d=.35,rot=0):
    """黄铜包边的黑色壁柱。"""
    with M.at(x,y,z,rot):M.box('blk',0,-d/2,0,w,d,h);[M.box('brass',e*w*.32,-d-.02,.3,.07,.05,h-.6) for e in(-1,1)];M.box('brass',0,-d/2,h,w+.16,d+.12,.14)
def shell():
    M.box('blk',0,(Y0+Y1)/2,-.4,X1-X0+.5,Y1-Y0+.5,Z+.38);K.floor('trav',X0+.3,X1-.3,Y0+.05,Y1-.3,Z)
    # 门脸：双开门、两扇大橱窗、二楼一排竖窗，招牌横跨两层之间
    W=XC-X0;gl=dict(depth=.2,back='ember',reveal='brass',frame=('brass',.12,.09))
    O=[dict(x=W/2,z=Z,w=2.6,h=3.3,depth=.7,back='!win',uvr=L.W8(5),reveal='brass',frame=('brass',.2,.14))]+[dict(x=x,z=Z+.7,w=2.5,h=2.6,**gl) for x in(2.5,W-2.5)]+[dict(x=1.6+i*(W-3.2)/4,z=7.6,w=1.05,h=2.5,**gl) for i in range(5)]
    K.edge((X0,Y0),(XC,Y0),TP,'black',O)
    for x in(X0+.3,X0+4.4,XC-4.4,XC-.3):deco(x,Y0,0,TP+.3)
    for x in(2.5,W-2.5):[M.box('brass',X0+x+q,Y0+.22,Z+.7,.07,.06,2.6) for q in(-.42,.42)];M.box('brass',X0+x,Y0+.22,Z+2.4,2.5,.06,.07)
    for i in range(5):x=X0+1.6+i*(W-3.2)/4;[M.box('brass',x,Y0+.2,7.6+q,1.05,.06,.07) for q in(.8,1.65)]
    xs=(X0+XC)/2;M.box('blk',xs,Y0-.34,4.7,10.6,.34,2.5,bot=True);K.card('sign',xs,Y0-.53,4.76,8.0,2.36);M.box('brass',xs,Y0-.36,4.58,10.8,.44,.12,bot=True);M.box('brass',xs,Y0-.36,7.16,10.8,.44,.12,bot=True);M.box('ember',xs,Y0-.6,7.3,10,.1,.1,bot=True);M.box('ember',xs,Y0-.6,4.44,10,.1,.1,bot=True)
    M.box('blk',xs,Y0-1.2,3.95,4.6,2.4,.24,bot=True);M.box('brass',xs,Y0-2.42,3.93,4.7,.08,.3,bot=True);[M.beam('brass',(xs+e*2.1,Y0-2.3,4.1),(xs+e*2.1,Y0-.2,4.8),.05,caps=False) for e in(-1,1)];M.box('ember',xs,Y0-1.2,3.88,3.4,1.2,.08,bot=True)
    for i in range(2):M.box('stone',xs,Y0-.7-i*.42,-.1,4.4-.0*i,.9,Z+.08-i*.17)
    K.floor('red',xs-1.1,xs+1.1,Y0-6.,Y0-1.5,.05);[M.tube('brass',[(xs+e*1.4,Y0-2.-q*1.5,0),(xs+e*1.4,Y0-2.-q*1.5,1.05)],[.06,.05],6,cap=True) for e in(-1,1) for q in range(3)];[M.tube('red',[(xs+e*1.4,Y0-2.-q*1.5,.95),(xs+e*1.4,Y0-2.75-q*1.5,.72),(xs+e*1.4,Y0-3.5-q*1.5,.95)],.05,5) for e in(-1,1) for q in range(2)]
    # 两侧和背面
    sd=[dict(x=x,z=z,w=1.3,h=2.4,**gl) for x in(3.4,8.4,13.4) for z in(Z+1.1,7.3)];K.edge((X1,Y0),(X1,Y1),TP,'black',sd);K.edge((X0,Y1),(X0,Y0),TP,'black',sd)
    bk=[dict(x=x,z=7.3,w=1.3,h=2.2,**gl) for x in(4,9,14,19,24,29)]+[K.door(10,Z,1.3,2.5,'steel',5),K.door(22,Z,2.2,2.7,'steel',6)];K.edge((X1,Y1),(X0,Y1),TP,'brick',bk)
    q=[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)];M.mould('brass',[(X1,Y0),(X1,Y1),(X0,Y1),(X0,Y0),(XC,Y0)],[(0,-.5),(.3,-.35),(.3,-.1),(.12,0),(.12,.35),(-.3,.35),(-.3,0)],z=TP,closed=False)
    with M.at(X1-.3,Y1-.3,0,-90):M.panel('paper',Y1-Y0-.3,TP-.1,[dict(x=Y1-Y0-.3-(x-.0)+0,z=z,w=1.3,h=2.4,depth=.05,back='ember',reveal='brass',frame=('brass',.12,.06)) for x in(3.4,8.4,13.4) for z in(Z+1.1,7.3)],z0=Z)
    M.quad('blk',(X1-.3,Y0,TP),(X1,Y0,TP),(X1,Y1,TP),(X1-.3,Y1,TP));M.quad('blk',(X1-.3,Y0,Z),(X1,Y0,Z),(X1,Y0,TP),(X1-.3,Y0,TP))
    # 左半边的屋顶、和剖面相接的隔墙
    K.slab('conc',X0+.1,XC,Y0+.1,Y1-.1,TP-.1,.3);town.roofbits.__call__ if 0 else None
    with M.at((X0+XC)/2,(Y0+Y1)/2,TP-.1):M.box('steel',-2.6,3,0,3.4,2.4,1.6);M.tube('dark',[(-3.4,3,1.6),(-3.4,3,1.75)],.7,9,cap=True);M.tube('dark',[(-1.8,3,1.6),(-1.8,3,1.75)],.7,9,cap=True);M.box('brick',3.4,5,0,1.1,1.1,2.6,top='dark');K.pipe([(1,-2,.4),(1,4.4,.4),(3.2,4.4,.4)],.22,'steel')
    with M.at(XC,Y1-.3,0,-90):M.panel('paper',Y1-Y0-.3,H,[dict(x=13.4,z=Z,w=2.4,h=3.2,depth=.3,back='dark',reveal='dwood',frame=('dwood',.2,.1))],z0=Z)
    M.quad('blk',(XC-.3,Y0,TP),(XC,Y0,TP),(XC,Y1,TP),(XC-.3,Y1,TP)) if 0 else None;M.box('blk',XC-.15,(Y0+Y1)/2,H-.1,.34,Y1-Y0,TP-H+.12)
def bar():
    """画面 1186：弧形吧台，浅色台面深色木身，一排吧凳，身后整墙格子酒架，两盏吊灯。"""
    z=Z+.02;yb=YM-.1
    with M.at(XC+.05,yb,z):M.panel('plast',X1-XC-.35,F2-Z-.3)
    with M.at(XC,yb-.05,z):
        for x,w in((6.2,3.2),(9.6,3.2),(13.,3.2)):K.card('rack',x,-.12,.1,w,4.1);M.box('dwood',x-w/2-.08,-.1,0,.2,.34,4.4);M.box('dwood',x,-.12,4.2,w+.3,.4,.22,bot=True)
        M.box('dwood',14.72,-.1,0,.2,.34,4.4)
        for x in(3.8,16.6):M.box('trim',x,-.2,0,1.1,.5,4.5);M.box('brass',x,-.24,3.9,1.3,.6,.16);K.sconce(x,-.45,2.6)
        M.box('blk',1.6,-.06,0,1.9,.16,3.2);M.box('brass',1.6,-.1,3.2,2.2,.2,.14);K.card('pict',5.0 if 0 else 3.8,-.5,1.2 if 0 else 10,1,.7) if 0 else None
    cx=6.6;a=np.linspace(PI*1.12,PI*1.88,13);o=[(cx+5.4*C(t),yb-1.1+3.7*S(t)*.95) for t in a];inn=[(cx+4.6*C(t),yb-1.1+2.95*S(t)*.95) for t in a]
    for (p,q),(u,v) in zip(zip(o,o[1:]),zip(inn,inn[1:])):M.quad('dwood',(*p,z),(*q,z),(*q,z+1.05),(*p,z+1.05));M.quad('dwood',(*v,z),(*u,z),(*u,z+1.05),(*v,z+1.05));M.quad('white',(*p,z+1.13),(*q,z+1.13),(*v,z+1.13),(*u,z+1.13));M.quad('brass',(p[0],p[1]-.08,z+1.02),(q[0],q[1]-.08,z+1.02),(q[0],q[1]-.08,z+1.13),(p[0],p[1]-.08,z+1.13));M.quad('ember',(p[0],p[1]-.02,z+.1),(q[0],q[1]-.02,z+.1),(q[0],q[1]-.02,z+.17),(p[0],p[1]-.02,z+.17))
    for i in range(1,12,2):
        t=a[i];x,y=cx+6.05*C(t),yb-1.1+4.25*S(t)*.95;M.tube('iron',[(x,y,z),(x,y,z+.06),(x,y,z+.07)],[.24,.24,.05],8);M.tube('iron',[(x,y,z),(x,y,z+.72)],.04,5);M.tube('red',[(x,y,z+.7),(x,y,z+.82)],.22,9,cap=True)
    for x,m in((5.2,'green'),(5.45,'red'),(8.4,'brass'),(7.2,'green')):y=yb-4.15;M.tube(m,[(x,y,z+1.13),(x,y,z+1.36),(x,y,z+1.5)],[.06,.06,.02],6)
    K.man(cx+.4,yb-1.6,z,-90,'white','dark',1.78,.5);[pend(x,yb-3.1,z+3.2,1.5) for x in(4.4,8.8)];K.man(cx-2.9,yb-5.3,z,75,'navy','hair2',1.7,.6)
    town.potted(K,14.6,yb-1.2,z,'hedge','white',1.7,.7);town.potted(K,XC+.8,yb-1.,z,'hedge','white',1.7,.7)
    # 大堂：圆桌、弹琴的人（古典乐）
    rtable(.4,3.3,z,.7,3,.5,('coatw','red'));rtable(4.3,2.9,z,.62,2,.2);rtable(9.,2.9,z,.7,3,1.3,('green',));rtable(12.8,4.6,z,.7,3,2.2,('coatd','bear') if 0 else ('coatd','sheet'))
    x,y=-.9,7.2;PN=[(x-.75,y-.9),(x+.75,y-.9),(x+.75,y+.2),(x+.35,y+.9),(x-.1,y+1.25),(x-.75,y+1.3)]
    with M.at(0,0,z):town.prism(M,'blk',PN,.62,.95);M.quad('blk',(x-.75,y-.5,.98),(x-.75,y+1.3,.98),(x+.2,y+1.2,1.85),(x+.3,y-.4,1.85));M.quad('blk',(x+.3,y-.4,1.85),(x+.2,y+1.2,1.85),(x-.75,y+1.3,.98),(x-.75,y-.5,.98));M.box('white',x,y-1.02,.68,1.35,.24,.08,bot=True);[M.beam('brass',(a,b,0),(a,b,.62),.09,caps=False) for a,b in((x-.6,y-.7),(x+.6,y-.7),(x-.3,y+1.))];M.box('dwood',x,y-1.75,0,.8,.4,.48,top='red')
    K.man(x,y-1.75,z-.28,90,'coatd','hair',1.72,.9)
def office():
    """画面 1303：花墙纸、壁炉前的大书桌、橙色皮椅、书柜、蓝窗帘、留声机、大地毯。"""
    z=F2;ya,yb=YM-.4,Y1-.3;K.slab('wood',XC+.02,X1-.3,ya,yb,z,.35,'dwood');M.box('brass',(XC+X1-.3)/2,ya-.05,z-.38,X1-XC-.3,.1,.4,bot=True)
    n=X1-XC-.3
    with M.at(XC,yb,0):M.panel('paper',n,H,[dict(x=x,z=z+1.6,w=1.3,h=2.2,depth=.05,back='ember',reveal='dwood',frame=('dwood',.14,.08)) for x in(14.6,)],z0=z)
    with M.at(XC,yb,z):
        M.box('dwood',n/2,-.06,0,n,.14,1.05);M.box('dwood',n/2,-.1,1.05,n,.2,.1);M.box('dwood',n/2,-.12,H-z-.3,n,.26,.34,bot=True);[M.box('dwood',x,-.12,0,.42,.26,H-z) for x in(.2,5.2,12.4,n-.3)]
        [M.quad('teal',(x-.55,-.22,1.3),(x+.55,-.22,1.3),(x+.35,-.2,4.),(x-.35,-.2,4.)) for x in(13.7,15.5)];M.box('teal',14.6,-.24,3.9,3.1,.16,.45,bot=True)
        K.card('pict',8.8,-.12,2.4,2.3,1.5);[K.sconce(x,-.1,2.) for x in(6.9,10.7)];K.shelf(3.4,-.5,0,2.8,3.4,.6,0,'dwood',('red','teal','brass','sheet','green'),6);M.box('dwood',8.8,-.5,0,3.4,.7,1.5);M.box('dark',8.8,-.9,.1,1.6,.1,1.1);M.box('dwood',8.8,-.5,1.5,3.8,.9,.14)
    X=XC+8.8;K.card('rug',0,0,0,1,1) if 0 else M.add('!rug',[(X-3.4,ya+.5,z+.03),(X+3.4,ya+.5,z+.03),(X+3.4,yb-1.3,z+.03),(X-3.4,yb-1.3,z+.03)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    K.desk(X,yb-2.9,z,3.3,1.3,0,'dwood');K.sofa(X,yb-1.7,z,0,1.2,'leather');M.box('leather',X,yb-1.35,z+.5,1.,.2,1.1);M.tube('brass',[(X+1.1,yb-2.8,z+.82),(X+1.1,yb-2.8,z+1.2)],.06,6);M.tube('ember',[(X+1.1,yb-2.8,z+1.15),(X+1.1,yb-2.8,z+1.5)],[.26,.14],8,cap=True);M.box('blk',X+.4,yb-2.9,z+.82,.34,.26,.16);M.box('sheet',X-.7,yb-2.95,z+.82,.5,.36,.04)
    K.card('cam',X-3.1,ya+2.3,z+1.35,2.6,1.3);K.man(X-1.9,ya+1.5,z,140,'coatw','dark',1.62,.9);K.man(X-4.4,ya+1.2,z,40,'sheet','hair2',1.8,.2);K.man(X+1.4,ya+1.5,z,175,'brass','hair2',1.68,.9)   # 探员和擦汗的经理，六格监控
    x,y=X1-1.6,yb-3.4;M.box('dwood',x,y,z,1.6,1.,.9);M.box('wood',x,y,z+.9,.6,.6,.22);M.tube('brass',[(x+.1,y+.1,z+1.12),(x+.15,y+.1,z+1.5),(x-.05,y-.1,z+1.75),(x-.35,y-.3,z+1.9)],[.03,.06,.14,.4],9);K.table(X+4.6,ya+1.1,z,1.,.6,'dwood');K.chair(X+4.6,ya+2.,z,0,'red')
    K.rail([(XC+.1,ya+.05,z),(X1-.4,ya+.05,z)],'brass',.9,1.4,.05);[M.beam('brass',(x,ya+.05,z),(x,ya+.05,z+.9),.035,caps=False) for x in np.arange(XC+.4,X1-.4,.36)]
def street():
    xs=(X0+XC)/2;K.man(xs-1.4,Y0-1.7,Z*.5,-60,'coatd','dark',1.8,.7);K.man(xs-.2,Y0-4.4,.05,100,'bear','hair',1.58,.2);K.man(xs+.9,Y0-4.9,.05,95,'sheet','hair2',1.8,.2)
    for a in((-27.6,7,0,13,12,2,'brick2'),(-30,-12,90,11,9,2,'brick'),(27.6,7.5,0,13,12,3,'brick'),(29.6,-11.6,-90,12,9.5,2,'brick2'),(-12.5,31,180,14,9,3,'brick2'),(4.5,32.2,180,13,9,3,'brick')):L.block(M,rng,a[0],a[1],0,a[2],a[3],a[4],a[5],a[6],'trim','roof','stone',2.4,down=.4)
    for x,y in((-10.6,-19.5),(-10.6,-27.5),(10.6,-11.5),(10.6,-19.5),(10.6,-27.5),(-20.6,-26),(20.6,-26),(-21,21.5),(20.5,22)):K.tree(x,y,rng.uniform(5.6,6.8),'leaf',7,.38);M.mould('stone',M.reg(4,1.5,PI/4,x,y),[(0,0),(.16,0),(.16,.28),(0,.28)])
    for x,y in((-8.6,-14.5),(8.6,-14.5),(-8.6,-24),(8.6,-24),(-20,-3.4),(20,-3.4)):K.streetlamp(x,y,5.)
    P.car(-4.6,-20,90,'navy',burnt=False);P.car(4.8,-26,-90,'blk',burnt=False);P.car(14.,-5.4,8,'red',burnt=False);[town.bench(K,x,y,r,'wood') for x,y,r in((9.4,-6.2,180),(-20.5,-6.4,180))]
    for x,y,a,w,c in((-27.6,1.,0,12,'red'),(-25.5,-12,90,10,'green'),(27.6,1.5,0,12,'navy'),(24.85,-11.6,-90,11,'red')):   # 邻居的店面
        with M.at(x,y,0,a):
            M.box('blk',0,-.12,0,w,.3,3.7);M.box('brass',0,-.2,3.6,w+.2,.5,.18)
            for i in range(4):u=-w/2+w*(i+.5)/4;M.box('ember' if i!=2 else 'dwood',u,-.3,.6 if i!=2 else .05,w/4-.6,.06,2.3 if i!=2 else 2.8);[M.box('brass',u+q,-.34,.6,.06,.06,2.3) for q in(-.5,.5)] if i!=2 else M.box('brass',u+.4,-.36,1.2,.06,.08,.4)
            for i in range(6):M.quad(c if i%2 else 'sheet',(-w/2+i*w/6,-1.7,2.75),(-w/2+(i+1)*w/6,-1.7,2.75),(-w/2+(i+1)*w/6,-.2,3.5),(-w/2+i*w/6,-.2,3.5));M.quad(c if i%2 else 'sheet',(-w/2+i*w/6,-1.7,2.5),(-w/2+(i+1)*w/6,-1.7,2.5),(-w/2+(i+1)*w/6,-1.7,2.75),(-w/2+i*w/6,-1.7,2.75))
    for x,y in((-7.6,-11),(7.6,-15.6),(-7.7,-22.6),(7.7,-32)):M.tube('red' if x<0 else 'iron',[(x,y,0),(x,y,.7),(x,y,.85)],[.2,.2,.08],7);M.box('blk',x*1.12,y-2.4,0,.6,.6,1.05,top='iron')
    for x in(-12,-6.4):M.box('blk',x,21.2,0,1.9,1.1,1.2,top='green');
    [K.crate(x,20.6,0,.8) for x in(5,6.1)];K.streetlamp(0,22.6,4.6);town.crowd(K,[(-9,-23),(8.8,-12.6),(14,-4.),(-22,-4.6)],['green','sheet','coatb','coatr'])
    [town.potted(K,x,Y0-.75,.02,'hedge','blk',1.5,.6) for x in(X0+.9,X0+4.4,XC-4.4,XC-.7)]
def main():
    shell();bar();office();street()
    cb,pv,gr=photo('cobblestone_floor_08',3,6,mean=(128,124,124),sat=.15,flat=.4),photo('concrete_floor_worn_001',3,6,mean=(186,180,172),sat=.2,flat=.4),photo('leafy_grass',4,8,mean=(92,104,74),sat=.4,flat=.5);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        rd=np.minimum(np.abs(X)-6.8,1e9);end=hyp(X,Y+8)-10.4;q=np.minimum(np.maximum(rd,Y+8),end);q=np.minimum(q,np.maximum(np.abs(Y-23.4)-2.,np.abs(X)-38));c=g(pv,6)*np.where((np.minimum(X%1.5,Y%1.5)<.05),.72,1)[...,None];c=mix(g(cb,6),c,smooth(q,-.05,.1));c=mix(c,rgb(X,(214,208,198)),(1-smooth(np.abs(q-.16),.12,.2))*.9);return mix(c,c*.72,smooth(g(n2,9),.6,.8)*(q<0)*.6)
    K.done(col,skip=('leaf','hedge'),rad=6)
main()
