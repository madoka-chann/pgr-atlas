# 半成品：第 2 批，没做完，没有接进地图
"""洛城外的残破教堂（ZX05912BA:55–115）：保育区外的废教堂，大门敞着，里面黑，只有一束光从窗户缺口斜进来，照着一台破钢琴。
南墙塌了，从南面能看进中殿。"""
import b4
from b4 import *
from kz import *
from tex import T
R=46.
n0=st.noise(fbm(px=512,seed=41,lo=2,hi=24,beta=1.8),90)
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);q=np.maximum(np.abs(x+3)-22,np.abs(y-6)-14);return (n0(x,y)-.4)*4.5*smooth(q,0,20)
K=b4.Kit(T,R,-4.5,seed=5912,h=h,NT=4,step=1.9);M,rng,P=K.M,K.rng,K.P
X0,X1,Y0,Y1=-13.,15.,2.,14.;Z=.5;H=8.6;YM=(Y0+Y1)/2;RH=6.4;t=.7
lan=lambda x,z=2.6,w=1.7,h=4.8,g=True,**k:dict(x=x,z=Z+z,w=w,h=h,arch='point',n=8,reveal='trim',frame=('trim',.24,.12),sill=('trim',.16,.18,.2),**(dict(back='!glass',uvr=(0,0,1,1)) if g else {}),**k)
def nave():
    M.box('stone',(X0+X1)/2,YM,-1.2,X1-X0+1.4,Y1-Y0+1.4,1.2+Z-.03);K.floor('conc',X0,X1,Y0,Y1,Z);l=X1-X0
    M.poly('!tile',[(X0,YM-1.5),(X1+2,YM-1.5),(X1+2,YM+1.5),(X0,YM+1.5)],uv=[(X0/3,0),((X1+2)/3,0),((X1+2)/3,1),(X0/3,1)],z=Z+.03)
    # 北墙完整；有一扇窗只剩窗洞，光从这里进来
    rwall(K,(X1,Y1+t),(X0,Y1+t),'stone',H,t=t,inner='plast',cap='trim',opens=[lan((i+.5)*l/6,g=i not in(1,4)) for i in range(6)],pts=None)
    # 南墙：西头还高，往东塌成一截矮墙
    pts=jag(rng,l,[8.2,7.4,3.6,1.5,1.,1.1,.9,1.6,4.6,7.6],.8,.45);rwall(K,(X0,Y0-t),(X1,Y0-t),'stone',pts=pts,t=t,inner='plast',cap='rub',opens=[lan(2.4),lan(26.6-1.2,h=3.6,g=False)])
    for i in range(7):      # 扶壁：北面一整排，南面剩几根
        x=X0+i*l/6
        for y,s_,hs in((Y1+t,1,7.2),(Y0-t,-1,(7.4,6.2,2.2,.9,1.,2.6,6.8)[i])):
            M.box('stone',x,y+s_*.6,-1.,1.05,1.3,min(hs,4.2)+1.,top='trim')
            if hs>4.2:M.box('stone',x,y+s_*.35,4.2,.95,.8,hs-4.2,top='trim');M.quad('trim',(x-.5,y+s_*1.25,4.2),(x+.5,y+s_*1.25,4.2),(x+.5,y+s_*.7,5.1),(x-.5,y+s_*.7,5.1))
        for y,s_ in((Y1-.25,1),(Y0+.25,-1)):
            q=H-.6 if s_>0 else (7.,5.6,2.4,.8,.7,1.9,6.6)[i];M.box('trim',x if 0<i<6 else x+(.4 if i==0 else -.4),y,Z,.7,.6,q-Z)
    # 屋架、北坡瓦顶（缺一块），南坡只剩几根椽
    zy=lambda y:H+RH*(1-abs(y-YM)/((Y1-Y0)/2))
    for i in range(10):
        x=X0+.5+(l-1)*i/9;ok=i not in(5,6);M.beam('dwood',(x,Y1,H),(x,YM,H+RH),.28,.34)
        if ok:M.beam('dwood',(x,Y0 if i<4 or i>7 else YM-2,H),(x,Y1,H),.3,.36);M.beam('dwood',(x,YM,H),(x,YM,H+RH-.2),.24)
        if i<4 or i>7:M.beam('dwood',(x,Y0,H),(x,YM,H+RH),.28,.34);M.beam('dwood',(x,YM,H+.4),(x,YM-3,zy(YM-3)-.1),.2)
        M.beam('dwood',(x,YM,H+.4),(x,YM+3,zy(YM+3)-.1),.2)
    M.beam('dwood',(X0,YM,H+RH),(X1,YM,H+RH),.3,.36);[M.beam('dwood',(X0,y,zy(y)+.12),(X1,y,zy(y)+.12),.16) for y in(YM+1.6,YM+3.4,YM+5.2)];[M.beam('dwood',(X0,y,zy(y)+.12),(X0+8,y,zy(y)+.12),.16) for y in(YM-1.6,YM-3.4)]
    ey=Y1+t+.6;ncol,nr=14,5
    for i in range(ncol):
        for j in range(nr):
            a,b=X0-.2+(l+.4)*i/ncol,X0-.2+(l+.4)*(i+1)/ncol;y0,y1=YM+(ey-YM)*j/nr,YM+(ey-YM)*(j+1)/nr
            if (i in(8,9) and j<4) or (i==10 and j in(1,2)) or (i==4 and j==1) or rng.random()<.03:continue
            M.quad('roof',(b,y1,zy(y1)+.26),(a,y1,zy(y1)+.26),(a,y0,zy(y0)+.26),(b,y0,zy(y0)+.26),uv=[(b,y1*1.45),(a,y1*1.45),(a,y0*1.45),(b,y0*1.45)])
    for i in range(3):
        for j in range(3-i%2):
            a,b=X0-.2+2*i,X0+1.8+2*i;y1,y0=YM-1.3*j,YM-1.3*(j+1);M.quad('roof',(a,y0,zy(y0)+.26),(b,y0,zy(y0)+.26),(b,y1,zy(y1)+.26),(a,y1,zy(y1)+.26),uv=[(a,y0*1.45),(b,y0*1.45),(b,y1*1.45),(a,y1*1.45)])
    # 东端：三扇长窗的后殿（506 的三扇窗），墙头缺角
    A=[(X1,Y0-t),(X1+3.4,Y0+2.6),(X1+4.8,YM-2.6),(X1+4.8,YM+2.6),(X1+3.4,Y1-2.6),(X1,Y1+t)];top=[(7.6,6.),(6.2,8.4),(8.8,9.4),(9.2,8.8),(8.8,8.6)]
    M.poly('conc',[(p[0]-.3,p[1]) for p in A],z=Z);M.poly('stone',[(p[0]+.3,p[1]) for p in A],z=Z-.05);M.walls('stone',[(p[0]+.12*(p[0]>X1),p[1]) for p in A],Z-.02,closed=False,z0=-1.2)
    for i,(a,b) in enumerate(zip(A,A[1:])):
        q=math.dist(a,b);rwall(K,a,b,'stone',pts=jag(rng,q,top[i],.8,.3),t=t,inner='plast',cap='rub',opens=[lan(q/2,2.,2.6 if i==2 else 1.3,6.3 if i==2 else 5.,True)] if i in(1,2,3) else [])
