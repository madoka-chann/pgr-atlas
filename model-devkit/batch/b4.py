"""自建地点共用的小零件。单位米，x 东 y 北 z 上。
约定：朝向不写就是面朝 -y（南）。房间朝南剖开，只有地面、后墙、两侧墙。"""
import os,sys,math,numpy as np
HERE=os.path.dirname(os.path.abspath(sys.argv[0]));sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib')]   # HERE 是正在跑的那座的文件夹
import stdtex as sx,texkit as tk,terrain as tn,stage as st,land as L
from texkit import photo,fbm,mix,smooth,srgb
from meshkit import Mesh,PI
from parts import Parts
from PIL import Image,ImageDraw,ImageFont
C,S=math.cos,math.sin;hyp=np.hypot
class Tex:
    """贴图登记表。tex.py 里登记，直接运行 tex.py 才真的生成；model.py 只要格子大小。"""
    def __init__(s,here):s.D=here+'/_tex';s.SZ={};s.F=[];s.cut=[];s.flats()
    def reg(s,n,sz,f):s.SZ[n]=sz if isinstance(sz,tuple) else (sz,sz);s.F.append((n,f))
    def ph(s,n,src,size,cell,mean,sat=.4,con=1.,damp=0,**k):
        def f():a=photo(src,size,cell,mean=mean,sat=sat,contrast=con,**k);sx.save(sx.damp(a,damp) if damp else a,s.D,n)
        s.reg(n,cell,f)
    def std(s,n,kind,sz,/,**k):s.reg(n,sz,lambda:getattr(sx,kind)(s.D,n,**k))
    def clean(s,n,c,seed=3,k=.16,cell=4):s.reg(n,cell,lambda:sx.save(np.clip(srgb(*c)*(1-k/2+k*fbm(px=512,seed=seed,lo=2,hi=40,beta=1.3))[...,None],0,1),s.D,n))
    def flat(s,n,c):s.reg(n,1,lambda:L.flat(s.D,n,c))
    def flats(s):
        for n,c in(('skin',(222,186,164)),('hair',(196,200,210)),('hair2',(84,62,50)),('glow',(255,220,150)),('glowb',(120,214,250)),('glowr',(255,92,72)),('glowg',(120,240,150)),('lampg',(255,226,170)),('coatd',(50,54,64)),('coatw',(222,224,226)),('coatb',(76,100,150)),('coatr',(150,58,52))):s.flat(n,c)
    def grid(s,n,c0,c1,cell,k,line=.02,dark=.55,check=False,seed=8):
        """方格地砖或面板：cell 米一张，每边 k 格。"""
        def f():
            px=512;y,x=np.mgrid[0:px,0:px]/px*k;e=np.minimum(np.minimum(x%1,1-x%1),np.minimum(y%1,1-y%1));q=((np.floor(x)+np.floor(y))%2)[...,None] if check else (((np.floor(x)*7+np.floor(y)*13)%5)/5)[...,None];sx.save(np.clip((srgb(*c0)*(1-q)+srgb(*c1)*q)*(.86+.28*fbm(px=px,seed=seed,lo=3,hi=60,beta=1.2))[...,None]*(1-dark*(1-smooth(e,line,line*2.4)))[...,None],0,1),s.D,n)
        s.reg(n,cell,f)
    def win(s,n='win'):s.reg(n,1,lambda:L.win_atlas(f'{s.D}/{n}.png'))
    def cards(s,n,cols,/,**k):s.cut.append(n);s.reg(n,1,lambda:L.cards(f'{s.D}/{n}.png',cols,**k))
    def draw(s,n,w,h,f,cut=False,mode=None):
        """自己画的贴图。f(ImageDraw, 图, 宽, 高)。"""
        def g():im=Image.new('RGBA' if cut else 'RGB',(w,h),(0,0,0,0) if cut else (0,0,0));f(ImageDraw.Draw(im),im,w,h);im.save(f'{s.D}/{n}.png')
        if cut:s.cut.append(n)
        s.reg(n,1,g)
    def run(s):
        os.makedirs(s.D,exist_ok=True);want=set(sys.argv[1:])
        for n,f in s.F:
            if not want or n in want:f()
        print('贴图',len(s.F))
