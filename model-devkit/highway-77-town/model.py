# 半成品：第 2 批，没做完，没有接进地图
"""七十七号公路上的小镇（HD02208BA:5–32、HD02217BA:0–29）：荒原公路边的镇子。夜里“胡子”支起银幕放黑白电影，镇民、诺克提和 21 号坐在幕布前，薇拉站在稍远的电影机旁。镇子正当中立着一块牌子，三头犬的车停在路上。"""
import b4
from b4 import *
from bx import *
from tex import T
R=62.
n0,n1_=st.noise(fbm(px=512,seed=81,lo=2,hi=20,beta=1.8),130),st.noise(fbm(px=512,seed=82,lo=4,hi=60,beta=1.5),40)
ROAD=L.spline([(-61,-34),(-42,-31),(-20,-27),(4,-25),(28,-27),(48,-34),(58,-40)],70);rdm=st.sampler(L.line_map(ROAD,R,700)[0],R)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);d=rdm(x,y);q=hyp(x,y-2);return ((n0(x,y)-.38)*8*smooth(q,38,58)+(n1_(x,y)-.5)*.7*smooth(q,16,34))*smooth(d,4.5,11)+.16*(1-smooth(d,4.2,5.6))
K=b4.Kit(T,R,-6.,seed=2208,h=h,NT=4,step=2.5);M,rng,P=K.M,K.rng,K.P;OC=[]
def house(x,y,w,d,H,r,m,**o):OC.append((x,y,w*.7));return hut(K,x,y,w,d,H,r,m,**o)
def adobe(x,y,w,d,H,r,dome=False):
    """土坯平房：厚墙、女儿墙、伸出来的檩条、水缸。"""
    z=K.gz(x,y);OC.append((x,y,w*.7));q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    with M.at(x,y,z,r):
        O={0:[dict(x=w*.5,z=.05,w=1.2,h=2.2,depth=.3,back='!win',uvr=L.W8(5),reveal='dwood',frame=('dwood',.13,.06)),dict(x=w*.2,z=1.1,w=.9,h=.95,depth=.3,back='lamp2',reveal='mud',frame=('dwood',.09,.05)),dict(x=w*.8,z=1.1,w=.9,h=.95,depth=.3,back='!win',uvr=L.W8(1),reveal='mud',frame=('dwood',.09,.05))],1:[dict(x=d*.5,z=1.1,w=.9,h=.9,depth=.3,back='!win',uvr=L.W8(3),reveal='mud')],2:[dict(x=w*.3,z=1.2,w=.9,h=.8,depth=.3,back='!win',uvr=L.W8(3),reveal='mud')],3:[dict(x=d*.5,z=1.1,w=.9,h=.9,depth=.3,back='!win',uvr=L.W8(3),reveal='mud')]}
        M.walls('mud',q,H,O,z0=-1.);K.floor('mud',-w/2,w/2,-d/2,d/2,H-.45);M.mould('mud',q,[(0,-.05),(.07,.0),(.05,.22),(-.3,.2),(-.32,-.5)],z=H);[M.beam('dwood',(u,-d/2-.45,H-.72),(u,-d/2+.1,H-.72),.17) for u in np.arange(-w/2+.6,w/2-.3,1.05)]
        M.box('mud',-w/2-.55,-d*.1,-.3,1.1,d*.55,1.2,taper=.94);M.tube('mud',[(w/2+.5,-d/2+.6,0),(w/2+.5,-d/2+.6,.4),(w/2+.5,-d/2+.6,.75),(w/2+.5,-d/2+.6,.9)],[.24,.4,.32,.22],10);[M.beam('dwood',(w*.36+e*.22,-d/2-.9,0),(w*.36+e*.22,-d/2-.02,H+.6),.07) for e in(-1,1)];[M.beam('dwood',(w*.36-.22,-d/2-.9+.88*q/7,(H+.6)*q/7),(w*.36+.22,-d/2-.9+.88*q/7,(H+.6)*q/7),.05,caps=False) for q in range(1,7)]
