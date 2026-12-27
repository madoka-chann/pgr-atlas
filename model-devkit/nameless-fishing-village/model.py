# 半成品：第 2 批，没做完，没有接进地图
"""克索斯·无名渔村（HG16802BA:22–67）：海边的小渔村。卡列尼娜用浮木搭的临时居所、篝火、汤锅、宽阔蕉叶铺的床；远处是城会的古堡、高塔和石阶。"""
import b4
from b4 import *
from kz import *
from tex import T
R=54.
n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),100)
CO=lambda x:-12+4.5*np.sin(x*.055+.6)+1.6*np.sin(x*.17)        # 海岸线，海在南边
def h(x,y):
    x,y=np.asarray(x,float),np.asarray(y,float);d=y-CO(x);return np.where(d<0,np.maximum(-1.1,d*.22-.12),np.minimum(1.5,d*.11)+(n0(x,y)-.4)*1.6*smooth(d,10,22)+3.6*smooth(y,24,46)+2.*smooth(hyp(x,y),44,54)*smooth(d,8,18))
K=b4.Kit(T,R,-5.,seed=16802,h=h,NT=4,step=2.2);M,rng,P=K.M,K.rng,K.P
SITES=[(0,0,9)]
def fish(x,y,z,l=.42,r=0.,up=False):
    a=np.eye(4)
    if up:a[:3,:3]=[[0,0,1],[0,1,0],[-1,0,0]]
    with M.at(x,y,z,r,mat=a):M.tube('fish',[(-l/2,0,0),(-l*.2,0,0),(l*.15,0,0),(l*.36,0,0)],[.02,l*.17,l*.15,l*.04],6);M.add('fish',[(l*.32,0,0),(l*.55,0,.1),(l*.55,0,-.1)],[(0,0),(1,0),(1,1)],[(0,1,2)])
