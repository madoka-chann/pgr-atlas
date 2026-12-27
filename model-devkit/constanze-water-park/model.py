# 半成品：第 2 批，没做完，没有接进地图
"""康斯塔雷耶水上游乐场（HD03511BA）：平衡木、浮球，最后一关是高悬在大水池上、湿滑的悬空桥，桥面中央会收缩折叠，只留两端的助跑平台。
摩天轮和过山车轨道切自游戏场景 Scene01302（剧情画面 184）；沙滩、玻璃大厅和闯关赛道照画面和正文自建。"""
import b4,game
from b4 import *
from tex import T
R=78.;PX0,PX1,PY0,PY1=-52.,46.,-34.,-8.;PZ=-3.2;WZ=-.7;SH=lambda x:14+3*np.sin(x*.07+.6)+1.2*np.sin(x*.19)   # 岸线
def h(x,y):x,y=np.asarray(x,float),np.asarray(y,float);return -1.4*smooth(y-SH(x),0,4)
K=b4.Kit(T,R,-6.,seed=3511,h=h,NT=4,step=2.4);M,rng,P=K.M,K.rng,K.P;BZ=7.;CY=-21.
def pool():
    """巨大的水池。"""
    K.pit(PX0,PX1,PY0,PY1,PZ,'pool','pool','trim');M.poly('water',[(PX0,PY0),(PX1,PY0),(PX1,PY1),(PX0,PY1)],z=WZ)
    for y in(PY0+2.2,PY1-2.2):   # 泳道浮标
        for i in range(48):x=PX0+1.5+i*2.;M.tube(('red','white')[i//2%2],[(x-.55,y,WZ+.05),(x+.55,y,WZ+.05)],.2,6,cap=True)
    for x,y in((PX0+6,PY0),(PX1-6,PY0),(PX0+6,PY1),(PX1-6,PY1)):
        for e in(-.35,.35):s=1 if y==PY1 else -1;M.tube('steel',[(x+e,y+s*.7,0),(x+e,y+s*.6,1.),(x+e,y-s*.3,1.),(x+e,y-s*.4,-2)],.06,5)
    for x,y,c in((-30,-29,'pink'),(-10,-13,'yellow'),(28,-30,'red'),(38,-14,'teal'),(-44,-12,'blue')):M.tube(c,[(x+1.1*C(t),y+1.1*S(t),WZ+.12) for t in np.linspace(0,2*PI,13)],.32,6)
def post(x,y,z,w=.5,m='white'):M.tube(m,[(x,y,PZ),(x,y,z)],w,8)
def deck(x0,x1,y,w,z,top='blue',legs=True):
    M.box('white',(x0+x1)/2,y,z-.6,x1-x0,w,.6,top=top,bot=True);M.box('strp',(x0+x1)/2,y-w/2-.03,z-.5,x1-x0,.05,.42)
    if legs:[(post(x,y+e*(w/2-.6),z-.6),M.tube('red',[(x,y+e*(w/2-.6),WZ-.1),(x,y+e*(w/2-.6),WZ+.7)],.62,8)) for x in((x0+x1)/2-(x1-x0)*.36,(x0+x1)/2+(x1-x0)*.36) for e in(-1,1)]
def course():
    # 起点塔和楼梯
    x=-47.;deck(-51,-43,CY,8,BZ);K.stairs('white',-47,PY0-10.2,0,2.6,BZ/16,.62,16,0,False);M.box('white',-47,(PY0+CY-4)/2+0,BZ-.4,3,abs(CY-4-PY0)+.4,.4,top='blue',bot=True);[M.beam('steel',(-47+e*1.4,PY0-10,1),(-47+e*1.4,PY0,BZ+1),.1) for e in(-1,1)];K.rail([(-51,CY-4,BZ),(-51,CY+4,BZ),(-43.4,CY+4,BZ)],'steel')
    [M.tube('yellow',[(-43.6,CY+e*3.6,BZ),(-43.6,CY+e*3.6,BZ+4.6)],.22,7) for e in(-1,1)];M.box('red',-43.6,CY,BZ+4.4,.5,8,1.3,bot=True);[M.rock('white',-43.9,CY+q,BZ+5.05,.3,rng,(.3,1,1),2) for q in(-2.6,-1.3,0,1.3,2.6)]
    # 平衡木
    for y,c in((CY-2,'yellow'),(CY+2,'pink')):M.tube(c,[(-43,y,BZ-.3),(-31,y,BZ-.3)],.34,9,cap=True);post(-37,y,BZ-.5,.28)
    deck(-31,-26.5,CY,7,BZ)
    # 浮球：四只大红球漂在两台之间，用柱子托着
    for i in range(4):
        u=-23.6+i*4.1;c=('red','yellow','red','yellow')[i];post(u,CY,BZ-3.4,.3,'steel');b=[(u,CY,BZ-1.75+1.75*S(t)) for t in np.linspace(-PI/2,PI/2,9)];M.tube(c,b,[max(.02,1.75*C(t)) for t in np.linspace(-PI/2,PI/2,9)],14);M.tube('white',[(u,CY,BZ-1.95),(u,CY,BZ-1.55)],1.78,14)
    # 终极挑战：悬空桥。左右助跑平台留着，中央折起来收在两头
    deck(-8,10,CY,6,BZ,'teal');deck(27,42,CY,8,BZ,'teal')
    for s,x in((1,10.),(-1,27.)):      # 折叠起来的桥面，像手风琴
        for i in range(5):a=x+s*i*.62;b=a+s*.31;M.quad('blue' if i%2 else 'white',(a,CY-3,BZ-.2),(b,CY-3,BZ-2.4),(b,CY+3,BZ-2.4),(a,CY+3,BZ-.2));M.quad('white' if i%2 else 'blue',(b,CY-3,BZ-2.4),(a+s*.62,CY-3,BZ-.2),(a+s*.62,CY+3,BZ-.2),(b,CY+3,BZ-2.4))
        M.box('glowr',x+s*.1,CY,BZ-.12,.3,6,.14)
    for e in(-1,1):   # 桥两侧的钢索和高塔，把桥吊着
        for x in(-8.4,42.4):M.tube('white',[(x,CY+e*4.6,PZ),(x,CY+e*4.6,BZ+13)],[.55,.38],8,cap=True);M.rock('red',x,CY+e*4.6,BZ+13.4,.6,rng,(1,1,1),2)
        P.cable((-8.4,CY+e*4.6,BZ+12.6),(42.4,CY+e*4.6,BZ+12.6),7.4,14,.2,'steel')
        for i in range(1,14):t=i/14;x=-8.4+50.8*t;z=BZ+12.6-7.4*4*t*(1-t);(x<10 or x>27) and M.beam('steel',(x,CY+e*4.6,z),(x,CY+e*3.,BZ-.2),.07,caps=False);9<x<28 and i%2 and M.quad(('red','yellow','teal','pink')[i%4],(x-.5,CY+e*4.6,z),(x+.5,CY+e*4.6,z),(x,CY+e*4.6,z-1.3),(x,CY+e*4.6,z-1.3))
    [M.beam('white',(x,CY-4.6,BZ+9),(x,CY+4.6,BZ+9),.5) for x in(-8.4,42.4)]
    [M.quad('water',(a-1.1,CY+b-.6,BZ+.03),(a+1.1,CY+b-.7,BZ+.03),(a+.9,CY+b+.6,BZ+.03),(a-1.2,CY+b+.5,BZ+.03)) for a,b in((-4,-1.2),(0,1.3),(5.6,-.8),(31,1.4))]   # 湿漉漉的桥面
    # 终点线
    K.card('chk',30.2,CY-4.05,BZ-.55,2,.5);M.quad('!chk',(29.4,CY-4,BZ+.04),(31.2,CY-4,BZ+.04),(31.2,CY+4,BZ+.04),(29.4,CY+4,BZ+.04),[(0,0),(1,0),(1,4),(0,4)]) if 0 else M.add('!chk',[(29.4,CY-4,BZ+.04),(31.2,CY-4,BZ+.04),(31.2,CY+4,BZ+.04),(29.4,CY+4,BZ+.04)],[(0,0),(.8,0),(.8,3.6),(0,3.6)],[(0,1,2,3)])
    [M.tube('blue',[(35,CY+e*3.7,BZ),(35,CY+e*3.7,BZ+5.4)],.26,7) for e in(-1,1)];M.box('yellow',35,CY,BZ+5.2,.5,8.4,1.5,bot=True);K.rail([(27.4,CY+4,BZ),(42,CY+4,BZ),(42,CY-4,BZ)],'steel')
    # 牵着手起跳的两个人
    K.man(13.2,CY-.6,BZ+1.1,20,'pink','hair2',1.68,.9);K.man(13.,CY+.6,BZ+1.,20,'coatw','hair2',1.8,.9)
    # 池底放出来的充气浮囊：从落水的地方一直铺到岸边
    for i in range(6):M.tube(('yellow','white')[i%2],[(16.+i*.9,CY-2-i*1.9-.9,WZ+.2),(20.+i*.9,CY-2-i*1.9-.9,WZ+.2)],.85,10,cap=True)
    # 岸边的工作人员和开关台
    M.box('white',22,PY0-3.4,0,2,1,1.1);M.box('glowr',22,PY0-3.5,1.1,.4,.4,.16);K.man(22,PY0-4.6,None,90,'red','hair2',1.78,.5);K.man(24.6,PY0-3.8,None,100,'red','hair',1.72,.9);M.tube('white',[(24.6,PY0-3.3,1.5),(24.7,PY0-2.8,1.6)],[.07,.24],8)
def hall():
    """画面 184 左边的玻璃大厅：几道波浪形的大屋顶。"""
    for j,(x0,x1,y0,y1,H) in enumerate(((-66,-38,-3,11,11.),(-40,-20,0,11,8.))):
        n=14;f=lambda t:H*(.55+.45*S(PI*(t*.92+.05)))+(1.2*S(t*2*PI));X=np.linspace(x0,x1,n+1);Z=[f(i/n) for i in range(n+1)]
        for a,b,p,q in zip(X,X[1:],Z,Z[1:]):
            M.quad('white',(a,y0-2,p+.35),(b,y0-2,q+.35),(b,y1+1,q+.35),(a,y1+1,p+.35));M.quad('trim',(a,y1+1,p),(b,y1+1,q),(b,y0-2,q),(a,y0-2,p));M.quad('blue',(a,y0-2,p),(b,y0-2,q),(b,y0-2,q+.35),(a,y0-2,p+.35))
            for y,o in((y0,1),(y1,-1)):V=[(a,y,0),(b,y,0),(b,y,q),(a,y,p)];M.add('glass',V,[(v[0],v[2]) for v in V],[(0,1,2,3) if o>0 else (3,2,1,0)])
            M.beam('steel',(a,y0-.1,0),(a,y0-.1,p),.24)
        for x,z in((x0,Z[0]),(x1,Z[-1])):s=1 if x==x1 else -1;V=[(x,y0,0),(x,y1,0),(x,y1,z),(x,y0,z)];M.add('glass',V,[(v[1],v[2]) for v in V],[(0,1,2,3) if s>0 else (3,2,1,0)])
        M.box('trim',(x0+x1)/2,y0-.2,0,x1-x0,.5,.6);M.box('dark',(x0+x1)/2,y0-.18,0,4,.3,3.2);M.box('pink' if j==0 else 'yellow',(x0+x1)/2,y0-.6,3.4,6,.5,1.3,bot=True);[M.box('glow',(x0+x1)/2+q,y0-.9,3.75,.6,.1,.6) for q in(-2,-1,0,1,2)]
def rides():
    game.put(M,'c1302',18.,40.,-.6,0,.205)
    x,y,z=26.,40.,1.5;k=.36;_,V,_,_,_=game.load('w1302');c=V-V.mean(0);w,E=np.linalg.eigh(c[:,:2].T@c[:,:2]);n=E[:,0];rot=-90-math.degrees(math.atan2(n[1],n[0]))+12;t=math.radians(rot);m=(V.min(0)+V.max(0))/2*k;game.put(M,'w1302',x-(m[0]*C(t)-m[1]*S(t)),y-(m[0]*S(t)+m[1]*C(t)),z,rot,k);cz=z+m[2]
    d=np.array([S(t+math.radians(-90)+PI/2) ,0]);a=math.radians(12);nx,ny=S(a),-C(a);ux,uy=C(a),S(a)
    for e in(-1,1):
        for s in(-1,1):M.beam('teal',(x+nx*e*4.6+ux*s*8,y+ny*e*4.6+uy*s*8,-1.6),(x+nx*e*2.6,y+ny*e*2.6,cz),1.,1.);M.box('conc',x+nx*e*4.6+ux*s*8,y+ny*e*4.6+uy*s*8,-2.4,2.8,2.8,2.)
    M.tube('red',[(x+nx*3.2,y+ny*3.2,cz),(x-nx*3.2,y-ny*3.2,cz)],1.,10,cap=True);M.box('wood',x,y-7,-1.2,18,5,1.6);[M.box('wood',x-2+q*0,y-12-i*4,-1.2,5,4,1.6) for q in(0,) for i in range(5)]
def balloon(x,y,z,r,c):
    t=np.linspace(-1.2,PI/2,9);M.tube('strp' if c else 'strb',[(x,y,z+r*S(a)) for a in t],[max(.03,r*C(a)) for a in t],14);[M.beam('iron',(x+e*r*.34,y+f*r*.34,z-r*.93),(x+e*.4,y+f*.4,z-r*1.5),.05,caps=False) for e in(-1,1) for f in(-1,1)];M.box('wood',x,y,z-r*1.5-.9,1.1,1.1,.9)
def beach():
    """沙滩上的翼形遮阳棚、躺椅、彩伞、海鸥，天上的热气球。"""
    for i,(x,y,r) in enumerate(((-58,-22,20),(-57,-38,10),(-34,-46,0),(-14,-50,-8),(4,-52,6),(44,-46,-16),(56,-30,-24),(59,-10,-20))):
        with M.at(x,y,0,r):
            A,B,C_,D=(-3.4,-1.2,.3),(3.2,-1.8,1.1),(2.2,1.6,3.6),(-2.6,1.8,4.4);M.add('!wing',[A,B,C_,D],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3),(3,2,1,0)]);[M.beam('navy',p,q,.13) for p,q in((A,D),(B,C_),(D,C_),(A,B))];M.beam('iron',(0,1.8,0),(-.2,1.7,4.),.14);[M.beam('iron',(0,1.8,.05),(1.3*C(a),1.8+1.3*S(a),.05),.1) for a in(.5,2.6,4.7)]
            for u in(-1.2,1.4):M.box('wood',u,-.4,.35,.7,1.5,.1,bot=True);M.quad('white',(u-.35,.35,.45),(u+.35,.35,.45),(u+.35,.95,1.1),(u-.35,.95,1.1));[M.beam('iron',(u+e*.3,f,0),(u+e*.3,f,.38),.06) for e in(-1,1) for f in(-1.,.3)]
    for x,y,c in((-24,-43,'red'),(14,-47,'yellow'),(34,-48,'teal'),(52,-20,'pink')):M.beam('white',(x,y,0),(x+.3,y,2.6),.1);M.spire(c,M.reg(10,1.8,0,x+.3,y),[(1,0),(.6,.45),(0,.7)],z=2.2)
    for x,y in((-36,-54),(30,-56),(10,-60)):   # 小卖亭：冰淇淋
        M.box('white',x,y,0,3.6,2.6,1.2,top='wood');[M.beam('steel',(x+a*1.7,y+b*1.2,1.2),(x+a*1.7,y+b*1.2,3.),.12) for a in(-1,1) for b in(-1,1)];M.box('strp',x,y,3.,4.4,3.4,.4,bot=True);M.tube('cream',[(x,y,3.4),(x,y,4.2)],[.1,.42],9);M.rock('pink',x,y,4.45,.46,rng,(1,1,.9),2)
    for x,y,z,r,c in((-34,22,38,4.2,1),(-8,30,31,3.,0),(52,18,42,3.6,1),(-58,14,29,2.8,0)):balloon(x,y,z,r,c)
    for x,y in((-68,-14),(-66,-28),(-48,-50),(46,-56),(64,-24),(68,-2),(22,-66),(-20,-64)):   # 棕榈
        H=rng.uniform(6,8.5);b=rng.uniform(-1,1);M.tube('bark',[(x,y,-.2),(x+b*.4,y,H*.5),(x+b,y,H)],[.32,.24,.2],6);[M.add('!leaf',[(x+b,y,H),(x+b+1.9*C(a+.35),y+1.9*S(a+.35),H+.7),(x+b+3.4*C(a),y+3.4*S(a),H-.7),(x+b+1.9*C(a-.35),y+1.9*S(a-.35),H+.7)],[(0,.5),(.5,1),(1,.5),(.5,0)],[(0,1,2,3),(3,2,1,0)]) for a in np.linspace(0,2*PI,10)[:-1]]
    for i in range(20):x=rng.uniform(-60,60);y=rng.uniform(-60,-39);(hyp(x,y)<R-6 and abs(x+47)>5 and K.man(x,y,None,rng.uniform(0,360),('red','teal','yellow','white','navy')[i%5],('hair','hair2')[i%2],rng.uniform(1.6,1.82),rng.uniform(.1,.9)))
    for i in range(26):x=rng.uniform(-70,-10) if i%2 else rng.uniform(48,72);y=float(SH(x))+rng.uniform(-1,1.4);hyp(x,y)<R-3 and M.rock('rock',x,y,-.4,rng.uniform(.4,1.1),rng,(1,1,.7),1)
def main():
    pool();course();hall();rides();beach()
    sd,pv=photo('coast_sand_05',4,8,mean=(238,224,194),sat=.4,flat=.4,contrast=.8),photo('cobblestone_floor_08',3,6,mean=(226,222,212),sat=.12,flat=.4);n2=fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1);W=L.Water((44,140,170),(84,186,200),(170,224,222),seed=7,scale=1.2,foam=.7,caps=.3)
    def col(X,Y,g):
        d=SH(X)-Y;c=mix(g(pv,6),g(sd,8),smooth(np.minimum(box_d(X,Y,PX0-4,PX1+4,PY0-5,PY1+4),box_d(X,Y,-68,-18,-8,11))+(g(n2,7)-.5)*.5,-.1,.3));return mix(W(X,Y,-d),c,smooth(d+(g(n2,9)-.5),-.4,.8))
    K.done(col,skip=('leaf','water'),water=lambda x,y:SH(x)-y<0)
main()
