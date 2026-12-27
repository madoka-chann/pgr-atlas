"""这一批自建地点再加的零件：带厚度的断墙、房子、小船、栈桥、棕榈、货车。第一个参数都是 b4.Kit。"""
from b4 import *
def rwall(K,a,b,mat,H=None,pts=None,t=.6,inner=None,cap=None,opens=(),z=0.,z0=-.6,ends=(1,1)):
    """a→b 的厚墙，外面在右手边。pts=[(沿墙米数,高)…] 是断口；opens 是穿透的洞，写了 back 的在墙中间装窗。"""
    M=K.M;a,b=np.array(a,float),np.array(b,float);l=float(np.linalg.norm(b-a));d=(b-a)/l;n=np.array([-d[1],d[0]]);pts=pts or [(0,H),(l,H)]
    U,Z=[p[0] for p in pts],[p[1] for p in pts];top=lambda u:float(np.interp(u,U,Z));inner=inner or mat;cap=cap or mat;out=[];inn=[]
    for o in opens:
        back=o.get('back');out.append(dict(o,depth=t*.5 if back else t));q={k:v for k,v in o.items() if k not in('frame','sill')};q.update(x=l-o['x'],depth=t*.5 if back else .02);inn.append(q)
    mx=max(Z);M.panel(mat,l,mx,out,f=lambda u,e,v:(*(a+d*u-n*e),z+v),seg=[u for u in U if 0<u<l],top=top,z0=z0);M.panel(inner,l,mx,inn,f=lambda u,e,v:(*(b+n*t-d*u+n*e),z+v),seg=[l-u for u in U if 0<u<l],top=lambda u:top(l-u),z0=z0)
    for (u0,h0),(u1,h1) in zip(pts,pts[1:]):
        p,q=a+d*u0,a+d*u1;M.add(cap,[(*p,z+h0),(*q,z+h1),(*(q+n*t),z+h1),(*(p+n*t),z+h0)],[(u0,0),(u1+abs(h1-h0),0),(u1+abs(h1-h0),t),(u0,t)],[(0,1,2,3)])
    for p,h,e in((a,Z[0],ends[0]),(b,Z[-1],ends[1])):
        if e:M.add(cap,[(*p,z+z0),(*(p+n*t),z+z0),(*(p+n*t),z+h),(*p,z+h)],[(0,z0),(t,z0),(t,h),(0,h)],[(0,1,2,3)])
def jag(rng,l,hs,step=.9,k=.5):
    """把几个高度插成毛糙的断口：hs 均匀分布在 0..l。"""
    n=max(3,int(l/step));u=np.linspace(0,l,n+1);h=np.interp(u,np.linspace(0,l,len(hs)),hs)+rng.uniform(-k,k,n+1);out=[]
    for i in range(n+1):
        out.append((float(u[i]),max(.15,float(h[i]))))
        if i<n and i%2==0:out.append((float(u[i]+step*.12),max(.15,float(h[i]+rng.uniform(-k,k)*.8))))
    return out