def camp():
    """主角：浮木棚子、篝火和汤锅。比真实尺寸放大了一点。"""
    s=1.35;x,y=-1.,-1.
    with M.at(x,y,K.gz(x,y)-.05,0,scale=s):
        # 棚子：浮木架子，单坡，朝南敞着
        V=[(-2.8,1.,2.5),(2.8,1.1,2.6),(-2.9,4.2,1.5),(2.9,4.1,1.4),(0,1.,2.75),(0,4.2,1.6)]
        for a,b,c in V:M.tube('drift',[(a+rng.normal(0,.12),b,-.3),(a,b,c*.5),(a+rng.normal(0,.08),b,c+.25)],[.12,.1,.07],6)
        for a,b in((V[0],V[1]),(V[2],V[3]),(V[0],V[2]),(V[1],V[3]),(V[4],V[5])):M.tube('drift',[a,b],.08,6,cap=True)
        for i in range(13):
            u=-3.1+i*.51;M.quad(('drift','wood')[i%2],(u,.5,2.78+rng.uniform(-.04,.05)),(u+.46,.5,2.78+rng.uniform(-.04,.05)),(u+.46+rng.normal(0,.08),4.7,1.42),(u+rng.normal(0,.08),4.7,1.42))
        for i in range(6):   # 棚顶压的蕉叶
            u=-2.6+i*1.;c=np.array([u,2.6+(i%2)*.7,2.24-(i%2)*.24]);M.add('!frond',[c+[-.5,-1.6,.58],c+[.5,-1.6,.58],c+[.5,1.5,-.44],c+[-.5,1.5,-.44]],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
        for i in range(11):M.box(('drift','wood')[i%2],-2.6+i*.52,4.25,-.1,.46,.07,1.4+rng.uniform(-.25,.2),rot=rng.normal(0,3))
        for i in range(6):M.box('drift',-2.95,1.4+i*.5,-.1,.07,.42,1.2+rng.uniform(-.2,.4))
        # 蕉叶床，毯子
        for i in range(5):c=np.array([-1.7+i*.42,2.6,.1+.02*i]);M.add('!frond',[c+[-.55,-1.5,0],c+[.55,-1.5,0],c+[.55,1.5,.06],c+[-.55,1.5,.06]],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
        M.box('leafb',-.9,2.6,-.02,2.2,2.8,.1);M.box('sheet',-1.5,3.5,.12,.7,.45,.14,taper=.8);M.box('navy',-.6,2.2,.12,1.,1.5,.07,rot=10)
        M.box('drift',2.,3.2,0,.9,.6,.5);[M.tube('nut',[(1.8+i*.3,3.1,.5),(1.8+i*.3,3.1,.6),(1.8+i*.3,3.1,.68)],[.05,.12,.13],8) for i in range(3)];[M.rock('sun',2.3+.12*i,3.35,.56,.06,rng) for i in range(3)]
        # 篝火、三脚架、汤锅
        fx,fy=.6,-1.6
        for i in range(11):a=i/11*2*PI;M.rock('rock',fx+.78*C(a),fy+.78*S(a),.08,.17,rng)
        M.poly('dark',M.reg(10,.72,0,fx,fy),z=.05);[M.beam('dwood',(fx+.6*C(a),fy+.6*S(a),.05),(fx-.2*C(a),fy-.2*S(a),.34),.12) for a in(0,1.3,2.5,3.8,5.)]
        flame(K,fx,fy,.1,1.25,1.1,4)
        [M.tube('drift',[(fx+1.05*C(a),fy+1.05*S(a),0),(fx-.12*C(a),fy-.12*S(a),2.3)],.05,5) for a in(.5,2.6,4.7)];M.beam('iron',(fx,fy,2.05),(fx,fy,1.45),.025);M.tube('iron',[(fx,fy,.88),(fx,fy,.95),(fx,fy,1.35),(fx,fy,1.38)],[.2,.4,.42,.46],14);M.poly('soup',M.reg(14,.4,0,fx,fy),z=1.28);M.beam('wood',(fx+.1,fy,1.2),(fx+.5,fy-.1,1.75),.05);[M.tube('iron',[(fx+e*.42,fy,1.35),(fx+e*.3,fy,1.5),(fx,fy,1.55)],.02,4) for e in(-1,1)]
        for i in range(4):K.puff('smoke',fx+.15*i,fy+.1*i,2.7+i*.5,.17+.09*i,(1,1,1),2)
        # 烤鱼、地上的东西
        for i in range(4):a=2.9+i*.42;p=(fx+1.*C(a),fy+1.*S(a));M.beam('wood',(*p,0),(p[0]-.25*C(a),p[1]-.25*S(a),.85),.03);fish(p[0]-.18*C(a),p[1]-.18*S(a),.64,.36,math.degrees(a),True)
        M.box('leafb',2.1,-1.2,.02,.9,.6,.03,rot=20);[fish(1.9+i*.2,-1.2+.05*i,.09,.4,80+i*8) for i in range(3)];M.box('drift',-1.3,-1.9,0,1.6,.4,.36,rot=60);M.box('drift',.6,-3.,0,1.7,.4,.34,rot=-6)
    q=lambda a,b:(x+a*s,y+b*s);g=K.gz(x,y)-.05
    a=q(-.1,-1.75);K.man(*a,g-.3,20,'kare','sun',1.72,1.2);M.tube('iron',[(a[0]+.45,a[1]+.14,g+.9),(a[0]+1.05,a[1]+.2,g+.7)],.05,7);M.box('dark',a[0],a[1],g+1.35,.34,.34,.07)      # 举着铁皮圆筒吹火
    a=q(-1.,.9);K.man(*a,g-.42,-60,'coatd','hair2',1.76,1.);M.tube('nut',[(a[0]+.2,a[1]-.52,g+.66),(a[0]+.2,a[1]-.52,g+.76),(a[0]+.2,a[1]-.52,g+.83)],[.05,.13,.14],8)
def hut(x,y,r,w,d,stilt=.8,roof='thatch',wall='wood',porch=True):
    """渔家：架高的木屋，前面有晾台和木梯。"""
    SITES.append((x,y,max(w,d)*.75+1.5));z=K.gz(x,y)+stilt
    with M.at(x,y,z,r):
        [M.tube('dwood',[(a*w*.46,b,-stilt-.8),(a*w*.46,b,.02)],.13,6) for a in(-1,0,1) for b in(-d*.46-2.1,-d*.46,d*.46)];M.box('wood',0,-1.1,-.02,w+.3,d+2.3,.14,bot=True);q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        ww=lambda u:dict(x=u,z=.95,w=1.,h=1.05,depth=.12,back='!win',uvr=L.W8(int(rng.choice((1,3,4)))),reveal='trim',frame=('trim',.1,.05),sill=('trim',.08,.07,.12))
        M.walls(wall,q,2.6,{0:[dict(x=w*.32,z=.12,w=1.05,h=2.05,depth=.12,back='!win',uvr=L.W8(5),reveal='trim',frame=('trim',.12,.05)),ww(w*.72)],1:[ww(d/2)],2:[ww(w*.3),ww(w*.7)],3:[ww(d/2)]},z0=.1);[M.box('dwood',a,b,.1,.18,.18,2.5) for a,b in q]
        M.gable(roof,-w/2,w/2,-d/2,d/2,2.6,1.9,wall=wall,over=.6,th=.24 if roof=='thatch' else .14,fascia='dwood',sag=.16);M.ridge('dwood',(-w/2-.6,0,4.52),(w/2+.6,0,4.52),.3,.1);[M.beam('drift',(u,-e*.1,4.62),(u+rng.uniform(-.2,.2),e*(d/2+.4),2.66),.09) for u in np.arange(-w*.4,w*.45,w*.27) for e in(-1,1)] if roof=='thatch' else None
        M.add('canvas',[(-w/2,-d/2-.02,2.5),(w/2,-d/2-.02,2.5),(w/2+.1,-d/2-1.9,2.05),(-w/2-.1,-d/2-1.9,2.05)],[(0,0),(w,0),(w,2),(0,2)],[(0,1,2,3)]);[M.beam('drift',(e*w*.48,-d/2-1.9,.1),(e*w*.48,-d/2-1.9,2.06),.09) for e in(-1,1)]
        K.rail([(-w/2,-d/2-2.2,.12),(-w*.08,-d/2-2.2,.12)],'drift',.8,1.4,.07);[M.box('wood',w*.28,-d/2-2.4-i*.32,-.2-i*.27,1.2,.34,.07,bot=True) for i in range(max(2,int(stilt/.27)+1))]
        M.box('iron',w*.3,d*.2,3.,.3,.3,1.9);K.barrel(-w*.42,-d/2-.5,.12,.3,.8);M.tube('glow',[(w*.12,-d/2-.24,1.9),(w*.12,-d/2-.24,2.2)],[.08,.13],6,cap=True)
def rack(x,y,r,n=9):
    """晾鱼架。"""
    z=K.gz(x,y);SITES.append((x,y,3))
    with M.at(x,y,z,r):
        for e in(-1,1):[M.beam('drift',(e*2.1,s_*.8,-.2),(e*2.1,0,2.1),.1) for s_ in(-1,1)]
        for k in(1.2,2.):M.beam('drift',(-2.3,0,k),(2.3,0,k),.07);[fish(-1.9+i*3.8/n,0,k-.24,.4,rng.uniform(0,30),True) for i in range(n)]
def netrack(x,y,r):
    z=K.gz(x,y);SITES.append((x,y,3))
    with M.at(x,y,z,r):[M.beam('drift',(u,0,-.2),(u+.1,0,2.3),.1) for u in(-2.6,0,2.6)];M.beam('drift',(-2.8,0,2.25),(2.8,0,2.25),.07);[M.add('!net',[(u,0,2.2),(u+2.6,0,2.2),(u+2.5,e*.5,.1),(u+.1,e*.6,.2)],[(0,1),(1,1),(1,0),(0,0)],[(0,1,2,3)]) for u,e in((-2.6,-1),(0,-1),(-2.6,1),(0,1))];[M.rock('hull2',-2.4+i*.6,-.6,.12,.11,rng) for i in range(9)]
def village():
    for a in((-17,8,18,6.4,4.8,.9,'thatch','wood'),(-31,3,32,6,4.6,1.1,'roof','drift'),(-28,18,14,6.6,5,.7,'thatch','drift'),(-10,20,4,6.4,4.8,.7,'roof','wood'),(17,9,-14,6.6,4.8,.9,'thatch','drift'),(31,1,-34,6,4.6,1.2,'thatch','wood'),(30,16,-22,6.2,4.8,.7,'roof','drift')):hut(*a)
    rack(-11,1.5,24);rack(11.5,.5,-18);rack(22.5,-1,-28);netrack(-22,-3.5,16);netrack(8.5,-9.2 if 0 else 14,4);netrack(39,9,60)
    jetty(K,[(-14,-6),(-16,-22),(-17.5,-39)],2.6,1.15,'wood','dwood',None,3.);jetty(K,[(-17.2,-36),(-28,-38)],2.2,1.15,'wood','dwood',None,3.);jetty(K,[(22,-10),(24,-27)],2.2,1.05,'drift','dwood',None,3.,miss=.14)
    for a in((-12.4,-19,-.35,84,5.4,1.8,'hull'),(-20,-25,-.35,95,5.,1.7,'hull2'),(-23,-41,-.35,8,6.4,2.1,'hull3','wood','trim',0,'canvas'),(-13.6,-33,-.35,80,5.2,1.8,'hull2'),(27.6,-22,-.35,70,5.2,1.8,'hull3'),(8,-34,-.35,24,7,2.3,'hull','wood','trim',0,'sheet'),(20.4,-20,-.35,92,4.8,1.6,'hull')):skiff(K,*a)
    for x,y,r,m,ro in((-6.5,-8.2,64,'hull2',.18),(13.6,-7.6,-58,'hull',-.2),(30.5,-9.6,-70,'hull3',.16),(-29,-5.6,40,'hull',.2)):skiff(K,x,y,K.gz(x,y)+.02,r,5.2,1.8,m,roll=ro);SITES.append((x,y,3))
    with M.at(6.4,-6.,K.gz(6.4,-6)+.78,-20,mat=np.diag([1,-1,-1,1.])):skiff(K,0,0,0,0,4.8,1.7,'hull3',oars=False)      # 扣过来修的船
    [M.box('drift',6.4+C(a)*1.3,-6+S(a)*.5,K.gz(6.4,-6)-.1,.25,1.,.24,rot=-20) for a in(0,PI)];SITES.append((6.4,-6,3))
    for x,y in((-15,-3),(-14.2,-4),(20.4,-6.4),(21.2,-7),(-20.4,12.6),(27,6.6),(-26,-1.4)):K.barrel(x,y,K.gz(x,y),.34,.9)
    for x,y in((-16.2,-3.4),(22.4,-7.2),(23,-6),(13,5),(-23.4,5)):K.crate(x,y,K.gz(x,y),.8,None,'drift','dwood')
    P.fence([(-38,-2),(-42,10),(-38,22)],1.1,2.2,'drift');P.fence([(42,-2),(45,8),(42,20)],1.1,2.2,'drift')
    for x,y,r,c in((-15.4,-14,-100,'teal'),(14.5,3,200,'sheet'),(-19,3,-40,'green')):K.man(x,y,1.2 if y<-10 else None,r,c,'hair2',1.7,.6)
    # 月光下水边倚着的人鱼（HG16802BA:4 城内的池子，这里不做）
def city():
    """远处的城会：错落的古堡、高塔、石阶，做小一号放在北边高处。石路从村里通上去。"""
    z=5.
    for x,y,r_,hh,ch in((-6,42,2.2,13,6),(6,44.5,2.6,17,7),(13.5,40,2.,9.6,5),(-14,40.5,2.,8.4,4.6),(1,38.4,1.7,8,4)):K.tower(x,y,1.5,r_,hh,'brick',12,'roof',ch,True,2,.3,(4,3),'trim')
    for a,b,hs in(((-14,39.6),(-6,41),(6,7.4,5,6.6)),((-6,41),(1,38.4),(8,6,7.4,7)),((1,38.4),(6,43),(9,9,7.6)),((6,43),(13.5,39.6),(8.6,6,7,5.2))):l=math.dist(a,b);rwall(K,a,b,'brick',pts=jag(rng,l,hs,.8,.35),t=.9,cap='rub',z=1.5,z0=-1.5,opens=[dict(x=l*q,z=2.2,w=.7,h=1.7,arch='point',n=6,back='glow' if rng.random()<.5 else 'dark',reveal='trim') for q in(.3,.7)])
    for i in range(16):M.box('stone',1.5+i*-.12,28.6+i*.56,K.gz(1.5,28.6)-1.,3.4,.6,1.+i*.24)
    for i in range(7):M.box('stone',-6+i*-1.0,36.6-.2*i,2.,1.1,1.4,1.6+i*.42)
    rwall(K,(-3.4,28),(6,28),'stone',pts=[(0,3.4),(1.4,4.6),(1.5,5.2),(7.6,5.4),(7.7,4.2),(9.4,2.6)],t=1.,cap='rub',z=K.gz(1.5,28),z0=-1.2,opens=[dict(x=4.9,z=0.,w=3.4,h=4.2,arch='point',n=8,reveal='trim',frame=('trim',.3,.12))])
    [K.vine(x,y,K.gz(x,28),w,4,0) for x,y,w in((-2.4,27.9,1.8),(5.2,27.9,1.6))];[(K.puff('glowb',x,y,K.gz(x,y)+1.6,.16,(1,1,1.5),1)) for x,y in((-3.6,31),(6.6,32),(-9,36),(10,35.6),(4,24.6))]
def main():
    camp();village();city()
    ok=lambda x,y:hyp(x,y)<R-5 and y-CO(x)>5 and all(hyp(x-a,y-b)>c+1.2 for a,b,c in SITES) and not(-20<x<20 and y>25) and abs(x-1.5)>3.4 and not(-9<x<9 and y<8)
    for x,y,H_ in((-7.2,4.2,8.4),(6.6,5.4,9.2),(-9.4,-4.6,7.4)):palm(K,x,y,H_)
    print('棕榈',K.scatter(24,ok,lambda x,y:palm(K,x,y,rng.uniform(6,9.6)),gap=5),'树',K.scatter(18,lambda x,y:ok(x,y) and y>14,lambda x,y:K.tree(x,y,rng.uniform(5,8)),gap=5),'草',K.scatter(130,lambda x,y:hyp(x,y)<R-3 and y-CO(x)>6.5 and all(hyp(x-a,y-b)>c-.6 for a,b,c in SITES) and abs(x-1.5)>2.4 and not(-19<x<18 and y>32),lambda x,y:K.bush(x,y,rng.uniform(.5,1.),rng.uniform(.5,.9),'grass'),gap=2))
    for i in range(34):x=rng.uniform(-50,50);y=float(CO(x))+rng.uniform(-1.5,1.);M.rock('rock',x,y,-.2,rng.uniform(.3,1.1),rng,(1,1,.7),2 if rng.random()<.3 else 1) if hyp(x,y)<R-2 and not -20<x<-10 else None
    sd,gr,pv,wt=photo('coast_sand_05',4,8,mean=(218,204,174),sat=.35,flat=.5),photo('sparse_grass',4,8,mean=(150,150,106),sat=.4,flat=.4),photo('cobblestone_floor_08',3,6,mean=(164,164,164),sat=.15,flat=.4),photo('coast_sand_05',4,8,mean=(160,146,122),sat=.35,flat=.5);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1);W=L.Water((38,72,108),(66,112,146),(136,176,184),seed=7,scale=1.2,foam=1.,caps=.9)
    def col(X,Y,g):
        d=Y-CO(X);c=mix(g(sd,8),g(gr,8),smooth(d+(g(n1,24)-.5)*14,12,18));q=np.abs(X-1.5-1.8*np.sin(Y*.16)*(Y<26))-1.7+(g(n2,5)-.5);c=mix(mix(g(pv,6),c,.12),c,smooth(np.maximum(q,14-Y),-.3,.5));c=mix(g(wt,8),c,smooth(d+(g(n2,7)-.5)*1.2,1.2,3.));w=W(X,Y,-d);m=np.exp(-((X-6)/(3.4+.10*np.abs(Y+44)))**2)*smooth(-Y,16,30)*smooth(g(n2,6,.4),.5,.62);w=mix(w,rgb(X,(238,242,250)),m*.8);return mix(w,c,smooth(d+(g(n2,9)-.5)*.6,-.2,.3))
    K.done(col,skip=('ivy','leaf','grass','frond','net','smoke','ember','sun'),water=lambda x,y:y-CO(x)<.2)
main()
