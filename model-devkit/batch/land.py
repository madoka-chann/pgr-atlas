"""真实地形类地点共用的小函数。岸线、道路、水面上色、阔叶树、小人。"""
import os,math,struct,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
from shapely.geometry import LineString,Polygon,Point
import texkit as tk,terrain as tn,stage as st
from texkit import photo,fbm,mix,smooth,srgb
PI=math.pi;hyp=np.hypot
GEO=os.environ.get('PGR_GEO','')+'/'
# ── 真实地理数据（ETOPO5、Natural Earth，自己下载，放在 PGR_GEO）──
_z=None
def etopo(lat,lon):
    """双三次取样 ETOPO5，单位米。"""
    global _z
    if _z is None:_z=np.fromfile(GEO+'ETOPO5.DAT','>i2').reshape(2160,4320).astype('f4')
    lat,lon=np.asarray(lat,float),np.asarray(lon,float);return nd.map_coordinates(_z,[(90-lat)*12,(lon%360)*12],order=3,mode='nearest')
def shp(name,box):
    """读 shapefile 里和 box=(lon0,lat0,lon1,lat1) 相交的环。返回 [[环,…],…]。"""
    b=open(f'{GEO}{name}/{name}.shp','rb').read();o=100;R=[]
    while o<len(b):
        n=struct.unpack('>i',b[o+4:o+8])[0]*2;t=struct.unpack('<i',b[o+8:o+12])[0];p=o+12;o+=8+n
        if t not in(3,5):continue
        x0,y0,x1,y1=struct.unpack('<4d',b[p:p+32])
        if x1<box[0] or x0>box[2] or y1<box[1] or y0>box[3]:continue
        k,m=struct.unpack('<2i',b[p+32:p+40]);I=list(struct.unpack(f'<{k}i',b[p+40:p+40+4*k]))+[m];P=np.frombuffer(b,'<f8',2*m,p+40+4*k).reshape(-1,2);R.append([P[I[i]:I[i+1]] for i in range(k)])
    return R
# ── 地形 ──
def line_map(P,R,n=1024):
    """到折线的距离图和沿线里程图。"""
    g=np.linspace(-R,R,n);X,Y=np.meshgrid(g,g);D=np.full(X.shape,1e9);S=np.zeros(X.shape);s0=0
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float);v=b-a;L=np.linalg.norm(v);t=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/L**2,0,1);d=hyp(X-a[0]-v[0]*t,Y-a[1]-v[1]*t);m=d<D;D[m]=d[m];S[m]=(s0+t*L)[m];s0+=L
    return D.astype('f4'),S.astype('f4'),s0
def spline(P,n=60):
    from scipy.interpolate import splprep,splev
    t,_=splprep(np.array(P,float).T,s=0,k=min(3,len(P)-1));return np.array(splev(np.linspace(0,1,n),t)).T
def flatten(H,P,R,w,soft,sm=6):
    """把高度图 H 沿折线 P 压成平顺的路面。"""
    n=H.shape[0];D,S,L=line_map(P,R,n);q=LineString(P);m=80;Q=np.array([q.interpolate(i/m,normalized=True).coords[0] for i in range(m+1)]);z=tn.grid(H,R,Q[:,0],Q[:,1]);z=nd.gaussian_filter1d(z,sm,mode='nearest');Z=np.interp(S/L*m,np.arange(m+1),z);k=smooth(D,w,w+soft);return Z*(1-k)+H*k,D