def tower():
    """西头的方塔：大门在塔底，朝南敞开；尖顶塌了半边。"""
    x0,x1,y0,y1=-22.,-13.,1.,10.;q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)];HT=17.;w=9.
    dr=dict(x=w/2,z=Z,w=3.,h=4.8,arch='point',n=8,reveal='trim',frame=('trim',.4,.2));bel=lambda g=False:[dict(x=w/2+e*1.5,z=11.6,w=1.5,h=3.6,arch='point',n=6,reveal='trim',frame=('trim',.18,.1)) for e in(-1,1)];mid=dict(x=w/2,z=7.3,w=1.6,h=2.6,arch='point',n=8,reveal='trim',frame=('trim',.22,.1),back='!glass',uvr=(0,.4,1,1))
    tops=(jag(rng,w,[17.2,17,15.8,13.4],.7,.3),jag(rng,w,[13.2,15.4,16.8],.7,.3),[(0,17.2),(w,17.2)],[(0,17.2),(w,17.2)])
    for i in range(4):rwall(K,q[i],q[(i+1)%4],'stone',pts=tops[i],t=.8,inner='plast',cap='rub',opens=[*([dr,mid] if i==0 else [dict(dr,x=6.,w=3.4,h=5.4)] if i==1 else [mid] if i==3 else []),*[o for o in bel() if not(i==0 and o['x']>w/2)]],z0=-1.2)
    for z in(6.3,10.8):M.mould('trim',q,[(0,0),(.22,.08),(.22,.34),(0,.44)],z=z)
    for a,b in q:   # 角扶壁
        ex=1 if a>-17 else -1;ey=1 if b>5 else -1;g=11.5 if (ex,ey)==(1,-1) else 15.6;M.box('stone',a+ex*.35,b+ey*.35,-1.2,1.5,1.5,g*.55+1.2,top='trim');M.box('stone',a+ex*.2,b+ey*.2,g*.55,1.2,1.2,g*.45,top='trim',taper=.8)
    K.slab('wood',x0+.8,x1-.8,y0+.8,y1-.8,10.6,.3,'dwood');K.floor('conc',x0+.8,x1+.1,y0+.4,y1-.8,Z+.01);cx,cy=(x0+x1)/2,(y0+y1)/2
    # 尖顶：西、北两面瓦还在，东南只剩骨架
    M.spire('roof',[(x0-.3,y0-.3),(x1+.3,y0-.3),(x1+.3,y1+.3),(x0-.3,y1+.3)],[(1,0),(.62,3.6),(.3,7.4),(0,10.6)],z=17.2,skip={(0,0),(0,1),(1,0),(1,1),(1,2),(0,2)});[M.beam('dwood',(a,b,17.2 if (a,b)!=(x1,y0) else 13.4),(cx,cy,27.6),.3) for a,b in q];[M.beam('dwood',(cx+(a-cx)*k,cy+(b-cy)*k,17.2+10.4*(1-k)),(cx+(c-cx)*k,cy+(d-cy)*k,17.2+10.4*(1-k)),.18) for k in(.72,.45,.22) for (a,b),(c,d) in((q[0],q[1]),(q[1],q[2]))]
    M.beam('dwood',(x0+.8,cy,15.2),(x1-.8,cy,15.2),.4);M.tube('brass',[(cx-1,cy,14.9),(cx-1,cy,14.5),(cx-1,cy,13.6),(cx-1,cy,13.2)],[.2,.55,.75,1.05],12)
    # 敞开的两扇门、台阶
    for e in(-1,1):
        with M.at(cx+e*1.45,y0-.05,Z,(-62 if e>0 else 180+62)):M.box('dwood',.75,0,0,1.5,.14,3.5,bot=True);[M.box('iron',.75,0,q_,1.52,.2,.12) for q_ in(.6,1.8,3.)]
    [M.box('stone',cx,y0-.6-i*.5,-.6,5.6+i*.7,.52,.6+Z*(3-i)/4,top='trim') for i in range(3)]