def tavern():
    """酒馆：两层木楼、假门脸、回廊、酒桶。没有写字的招牌。"""
    x,y,r=-24,2,74.;z=K.gz(x,y);OC.append((x,y,9));w,d=12.,8.;H=3.7
    with M.at(x,y,z,r):
        M.box('conc',0,0,-1.,w+.5,d+.5,1.2);q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];O=[[dict(x=w/2,z=.2,w=2.,h=2.5,depth=.2,back='lamp2',reveal='dwood',frame=('dwood',.16,.08))]+[dict(x=w*a,z=1.1,w=1.7,h=1.4,depth=.18,back='lamp2' if a<.5 else '!win',uvr=L.W8(2),reveal='dwood',frame=('dwood',.12,.06)) for a in(.18,.82)]+[dict(x=w*a,z=H+1.,w=1.1,h=1.5,depth=.18,back='!win' if a!=.5 else 'lamp2',uvr=L.W8(1),reveal='dwood',frame=('dwood',.12,.06)) for a in(.18,.5,.82)]]+[[dict(x=l*a,z=k*H+1.1,w=1.,h=1.3,depth=.18,back='!win',uvr=L.W8(1),reveal='dwood',frame=('dwood',.12,.06)) for a in(.28,.72) for k in(0,1)] for l in(d,w,d)]
        M.walls('plank',q,H*2,dict(enumerate(O)),z0=0);M.gable('rust',-w/2,w/2,-d/2,d/2,H*2,1.7,wall='plank',over=.5,th=.1,fascia='dwood');M.box('plank',0,-d/2-.12,H*2-.3,w+.6,.22,2.1);M.box('dwood',0,-d/2-.16,H*2+1.8,w+1.,.42,.22);M.box('dwood',0,-d/2-.25,H*2+.2,5.6,.1,1.2);M.box('brown',0,-d/2-.31,H*2+.32,5.3,.04,.96)
        M.box('dwood',0,-d/2-1.3,0,w+.4,2.6,.2);K.slab('dwood',-w/2-.2,w/2+.2,-d/2-2.5,-d/2,H+.1,.16);[M.beam('dwood',(u,-d/2-2.35,.1),(u,-d/2-2.35,H*2-.6),.17,caps=False) for u in(-w/2,-w/4+.3,w/4-.3,w/2)];K.rail([(-w/2,-d/2-2.35,H+.1),(w/2,-d/2-2.35,H+.1)],'dwood',1.,1.1,.07);sheet(K,'rust',(-w/2-.4,-d/2-2.8,H*2-.7),(w/2+.4,-d/2-2.8,H*2-.7),(w/2+.4,-d/2,H*2-.15),(-w/2-.4,-d/2,H*2-.15))
        for e in(-1,1):M.quad('dwood',(e*.95,-d/2-.05,.7),(e*.12,-d/2-.45,.7),(e*.12,-d/2-.45,1.9),(e*.95,-d/2-.05,1.9));M.quad('dwood',(e*.12,-d/2-.47,.7),(e*.95,-d/2-.07,.7),(e*.95,-d/2-.07,1.9),(e*.12,-d/2-.47,1.9))
        [K.barrel(-w/2+.8+i*.85,-d/2-1.8,.2,.36,1.,'wood','iron') for i in range(3)];K.table(3.6,-d/2-1.2,.2,1.2,.9,'wood');K.chair(2.6,-d/2-1.2,.2,90);K.chair(4.7,-d/2-1.2,.2,-90);[M.tube('green',[(3.4+i*.25,-d/2-1.2,.97),(3.4+i*.25,-d/2-1.2,1.2),(3.4+i*.25,-d/2-1.2,1.3)],[.06,.06,.02],6) for i in range(3)];M.tube('lampg',[(1.6,-d/2-.4,2.5),(1.6,-d/2-.4,2.85)],[.16,.1],7,cap=True);M.tube('iron',[(-4,2,H*2),(-4,2,H*2+2.8)],.16,7)