# ── 贴图 ──
def cards(path,cols,seed=1,n=900,leaf=(.012,.024),shape='blob',px=256,ss=4,stem=None,dots=None):
    """镂空的叶丛。cols 从暗到亮。dots=(颜色,个数,半径) 在上面点花。"""
    w=px*ss;r=np.random.default_rng(seed);im=Image.new('RGBA',(w,w),(*cols[1],0));d=ImageDraw.Draw(im)
    def pt():
        while 1:
            x,y=r.uniform(-1,1,2);a=math.atan2(y,x);q=math.hypot(x,y)
            if shape=='bush':
                if y<-.1 and q>.93:continue
                if y>=-.1 and abs(x)>.9-.25*y:continue
                return x,y
            if q<.74+.16*math.sin(a*5+seed)+.08*math.sin(a*11+seed*2):return x,y
    if stem:
        for _ in range(9):x,y=pt();d.line([(w*.5,w*(.98 if shape=='bush' else .62)),(w*(.5+.3*x),w*(.5+.3*y)),(w*(.5+.46*x),w*(.5+.46*y))],fill=(*stem,255),width=int(ss*1.6))
    for i in range(n):
        x,y=pt();k=np.clip(.5-.42*y+.25*x*-1+r.normal(0,.22)+.25*(i/n-.5),0,.999)*(len(cols)-1);a,b=cols[int(k)],cols[min(len(cols)-1,int(k)+1)];f=k-int(k);c=tuple(int(a[q]*(1-f)+b[q]*f) for q in range(3));s=w*r.uniform(*leaf);t=r.uniform(0,PI);X,Y=w*(.5+.47*x),w*(.5+.47*y);e=[(X+s*math.cos(t+u)*q,Y+s*math.sin(t+u)*q) for u,q in((0,1),(1.2,.6),(PI,1),(PI+1.2,.6))];d.polygon(e,fill=(*c,255))
    if dots:
        c,m,s=dots
        for i in range(m):
            x,y=pt();X,Y=w*(.5+.46*x),w*(.5+.46*y);z=w*s*r.uniform(.7,1.25);v=r.uniform(.86,1.03);cc=tuple(min(255,int(q*v)) for q in c)
            for j in range(5):t=j/5*2*PI+i;d.ellipse((X+z*.62*math.cos(t)-z*.5,Y+z*.62*math.sin(t)-z*.5,X+z*.62*math.cos(t)+z*.5,Y+z*.62*math.sin(t)+z*.5),fill=(*cc,255))
    a=np.asarray(im,'f4')/255;al=a[...,3:];f=lambda x:x.reshape(px,ss,px,ss,-1).mean((1,3));A=f(al);C=f(a[...,:3]*al)/np.maximum(A,1e-4);C=np.where(A>1e-3,C,np.array(cols[1],'f4')/255);Image.fromarray((np.concatenate([C**.9,np.clip(A*1.7,0,1)],-1)*255).clip(0,255).astype('u1'),'RGBA').save(path)
def flat(D,n,c,k=.1,seed=9,px=64):
    a=np.ones((256,256,3),'f4')*srgb(*c)*(1-k+2*k*fbm(px=256,seed=seed,lo=3,hi=60,beta=1.2))[...,None];tk.out(np.clip(a,0,1)**.9,f'{D}/{n}.png',px=px)