def house(K,x,y,rot,w,d,h,rh,wall,roof='roof',trim='trim',base='stone',z=None,door=True,win=(0,1,3),chim='brick',shut=None,porch=False,fl=3.,over=.5,bay=2.8,hip=0,ww=1.05,wh=1.4,down=.8,gable=None,sag=0.,dk=5,step=True):
    """一座小房子，门朝本地 -y：勒脚、角板、窗台、门、台阶、檐、烟囱，可带百叶和门廊。"""
    M,rng=K.M,K.rng;z=K.gz(x,y) if z is None else z;q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];rows=max(1,int(h/fl+.2))
    with M.at(x,y,z,rot):
        O={}
        for i in range(4):
            l=math.dist(q[i],q[(i+1)%4]);n=max(1,round(l/bay));O[i]=[]
            for r in range(rows):
                for j in range(n):
                    u=(j+.5)*l/n;dr=door and i==0 and r==0 and j==n//2
                    if dr:O[i].append(dict(x=u,z=.12,w=1.15,h=2.2,depth=.14,back='!win',uvr=L.W8(dk),reveal=trim,frame=(trim,.14,.06)))
                    elif rng.random()<.92:
                        O[i].append(dict(x=u,z=.95+r*fl,w=ww,h=wh,depth=.16,back='!win',uvr=L.W8(int(rng.choice(win))),reveal=trim,frame=(trim,.11,.05),sill=(trim,.08,.08,.12)))
                        if shut:
                            ta=(np.array(q[(i+1)%4])-np.array(q[i]))/l;no=np.array([ta[1],-ta[0]])
                            for e in(-1,1):c=np.array(q[i])+ta*(u+e*(ww/2+.36))+no*.05;M.box(shut,c[0],c[1],.95+r*fl,.46,.06,wh,rot=math.degrees(math.atan2(ta[1],ta[0])))
        M.walls(wall,q,h,O,z0=-down);M.mould(base,q,[(.1,-down),(.1,.32),(0,.4)])
        if gable!='flat':
            M.gable(roof,-w/2,w/2,-d/2,d/2,h,rh,wall=wall,over=over,th=.16,fascia=trim,hip0=hip,hip1=hip,sag=sag)
            if not hip:M.ridge(trim,(-w/2-over,0,h+rh+.02),(w/2+over,0,h+rh+.02),.34,.1)
        else:M.poly(roof,q,z=h-.3);M.mould(trim,q,[(0,-.5),(.22,-.2),(.22,.25),(-.2,.3),(-.2,-.3)],z=h)
        for a,b in q:M.box(trim,a*1.004,b*1.004,-.1,.2,.2,h)
        if chim:M.box(chim,w*.27,d*.12,h+(rh*.35 if gable!='flat' else -.3),.8,.7,rh*.95+.6,top='dark');M.box(trim,w*.27,d*.12,h+(rh*1.3 if gable!='flat' else rh*.9)+.3,.95,.85,.14)
        n=max(1,round(w/bay));u=-w/2+(n//2+.5)*w/n
        if door and step:M.box(base,u,-d/2-.45,-down,1.9,.9,down+.12);M.box(base,u,-d/2-1.05,-down,2.1,.4,down-.04)
        if porch:
            M.box('wood',0,-d/2-1.1,-down,w*.8,2.2,down+.1);[M.box(trim,e*w*.38,-d/2-2.05,.1,.15,.15,2.3) for e in(-1,-.33,.33,1)];M.quad(roof,(-w*.43,-d/2-2.5,2.35),(w*.43,-d/2-2.5,2.35),(w*.43,-d/2+.02,3.05),(-w*.43,-d/2+.02,3.05));M.box(trim,0,-d/2-2.45,2.2,w*.86,.1,.16)
def skiff(K,x,y,z,rot,l=5.,b=1.7,m='hull',in_='wood',rim='trim',roll=0.,sail=None,oars=True):
    """敞口小木船：有舷、舱底、坐板。"""
    M=K.M;c,s=C(roll),S(roll);R_=np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
    st_=[(-.5,.34,.62),(-.25,.48,.52),(.1,.5,.52),(.34,.33,.62),(.5,.02,.86)]
    with M.at(x,y,z,rot,mat=R_):
        for (a,w0,h0),(q,w1,h1) in zip(st_,st_[1:]):
            for e in(-1,1):
                A,B,D,E_=(a*l,e*w0*b,h0),(q*l,e*w1*b,h1),(q*l*.94,e*w1*b*.55,0),(a*l*.94,e*w0*b*.55,0);M.quad(m,E_,D,B,A);k=.9;M.quad(in_,(E_[0],E_[1]*k,.09),(D[0],D[1]*k,.09),(B[0],B[1]*k,B[2]),(A[0],A[1]*k,A[2]));M.quad(rim,A,B,(B[0],B[1]*k,B[2]+.02),(A[0],A[1]*k,A[2]+.02))
            M.quad(in_,(a*l*.94,-w0*b*.5,.1),(q*l*.94,-w1*b*.5,.1),(q*l*.94,w1*b*.5,.1),(a*l*.94,w0*b*.5,.1));M.quad(m,(a*l*.94,-w0*b*.55,0),(q*l*.94,-w1*b*.55,0),(q*l*.94,w1*b*.55,0),(a*l*.94,w0*b*.55,0))
        w0=st_[0][1]*b;M.quad(m,(-.5*l,w0,.62),(-.5*l,-w0,.62),(-.47*l,-w0*.55,0),(-.47*l,w0*.55,0));[M.box(in_,q*l,0,.36,.26,b*.86,.05,bot=True) for q in(-.28,0,.24)]
        if oars:[M.beam(in_,(-.3*l,e*b*.2,.45),(.3*l,e*b*.28,.5),.05) for e in(-1,1)]
        if sail:M.beam(rim,(.12*l,0,.1),(.12*l,0,l*.95),.09);M.add(sail,[(.1*l,0,l*.9),(.1*l,0,.9),(-.42*l,.25,1.),(-.3*l,.3,l*.55)],[(0,3),(0,0),(3,0),(2,2)],[(0,1,2,3)]);M.beam(rim,(.12*l,0,.85),(-.45*l,.25,.95),.06)
def jetty(K,P,w=2.2,z=1.,m='wood',pile='dwood',rail=None,depth=2.6,step=2.6,plank=.45,miss=.04):
    """沿折线的木栈桥：一块块板、桩、横梁。"""
    M,rng=K.M,K.rng
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float);l=float(np.linalg.norm(b-a));d=(b-a)/l;n=np.array([-d[1],d[0]]);r=math.degrees(math.atan2(d[1],d[0]));k=int(l/plank)
        for i in range(k):
            if rng.random()>miss:c=a+d*(i+.5)*l/k;M.box(m,c[0],c[1],z-.08+rng.uniform(-.015,.015),l/k*.9,w*rng.uniform(.97,1.05),.08,rot=r+rng.uniform(-1,1))
        [M.beam(pile,(*(a+n*e*w*.36),z-.2),(*(b+n*e*w*.36),z-.2),.16,.2) for e in(-1,1)]
        for i in range(int(l/step)+1):
            c=a+d*min(l,i*step)
            for e in(-1,1):p=c+n*e*w*.46;M.tube(pile,[(*p,z-depth),(*p,z+(.95 if rail else .3))],.11,6,cap=True)
        if rail:[M.beam(rail,(*(a+n*e*w*.46),z+q),(*(b+n*e*w*.46),z+q),.07) for e in(-1,1) for q in(.5,.9)]