def cinema():
    """银幕、坐着的人群、电影机。"""
    x,y=4.,20.;z=K.gz(x,y);w,hh=11.,6.2;OC.append((x,y+1,8))
    for e in(-1,1):M.beam('dwood',(x+e*(w/2+.35),y+.1,z-.4),(x+e*(w/2+.35),y+.1,z+8.4),.26);M.beam('dwood',(x+e*(w/2+.35),y+.2,z+6.4),(x+e*(w/2+.6),y+3.6,z),.16);P.wire((x+e*(w/2+.35),y,z+8.2),(x+e*(w/2+4),y-1.4,z),.05)
    M.beam('dwood',(x-w/2-.7,y+.1,z+8.),(x+w/2+.7,y+.1,z+8.),.2);M.beam('dwood',(x-w/2-.4,y+.1,z+1.5),(x+w/2+.4,y+.1,z+1.5),.14);K.card('film',x,y-.06,z+1.7,w,hh);M.quad('white',(x+w/2,y+.02,z+1.7),(x-w/2,y+.02,z+1.7),(x-w/2,y+.02,z+7.9),(x+w/2,y+.02,z+7.9));[P.wire((x-w/2+i*w/8,y,z+7.9),(x-w/2+i*w/8,y+.05,z+8.1),.05,'dwood') for i in range(9)]
    for e in(-1,1):M.box('black',x+e*(w/2+1.6),y-.6,z,1.,.8,1.9);[M.tube('iron',[(x+e*(w/2+1.6),y-1.01,z+q),(x+e*(w/2+1.6),y-1.05,z+q)],.3,9,cap=True) for q in(.5,1.3)]
    cs=['brown','coatd','green','sheet','teal','coatr','coatb','canvas'];hs=['hair2','dark','hair','brown'];n=0
    for k in range(5):
        for i in range(8+k):
            a=x+(i-(7+k)/2)*1.32+rng.uniform(-.2,.2);b=13.6-k*1.75+rng.uniform(-.15,.15)
            if rng.random()<.84 or (k==3 and i in(5,6)):
                sp={(3,5):('white','hair',.86),(3,6):('coatr','red',1.12)}.get((k,i));c,hr,q=sp or (cs[n%8],hs[n*3%4],.7 if n%7==3 else rng.uniform(.92,1.03));zz=K.gz(a,b);M.box(('wood','dwood')[k%2],a,b,zz,.6,.5,.42);sit(K,a,b,zz+.42*1.,90+rng.uniform(-8,8),c,hr,rng.uniform(0,.3),q);n+=1
    # 电影机、胶片盒、胡子和薇拉、板凳
    a,b=5.6,-1.4;zz=K.gz(a,b);[M.beam('dwood',(a+.55*C(q),b+.55*S(q),zz),(a+.1*C(q),b+.1*S(q),zz+1.15),.07) for q in(.5,2.6,4.7)];M.box('black',a,b,zz+1.15,.36,.8,.5);M.tube('steel',[(a,b+.4,zz+1.42),(a,b+.72,zz+1.45)],[.1,.13],8,cap=True);[M.tube('steel',[(a-.06,b-.3+q*.62,zz+1.95),(a+.06,b-.3+q*.62,zz+1.95)],.29,12,cap=True) for q in(0,1)];M.tube('glow',[(a,b+.73,zz+1.45),(a,b+.76,zz+1.45)],.11,8,cap=True);P.cable((a,b-.4,zz+1.2),(9.6,-7.4,K.gz(9.6,-7.4)+.8),.3,6,.05)
    M.box('hull',9.8,-7.8,K.gz(9.8,-7.8),1.4,.9,.95);M.tube('rust',[(10.2,-7.8,K.gz(9.8,-7.8)+.9),(10.2,-7.8,K.gz(9.8,-7.8)+1.6)],.07,6);M.box('steel',a+1.1,b-.4,zz,.7,.7,.4);[M.tube('steel',[(a+1.1,b-.4,zz+.4+i*.09),(a+1.1,b-.4,zz+.47+i*.09)],.26,12,cap=True) for i in range(3)]
    K.man(a-1.2,b-.2,None,80,'coatr','red',1.72,.1);K.man(a+2.2,b+.3,None,110,'brown','brown',1.85,.7);M.tube('brown',[(a+2.2+.02,b+.42,zz+1.6),(a+2.2+.02,b+.46,zz+1.42)],[.1,.05],6);K.man(a+3.4,b-.6,None,150,'sheet','hair2',1.72,.4);M.box('dwood',a-.2,b-1.8,zz+.4,2.2,.4,.08);[M.box('dwood',a-.2+e*.9,b-1.8,zz,.1,.36,.42) for e in(-1,1)];M.beam('steel',(a-1.55,b-.4,zz),(a-1.5,b-.35,zz+2.7),.05);sheet(K,'red',(a-1.5,b-.35,zz+1.9),(a-1.5+.9,b-.55,zz+1.8),(a-1.5+.9,b-.55,zz+2.4),(a-1.5,b-.35,zz+2.55))
