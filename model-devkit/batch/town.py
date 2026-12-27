"""共用的城市零件：有窗的外墙贴图、高楼、废楼、摩托和汽车以外的街上小东西。单位米，门脸朝本地 -y。"""
import math,numpy as np
from PIL import Image,ImageDraw,ImageFont
import land as L,stdtex as sx
from texkit import fbm,srgb
PI=math.pi;C,S=math.cos,math.sin
def fac(T,n,wall,glass,lit=.12,litc=(255,214,140),bay=3.2,fl=3.4,nx=5,ny=5,style='grid',seed=5,frame=None,broken=0.):
    """外墙贴图：一张 nx×ny 个开间。style grid 单窗 / strip 横长窗 / curtain 玻璃幕墙。"""
    def f():
        c=128;W,H=nx*c,ny*c;im=Image.new('RGB',(W,H),wall);d=ImageDraw.Draw(im);r=np.random.default_rng(seed);fr=frame or tuple(int(q*.72) for q in wall)
        for i in range(nx):
            for j in range(ny):
                x,y=i*c,j*c;k=r.uniform(.84,1.14);g=tuple(min(255,int(q*k)) for q in glass);on=r.random()<lit
                if on:g=tuple(int(q*v) for v in [r.uniform(.8,1)] for q in litc)
                b=(x+30,y+26,x+98,y+100) if style=='grid' else (x,y+34,x+c,y+94) if style=='strip' else (x+5,y+8,x+c-5,y+c-14)
                if style!='strip':d.rectangle((b[0]-6,b[1]-6,b[2]+6,b[3]+6),fill=fr)
                d.rectangle(b,fill=g)
                if r.random()<broken:d.rectangle(b,fill=(26,28,32));[d.polygon([(b[0],b[1]+20*q),(b[0]+r.uniform(14,40),b[1]+20*q+8),(b[0],b[1]+20*q+22)],fill=g) for q in range(3)]
                elif not on:d.polygon([(b[0],b[3]),(b[0],b[1]+26),(b[0]+44,b[1]),(b[0]+64,b[1])],fill=tuple(min(255,int(q*1.18+8)) for q in g))
                m=(b[0]+b[2])/2;d.line([(m,b[1]),(m,b[3])],fill=fr,width=5)
                if style=='grid':d.line([(b[0],b[1]+24),(b[2],b[1]+24)],fill=fr,width=4);d.rectangle((b[0]-9,b[3]+5,b[2]+9,b[3]+12),fill=tuple(min(255,int(q*1.12)) for q in wall))
                if style=='strip':d.line([(x,b[1]),(x+c,b[1])],fill=fr,width=5);d.line([(x,b[3]),(x+c,b[3])],fill=fr,width=5)
                if style=='curtain':d.rectangle((x,y+c-14,x+c,y+c),fill=wall)
        a=np.asarray(im,'f4')/255;y,x=np.mgrid[0:H,0:W];q=fbm(px=1024,seed=seed,lo=3,hi=120,beta=1.3)[(y*1024//H),(x*1024//W)];a=np.clip(a*(.84+.32*q)[...,None],0,1)
        Image.fromarray((a**.88*255).astype('u1')).resize((512,512),3).save(f'{T.D}/{n}.png')
    T.reg(n,(nx*bay,ny*fl),f)
def roofbits(K,w,d,z,m='steel',n=4,mast=0):
    """屋顶设备：机房、风机、水箱、管子、天线。本地坐标。"""
    M,r=K.M,K.rng;M.box(m,-w*.2,d*.12,z,w*.28,d*.34,2.6,top='conc');M.box('dark',-w*.2,d*.12-d*.17-.04,z+.1,1.,.08,2.)
    for i in range(n):x,y=w*(.06+.32*(i%2)),d*(-.3+.55*(i//2)/max(1,(n+1)//2-1 or 1));M.box(m,x,y,z,2.2,1.6,1.2);M.tube('dark',[(x,y,z+1.2),(x,y,z+1.36)],.6,8,cap=True)
    M.beam(m,(-w*.05,d*.1,z+.4),(w*.4,d*.1,z+.4),.3)
    if mast:M.tube(m,[(w*.3,d*.3,z),(w*.3,d*.3,z+mast)],[.2,.05],5);[M.beam(m,(w*.3-1.2+q*.4,d*.3,z+mast*(.6+q*.14)),(w*.3+1.2-q*.4,d*.3,z+mast*(.6+q*.14)),.08) for q in range(3)]
def highrise(K,x,y,rot,w,d,nf,face,trim='conc',base='conc',fl=3.4,z=None,ribs=2,belt=4,step=0,mast=0,glass=(1,3,7),door=5,down=1.):
    """一栋楼：底层真门窗，上面是有窗的贴图墙加竖肋、腰线、檐口、屋顶设备。step 是顶上收进去的层数。"""
    M=K.M;z=K.gz(x,y) if z is None else z;q=lambda a,b:[(-a/2,-b/2),(a/2,-b/2),(a/2,b/2),(-a/2,b/2)]
    with M.at(x,y,z,rot):
        P=q(w,d);B=4.6;O={}
        for i,l in enumerate((w,d,w,d)):
            n=max(2,int(l/3.6));O[i]=K.wins(l,n,.8,min(2.7,l/n*.76),2.9,glass,trim)
            if i in(0,2):O[i][n//2].update(z=.05,h=3.5,uvr=L.W8(door))
        M.walls(base,P,B,O,z0=-down);M.mould(trim,P,[(0,-.3),(.35,-.05),(.35,.35),(0,.45)],z=B)
        def body(a,b,z0,H,oy=0):
            p=[(u,v+oy) for u,v in q(a,b)];M.walls(face,p,z0+H,z0=z0,ov=-z0)
            if ribs:
                for l,ax in((a,0),(b,1)):
                    n=max(1,round(l/(3.2*ribs)))
                    for i in range(n+1):
                        u=-l/2+l*i/n
                        for e in(-1,1):M.beam(trim,((u,e*(b/2+.06)+oy,z0) if ax==0 else (e*(a/2+.06),u+oy,z0)),((u,e*(b/2+.06)+oy,z0+H) if ax==0 else (e*(a/2+.06),u+oy,z0+H)),.42,.3,caps=False)
            for k in range(belt,int(H/fl),belt) if belt else ():M.mould(trim,p,[(0,-.2),(.24,-.12),(.24,.2),(0,.28)],z=z0+k*fl)
            M.mould(trim,p,[(0,-.5),(.4,-.1),(.4,.9),(-.3,.9),(-.3,0)],z=z0+H);M.poly(base,p,z=z0+H+.02);return z0+H
        h=body(w,d,B,(nf-1-step)*fl)
        if step:h=body(w*.7,d*.72,h,step*fl);roofbits(K,w*.68,d*.7,h,mast=mast)
        else:roofbits(K,w,d,h,mast=mast)
    return z+h
def ruin(K,x,y,rot,w,d,nf,face,wall='conc',fl=3.4,z=None,cut=.55,slab='conc',bar='rust',seed=0):
    """塌了一角的楼：外墙顶高低不齐，断开的楼板一层层露出来，有柱子和钢筋。cut 是塌掉的那一角占多大。"""
    M,r=K.M,np.random.default_rng(seed+int(abs(x)*7+abs(y)*13));z=K.gz(x,y) if z is None else z;H=nf*fl
    with M.at(x,y,z,rot):
        cx=w/2-w*cut;P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        jag=lambda n,a,b:np.clip(np.linspace(a,b,n)+r.normal(0,.09,n),.10,1)*H
        S_=[jag(9,.98,.16),jag(7,.14,.5),jag(9,.52,1),jag(7,1,.96)]
        for i,h in enumerate(S_):
            a,b=np.array(P[i]),np.array(P[(i+1)%4]);l=float(np.linalg.norm(b-a));u=np.linspace(0,l,len(h));top=lambda q,u=u,h=h:float(np.interp(q,u,h));K.edge(a,b,H,face,seg=list(u[1:-1]),top=top,z0=-.8);t=(b-a)/l;nn=np.array([-t[1],t[0]])*.35
            for k in range(len(u)-1):   # 墙里面和墙头
                p,q=a+t*u[k],a+t*u[k+1];M.quad('dark',(*(q+nn),-.2),(*(p+nn),-.2),(*(p+nn),h[k]),(*(q+nn),h[k+1]));M.quad(wall,(*p,h[k]),(*q,h[k+1]),(*(q+nn),h[k+1]),(*(p+nn),h[k]))
        for f in range(1,nf):
            t=f/nf;x1=w/2-.4-w*cut*1.25*t+r.uniform(-.8,.8);x1=max(x1,-w/2+2);n=6;ed=[(x1+r.uniform(-.9,.9),-d/2+.36+(d-.72)*i/n) for i in range(n+1)];p=[(-w/2+.36,-d/2+.36)]+ed+[(-w/2+.36,d/2-.36)];M.poly(slab,p,z=f*fl);M.add(slab,[(*q,f*fl-.3) for q in p],[q for q in p],[tuple(range(len(p)))[::-1]])
            for a,b in zip(ed,ed[1:]):M.quad(slab,(*a,f*fl-.3),(*b,f*fl-.3),(*b,f*fl),(*a,f*fl))
            for a in ed[1:-1]:M.beam(bar,(*a,f*fl-.15),(a[0]+r.uniform(.4,1.4),a[1]+r.uniform(-.3,.3),f*fl-r.uniform(.1,1.1)),.06,caps=False)
        for i in range(3):
            for e in(-1,1):X=-w/2+w*(.25+.25*i);h=H*np.clip(1-(X+w/2)/w*cut*1.5+r.normal(0,.05),.12,.96);M.box(slab,X,e*d*.26,-.3,.55,.55,h)
        K.P.heap(w*.34,-d*.2,w*.24,H*.1+1,z=-.2,m='rub',n=8);K.P.rubble(w*.4,-d*.35,w*.36,16,z=0,m=('rub',slab),size=(.3,1.1))
def bench(K,x,y,rot,m='wood',z=None,l=2.):
    M=K.M
    with M.at(x,y,K.gz(x,y) if z is None else z,rot):M.box(m,0,0,.42,l,.5,.08,bot=True);M.box(m,0,.24,.5,l,.06,.5);[M.box('iron',e*(l/2-.25),0,0,.08,.46,.42) for e in(-1,1)]
def van(K,x,y,rot,m='white',z=None,L_=5.6,B=2.1,H=2.5,stripe=None,beacon=None,glass='dark'):
    """厢式车、救护车、指挥车。车头朝本地 +x。"""
    M=K.M
    with M.at(x,y,K.gz(x,y) if z is None else z,rot):
        pr=[(-L_/2,.4),(-L_/2,H),(L_*.18,H),(L_*.34,H*.58),(L_/2-.1,H*.5),(L_/2,.4)]
        for i,(a,b) in enumerate(zip(pr,pr[1:])):M.quad(glass if i==2 else m,(a[0],-B/2,a[1]),(a[0],B/2,a[1]),(b[0],B/2,b[1]),(b[0],-B/2,b[1]))
        for e in(-1,1):
            V=[(p[0],e*B/2,p[1]) for p in pr];M.add(m,V,pr,[tuple(range(6)) if e<0 else tuple(range(5,-1,-1))]);y1=e*(B/2+.012)
            V=[(L_*.05,y1,H*.56),(L_*.33,y1,H*.56),(L_*.19,y1,H*.92),(L_*.05,y1,H*.92)];M.add(glass,V,[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3) if e<0 else (3,2,1,0)])
            if stripe:V=[(-L_/2+.05,y1,H*.36),(L_/2-.1,y1,H*.36),(L_/2-.1,y1,H*.46),(-L_/2+.05,y1,H*.46)];M.add(stripe,V,[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3) if e<0 else (3,2,1,0)])
            for X in(-L_*.3,L_*.3):M.tube('dark',[(X,e*B*.40,.4),(X,e*(B/2+.04),.4)],.4,9,cap=True);M.tube('steel',[(X,e*B*.45,.4),(X,e*(B/2+.055),.4)],.2,7,cap=True)
            M.box('glow',L_/2-.02,e*B*.36,.75,.08,.34,.2);M.box('glowr',-L_/2,e*B*.4,.9,.06,.2,.3)
        if beacon:M.box(beacon,L_*.08,0,H,.4,B*.7,.2)
def crowd(K,P,cols,z=None,rot=None,h=(1.6,1.85),face=None):
    """一群人。face=(x,y) 时都朝那边看。"""
    for i,(x,y) in enumerate(P):
        a=math.degrees(math.atan2(face[1]-y,face[0]-x))+K.rng.uniform(-25,25) if face else (K.rng.uniform(0,360) if rot is None else rot+K.rng.uniform(-15,15));K.man(x,y,z,a,cols[i%len(cols)],('hair2','dark','hair')[int(K.rng.integers(3))],K.rng.uniform(*h),K.rng.uniform(.05,.6))
def script(T,n,text,col,bg=None,w=1024,h=300,size=230,face='STXINGKA.TTF',shear=.18,swash=True):
    """手写体招牌字。"""
    def f(d,im,W,H):
        if bg:d.rectangle((0,0,W,H),fill=bg)
        t=Image.new('L',(W,H),0);q=ImageDraw.Draw(t);F=ImageFont.truetype('C:/Windows/Fonts/'+face,size);b=q.textbbox((0,0),text,font=F);q.text(((W-b[2]+b[0])/2-b[0],(H-b[3]+b[1])/2-b[1]-(16 if swash else 0)),text,font=F,fill=255,stroke_width=3,stroke_fill=255)
        if swash:P=[(W*.10+W*.8*u,H*.90+H*.055*math.sin(u*5.6)) for u in np.linspace(0,1,60)];[q.ellipse((x-r,y-r,x+r,y+r),fill=255) for (x,y),r in zip(P,3+5*np.sin(np.linspace(0,PI,60)))]
        t=t.transform((W,H),Image.AFFINE,(1,shear,-shear*H/2,0,1,0),3);im.paste(Image.new(im.mode,(W,H),(*col,255) if im.mode=='RGBA' else col),(0,0),t)
    T.draw(n,w,h,f,cut=bg is None)
def prism(M,m,P,z0,z1,top=None):
    """平面多边形（逆时针）往上拉成块。"""
    M.walls(m,P,z1,z0=z0);M.poly(top or m,P,z=z1)
def potted(K,x,y,z,m='hedge',pot='white',h=1.3,r=.5):K.M.tube(pot,[(x,y,z),(x,y,z+.15),(x,y,z+.55)],[.2,.3,.34],8);L.crown(K.M,x,y,z+.4,r,h,m,K.rng,3,False)
def lathe(M,m,prof,n=16,x=0.,y=0.,amp=0.,k=8,twist=0.,skip=None,a0=0.,inside=False):
    """绕竖轴转出来的壳。prof [(半径,高)…]；amp 是花瓣形起伏，k 是瓣数，twist 每米转多少弧度。skip(角度,高) 为真的面不做。"""
    pt=lambda r,z,t:(x+r*(1+amp*C(k*(t-twist*z)))*C(t),y+r*(1+amp*C(k*(t-twist*z)))*S(t),z)
    v=0
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        l=math.hypot(r1-r0,z1-z0);rm=max(r0,r1)
        for i in range(n):
            t0,t1=a0+i/n*2*PI,a0+(i+1)/n*2*PI
            if skip and skip((t0+t1)/2%(2*PI),(z0+z1)/2):continue
            V=[pt(r0,z0,t0),pt(r0,z0,t1),pt(r1,z1,t1),pt(r1,z1,t0)];U=[(t0*rm,v),(t1*rm,v),(t1*rm,v+l),(t0*rm,v+l)];M.add(m,V,U,[(3,2,1,0) if inside else (0,1,2,3)])
        v+=l
def tuft(K,x,y,m,w=1.,h=.9,n=2):
    """一丛草：交叉的镂空片。"""
    z=K.gz(x,y)-.05;a0=K.rng.uniform(0,PI)
    for i in range(n):
        a=a0+i*PI/n;c,s=C(a)*w/2,S(a)*w/2;K.M.add('!'+m,[(x-c,y-s,z),(x+c,y+s,z),(x+c,y+s,z+h),(x-c,y-s,z+h)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
def grass(T,n,cols,k=150,seed=4):
    """一丛细叶草的镂空贴图。"""
    def f(d,im,w,h):
        r=np.random.default_rng(seed)
        for i in range(k):
            x=r.uniform(.12,.88)*w;l=r.uniform(.35,.95)*h*(1-abs(x/w-.5));b=r.uniform(-.16,.16)*w;c=cols[int(r.integers(len(cols)))];d.polygon([(x-4,h),(x+4,h),(x+b*.4+2,h-l*.6),(x+b,h-l),(x+b*.4-2,h-l*.6)],fill=(*c,255))
    T.draw(n,192,192,f,cut=True)