def palm(K,x,y,h,mat='frond',bark='bark',n=10,z=None):
    """棕榈：弯树干，折两段下垂的镂空叶。"""
    M,rng=K.M,K.rng;z=K.gz(x,y)-.3 if z is None else z;l=rng.normal(0,.09,2)*h;P=[(x,y,z),(x+l[0]*.2,y+l[1]*.2,z+h*.35),(x+l[0]*.55,y+l[1]*.55,z+h*.7),(x+l[0],y+l[1],z+h)];r=.14+h*.01;M.tube(bark,P,[r*1.5,r,r*.85,r*.8],6);c=np.array(P[3]);a0=rng.uniform(0,6);F=2.+h*.2
    for i in range(n):
        a=a0+i*2.4;up=(.8,.4,.05)[i%3];d=np.array([C(a),S(a),0]);s=np.array([-S(a),C(a),0])*F*.2;p1=c+d*F*.5+[0,0,F*.36*up];p2=c+d*F*.98+[0,0,F*(.12*up-.38)];M.add('!'+mat,[c-s,c+s,p1+s,p1-s,p2+s,p2-s],[(0,0),(1,0),(1,.5),(0,.5),(1,1),(0,1)],[(0,1,2,3),(3,2,4,5)])
def frond_tex(T,n='frond',c0=(66,98,58),c1=(120,150,84)):
    def f(d,im,w,h):
        r=np.random.default_rng(5);d.line([(w/2,h),(w/2,h*.02)],fill=(142,150,96,255),width=6)
        for i in range(46):
            y=h*(1-i/47);l=w*.48*math.sin(min(1,.25+i/20)*1.57)*(1 if i<34 else (47-i)/13)
            for e in(-1,1):k=r.uniform(0,1);d.polygon([(w/2,y),(w/2+e*l,y-h*.10-r.uniform(0,6)),(w/2+e*l*.5,y-h*.075),(w/2,y-7)],fill=tuple(int(a*(1-k)+b*k) for a,b in zip(c0,c1))+(255,))
    T.draw(n,256,256,f,cut=True)
def rays_tex(T,n='ray',c=(255,240,206)):
    """光柱：一道道细的镂空条，越往下越稀。"""
    def f(d,im,w,h):
        r=np.random.default_rng(4)
        for i in range(34):x=r.uniform(4,w-4);y=r.uniform(.45,1)*h;d.line([(x,0),(x,y)],fill=(*c,255),width=1 if i%4 else 2)
    T.draw(n,256,256,f,cut=True)
def heapwall(K,a,b,n,m,size=(.25,.7),w=1.6):
    for _ in range(n):t=K.rng.random();x=a[0]+(b[0]-a[0])*t+K.rng.normal(0,w*.5);y=a[1]+(b[1]-a[1])*t+K.rng.normal(0,w*.5);r=K.rng.uniform(*size);K.M.box(m[int(K.rng.integers(len(m)))],x,y,K.gz(x,y)-.08,r*1.7,r,r*.8,rot=K.rng.uniform(0,180),taper=K.rng.uniform(.8,1)) if K.rng.random()<.6 else K.M.rock(m[int(K.rng.integers(len(m)))],x,y,K.gz(x,y)+.08,r*.6,K.rng)