def sign():
    """镇子正当中的立牌（HD02208EA:12），上面没写字。"""
    x,y=-6.,-9.6;z=K.gz(x,y);OC.append((x,y,3));[M.beam('dwood',(x+e*2.3,y,z-.4),(x+e*2.2,y,z+5.4),.3) for e in(-1,1)];M.box('plank',x,y,z+2.7,5.4,.18,2.2);[M.beam('dwood',(x-2.8,y-.12,z+q),(x+2.8,y-.12,z+q),.14) for q in(2.7,4.9)];[M.box('rust',x-1.7+i*1.15,y-.12,z+3.2+.2*(i%2),.7,.03,1.) for i in range(4)];M.spire('rust',[(x-3.1,y-.6),(x+3.1,y-.6),(x+3.1,y+.6),(x-3.1,y+.6)],[(1,0),(.9,.4)],z=z+5.4);[M.rock('rock',x+e*2.3+rng.uniform(-.5,.5),y+rng.uniform(-.5,.5),z+.1,.4,rng,(1.2,1,.7),1) for e in(-1,1) for _ in range(3)];lampbulb(K,(x-2.2,y-.2,z+5.3),(x+2.2,y-.2,z+5.3),6,.3)
def road_():
    # 三头犬的军用车：车篷上坐过人；胡子的摩托绑在后面
    x,y,r=14.,-24.6,-8;z=K.gz(x,y);truck(K,x,y,r,'coatd','canvas',z);OC.append((x,y,5))
    with M.at(x,y,z,r):M.beam('steel',(-3.9,-1.2,.8),(-3.9,1.2,.8),.12);bike(K,-4.6,0,90,'brown',.35)
    P.car(-33,-24,-20,'teal',z=K.gz(-33,-24));P.car(34,-20.5,150,'rust',z=K.gz(34,-20.5)-.1);OC.extend([(-33,-24,3.4),(34,-20.5,3.4)])
    x,y=-9,-20.6;z=K.gz(x,y);M.box('conc',x,y,z-.4,3.6,1.6,.62);[M.box(c,x+e*.85,y,z+.2,.75,.6,1.6) for e,c in((-1,'red'),(1,'teal'))];[M.box('white',x+e*.85,y-.31,z+1.1,.5,.03,.5) for e in(-1,1)];[M.beam('steel',(x+e*2.6,y+1.2,z),(x+e*2.6,y+1.2,z+4.),.16) for e in(-1,1)];K.slab('rust',x-3.3,x+3.3,y-1.8,y+2.6,z+4.2,.22);OC.append((x,y,4));[P.drum(x-4+i*.8,y+2.6,z,('red','rust')[i%2]) for i in range(3)]
    for t in np.linspace(.06,.94,12):
        i=int(t*len(ROAD));p,q=np.array(ROAD[i]),np.array(ROAD[min(i+1,len(ROAD)-1)]);v=(q-p)/np.linalg.norm(q-p);o=np.array([v[1],-v[0]]);c=p+o*5.4;zz=K.gz(*c);M.box('white',*c,zz-.2,.14,.14,1.);M.box('red',*c,zz+.6,.16,.16,.16)
def cactus(x,y,s):
    z=K.gz(x,y);M.tube('cactus',[(x,y,z-.1),(x,y,z+s*2.4),(x,y,z+s*2.75)],[.26*s,.25*s,.06*s],8)
    for e in(-1,1):b=s*rng.uniform(.9,1.4);M.tube('cactus',[(x,y,z+b),(x+e*.6*s,y,z+b+.1*s),(x+e*.72*s,y,z+b+.9*s),(x+e*.72*s,y,z+b+1.1*s)],[.15*s,.16*s,.15*s,.04*s],7)