def inside():
    """钢琴、琴凳上的两个人、长椅、吊灯、掉下来的瓦和梁。"""
    x,y=8.2,6.6;z=Z+.04
    with M.at(x,y,z,8):       # 三角钢琴：琴盖裂了一半，缺一条腿用石块垫着
        q=[(-1.,-.75),(.95,-.75),(.95,.1),(.55,.75),(.1,1.35),(-.4,1.7),(-.8,1.65),(-1.,1.3)];M.walls('black',[p for p in q],1.05,z0=.68);M.poly('black',q[::-1],z=.68);M.poly('brass',[(a*.93,b*.93+.03) for a,b in q[0:]],z=.94);[M.beam('iron',(-.8+i*.22,-.35,.97),(-.72+i*.16,1.3-i*.17,.97),.02,caps=False) for i in range(8)]
        M.add('black',[(-1.,-.4,1.06),(-1.,1.3,1.06),(-.8,1.65,1.1),(-.05,1.55,1.75),(.45,.75,1.9),(.2,-.4,1.8)],[(0,0),(1.7,0),(2,.2),(2,1),(1.2,1.6),(0,1.4)],[(0,1,2,3,4,5)]);M.beam('dwood',(.8,.2,1.),(.25,.3,1.78),.05)
        M.box('black',-.02,-.95,.62,1.94,.46,.14,bot=True);M.box('white',-.02,-1.02,.765,1.7,.27,.03);[M.box('dark',-.8+i*.115,-.95,.795,.05,.15,.03) for i in range(15) if i%7 not in(2,6) and i!=9];M.quad('black',(-.95,-.76,1.05),(.9,-.76,1.05),(.9,-.6,1.45),(-.95,-.6,1.45));M.quad('sheet',(-.4,-.78,1.08),(.3,-.78,1.08),(.3,-.66,1.42),(-.4,-.66,1.42))
        [M.beam('black',(a,b,0),(a,b,.7),.14) for a,b in((-.85,-.6),(-.5,1.4))];M.box('rub',.82,-.6,0,.42,.4,.68);M.box('dwood',-.02,-1.95,.0,1.5,.5,.46)
    K.man(x+.02,y-1.88,z-.32,82,'navy','hair',1.75,.8);K.man(x+.78,y-1.8,z-.32,98,'coatr','hair2',1.62,.6)
    for i in range(5):      # 长椅：靠墙排着，几条歪倒
        for s_ in(-1,1):
            xx=-10.5+i*3.1;yy=YM+s_*3.6
            if (i,s_) in((3,-1),(4,-1)):continue
            r=rng.normal(0,5)+(24 if (i,s_)==(2,-1) else 0)
            with M.at(xx,yy,z-.03,90+r):M.box('dwood',0,0,.42,3.6,.44,.07,bot=True);M.box('dwood',0,.24,.45,3.6,.06,.62);[M.box('dwood',e*1.7,.04,0,.08,.56,.95) for e in(-1,1)]
    with M.at(3.4,3.6,z+.25,60,mat=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1.]])):M.box('dwood',0,0,.0,3.4,.44,.07,bot=True);M.box('dwood',0,.24,.03,3.4,.06,.62)
    K.chandelier(-8,YM,5.6,1.2,8,3.,'iron',True);K.chandelier(-1.5,YM,5.6,1.2,8,3.,'iron',True);K.chandelier(5.6,10.6,Z+.35,1.1,8,.5,'iron',True);[K.sconce(X0+q*(X1-X0)/6,Y1-.6,3.4,0,'iron') for q in(1,3,5)]
    P.heap(3.6,2.9,3.2,1.5,z=Z-.1,m='rub',n=10);P.heap(6.6,11.6,2.4,1.1,z=Z-.1,m='rub',n=9);P.rubble(4,5,5,46,z=Z,m=('rub','stone'),size=(.18,.5));P.rubble(6.5,10.5,3.2,26,z=Z,m=('rub',),size=(.15,.45));[M.beam('dwood',a,b,.28,.32) for a,b in(((1.,2.6,.5),(5.8,5.,3.4)),((4.,12.6,.8),(7.6,9.4,1.6)),((-1.4,3.4,.7),(2.4,2.2,.9)))]
    # 从窗洞斜进来的那束光，落在钢琴前的地上
    p=lambda u,v:(x-1.9+u*2.6+v*.9,y-4.+v*4.6,Z+.05)
    M.add('lit',[p(-.5,0),p(.5,0),p(.5,.72),p(.28,.9),p(0,1.),p(-.28,.9),p(-.5,.72)],[(0,0)]*7,[tuple(range(7))])
    for a,b,w,h_,r in((-9,Y1-.02,3,5,0),(X1-9,Y1+t+.05,4,6.6,180),(X0+3,Y1+t+.05,4,6,180),(X0+4.5,Y0-t-.05,3,5.4,0),(-22.05,6,4,9,-90),(-20.6,.95,2.2,8,0),(X1+4.9,YM+3.4,2.6,5,90)):K.vine(a,b,0,w,h_,r)