def lorry(K,x,y,rot,cab='teal',body='canvas',z=None,load=None):
    """两轴运货车，车头朝本地 +x。body=None 是平板。"""
    M=K.M;z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,rot):
        M.box('iron',-.3,0,.6,7.,1.1,.24,bot=True);M.box(cab,2.5,0,.7,1.5,2.2,1.9,taper=.93,bot=True);M.box(cab,3.6,0,.7,.9,2.,1.,taper=.95,bot=True);M.quad('dark',(3.26,-.95,1.72),(3.26,.95,1.72),(3.22,.88,2.45),(3.22,-.88,2.45));[M.quad('dark',(2.,e*1.1,1.65),(3.,e*1.1,1.65),(2.95,e*1.05,2.4),(2.,e*1.05,2.4)) for e in(-1,1)];M.box('iron',4.1,0,.5,.12,2.1,.3,bot=True);[M.box('glow',4.07,e*.75,1.1,.06,.28,.22) for e in(-1,1)]
        M.box('wood',-1.3,0,.86,5.4,2.3,.12,bot=True)
        if body:M.box(body,-1.3,0,.98,5.3,2.25,1.5);P=[(-1.12,2.48),(-.7,2.85),(.7,2.85),(1.12,2.48)];[M.quad(body,(-3.95,p[0],p[1]),(1.35,p[0],p[1]),(1.35,q[0],q[1]),(-3.95,q[0],q[1])) for p,q in zip(P,P[1:])];[M.add(body,[(X,*p) for p in P],[p for p in P],[(0,1,2,3)]) for X in(-3.95,1.35)]
        else:[M.box('wood',-1.3,e*1.13,.98,5.4,.06,.5) for e in(-1,1)];M.box('wood',-3.97,0,.98,.06,2.3,.5)
        for X in(3.,-2.6):
            for e in(-1,1):M.tube('dark',[(X,e*.78,.48),(X,e*1.12,.48)],.48,12,cap=True);M.tube('steel',[(X,e*1.10,.48),(X,e*1.14,.48)],.24,8,cap=True)
        if load:load(M)
def suv(K,x,y,rot,m='green',z=None,glass='dark'):
    """越野车，车头朝本地 +x：方顶、备胎、行李架。"""
    M=K.M;z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,rot):
        M.box(m,0,0,.5,4.7,1.9,.62,bot=True);M.box(m,-.55,0,1.12,3.3,1.76,.72,taper=.93);M.box(m,1.72,0,1.12,1.2,1.7,.1);[M.quad(glass,(q-.62,e*.885,1.2),(q+.4,e*.885,1.2),(q+.38,e*.845,1.72),(q-.6,e*.845,1.72)) for q in(-1.35,-.2) for e in(-1,1)];M.quad(glass,(1.13,-.8,1.2),(1.13,.8,1.2),(1.02,.76,1.76),(1.02,-.76,1.76));M.quad(glass,(-2.215,-.78,1.2),(-2.215,.78,1.2),(-2.12,.74,1.74),(-2.12,-.74,1.74))
        M.box('iron',2.38,0,.42,.14,1.9,.26,bot=True);M.box('iron',-2.38,0,.42,.14,1.9,.26,bot=True);[M.box('glow',2.36,e*.68,.8,.05,.3,.2) for e in(-1,1)];[M.box('red',-2.36,e*.8,.8,.05,.16,.24) for e in(-1,1)];M.tube('dark',[(-2.36,0,1.05),(-2.62,0,1.05)],.36,12,cap=True);M.box('iron',-.6,0,1.88,2.4,1.5,.05);[M.box(c,p,o,1.93,.7,.55,.3) for c,p,o in(('canvas',-1.2,.3),('sheet',-.4,-.3),('canvas',.1,.35))]
        for X in(1.45,-1.45):
            for e in(-1,1):M.tube('dark',[(X,e*.72,.4),(X,e*1.,.4)],.4,12,cap=True);M.tube('steel',[(X,e*.98,.4),(X,e*1.02,.4)],.2,8,cap=True)