def town():
    tavern();adobe(-17,17.4,8.,6.4,3.5,24);adobe(21.6,12.6,8.4,6.6,3.6,-42);adobe(-34.5,13,7.6,6.4,3.4,62);adobe(30.4,1.4,7.4,6.,3.4,-84)
    house(-8,28.6,8.4,6,3.8,10,'plank',win=(2,1,1,1),awn=2.2);house(12.5,30,8,6,3.5,-10,'corr',win=(1,1,1,1));house(-25,30,8.4,6.2,3.7,30,'plank',kind='gable',rh=1.7,win=(2,1,2,1),lit=True);house(27.6,24.4,8,6,3.6,-46,'corr2',win=(1,1,1,1),lit=True);house(-39,-4.4,7,5.4,3.4,84,'corr',win=(1,1,1,1),awn=-2.);house(21,-11.6,7.6,5.6,3.6,-150,'plank',win=(1,1,1,1)) if 0 else None
    house(33.4,-9.6,7.4,5.6,3.5,-104,'plank',win=(1,1,1,1),lit=True,awn=2.)
    # 半圆帆布棚（画面 309 右边）
    for x,y,r in((23.4,-5.4,-70),(41,10.6,-86)):
        z=K.gz(x,y);OC.append((x,y,4.4));n=8
        with M.at(x,y,z,r):
            f=lambda i,u:(2.6*C(PI*i/n),u,2.7*S(PI*i/n))
            for i in range(n):sheet(K,'canvas',f(i,-3.2),f(i,3.2),f(i+1,3.2),f(i+1,-3.2))
            M.add('canvas',[f(i,3.1) for i in range(n+1)],[f(i,0)[::2] for i in range(n+1)],[tuple(range(n+1))]);M.add('dark',[f(i,-2.6) for i in range(n+1)],[f(i,0)[::2] for i in range(n+1)],[tuple(range(n,-1,-1))]);[M.tube('steel',[f(i,u) for i in range(n+1)],.06,4) for u in(-3.2,0,3.2)]
    for x,y,r,c,k in((-46,16,96,0,0),(-46.4,16.4,92,2,1),(38,30,130,1,0),(-2,40,4,3,0)):P.container(x,y,K.gz(x,y)+2.6*k,r,c);OC.append((x,y,3.6))
    # 水塔
    x,y=1.,34.;x,y=-15.6,37.;z=K.gz(x,y);OC.append((x,y,3));[M.beam('dwood',(x+a*1.9,y+b*1.9,z-.4),(x+a*1.5,y+b*1.5,z+8),.26) for a in(-1,1) for b in(-1,1)];[M.beam('dwood',(x-1.8,y+b*1.75,z+1+k*3.2),(x+1.7,y+b*1.65,z+3.8+k*3.2),.12) for b in(-1,1) for k in(0,1)];[M.beam('dwood',(x+b*1.75,y-1.8,z+1+k*3.2),(x+b*1.65,y+1.7,z+3.8+k*3.2),.12) for b in(-1,1) for k in(0,1)];M.box('dwood',x,y,z+8,4.2,4.2,.24,bot=True);M.tube('wood',[(x,y,z+8.2),(x,y,z+11.6)],[1.9,1.8],14);[M.tube('iron',[(x,y,z+8.2+q),(x,y,z+8.3+q)],1.93,14) for q in(.4,1.6,2.8)];M.tube('rust',[(x,y,z+11.55),(x,y,z+13.)],[2.15,.05],14)
    poles(K,[((-44,-22),20),((-29,-14),20),((-11,2),10),((-6,17),20),((-13,31),40)],7.2,rag='canvas');poles(K,[((44,-20),-20),((28,-15.6),-10),((15.4,2),0),((19.6,20),-30),((22,36),-30)],7.2,rag='canvas')
    lampbulb(K,(-11,2,6.),(15.4,2,6.),14,1.3);lampbulb(K,(-11,2,6.),(-6,17,6.),8,.8);lampbulb(K,(15.4,2,6.),(19.6,20,6.),9,.8)
    P.sandbags([(-24,-19),(-18,-17.6)],1.1);P.sandbags([(22,-19.4),(27,-20.6)],1.1);P.fence([(-46,-14),(-40,-18),(-33,-19)],1.2,2.,'dwood',2,.2);P.fence([(-28,38),(-38,28),(-42,22)],1.3,2.,'dwood',2,.2);P.fence([(32,36),(41,24),(46,16)],1.3,2.,'dwood',2,.2)
    fire(K,-13.6,7.6,K.gz(-13.6,7.6),.8);ringstones(K,-13.6,7.6,K.gz(-13.6,7.6),1.1);[K.man(a,b,None,math.degrees(math.atan2(7.6-b,-13.6-a)),c,'hair2',1.75,.4) for a,b,c in((-15.4,7.,'brown'),(-13.,9.4,'coatd'))];K.man(-16.8,-2.4,None,10,'sheet','dark',1.7,.1)
    for x,y in((-17.6,-6.),(-18.4,-5.2),(16.6,8.),(17.4,7.4),(-28,18),(-30,-10),(26.4,6.),(20,28),(4,29)):K.crate(x,y,K.gz(x,y),rng.uniform(.7,1.),None,('wood','plank','corr')[int(rng.integers(3))]);P.drum(x+1.1,y+.3,K.gz(x,y),str(rng.choice(['red','rust','teal'])),rng.random()<.3)
    for x,y in((-20,-13.4),(17.,-14.8)):[tyre(K,x,y,K.gz(x,y)+i*.27,.46) for i in range(4)]
