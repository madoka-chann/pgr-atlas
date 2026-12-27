# 半成品：第 2 批，没做完，没有接进地图
"""岩壁下的废弃营地（HG14402BA:0–70）：几个棚子靠着岩壁，围出一片空地。倒塌的房屋、铁锈、杂草，一辆改装得很狂放的越野车掀着前盖，旁边摆着太阳能板。"""
import b4
from b4 import *
from bx import *
from tex import T
R=50.
n0,n1_=st.noise(fbm(px=512,seed=31,lo=2,hi=20,beta=1.8),150),st.noise(fbm(px=512,seed=32,lo=4,hi=60,beta=1.5),50)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=hyp(x,(y+6)*1.0);return np.maximum(-1.,(n0(x,y)-.4)*7*smooth(q,22,46)+(n1_(x,y)-.5)*.9*smooth(q,10,26))
K=b4.Kit(T,R,-7.,seed=14402,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P
OC=[]                                   # 占地：(x,y,半径)
def cliffs():
    # 马蹄形岩壁：后面一整排，两边往前收（画面 315、316）
    rockmass(K,[(-54,-2),(-40,1),(-31,11),(-22,20),(-8,24.5),(6,24),(18,21),(28,14),(37,4),(54,-4),(52,20),(38,40),(18,53),(-8,55.6),(-34,44),(-50,24)],lambda x,y:15+7*math.exp(-((x+4)/16)**2)-6*smooth(abs(x),30,52),seed=5,amp=1.2,step=1.5,capn=3.)
    rockmass(K,[(-22,36),(4,33),(16,38),(10,48),(-14,51),(-26,44)],lambda x,y:9,seed=8,z=17.5,amp=1.1,step=1.6,capn=3.);rockmass(K,[(22,30),(34,24),(40,32),(28,42)],7,seed=9,z=13,amp=.9,step=1.6,capn=3.)
    rockmass(K,[(23,-34),(32,-37),(42,-26),(36,-18),(26,-22)],5.4,seed=11,amp=.9,step=2.,capn=4);rockmass(K,[(-43,-24),(-34,-31),(-28,-25),(-33,-16),(-43,-15)],4.6,seed=12,amp=.9,step=2.,capn=4);OC.extend([(32,-28,10),(-35,-23,9)])
    for _ in range(110):
        a=rng.uniform(-1,1);x=a*46;y=22-.013*x*x-rng.uniform(-1,3.4)
        if hyp(x,y)<R-3:M.rock('rock',x,y,K.gz(x,y)+.2,rng.uniform(.4,1.7),rng,(1.2,1,.7),2)
def camp():
    # 靠岩壁的棚子
    A=[(-27,8,7,5,3.3,32,dict(wall='corr',win=(1,1,0,0))),(-16.5,17.2,8.5,5.4,3.8,12,dict(wall='wood',win=(2,1,0,1),awn=-2.6)),(-3.6,20.2,7.6,5,3.4,0,dict(wall='corr2',win=(1,0,0,1))),(19.6,14.4,8,5.2,3.7,-30,dict(wall='wood',win=(1,1,0,1),awn=2.4)),(30.5,4.8,7,5,3.2,-46,dict(wall='corr',win=(1,1,0,1)))]
    for x,y,w,d,H,r,o in A:hut(K,x,y,w,d,H,r,patch=3,**o);OC.append((x,y,w*.75))
    hut(K,-16.2,18.2,4.4,3.6,2.8,12,'corr','rust',z=K.gz(-16,17)+3.9,win=(1,0,0,0),patch=1,base='dwood')     # 摞在上面的小间
    K.stairs('dwood',-11.4,13.4,K.gz(-11,13),1.,.33,.36,11,12,False);P.deck('dwood',[(-12.2,17.2,K.gz(-11,13)+3.75),(-13.2,17.,K.gz(-11,13)+3.8)],1.6)
    for x,y,w,d,H,r,m in((7.6,19.4,8,5,3.2,-8,'corr'),(-33.5,-3,6.4,4.6,2.9,58,'wood'),(35,-9,6,4.6,2.9,-70,'corr')):wreckhut(K,x,y,w,d,H,r,m);OC.append((x,y,w*.75))
    # 棚子之间拉的布、管子、架子
    for a,b in(((-22.4,12.4,3.2),(-20.4,14.4,3.6)),((23.2,10.6,3.2),(27,8.2,3.))):a,b=np.array(a),np.array(b);sheet(K,'canvas',a+[0,-2.4,-1.],b+[0,-2.6,-1.1],b,a)
    K.pipe([(-23,4,.7),(-19,5.6,.6),(-13.6,8.6,.5)],.42,'teal',8,4);[M.box('dwood',x,y,-.3,.3,1.2,.7,rot=-30) for x,y in((-21.6,4.4),(-15.4,7.6))]
    x,y=12.6,18.;z=K.gz(x,y);[M.beam('rust',(x+a,y+b,z-.3),(x+a*.8,y+b*.8,z+5),.14) for a in(-1.3,1.3) for b in(-1.3,1.3)];[M.beam('rust',(x+a,y-1.2,z+.4),(x-a,y-1.1,z+4.6),.08) for a in(-1.2,1.2)];M.box('dwood',x,y,z+4.9,2.8,2.8,.12);M.tube('rust',[(x,y,z+5),(x,y,z+7.2),(x,y,z+7.8)],[1.25,1.25,.1],12);K.pipe([(x-1.25,y,z+5.3),(x-1.9,y,z+4.8),(x-1.9,y,z)],.08,'rust',5);OC.append((x,y,2.4))
    poles(K,[((-30,-12),20),((-20,2),10),((-4,14.6),0),((13,10),-20),((27,-4),-30)],6.4,rag='canvas',sag=.9)
    P.fence([(-28,-15),(-22,-20),(-14,-22.5)],1.3,2.,'dwood',2,.25);P.fence([(26,-15),(22,-20.5),(13,-23.5)],1.3,2.,'dwood',2,.3)
def car_():
    x,y=1.5,-7.;z=K.gz(x,y);jeep(K,x,y,-24,'hull',True,z);OC.append((x,y,5))
    # 储物箱里翻出来的太阳能充电板，铺开充电
    for i,(a,b,r) in enumerate(((-4.6,-9.2,4),(-2.4,-10.6,-8),(-6.6,-7.4,18))):solar(K,a,b,K.gz(a,b)+.02,r,2.,1.2,.5);P.cable((a,b,K.gz(a,b)+.12),(.6,-8.2,z+.9),.25,4,.035)
    # 半个身子埋在前盖里的指挥官，工具箱
    a,b=3.95,-9.7;zz=K.gz(a,b)
    with M.at(a,b,zz,112):
        for e in(-1,1):M.tube('dark',[(-.1,e*.12,0),(-.05,e*.12,.9)],[.08,.1],5)
        M.tube('coatd',[(-.05,0,.82),(.18,0,1.16),(.5,0,1.34)],[.18,.22,.18],7,cap=True);[M.tube('coatd',[(.45,e*.2,1.3),(.85,e*.2,1.22)],[.07,.05],5) for e in(-1,1)];M.tube('hair2',[(.5,0,1.42),(.72,0,1.44)],[.13,.11],7,cap=True)
    M.box('red',4.9,-8.7,K.gz(4.9,-8.7),.6,.34,.32,rot=30);[M.beam('steel',(5.2+i*.2,-9.5+i*.1,zz+.05),(5.5+i*.22,-9.3,zz+.06),.05) for i in range(3)]
    # 露娜坐在石头上看远处，手边是一直提着的箱子
    x,y=9.6,-3.4;z=K.gz(x,y);M.rock('rock',x,y,z+.1,1.05,rng,(1.3,1.1,.6),1);M.rock('rock',x+1.4,y+.9,z+.2,.8,rng,(1.3,1.1,.7),1);M.box('rock',x-.1,y-.1,z+.2,1.1,1.1,.5,taper=.85);sit(K,x-.1,y-.35,z+.74,-120,'white','hair',.05,.92,'white')
    with M.at(x-.1,y-.35,z+.74,-120):M.tube('hair',[(-.02,0,.9),(-.2,0,.5),(-.3,0,-.1)],[.13,.17,.06],7);M.tube('white',[(0,0,.22),(.15,0,.02),(.42,0,-.12)],[.2,.34,.36],8)
    M.box('black',x+1.25,y-1.5,K.gz(x+1.2,y-1.5),.8,.26,.56,rot=20);M.beam('steel',(x+1.05,y-1.58,z+.66),(x+1.45,y-1.42,z+.66),.05);OC.append((x,y,2.4))
def junk():
    for x,y in((-24.5,3.4),(-20.8,11.),(15.6,10.),(24,6.6),(-8.2,15.4),(-6.6,15.8),(2.6,15.4),(-29.6,2.4)):P.drum(x,y,K.gz(x,y),('rust','teal','red','rust')[int(rng.integers(4))],rng.random()<.35)
    for i in range(9):x,y=[(-10,14),(-9,14.6),(16.4,9.),(17.2,8.4),(-24,6.4),(25.6,1.2),(26.2,2.2),(1.4,16.2),(-31,5)][i];K.crate(x,y,K.gz(x,y),rng.uniform(.7,1.1),None,('wood','corr','dwood')[i%3])
    for i in range(6):tyre(K,-13.4+(i%2)*.1,10.2,K.gz(-13.4,10.2)+i*.27 if i<4 else K.gz(-12,9)+(i-4)*.27,.46) if i<4 else tyre(K,-12.2,9.4,K.gz(-12.2,9.4)+(i-4)*.27,.46)
    P.car(-18.4,-13.,40,'rust',z=K.gz(-18.4,-13)-.12);OC.append((-18.4,-13,3.4));z=K.gz(-6,8);ringstones(K,-6,7,K.gz(-6,7),.8);M.poly('dark',M.reg(8,.7,0,-6,7),z=K.gz(-6,7)+.05);[M.beam('dwood',(-6.4,6.6+i*.3,K.gz(-6,7)+.1),(-5.4,7.2-i*.2,K.gz(-6,7)+.2),.12) for i in range(3)];M.beam('dwood',(-8.4,6.2,K.gz(-8,6)+.2),(-7.6,8.6,K.gz(-8,8)+.2),.4);K.table(16.2,11.9,K.gz(16,12),1.8,.9,'dwood',-30);K.chair(14.6,10.8,K.gz(14.6,10.8),60)
    for _ in range(16):
        a,q=rng.uniform(0,6.28),rng.uniform(8,26);x,y=q*C(a),q*S(a)*.8;t=rng.uniform(0,3);z=K.gz(x,y);sheet(K,str(rng.choice(['rust','corr','dwood'])),(x-.7*C(t),y-.7*S(t),z+.05),(x+.6*C(t),y+.6*S(t),z+.08),(x+.6*C(t)-.6*S(t),y+.6*S(t)+.6*C(t),z+.25),(x-.7*C(t)-.6*S(t),y-.7*S(t)+.6*C(t),z+.06)) if y<14 else None
def main():
    cliffs();camp();car_();junk();free=lambda x,y,g=0:all(hyp(x-a,y-b)>c+g for a,b,c in OC) and y<18-.013*x*x
    def weed(x,y):r=rng.uniform(.35,.8);L.crown(M,x,y,K.gz(x,y)-.05,r,r*1.3,'weed',rng,3,False)
    print('草',K.scatter(120,lambda x,y:free(x,y) and (hyp(x,y)>12 or rng.random()<.35),weed,gap=1.2),'石',K.scatter(70,lambda x,y:free(x,y,1) and hyp(x,y)>20,lambda x,y:M.rock('rock',x,y,K.gz(x,y)+.1,rng.uniform(.25,1.3)**1.2,rng,(1.2,1,.65),1),gap=2.5));P.rubble(0,2,24,90,m=('rock',),size=(.08,.24))
    sd,gr,rk=ground(('coast_sand_05',4,(206,172,132),.45),('rocks_ground_08',4,(176,148,118),.35),('aerial_rocks_02',6,(168,140,112),.3));m1,m2=N1(),N2();RD=L.spline([(20,-56),(14,-38),(6,-22),(2,-8)],50)
    def col(X,Y,g):
        q=hyp(X,Y+4);c=mix(g(sd,8),g(gr,8),smooth(g(m1,34)*.7+g(m2,9)*.3,.42,.62)*.7);c=mix(c,g(rk,12),smooth(Y-(17-.013*X*X)+(g(m2,9)-.5)*5,-2,2)*.8);c=c*mix(.86,1.1,g(m1,70))[...,None];d=seg_d(X,Y,RD[::4]);c=tracks(g,m1,d,c,X,(132,106,80),((.82,.4),),.5)
        for a,b,r in OC[2:]:
            if r<9:c=mix(c,c*srgb(150,138,126)*1.25,(1-smooth(hyp(X-a,Y-b)+(g(m2,7)-.5)*3,r*.6,r*1.4))*.5)
        return np.clip(c,0,1)
    K.done(col,skip=('weed',))
main()