def yard():
    """门外的石墩（她坐在上面听琴），塌下来的石头，再远是保育区的棚子和铁网。"""
    for x,y,w,h_,r in((-12.6,-6.4,1.3,.62,12),(-10.2,-7.6,.9,.5,40),(-15.4,-8.2,1.,.44,70)):M.box('stone',x,y,K.gz(x,y)-.1,w,w*.8,h_+.1,rot=r,top='trim',taper=.94)
    heapwall(K,(-2,-.4),(13,-1.6),60,('stone','rub','stone'),(.3,1.),3.2);heapwall(K,(-14,-1.5),(-11,-3),14,('stone','rub'),(.3,.8),2.4);P.heap(6,-.6,3.6,1.2,z=-.2,m='rub');P.heap(20.6,1.6,2.6,1.,z=-.2,m='rub')
    def hut(x,y,r,w,d,m):
        z=K.gz(x,y)
        with M.at(x,y,z,r):
            K_=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];M.walls(m,K_,2.5,{0:[dict(x=w*.3,z=.05,w=1.,h=2.,depth=.1,back='dark',reveal='dwood',frame=('dwood',.1,.04)),dict(x=w*.72,z=1.,w=1.1,h=.9,depth=.1,back='!win',uvr=L.W8(1),reveal='dwood',frame=('dwood',.08,.04))],2:[dict(x=w*.5,z=1.,w=1.1,h=.9,depth=.1,back='!win',uvr=L.W8(1),reveal='dwood',frame=('dwood',.08,.04))]},z0=-.6);M.add('corr',[(-w/2-.4,-d/2-.6,2.45),(w/2+.4,-d/2-.6,2.45),(w/2+.4,d/2+.4,3.2),(-w/2-.4,d/2+.4,3.2)],[(0,0),(w,0),(w,d),(0,d)],[(0,1,2,3)]);[M.box('rust',a,b,2.75+.15*b,.5,.4,.16,rot=20) for a,b in((-w*.3,-.6),(w*.2,.8))];K.pipe([(w*.3,d*.2,2.6),(w*.3,d*.2,4.1)],.12,'iron',6)
    for a in((27,-15,-28,5.4,4.,'corr'),(20,-24,-10,5.,3.8,'dwood'),(33,-6,-60,5.,3.8,'corr'),(11,-31,6,5.4,3.8,'plast')):hut(*a)
    P.tent(25,-29,30,5,3.6,2.5,'canvas');[K.barrel(*q) for q in((23.6,-12.2,K.gz(23.6,-12.2)),(24.3,-12.,K.gz(24.3,-12)))];[K.crate(x,y,K.gz(x,y),.9) for x,y in((17.2,-20.8),(16.,-21.4),(17.,-19.4))]
    for x,y,r_ in((36,3.5,1.7),(35,7.4,1.5)):z=K.gz(x,y)-.3;M.tube('steel',[(x,y,z+1.6),(x,y,z+5.)],r_,14,cap=True);M.tube('steel',[(x,y,z+5),(x,y,z+5.6)],[r_,.2],14);[M.beam('iron',(x+r_*.8*C(a),y+r_*.8*S(a),z),(x+r_*.8*C(a),y+r_*.8*S(a),z+1.7),.16) for a in(.7,2.3,3.9,5.5)]
    F=[(38,-14),(33,-21),(26,-33),(14,-38)]
    for a,b in zip(F,F[1:]):
        n=int(math.dist(a,b)/3)
        for i in range(n+1):
            p=np.array(a)+(np.array(b)-np.array(a))*i/n;z=K.gz(*p);M.beam('iron',(*p,z-.3),(*p,z+2.4),.1)
            if i<n:
                q=np.array(a)+(np.array(b)-np.array(a))*(i+1)/n
                for k in(.4,.9,1.4,1.9,2.3):P.wire((*p,z+k),(*q,K.gz(*q)+k),.05,'iron')
    for x,y in((15,-14),(29,-22)):K.streetlamp(x,y,5.)
    K.man(18.4,-15.4,None,200,'teal','hair2',1.72);K.man(19.6,-15.9,None,30,'sheet','hair2',1.66)
    for i in range(6):   # 保育区的菜地
        a=5.+i*1.7;z=K.gz(a,-27);M.box('crop',a,-26.6,z-.3,.8,9.,.5);[K.bush(a,-30.6+k*1.1,.42,.5,'grass',2) for k in range(8)]
    P.fence([(3,-32),(3,-21.4),(15.4,-21.4)],1.,2.,'dwood');P.lattice((-33,-20,K.gz(-33,-20)-.3),(-33,-20,K.gz(-33,-20)+9),2.4,1.8,5,'rust',.2,.12);z=K.gz(-33,-20)+9;M.tube('rust',[(-33,-20,z),(-33,-20,z+.2),(-33,-20,z+2.6),(-33,-20,z+3.4)],[1.7,1.8,1.8,.2],14)      # 544 的旧水塔
    z=K.gz(-22,-24);M.tube('dwood',[(-24,-24,z+1.2),(-22,-24,z+1.25),(-20,-24,z+1.2)],[1.25,1.45,1.25],14,cap=True);[M.tube('iron',[(q-.1,-24,z+1.24),(q+.1,-24,z+1.24)],1.44,14) for q in(-23.3,-20.7)]
    P.car(-28,-13,34,'rust');P.car(-32,-6,80,'rust',roll=1.57)
    ok=lambda x,y:hyp(x,y)<R-6 and not(-26<x<24 and -5<y<18) and not(x>1 and y<0) and not(-38<x<-18 and -30<y<-8) and abs(x+17.5+.10*(y+4)*(y<0))>4 and not(x>32)
    print('树',K.scatter(26,lambda x,y:ok(x,y) and (y>17 or x<-27),lambda x,y:K.tree(x,y,rng.uniform(6,10)) if rng.random()<.6 else deadtree(K,x,y,rng.uniform(6,9)),gap=5),'草',K.scatter(120,lambda x,y:hyp(x,y)<R-3 and not(-23<x<21 and -1<y<16) and not(2<x<16 and -33<y<-20) and abs(x+17.5)>2.6,lambda x,y:K.bush(x,y,rng.uniform(.4,.9),rng.uniform(.4,.8),'grass'),gap=1.6))
    [K.bush(x,y,.5,.55,'grass') for x,y in((0,3.2),(5,3.4),(10.5,12.6),(7.4,3.),(12,3.))] if 0 else None
def main():
    nave();tower();inside();yard()
    a_,b_,c_=photo('withered_grass',4,8,mean=(148,140,104),sat=.4,flat=.4),photo('brown_mud_02',3,6,mean=(148,130,108),sat=.35,flat=.4),photo('gravel_road',3,6,mean=(168,162,150),sat=.2,flat=.4);n1,n2=fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4),fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
    def col(X,Y,g):
        c=mix(g(a_,8),g(b_,6),smooth(g(n1,34)+.25*(g(n2,9)-.5),.42,.62));d=np.minimum(np.maximum(np.abs(X+17.5+.004*(Y+4)**2)-1.9,Y),seg_d(X,Y,[(-18,-13),(4,-16),(22,-17),(36,-26)])-1.7)+(g(n2,6)-.5)*1.6;c=mix(g(c_,6),c,smooth(d,-.4,.7));q=box_d(X,Y,-23,21,-1,16);return mix(c,g(c_,6)*.9,(1-smooth(q+(g(n1,9)-.5)*3,0,3.4))*.7)
    K.done(col,skip=('ivy','leaf','grass','ray'),rad=6)
main()