def main():
    town();cinema();sign();road_()
    rockmass(K,[(-52,26),(-42,30),(-36,42),(-44,43),(-55,32)],8,seed=3,amp=.9,step=2.);rockmass(K,[(44,30),(52,22),(56,26),(44,43),(34,48),(36,41)],7,seed=4,amp=.9,step=2.);rockmass(K,[(-14,52),(4,50),(16,53),(6,61),(-8,61)],6,seed=5,amp=.9,step=2.)
    ok=lambda x,y,g=0:all(hyp(x-a,y-b)>c+g for a,b,c in OC) and float(rdm(x,y))>5.6 and not(-7<x<17 and -5<y<20)
    K.scatter(110,lambda x,y:ok(x,y) and hyp(x,y-4)>20,lambda x,y:L.crown(M,x,y,K.gz(x,y)-.05,rng.uniform(.35,.8),rng.uniform(.5,1.),'weed',rng,3,False),gap=1.4);K.scatter(24,lambda x,y:ok(x,y,1) and hyp(x,y)>33,lambda x,y:cactus(x,y,rng.uniform(.8,1.6)),gap=5);K.scatter(60,lambda x,y:ok(x,y,1) and hyp(x,y)>28,lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.3,1.3),rng,(1.2,1,.7),1),gap=2.6)
    sd,gr,asp=ground(('coast_sand_05',4,(202,168,130),.42),('rocks_ground_08',4,(174,146,116),.35),('worn_asphalt',4,(132,130,126),.1));m1,m2=N1(),N2()
    def col(X,Y,g):
        w=g(m2,8)-.5;c=mix(g(sd,8),g(gr,8),smooth(g(m1,32)*.7+g(m2,9)*.3,.42,.62)*.75);c=mix(c,c*srgb(176,160,146)*1.12,(1-smooth(hyp((X-2)/1.3,Y-4)+w*8,15,25))*.6)*mix(.86,1.08,g(m1,60))[...,None]
        d=rdm(X,Y);c=mix(c,rgb(X,(178,148,116)),(1-smooth(d,4.4,6.6))*.5);a=g(asp,8)*mix(.85,1.08,g(m1,18))[...,None];a=mix(a,c,smooth(g(m2,10)+.35*smooth(d,2.5,4.4),.74,.86)[...,None] if 0 else smooth(g(m2,10)+.35*smooth(d,2.5,4.4),.74,.86));s=((X*1.+200)%5.<2.6);a=mix(a,rgb(X,(214,196,130)),(1-smooth(d,.09,.16))*s*.85);a=mix(a,rgb(X,(206,202,190)),(1-smooth(np.abs(d-3.7),.07,.13))*.7);return np.clip(mix(a,c,smooth(d+w*.8,4.05,4.35)),0,1)
    K.done(col,skip=('weed',))
main()