def font(px):return ImageFont.truetype(os.environ.get('FONT_ZH','C:/Windows/Fonts/msyhbd.ttc'),px)
class Kit:
    def __init__(s,T,R,base,seed=1,h=None,NT=4,step=2.6):
        s.T=T;s.R=R;s.base=base;s.NT=NT;s.step=step;s.rng=np.random.default_rng(seed);s.M=Mesh(dict(T.SZ));s.h=h or (lambda x,y:np.zeros(np.broadcast(np.asarray(x,float),np.asarray(y,float)).shape));s.gz=lambda x,y:float(np.asarray(s.h(np.array([float(x)]),np.array([float(y)]))).ravel()[0]);s.P=Parts(s.M,s.gz,s.rng);s.holes=[]
    # ── 面和墙 ──
    def card(s,m,x,y,z,w,h,rot=0,uv=(0,0,1,1)):
        """一张画、一块牌，朝本地 -y。"""
        a,b,c,d=uv
        with s.M.at(x,y,z,rot):s.M.add('!'+m,[(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[(a,b),(c,b),(c,d),(a,d)],[(0,1,2,3)])
    def floor(s,m,x0,x1,y0,y1,z):s.M.poly(m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z=z)
    def slab(s,m,x0,x1,y0,y1,z,t=.35,under=None):s.M.box(under or m,(x0+x1)/2,(y0+y1)/2,z-t,x1-x0,y1-y0,t,top=m,bot=True)
    def room(s,x0,x1,y0,y1,z,h,wall,floor=None,back=(),left=(),right=(),sides='lbr',ov=0):
        """朝里的墙。back/left/right 是开洞；left 从南往北量，right 从北往南量。"""
        M=s.M
        if floor:s.floor(floor,x0,x1,y0,y1,z+.02)
        if 'b' in sides:
            with M.at(x0,y1,z):M.panel(wall,x1-x0,h,back,ov=ov)
        if 'l' in sides:
            with M.at(x0,y0,z,90):M.panel(wall,y1-y0,h,left,ov=ov)
        if 'r' in sides:
            with M.at(x1,y1,z,-90):M.panel(wall,y1-y0,h,right,ov=ov)
    def pit(s,x0,x1,y0,y1,z,wall,floor,rim='conc',back=(),left=(),right=(),front=()):
        """地上挖开的地下室，四面墙朝里，口沿一圈边。"""
        s.holes.append((x0,x1,y0,y1));s.room(x0,x1,y0,y1,z,-z,wall,floor,back,left,right)
        with s.M.at(x1,y0,z,180):s.M.panel(wall,x1-x0,-z,front)
        s.M.mould(rim,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(-.02,-.35),(.5,-.35),(.5,.16),(-.02,.16)],z=.04)
    def door(s,x,z,w=1.3,h=2.4,fr='trim',k=5,arch=None,**o):return dict(x=x,z=z,w=w,h=h,depth=.18,back='!win',uvr=L.W8(k),reveal=fr,frame=(fr,.14,.06),arch=arch,**o)
    def wins(s,l,n,z,w,h,k=(0,1,3),fr='trim',arch=None,rows=1,dz=3.6,depth=.28,sill=False,skip=()):
        o=dict(arch=arch,depth=depth,back='!win',reveal=fr,frame=(fr,.13,.07))
        if sill:o['sill']=(fr,.12,.14,.16)
        return [dict(x=(i+.5)*l/n,z=z+r*dz,w=w,h=h,uvr=L.W8(int(s.rng.choice(k))),**o) for r in range(rows) for i in range(n) if (i,r) not in skip]
    def edge(s,a,b,H,m,opens=(),z=0.,**k):
        """a→b 走的一面外墙，外面在右手边。"""
        a,b=np.array(a,float),np.array(b,float);l=float(np.linalg.norm(b-a));t=(b-a)/l;o=np.array([t[1],-t[0]]);s.M.panel(m,l,H,opens,f=lambda u,d,v:(*(a+t*u+o*d),z+v),**k);return l
    def rail(s,P,m='steel',h=1.05,step=2.,t=.06,mid=1):
        for a,b in zip(P,P[1:]):
            a,b=np.array(a,float),np.array(b,float);n=max(1,round(float(np.linalg.norm(b-a))/step));[s.M.beam(m,a+[0,0,h*q],b+[0,0,h*q],t,caps=False) for q in np.linspace(1,0,mid+1,endpoint=False)]
            for i in range(n+1):p=a+(b-a)*i/n;s.M.beam(m,p,p+[0,0,h],t,caps=False)
    def stairs(s,m,x,y,z,w,rise,run,n,rot=0,solid=True):
        """从 (x,y,z) 朝本地 +y 往上走 n 级。"""
        with s.M.at(x,y,z,rot):
            for i in range(n):s.M.box(m,0,(i+.5)*run,0 if solid else i*rise,w,run*1.02,(i+1)*rise if solid else rise)
    # ── 灯 ──
    def tubelamp(s,x,y,z,l=2.,rot=0,m='glowb',body='steel'):
        with s.M.at(x,y,z,rot):s.M.box(body,0,0,.0,l,.34,.1,bot=True);s.M.box(m,0,0,-.08,l*.94,.2,.08,bot=True)
    def sconce(s,x,y,z,rot=0,m='brass'):
        with s.M.at(x,y,z,rot):s.M.beam(m,(0,0,0),(0,-.24,0),.07);s.M.tube('glow',[(0,-.26,0),(0,-.26,.36)],[.09,.15],6,cap=True)
    def chandelier(s,x,y,z,r=.9,n=8,drop=1.2,m='brass',ring=False):
        M=s.M;M.beam(m,(x,y,z+drop),(x,y,z),.06,caps=False)
        for i in range(n):
            a=i/n*2*PI;p=(x+r*C(a),y+r*S(a),z);M.beam(m,(x,y,z+(.1 if not ring else .5)),p,.055,caps=False);M.tube('glow',[(p[0],p[1],z+.05),(p[0],p[1],z+.36)],[.11,.06],5,cap=True)
            if ring:b=(i+1)/n*2*PI;M.beam(m,p,(x+r*C(b),y+r*S(b),z),.12,caps=False)
    # ── 家具 ──
    def table(s,x,y,z,w,d,m='dwood',rot=0,h=.76,leg=.1):
        with s.M.at(x,y,z,rot):
            s.M.box(m,0,0,h-.07,w,d,.07,bot=True)
            for a in(-1,1):
                for b in(-1,1):s.M.beam(m,(a*(w/2-leg),b*(d/2-leg),0),(a*(w/2-leg),b*(d/2-leg),h-.07),leg,caps=False)
    def chair(s,x,y,z,rot=0,m='wood',leg='dwood',k=1.1):
        """人坐上去面朝本地 -y。"""
        with s.M.at(x,y,z,rot,scale=k):
            [s.M.beam(leg,(a,b,0),(a,b,.45),.05,caps=False) for a in(-.2,.2) for b in(-.2,.2)];s.M.box(m,0,0,.43,.48,.48,.07);s.M.box(m,0,.21,.5,.46,.06,.55)
    def desk(s,x,y,z,w=2.2,d=1.,rot=0,m='dwood'):
        with s.M.at(x,y,z,rot):s.M.box(m,0,0,.74,w,d,.08);[s.M.box(m,e*(w/2-.3),0,0,.5,d*.9,.74) for e in(-1,1)];s.M.box(m,0,d*.4,.2,w-1,.05,.54)
    def sofa(s,x,y,z,rot=0,w=2.,m='red'):
        with s.M.at(x,y,z,rot):s.M.box(m,0,0,.1,w,.9,.35);s.M.box(m,0,.36,.4,w,.24,.6);[s.M.box(m,e*(w/2-.1),0,.4,.22,.9,.28) for e in(-1,1)]
    def bed(s,x,y,z,rot=0,m='iron',sheet='white',blanket='teal',l=2.2,w=1.1,rail=True):
        """床头在本地 +y。"""
        M=s.M
        with M.at(x,y,z,rot):
            for Y,h in((l/2,1.1),(-l/2,.8)):
                [M.beam(m,(e*w/2,Y,0),(e*w/2,Y,h),.07,caps=False) for e in(-1,1)];M.beam(m,(-w/2,Y,h),(w/2,Y,h),.07)
                if rail:[M.beam(m,(q*w,Y,.4),(q*w,Y,h),.035,caps=False) for q in(-.25,0,.25)]
            M.box(m,0,0,.34,w,l,.08);M.box(sheet,0,0,.42,w*.94,l*.97,.18);M.box(blanket,0,-l*.14,.44,w*1.0,l*.68,.2);M.box('white',0,l*.37,.6,w*.62,.42,.13,taper=.85)
    def puff(s,mat,x,y,z,r,sq=(1.,1.,1.),n=3):
        """圆滚滚的烟团：顶点共用，起伏是连续的，不像石头那样一面一面的。"""
        from meshkit import _ico
        V,F=_ico(n);V=np.asarray(V,float);V=V/np.linalg.norm(V,axis=1)[:,None];q=s.rng.normal(size=(9,3));q/=np.linalg.norm(q,axis=1)[:,None]
        k=.80+.34*np.max(np.clip((V@q.T-.55)/.45,0,1)**.8,axis=1);P=V*k[:,None]*np.array(sq)*r+np.array([x,y,z])
        s.M.add(mat,P,np.c_[np.arctan2(V[:,1],V[:,0])/PI*r,V[:,2]*r],[tuple(f) for f in F])
    def shelf(s,x,y,z,w=1.6,h=2.2,d=.45,rot=0,m='dwood',fill=('red','teal','brass','sheet'),n=4):
        M=s.M
        with M.at(x,y,z,rot):
            M.box(m,0,d/2-.03,0,w,.06,h);[M.box(m,e*(w/2-.03),0,0,.06,d,h) for e in(-1,1)]
            for i in range(n+1):M.box(m,0,0,i*(h-.06)/n,w,d,.06,bot=True)
            for i in range(n):
                u=-w/2+.12
                while u<w/2-.2 and fill:q=float(s.rng.uniform(.12,.42));M.box(str(s.rng.choice(fill)),u+q/2,0,i*(h-.06)/n+.06,q*.9,d*.7,float(s.rng.uniform(.5,.85))*(h/n-.1));u+=q
    def crate(s,x,y,z,w=.9,rot=None,m='wood',band='dwood',h=None):
        h=h or w
        with s.M.at(x,y,z,s.rng.uniform(0,90) if rot is None else rot):s.M.box(m,0,0,0,w,w,h);[s.M.box(band,0,0,q*h,w*1.04,w*1.04,.07) for q in(.08,.84)]
    def barrel(s,x,y,z,r=.36,h=1.,m='wood',band='iron',lie=None):
        P=[(0,0,0),(0,0,h*.5),(0,0,h)];mat=np.eye(4)
        if lie is not None:a=math.radians(lie);mat[:3,:3]=np.array([[S(a),0,C(a)],[-C(a),0,S(a)],[0,-1,0]]);mat[:3,3]=(0,0,r)
        with s.M.at(x,y,z,0,mat=mat):
            s.M.tube(m,P,[r*.86,r,r*.86],9,cap=True);s.M.poly(m,s.M.reg(9,r*.84)[::-1],z=.01)
            for q in(.2,.78):s.M.tube(band,[(0,0,h*q),(0,0,h*q+.07)],r*.985,9)
    def console(s,x,y,z,w=2.,rot=0,m='steel',scr='glowb'):
        with s.M.at(x,y,z,rot):
            s.M.box(m,0,0,0,w,.8,.8);s.M.quad('dark',(-w/2,-.4,.8),(w/2,-.4,.8),(w/2,.1,1.05),(-w/2,.1,1.05));s.M.box(m,0,.25,.8,w,.3,.9)
            n=max(1,int(w/.9));[s.M.box(scr,(i-(n-1)/2)*w/n,.08,1.12,w/n*.8,.04,.48) for i in range(n)]
    def screen(s,x,y,z,w,h,rot=0,m='glowb',fr='iron'):
        with s.M.at(x,y,z,rot):s.M.box(fr,0,.06,0,w+.2,.1,h+.2);s.M.box(m,0,-.01,.1,w,.05,h)
    def pod(s,x,y,z,rot=0,body='white',glass='glowb',h=2.6,r=.75):
        """竖着的胶囊舱。"""
        M=s.M
        with M.at(x,y,z,rot):M.tube(body,[(0,0,0),(0,0,.5),(0,0,.55)],[r*1.15,r*1.15,r],10,cap=True);M.tube(glass,[(0,0,.5),(0,0,h*.78)],r*.9,10);M.tube(body,[(0,0,h*.78),(0,0,h*.9),(0,0,h)],[r,r*.95,r*.4],10,cap=True)
    def pipe(s,P,r=.25,m='steel',n=7,rings=0):
        s.M.tube(m,P,r,n)
        a,b=np.array(P[0],float),np.array(P[-1],float)
        for i in range(rings):q=a+(b-a)*(i+.5)/rings;d=(b-a)/np.linalg.norm(b-a);s.M.tube(m,[q-d*.08,q+d*.08],r*1.25,n)
    def man(s,x,y,z=None,rot=0,c='coatd',hr='hair2',h=1.75,arm=.2):L.man(s.M,x,y,s.gz(x,y) if z is None else z,rot,c,hair=hr,h=h,arm=arm)
    def lie(s,x,y,z,rot,c='coatd',hr='hair2',h=1.7):
        """躺着的人，头在本地 +x。"""
        a=np.eye(4);a[:3,:3]=[[0,0,1],[0,1,0],[-1,0,0]];a[2,3]=.22
        with s.M.at(x,y,z,rot,mat=a):L.man(s.M,0,0,-h/2,0,c,hair=hr,h=h,arm=0)
    # ── 屋外 ──
    def streetlamp(s,x,y,h=5.2,m='iron'):L.lamp(s.M,x,y,s.gz(x,y),h,m)
    def tree(s,x,y,h,mat='leaf',k=5,spread=.36,bark='bark'):L.broadleaf(s.M,s.gz,x,y,h,s.rng,bark=bark,mat=mat,k=k,spread=spread)
    def bush(s,x,y,r=.8,h=1.,mat='hedge',n=2):L.crown(s.M,x,y,s.gz(x,y)-.1*h,r,h,mat,s.rng,n,False)
    def vine(s,x,y,z,w,h,rot=0,mat='ivy',n=4):
        """贴墙的藤叶：几张错开的镂空片，面朝本地 -y。"""
        with s.M.at(x,y,z,rot):
            for i in range(n):a=s.rng.uniform(.5,.9)*w;b=s.rng.uniform(.5,.85)*h;u=s.rng.uniform(-(w-a)/2,(w-a)/2);v=s.rng.uniform(0,h-b);d=-.12-.05*i;s.M.add('!'+mat,[(u-a/2,d,v),(u+a/2,d,v),(u+a/2,d-.05,v+b),(u-a/2,d-.05,v+b)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    def scatter(s,n,ok,f,r0=0,r1=None,gap=0,tries=40):
        """在圆盘上撒 n 个，ok(x,y) 说能不能放，f(x,y) 放。"""
        r1=r1 or s.R*.94;Q=[];k=0
        for _ in range(n*tries):
            a,q=s.rng.uniform(0,2*PI),math.sqrt(s.rng.uniform((r0/r1)**2,1))*r1;x,y=q*C(a),q*S(a)
            if ok(x,y) and all((x-u)**2+(y-v)**2>gap*gap for u,v in Q):f(x,y);Q.append((x,y));k+=1
            if k>=n:break
        return k
    def tower(s,x,y,z,r,h,m,n=12,cap='roof',ch=0,crown=True,win=0,out=.35,wk=(3,),fr=None):
        """圆塔：塔身、挑出的垛口、尖顶。"""
        M=s.M;P=M.reg(n,r,PI/n,x,y);L_=math.dist(P[0],P[1]);O={}
        if win:
            for i in range(n):
                if i%3==0:O[i]=[dict(x=L_/2,z=h*(q+.6)/win,w=min(.9,L_*.5),h=min(2.2,h/win*.5),arch='round',depth=.3,back='!win',uvr=L.W8(int(s.rng.choice(wk))),reveal=fr or m) for q in range(win) if (q+i//3)%2==0 or win<3]
        with M.at(0,0,z):M.walls(m,P,h,O)
        if crown:
            Q=M.reg(n,r+out,PI/n,x,y);M.mould(m,P,[(0,-1.),(out,0)],z=z+h);M.walls(m,Q,z+h+.7,z0=z+h);M.poly(m,Q,z=z+h+.02)
            for i in range(n):a=(i+1)/n*2*PI;M.box(m,x+(r+out-.18)*C(a),y+(r+out-.18)*S(a),z+h+.7,.36,L_*.52,.7,rot=math.degrees(a))
        if ch:q=r*.86 if crown else r*1.12;M.spire(cap,M.reg(n,q,PI/n,x,y),[(1,0),(.5,ch*.42),(0,ch)],z=z+h+(.02 if crown else -.05))
    # ── 收尾 ──
    def done(s,col=None,skip=(),hide=None,rad=8,ao_n=960,sk='skirt',extra=(),water=None):
        """铺地、侧面、烘地面、检查、存盘。col(X,Y,g) 返回地面颜色，g(图,米,转角) 取样。--mesh 只算网格。"""
        M=s.M;R=s.R;T=Disc2(R,s.NT,s.h,s.step,s.base);T.near=s.holes or None;e=[]
        for x0,x1,y0,y1 in s.holes:e+=[(x,y) for x in np.linspace(x0,x1,max(2,int((x1-x0)/1.2)+1)) for y in(y0,y1)]+[(x,y) for y in np.linspace(y0,y1,max(2,int((y1-y0)/1.2)+1)) for x in(x0,x1)]
        e+=list(extra);inh=lambda x,y:any(a-.3<=x<=b+.3 and c-.3<=y<=d+.3 for a,b,c,d in s.holes) or bool(hide and hide(x,y))
        T.mesh(M,skirt=None,extra=np.array(e) if e else None,hide=inh if s.holes or hide else None);st.skirt(M,R,s.gz,s.base,n=int(2*PI*R/T.step),water=water,mat=sk);ts=[k for k in M.d if k[0]=='t' and k[1:].isdigit()]
        st.clampbase(M,s.base);t=M.tris();print('出界',st.inside(M,R));print('最多的',sorted(t.items(),key=lambda x:-x[1])[:14]);miss=[k for k in M.d if k not in s.T.SZ and k not in ts];print('没登记的贴图',miss)
        if '--mesh' not in sys.argv:
            ao,_,_=tn.occlusion(M,R,s.h,n=ao_n,skip=(*ts,sk,*skip),rad=rad)
            def bake(X,Y):
                g=lambda a,m,r=0.:tn.samp(a,X,Y,m,rot=r);c=col(X,Y,g);A=np.clip(tn.grid(ao,R,X,Y)*1.08,.42,1);return np.clip(c*mix(srgb(108,120,150)*np.ones(c.shape,'f4'),np.ones(c.shape,'f4'),A),0,1)**.88
            T.bake(bake,s.T.D)
        M.save(HERE+'/_model.npz',s.T.D,meta={'cut':[k for k in s.T.cut if k in M.d]})
class Disc2(tn.Disc):
    """和 tn.Disc 一样，只是离坑边太近的地面格点先去掉，坑边的加密点全留下，免得坑口出锯齿。"""
    near=None
    def mesh(s,M,extra=None,hide=None,**k):
        if s.near is None or extra is None:return super().mesh(M,extra=extra,hide=hide,**k)
        D0=tn.Delaunay;E=np.asarray(extra,float);E=E[hyp(*E.T)<s.R-s.step*.3]
        def D(P):
            nr=int(2*math.pi*s.R/s.step);keep=np.ones(len(P),bool)
            for x0,x1,y0,y1 in s.near:
                x,y=P[:,0],P[:,1];d=np.maximum(np.maximum(x0-x,x-x1),np.maximum(y0-y,y-y1));keep&=~(np.abs(d)<s.step*.45)
            keep[:nr]=True;P2=np.r_[P[keep],E];P2=P2[np.unique(np.round(P2,3),axis=0,return_index=True)[1]];s.P2=P2;T=D0(P2);q=P2[T.simplices];return T,P2
        s.D=D;return s._mesh(M,hide,D)
    def _mesh(s,M,hide,D):
        R,st_=s.R,s.step;g=np.arange(-R,R+st_/2,st_);X,Y=np.meshgrid(g,g);P=np.c_[X.ravel(),Y.ravel()];P=P[hyp(*P.T)<R-st_*.55];nr=int(2*math.pi*R/st_);t=np.arange(nr)/nr*2*math.pi
        T,P=D(np.r_[np.c_[np.cos(t),np.sin(t)]*R,P]);T=T.simplices;a=P[T];ar=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);T=np.where(ar[:,None]<0,T[:,::-1],T);T=T[np.abs(ar)>1e-6];H=s.h(P[:,0],P[:,1]);polys={};k=1-2*tn.MARG/s.px
        for q in T:
            p=np.c_[P[q],H[q]]
            if hide is not None and all(hide(*v[:2]) for v in p) and hide(*p[:,:2].mean(0)):continue
            i0,j0=np.floor((p[:,:2].min(0)+R)/s.c+1e-6).astype(int);i1,j1=np.ceil((p[:,:2].max(0)+R)/s.c-1e-6).astype(int)-1
            for i in range(max(0,i0),min(s.N-1,i1)+1):
                for j in range(max(0,j0),min(s.N-1,j1)+1):
                    f=p if i0==i1 and j0==j1 else tn._clip(p,-R+i*s.c,-R+(i+1)*s.c,-R+j*s.c,-R+(j+1)*s.c)
                    if len(f)>2:polys.setdefault((i,j),[]).append(f)
        for (i,j),Q in polys.items():
            V=np.concatenate(Q);U=np.c_[((V[:,0]+R)/s.c-i),((V[:,1]+R)/s.c-j)]*k+tn.MARG/s.px;F=[];o=0
            for f in Q:F+=[(o,o+e,o+e+1) for e in range(1,len(f)-1)];o+=len(f)
            V2,ix=np.unique(np.round(V,4),axis=0,return_inverse=True);U2=np.zeros((len(V2),2));U2[ix.ravel()]=U;M.add(f'!t{i}{j}',V2,U2,ix.ravel()[np.array(F)])
one=lambda X:np.ones(np.shape(X)+(3,),'f4')
def rgb(X,c):return one(X)*srgb(*c)
def box_d(X,Y,x0,x1,y0,y1):
    """到矩形的距离，里面为负。"""
    return np.maximum(np.maximum(x0-X,X-x1),np.maximum(y0-Y,Y-y1))
def seg_d(X,Y,P):
    d=np.full(np.shape(X),1e9)
    for a,b in zip(P,P[1:]):a,b=np.array(a,float),np.array(b,float);v=b-a;t=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,hyp(X-a[0]-v[0]*t,Y-a[1]-v[1]*t))
    return d