# ── 植物、小人 ──
def crown(M,x,y,z,r,h,mat,rng,n=5,lid=True):
    """用交叉的镂空片拼一团树冠：几片竖的、两片斜的。"""
    a0=rng.uniform(0,PI)
    for i in range(n):
        a=a0+i/n*PI;c,s=math.cos(a),math.sin(a);t=rng.uniform(-.22,.22)*h;k=rng.uniform(.88,1.12);dx,dy=rng.normal(0,.08*r,2);p=lambda u,v:(x+dx+c*u*r*k-s*t*(v-.5)*2,y+dy+s*u*r*k+c*t*(v-.5)*2,z+v*h);M.add('!'+mat,[p(-1,0),p(1,0),p(1,1),p(-1,1)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    for q in(.42,.68) if lid else():
        w=r*(1.0 if q<.5 else .8);tx,ty=rng.uniform(-.25,.25,2);M.add('!'+mat,[(x+w*a,y+w*b,z+h*q+w*(a*tx+b*ty)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
def broadleaf(M,gz,x,y,H,rng,bark='bark',mat='leaf',k=5,spread=.36,z=None):
    """阔叶树：主干加几根枝，每根枝头一团叶子。约 100 面。"""
    z=gz(x,y)-.3 if z is None else z;l=rng.normal(0,.04*H,2);M.tube(bark,[(x,y,z),(x+l[0]*.4,y+l[1]*.4,z+H*.34),(x+l[0],y+l[1],z+H*.7)],[H*.03,H*.021,H*.008],5);a0=rng.uniform(0,6)
    for i in range(k):
        a=a0+i*2.4;q=H*spread*(.62 if i<k-1 else .05)*rng.uniform(.8,1.15);f=.42+.33*i/k;ex,ey,ez=x+l[0]*f+q*math.cos(a),y+l[1]*f+q*math.sin(a),z+H*(f+.12);M.tube(bark,[(x+l[0]*f*.7,y+l[1]*f*.7,z+H*(f-.1)),(ex,ey,ez)],[H*.011,H*.004],3);r=H*spread*rng.uniform(.5,.68);crown(M,ex,ey,ez-r*.75,r,r*1.75,mat,rng,3)
def pine(M,gz,x,y,H,rng,bark='pbark',mat='pine',z=None):
    """欧洲赤松：高而光的橙色树干，平顶的几层针叶团。约 60 面。"""
    z=gz(x,y)-.3 if z is None else z;l=rng.normal(0,.05*H,2);P=[(x,y,z),(x+l[0]*.3,y+l[1]*.3,z+H*.45),(x+l[0],y+l[1],z+H*.93)];M.tube(bark,P,[H*.022,H*.016,H*.006],5);a0=rng.uniform(0,6);n=int(rng.integers(4,7))
    for i in range(n):
        f=.52+.46*i/(n-1);a=a0+i*2.3;q=H*.15*(1.15-f*.85);cx,cy=x+l[0]*f+q*math.cos(a)*(i<n-1),y+l[1]*f+q*math.sin(a)*(i<n-1);r=H*.17*(1.25-.6*(f-.5)/.5)*rng.uniform(.85,1.15);crown(M,cx,cy,z+H*f-r*.45,r,r*1.05,mat,rng,2)
def bush(M,gz,x,y,r,h,mat,rng,n=3):
    crown(M,x,y,gz(x,y)-.12*h,r,h,mat,rng,n)
def man(M,x,y,z,rot=0,coat='dark',skin='skin',hair='dark',h=1.75,arm=0.):
    """小人：腿、外套、手臂、头，约 60 面。"""
    k=h/1.75
    with M.at(x,y,z,rot,scale=k):
        for e in(-1,1):M.tube('dark',[(0,e*.1,0),(0,e*.1,.85)],[.075,.095],5)
        M.tube(coat,[(0,0,.55),(0,0,1.02),(0,0,1.40),(0,0,1.50)],[.27,.20,.235,.09],7)
        for e in(-1,1):M.tube(coat,[(0,e*.24,1.40),(.06+arm*.2,e*.30,1.1),(.12+arm*.45,e*.27,.84+arm*.35)],[.075,.06,.05],4)
        M.tube(skin,[(0,0,1.46),(0,0,1.56),(0,0,1.68),(0,0,1.76)],[.06,.105,.105,.04],6);M.tube(hair,[(-.03,0,1.56),(-.025,0,1.70),(-.01,0,1.79)],[.118,.122,.05],6,cap=True)
# ── 水面 ──
class Water:
    """静水或小浪的颜色。d 是到岸的距离（水里为正，米）。"""
    def __init__(s,deep,mid,shoal,seed=7,scale=1.,foam=.5,rough=1.,caps=1.):
        s.c=[deep,mid,shoal];s.k=scale;s.rough=rough;s.caps=caps;s.foam=foam;s.a=fbm(px=1024,seed=seed,lo=6,hi=170,beta=1.45,ax=.8,ay=2.2);s.b=fbm(px=1024,seed=seed+1,lo=4,hi=170,beta=1.4);s.cel=np.abs(fbm(px=1024,seed=seed+2,lo=5,hi=95,beta=1.1)-.5)*2
    def __call__(s,X,Y,d,wide=9.):
        o=lambda c:np.ones(X.shape+(3,),'f4')*srgb(*c);k=s.k;r1,r2,m=tn.samp(s.a,X,Y,22*k,rot=.5),tn.samp(s.a,X,Y,8.5*k,rot=.95),tn.samp(s.b,X,Y,60*k,rot=.2);t=.5+s.rough*(.34*(r1-.5)+.42*(r2-.5))+.40*(m-.5);c=mix(o(s.c[0]),o(s.c[1]),smooth(t,.15,.95));c=mix(c,o(s.c[2]),(1-smooth(d,0,wide))*.72);lace=1-smooth(tn.samp(s.cel,X,Y,11*k,rot=.3),.05,.30);c=mix(c,o((226,235,238)),smooth(t,.80,.98)*.28*s.caps)
        return mix(c,o((236,241,242)),np.clip(((1-smooth(d,.2,1.5))*.8+(1-smooth(d,1.4,3.6))*lace*.8)*s.foam,0,1))
# ── 楼 ──
def win_atlas(path,seed=3):
    """窗户图集，4×2 格：木窗、双扇、宽横窗、暗窗、亮窗、门、铁窗、大玻璃。"""
    r=np.random.default_rng(seed);im=Image.new('RGB',(1024,512));d=ImageDraw.Draw(im)
    def cell(k,nx,ny,frame,glass,fw=12):
        x0,y0=k%4*256,k//4*256;d.rectangle((x0,y0,x0+255,y0+255),fill=frame);w,h=(256-fw)/nx,(256-fw)/ny
        for i in range(nx):
            for j in range(ny):
                v=r.uniform(.75,1.25);c=tuple(int(q*v) for q in glass);a=(x0+fw+i*w,y0+fw+j*h,x0+fw+(i+1)*w-fw,y0+fw+(j+1)*h-fw);d.rectangle(a,fill=c);d.polygon([(a[0],a[3]),(a[0],a[1]+(a[3]-a[1])*.5),(a[0]+(a[2]-a[0])*.7,a[1]),(a[2],a[1])],fill=tuple(int(q*1.22+8) for q in c))
    cell(0,2,3,(206,200,186),(62,78,90));cell(1,2,2,(188,184,172),(52,66,78));cell(2,4,2,(120,126,128),(70,92,104),8);cell(3,2,3,(150,140,124),(38,46,54));cell(4,2,3,(206,200,186),(150,140,106));cell(5,2,1,(86,66,50),(96,74,56),22);cell(6,5,4,(74,80,84),(78,100,110),6);cell(7,3,2,(92,98,102),(84,112,126),8)
    im.save(path)
W8=lambda k:((k%4)/4+.006,1-(k//4+1)/2+.006,(k%4+1)/4-.006,1-(k//4)/2-.006)
def gridwin(rng,L,n,z,w,h,k,dp=.3,rows=1,dz=3.4,**o):return [dict(x=(i+.5)*L/n,z=z+r*dz,w=w,h=h,depth=dp,back='!win',uvr=W8(int(rng.choice(k))),n=4,**o) for r in range(rows) for i in range(n)]
def block(M,rng,x,y,z,rot,w,d,floors,wall,trim='trim',roof='roof',base='stone',rh=2.8,style='old',fh=3.9,bay=3.4,down=1.5):
    """一栋老式楼房：门脸朝本地 -y。檐口、腰线、勒脚、四坡顶、烟囱。"""
    H=.9+fh*floors+.6;P=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
    with M.at(x,y,z,rot):
        O={}
        for i,L in enumerate((w,d,w,d)):
            n=max(2,int(L/bay));O[i]=[]
            for f in range(floors):
                g=gridwin(rng,L,n,.9+f*fh+.95,1.25,2.15 if f<floors-1 else 1.75,(0,0,0,1,3,4),reveal=trim)
                if f==0 and i==0:c=n//2;g[c].update(z=.1,h=3.1,w=1.7,uvr=W8(5))
                O[i]+=g
        M.walls(wall,P,H,O,z0=-down);M.mould(base,P,[(.16,-down),(.16,.8),(0,.92)]);M.mould(trim,P,[(0,0),(.18,.08),(.18,.34),(0,.42)],z=.9+fh-.35);M.mould(trim,P,[(0,-.55),(.42,-.15),(.42,.2),(-.1,.24)],z=H)
        M.gable(roof,-w/2,w/2,-d/2,d/2,H+.1,rh,over=.35,th=.12,hip0=d*.45,hip1=d*.45)
        for c in(-.28,.22):M.box(wall,w*c,rng.uniform(-.1,.1)*d,H+rh*.4,1.3,.9,rh*.95)
    return H
def lamp(M,x,y,z,h=5.2,m='iron'):
    M.tube(m,[(x,y,z),(x,y,z+.7),(x,y,z+h)],[.16,.08,.05],5);M.beam(m,(x-.5,y,z+h-.1),(x+.5,y,z+h-.1),.07,caps=False)
    for e in(-.5,.5):M.tube('lampg',[(x+e,y,z+h-.45),(x+e,y,z+h-.12)],[.17,.12],5,cap=True)
def boat(M,x,y,rot,L=16,B=4.2,z=0,hull='hull',deck='wood',cab='cab'):
    """小河轮：船身、甲板、驾驶室、栏杆。"""
    with M.at(x,y,z,rot):
        S=[(-.5,.42,.95),(-.38,.5,.85),(.1,.5,.85),(.32,.36,1.05),(.5,.03,1.5)]
        for (a,w0,h0),(b,w1,h1) in zip(S,S[1:]):
            for e in(-1,1):
                V=[(a*L,e*w0*B*.8,-.5),(b*L*.97,e*w1*B*.8,-.5),(b*L,e*w1*B,h1),(a*L,e*w0*B,h0)];M.add(hull,V,[(v[0],v[2]) for v in V],[(0,1,2,3) if e<0 else (3,2,1,0)])
            M.quad(deck,(a*L,-w0*B,h0-.12),(b*L,-w1*B,h1-.12),(b*L,w1*B,h1-.12),(a*L,w0*B,h0-.12))
        w0=S[0][1]*B;M.quad(hull,(-.5*L,w0,.95),(-.5*L,-w0,.95),(-.5*L,-w0*.8,-.5),(-.5*L,w0*.8,-.5))
        P=[(-.36*L,-.33*B),(.12*L,-.33*B),(.12*L,.33*B),(-.36*L,.33*B)];r=np.random.default_rng(5);n=max(3,int(.48*L/1.5));g=lambda q,m:gridwin(r,q,m,.85,1.05,.85,(1,3),dp=.08)
        M.walls(cab,P,2.2,{0:g(.48*L,n),2:g(.48*L,n),1:g(.66*B,2),3:g(.66*B,2)},z0=0,ov=0);M.poly(deck,[(p[0]*1.04,p[1]*1.08) for p in P],z=2.24);M.box(cab,.03*L,0,2.24,2.4,2.2,1.7,top=deck);M.box('dark',.03*L+1.22,0,3.0,.05,1.9,.65);M.tube('iron',[(-.12*L,0,2.2),(-.12*L,0,5.2)],[.07,.04],5)