def deadtree(K,x,y,h,m='bark',n=8):
    M=K.M;z=K.gz(x,y)-.3;l=K.rng.normal(0,.05*h,2);M.tube(m,[(x,y,z),(x+l[0]*.4,y+l[1]*.4,z+h*.4),(x+l[0],y+l[1],z+h*.85)],[h*.03,h*.02,h*.007],6)
    for i in range(n):a=i*2.4+K.rng.uniform(0,1);f=.35+.45*i/n;q=h*.34*(1.15-f);p=(x+l[0]*f,y+l[1]*f,z+h*f);e=(p[0]+q*C(a),p[1]+q*S(a),z+h*(f+.18));M.tube(m,[p,e],[h*.011,h*.004],4);[M.beam(m,e,(e[0]+q*.4*C(a+g),e[1]+q*.4*S(a+g),e[2]+q*.3),h*.005,caps=False) for g in(-.6,.5)]
def std(T,skirt=(112,100,88)):
    """每座都用得上的材质。"""
    T.std('skirtw','skirtw',(24,12));T.std('steel','metal',(6,6),mean=(156,162,168),rust=.12);T.std('iron','metal',(6,6),mean=(62,66,72),rust=.2);T.std('rust','rust',(4,4),mean=(122,94,80));T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(108,94,80));T.std('skirt','skirt',(24,12),mean=skirt);T.std('canvas','canvas',(4,4),mean=(178,166,140));T.std('rock','rock',(6,6),mean=(136,132,126))
    for n,c,k in(('white',(230,230,226),7),('sheet',(226,218,198),8),('red',(172,54,50),4),('teal',(74,116,124),5),('navy',(56,70,110),6),('brass',(206,170,98),9),('green',(92,120,82),10)):T.clean(n,c,k)
    T.clean('black',(46,46,50),3);T.win()

def ashlar(T,n,c0,c1,cell=4,kx=4,ky=8,line=.035,dark=.42,seed=8,ph='plastered_wall_04'):
    """错缝的石砌墙：每块深浅不同，缝细，表面带照片质感。"""
    def f():
        a=photo(ph,cell/2,cell,mean=(200,200,200),sat=.1,contrast=1.1);px=a.shape[0];y,x=np.mgrid[0:px,0:px]/px;v=y*ky;r=np.floor(v);u=x*kx+.5*(r%2)+.13*np.sin(r*5.1);i=np.floor(u)%kx;q=np.sin(i*12.9898+r*78.233+seed)*43758.5;q=(q-np.floor(q))[...,None]
        w=cell/kx;hh=cell/ky;e=np.minimum(np.minimum(u%1,1-u%1)*w,np.minimum(v%1,1-v%1)*hh)+.02*(fbm(px=px,seed=seed+3,lo=20,hi=200,beta=1.)-.5);j=1-smooth(e,line*.4,line*1.3)
        sx.save(np.clip((srgb(*c0)*(1-q)+srgb(*c1)*q)*(a[...,:3]/a[...,:3].mean())*(.88+.24*fbm(px=px,seed=seed,lo=2,hi=20,beta=1.3))[...,None]*(1-dark*j)[...,None],0,1),T.D,n)
    T.reg(n,cell,f)
def flame_tex(T,n='ember',cols=((226,66,24),(255,132,40),(255,206,96),(255,244,196))):
    """镂空的火苗：一层套一层的火舌。"""
    def f(d,im,w,h):
        r=np.random.default_rng(7)
        for k,c in enumerate(cols):
            s=1-.24*k
            for x0,hh,ww in((.5,.97,.30),(.3,.62,.2),(.7,.7,.2),(.17,.36,.13),(.84,.42,.13),(.42,.8,.18),(.6,.86,.16)):
                P=[];n_=14;ph=r.uniform(0,6);X=.5+(x0-.5)*(1-.12*k);H_=hh*s
                for e in(-1,1):
                    for i in range(n_+1) if e<0 else range(n_,-1,-1):t=i/n_;q=ww*s*math.sin(min(1,.32+t*1.5)*PI/2+max(0,t-.4)*1.9)*(1-t)**.55;P.append((w*(X+e*q*.62+.05*s*math.sin(t*6+ph)*t),h*(1-.01-H_*t)))
                d.polygon(P,fill=(*c,255))
    T.draw(n,256,256,f,cut=True)
def flame(K,x,y,z,w=1.,h=1.6,n=3,m='ember'):
    a0=K.rng.uniform(0,1)
    for i in range(n):a=a0+i*PI/n;c,s=C(a)*w/2,S(a)*w/2;K.M.add('!'+m,[(x-c,y-s,z),(x+c,y+s,z),(x+c,y+s,z+h),(x-c,y-s,z+h)],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
