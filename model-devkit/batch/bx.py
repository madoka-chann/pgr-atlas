"""第 2 批户外营地、废墟类地点共用的零件。单位米；人和车面朝本地 +x，房子门脸朝本地 -y。"""
from b4 import *
from shapely.geometry import Polygon as SP,Point as Pt
def _tri(K,m,p):
    """按朝向挑一面投影贴图，陡的地方不拉花。"""
    nn=np.abs(np.cross(p[1]-p[0],p[2]-p[0]));ax=int((nn*[1,1,1.5]).argmax());K.M.add(m,p,p[:,[(1,2),(0,2),(0,1)][ax]],[(0,1,2)])
def rockmass(K,P,H,mat='cliff',step=2.6,z=None,seed=1,prof=((0,-.12),(.25,.26),(1.7,.30),(2.0,.60),(3.5,.64),(3.9,1.)),amp=1.1,var=.13,top='rocktop',capn=5.):
    """一整块层状岩体：P 是底面轮廓（逆时针），H 是高度（数或 f(x,y)）。一层一层往里收，像风蚀的砂岩。"""
    r=np.random.default_rng(seed);g=SP(P).buffer(0);l=g.exterior.length;n=max(8,int(l/step));Q=np.array([g.exterior.interpolate(i/n,normalized=True).coords[0] for i in range(n)]);Q=Q if SP(Q).exterior.is_ccw else Q[::-1]
    from scipy import ndimage as nd
    t=np.roll(Q,-1,0)-np.roll(Q,1,0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;N=np.c_[t[:,1],-t[:,0]];sm=lambda a,s:nd.gaussian_filter1d(a,s,mode='wrap',axis=0);w=sm(r.normal(0,1,n),2.2);w/=w.std()+1e-9;hv=1+var*sm(r.normal(0,1,n),1.6)*1.8;G=[];Zs=[]
    for k,(i,v) in enumerate(prof):
        q=Q+N*(-i*(1 if k else 1)+amp*(w+.55*r.normal(0,1,n))*(.5+.5*(k>0)))[:,None];hh=np.array([(H(*p) if callable(H) else H) for p in Q])*hv;zz=np.array([K.gz(*p) if z is None else z for p in Q]);G.append(np.c_[q,zz+hh*v*(1+.05*r.normal(0,1,n)*(k>0))])
    u=np.r_[0,np.cumsum(np.linalg.norm(np.roll(Q,-1,0)-Q,axis=1))]
    lim=K.R*.992
    for a in G:d=hyp(a[:,0],a[:,1]);f=np.minimum(1,lim/np.maximum(d,1e-6));a[:,:2]*=f[:,None]
    for a,b in zip(G,G[1:]):
        for i in range(n):
            j=(i+1)%n;V=[a[i],a[j],b[j],b[i]];m=top if abs(a[i][2]-b[i][2])<.12*max(1,G[-1][i][2]-G[0][i][2]) else mat;U=[(u[i],a[i][2]),(u[i+1],a[j][2]),(u[i+1],b[j][2]),(u[i],b[i][2])];K.M.add(m,V,U,[(0,1,2),(0,2,3)]) if m==mat else (_tri(K,m,np.array([V[0],V[1],V[2]])),_tri(K,m,np.array([V[0],V[2],V[3]])))
    T=G[-1];pg=SP(T[:,:2]).buffer(0);x0,y0,x1,y1=pg.bounds;ex=[(x,y) for x in np.arange(x0+capn/2,x1,capn) for y in np.arange(y0+capn/2,y1,capn) if pg.contains(Pt(x,y).buffer(1.5))];A=np.r_[T[:,:2],np.array(ex).reshape(-1,2)];Z=np.r_[T[:,2],[T[np.argsort(hyp(T[:,0]-x,T[:,1]-y))[:6],2].mean()+r.uniform(-.2,1.)  for x,y in ex]];F=[]
    for q in tn.Delaunay(A).simplices:
        if pg.buffer(.05).contains(Pt(*A[q].mean(0))):c=A[q];F.append(tuple(q) if np.cross(c[1]-c[0],c[2]-c[0])>0 else tuple(q[::-1]))
    V=np.c_[A,Z];[_tri(K,top,V[list(f)]) for f in F]
def sheet(K,m,a,b,c,d,s=1.):
    """两面都看得见的一张铁皮或布。"""
    a,b,c,d=[np.array(q,float) for q in(a,b,c,d)];w=np.linalg.norm(b-a);h=np.linalg.norm(d-a);o=np.cross(b-a,d-a);o=o/(np.linalg.norm(o)+1e-9)*.012;U=[(0,0),(w*s,0),(w*s,h*s),(0,h*s)];K.M.add(m,[a+o,b+o,c+o,d+o],U,[(0,1,2,3)]);K.M.add(m,[a-o,b-o,c-o,d-o],U,[(3,2,1,0)])      # 两面的点要分开，共用会发黑
def hut(K,x,y,w,d,h,rot=0,wall='corr',roof='rust',kind='mono',z=None,win=(1,1,0,1),door=0.,fr='dwood',patch=2,pipe=True,awn=0,base='conc',lit=False,over=.45,rh=1.6):
    """铁皮棚、木屋：门、窗、补丁、屋檐、烟囱、雨棚。kind mono 单坡（前高后低）、gable 双坡（脊沿 x）、flat 平顶。win 是四面窗数。"""
    M,rng=K.M,K.rng;z=min(K.gz(x+a*w*.4,y+b*d*.4) for a in(-1,1) for b in(-1,1)) if z is None else z;q=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)];hb=h-(d*.16 if kind=='mono' else 0);zf=.22
    with M.at(x,y,z,rot):
        M.box(base,0,0,-1.,w+.5,d+.5,1.+zf-.04);O={}
        for i in range(4):
            l=(w,d,w,d)[i];O[i]=[]
            if i==0:O[i].append(dict(x=l*(.5+door),z=zf,w=1.15,h=2.1,depth=.14,back='!win',uvr=L.W8(5),reveal=fr,frame=(fr,.12,.06)))
            for j in range(win[i]):
                u=(j+.5)*l/win[i] if i else (l*(.5+door)+(1 if j%2==0 else -1)*(1.7+j//2*1.9));
                if .7<u<l-.7 and not(i==0 and abs(u-l*(.5+door))<1.3):O[i].append(dict(x=u,z=zf+1.05,w=.95,h=.85,depth=.14,back='glow' if lit and j==0 and i==0 else '!win',uvr=L.W8(int(rng.choice([1,3]))),reveal=fr,frame=(fr,.1,.05)))
        tp={0:None,1:lambda u:h-(h-hb)*u/d,2:None,3:lambda u:hb+(h-hb)*u/d}
        for i in range(4):
            a,b=np.array(q[i]),np.array(q[(i+1)%4]);l=(w,d,w,d)[i];K.edge(a,b,h if i==0 else hb if i==2 else h,wall,O[i],z0=0,top=tp[i] if kind=='mono' else None)
        for a,b in q:M.beam(fr,(a,b,0),(a,b,(h if b<0 else hb)),.14,caps=False)
        if kind=='mono':
            n=max(2,int(w/1.5));k=(h-hb)/d
            for i in range(n):
                a=-w/2-over+i*(w+2*over)/n;b=a+(w+2*over)/n+.12;y0=-d/2-over-rng.uniform(0,.3);y1=d/2+over*.8+rng.uniform(0,.2);dz=.06+.05*(i%2);zz=lambda Y:h+dz-(Y+d/2)*k;m=roof if rng.random()>.25 else 'corr2' if 'corr2' in K.T.SZ else wall
                sheet(K,m,(a,y0,zz(y0)),(b,y0,zz(y0)),(b,y1,zz(y1)),(a,y1,zz(y1)))
            for Y in(-d/2-over*.6,d/2+over*.5):M.beam(fr,(-w/2-over,Y,h-(Y+d/2)*k-.05),(w/2+over,Y,h-(Y+d/2)*k-.05),.1,caps=False)
        elif kind=='gable':M.gable(roof,-w/2,w/2,-d/2,d/2,h,rh,wall=wall,over=over,th=.1,fascia=fr);
        else:K.slab(roof,-w/2-.2,w/2+.2,-d/2-.2,d/2+.2,h+.25,.25);M.mould(fr,[(-w/2-.2,-d/2-.2),(w/2+.2,-d/2-.2),(w/2+.2,d/2+.2),(-w/2-.2,d/2+.2)],[(0,0),(.08,.05),(.08,.35),(-.1,.35)],z=h+.05)
        for _ in range(patch):
            i=int(rng.integers(0,4));l=(w,d)[i%2];u=rng.uniform(.8,max(.9,l-.8));v=rng.uniform(.5,h*.55);a=np.array(q[i]);t=(np.array(q[(i+1)%4])-a)/l;o=np.array([t[1],-t[0]])*.05
            if not any(abs(e['x']-u)<1.2 for e in O[i]):e0=a+t*(u-.6)+o;e1=a+t*(u+.6)+o;M.quad('rust' if rng.random()<.5 else fr,(*e0,v),(*e1,v+rng.uniform(-.1,.1)),(*e1,v+rng.uniform(.6,1.)),(*e0,v+rng.uniform(.6,1.)))
        if pipe:a,b=w*.32,d*.2;M.tube('iron',[(a,b,hb),(a,b,h+1.1+(rh if kind=='gable' else 0)*.6)],.11,6);M.tube('rust',[(a,b,h+1.05+(rh if kind=='gable' else 0)*.6),(a,b,h+1.4+(rh if kind=='gable' else 0)*.6)],[.24,.03],6)
        if awn:
            sheet(K,'canvas' if awn<0 else roof,(-w/2,-d/2-abs(awn),h*.72),(w/2,-d/2-abs(awn),h*.70),(w/2,-d/2,h*.88),(-w/2,-d/2,h*.88));[M.beam(fr,(a,-d/2-abs(awn)+.1,-.4),(a,-d/2-abs(awn)+.1,h*.71),.1,caps=False) for a in(-w/2+.1,0,w/2-.1)]
    return z
def wreckhut(K,x,y,w,d,h,rot,wall='corr',roof='rust',fr='dwood'):
    """倒塌的棚子：几根歪柱子、塌下来的屋顶、散落的铁皮。"""
    M,rng=K.M,K.rng;z=K.gz(x,y)
    with M.at(x,y,z,rot):
        M.box('conc',0,0,-.9,w+.4,d+.4,1.02);T=[]
        for a in(-w/2,0,w/2):
            for b in(-d/2,d/2):hh=h*(rng.uniform(.8,1.) if b>0 else rng.uniform(.25,.7));e=rng.normal(0,.35,2);M.beam(fr,(a,b,0),(a+e[0],b+e[1],hh),.15);T.append((a+e[0],b+e[1],hh))
        for i in(0,1,2,3):M.beam(fr,T[i],T[i+2],.12)
        for i in(0,2):sheet(K,roof if i else 'corr',np.add(T[i],(0,-.4,.08)),np.add(T[i+2],(0,-.4,.08)),np.add(T[i+3],(0,.3,.1)),np.add(T[i+1],(0,.3,.1)))
        for i in range(int(w/1.1)):
            u=-w/2+.55+i*1.1
            if rng.random()<.8:K.M.quad(wall,(u+.5,d/2,0),(u-.5,d/2,0),(u-.5,d/2,h*rng.uniform(.5,.95)),(u+.5,d/2,h*rng.uniform(.5,.95)));K.M.quad(wall,(u-.5,d/2-.06,0),(u+.5,d/2-.06,0),(u+.5,d/2-.06,h*.7),(u-.5,d/2-.06,h*.7))
        for _ in range(4):a,b=rng.uniform(-w*.55,w*.55),rng.uniform(-d*.8,0);t=rng.uniform(0,PI);p,q=C(t)*rng.uniform(.8,1.3),S(t)*1.;sheet(K,str(rng.choice([wall,roof,fr])),(a-p,b-q,.2),(a+q,b-p,.25),(a+p,b+q,rng.uniform(.3,1.)),(a-q,b+p,.35))
        for _ in range(5):a,b=rng.uniform(-w/2,w/2),rng.uniform(-d/2,d/2);t=rng.uniform(0,6);M.beam(fr,(a,b,.18),(a+1.8*C(t),b+1.8*S(t),rng.uniform(.2,1.1)),.12)
def tyre(K,x,y,z,r=.42,w=.26,lie=True,rot=0,hub=True):
    if lie:K.M.tube('dark',[(x,y,z),(x,y,z+w)],r,10);K.M.poly('dark',K.M.reg(10,r,0,x,y),z=z+w);K.M.poly('rust',K.M.reg(8,r*.5,0,x,y),z=z+w+.01)
    else:
        with K.M.at(x,y,z,rot):
            for e in(-1,1):K.M.tube('dark',[(0,0,r),(0,e*w/2,r)],r,12,cap=True);K.M.tube('steel' if hub else 'rust',[(0,e*w/2,r),(0,e*(w/2+.03),r)],[r*.55,r*.4],8,cap=True)
def jeep(K,x,y,rot,body='hull',hood=False,z=None,wild=True):
    """越野车：制式底子，狂放改装：大轮胎、防撞杠、车顶架、排气管、铁皮护甲。"""
    M=K.M;z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,rot):
        for a in(-1.45,1.5):
            for e in(-1,1):tyre(K,a,e*1.02,0,.56,.42,False)
        M.beam('iron',(-1.45,-1,.56),(-1.45,1,.56),.12);M.beam('iron',(1.5,-1,.56),(1.5,1,.56),.12);M.box('iron',0,0,.55,4.5,1.3,.25)
        M.box(body,-1.15,0,.78,2.3,1.75,.72);M.box(body,.35,0,.78,.9,1.75,.55)
        M.box('dark' if hood else body,1.55,0,.78,1.5,1.45,.42)
        if hood:
            sheet(K,body,(.85,-.72,1.24),(.85,.72,1.24),(1.25,.72,2.3),(1.25,-.72,2.3));M.box('steel',1.55,.1,1.18,.8,.7,.22);M.box('rust',1.4,-.35,1.18,.4,.3,.3);[M.tube('red',[(1.2,q,1.4),(1.6,q+.1,1.5),(1.95,q,1.3)],.035,4) for q in(-.1,.15)]
        else:M.box(body,1.5,0,1.2,1.5,1.35,.12,taper=.9);M.box('iron',1.5,0,1.32,.5,.6,.22)
        for e in(-1,1):
            for a in(-1.45,1.5):M.box(body,a,e*1.02,1.14,1.25,.46,.08);M.quad(body,(a-.62,e*1.25,1.14),(a-.85,e*1.25,.8),(a-.85,e*.8,.8),(a-.62,e*.8,1.14)) if 0 else None
            [M.beam('iron',(a,e*.8,1.4),(b,e*.72,2.15),.09) for a,b in((.75,.35),(-.6,-.6),(-2.2,-2.1))];M.beam('iron',(.35,e*.72,2.15),(-2.1,e*.72,2.15),.09)
            M.quad('dark',(-.55,e*.82,1.5),(-2.1,e*.82,1.5),(-2.05,e*.74,2.05),(-.55,e*.74,2.05));M.quad('dark',(-2.1,e*.82,1.5),(-.55,e*.82,1.5),(-.55,e*.74,2.05),(-2.05,e*.74,2.05))
            M.tube('glow',[(2.32,e*.52,1.02),(2.36,e*.52,1.02)],.17,8,cap=True)
        M.quad('teal',(.78,-.75,1.42),(.78,.75,1.42),(.38,.7,2.1),(.38,-.7,2.1));M.box(body,-.85,0,2.17,2.6,1.6,.07)
        M.beam('steel',(2.55,-1.,.75),(2.55,1.,.75),.18,.24);M.beam('steel',(2.55,-.6,1.15),(2.55,.6,1.15),.09);[M.beam('steel',(2.55,e*.6,.7),(2.55,e*.6,1.15),.09) for e in(-1,1)];[M.beam('iron',(2.2,e*.5,.7),(2.55,e*.5,.75),.12) for e in(-1,1)]
        M.box('dark',.35,-.4,1.3,.5,.5,.5);M.box('dark',.35,.4,1.3,.5,.5,.5)
        if wild:
            [M.beam('iron',(-2.1,e*.75,2.42),(.3,e*.75,2.42),.06) for e in(-1,1)];[M.beam('iron',(a,-.75,2.42),(a,.75,2.42),.06) for a in(-2.1,-1.3,-.5,.3)];tyre(K,-1.6,.1,2.46,.46,.28);K.crate(-.6,-.2,2.46,.6,8,'wood','dwood',.45);M.box('red',-.6,.5,2.46,.5,.3,.42)
            for e in(-1,1):M.tube('rust',[(1.,e*.92,1.1),(.6,e*1.,1.15),(.5,e*1.02,2.5)],.09,6);M.tube('dark',[(.5,e*1.02,2.5),(.44,e*1.02,2.6)],.11,6)
            M.quad('rust',(-2.32,.85,.85),(-2.32,-.85,.85),(-2.36,-.8,1.6),(-2.36,.8,1.6));M.quad('rust',(-1.9,-.9,.85),(-.7,-.9,.85),(-.75,-.9,1.4),(-1.85,-.9,1.45));[M.box('glow',.4,q,2.24,.12,.22,.18) for q in(-.55,-.2,.2,.55)]
def truck(K,x,y,rot,cab='teal',cargo='canvas',z=None,L_=7.4):
    M=K.M;z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,rot):
        for a in(-L_*.34,-L_*.18,L_*.34):
            for e in(-1,1):tyre(K,a,e*.98,0,.52,.34,False)
        M.box('iron',-.1,0,.62,L_-.4,1.1,.28);c=L_*.34;M.box(cab,c,0,.75,1.9,2.2,1.05);M.box(cab,c-.15,0,1.8,1.5,2.05,.95,taper=.9);M.quad('dark',(c+.63,-.9,1.85),(c+.63,.9,1.85),(c+.57,.84,2.62),(c+.57,-.84,2.62))
        for e in(-1,1):V=[(c-.7,e*1.045,1.9),(c+.35,e*1.045,1.9),(c+.3,e*.97,2.6),(c-.65,e*.97,2.6)];M.add('dark',V,[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3) if e<0 else (3,2,1,0)]);M.tube('glow',[(c+.95,e*.75,1.15),(c+1.,e*.75,1.15)],.15,8,cap=True)
        M.box('iron',c+1.,0,.6,.16,2.2,.34);b0,b1=-L_*.5,c-1.1
        M.box('wood',(b0+b1)/2,0,.95,b1-b0,2.3,.14,bot=True);[M.box('wood',(b0+b1)/2,e*1.12,1.09,b1-b0,.07,.55) for e in(-1,1)];M.box('wood',b1,0,1.09,.07,2.3,.9)
        if cargo=='canvas':
            n=5;A=[(-1.14,1.6),(-1.12,2.5),(-.7,2.95),(0,3.1),(.7,2.95),(1.12,2.5),(1.14,1.6)]
            for p,q in zip(A,A[1:]):sheet(K,'canvas',(b0+.1,p[0],p[1]),(b1,p[0],p[1]),(b1,q[0],q[1]),(b0+.1,q[0],q[1]))
            M.add('canvas',[(b1,*p) for p in A],[p for p in A],[tuple(range(7))]);M.add('dark',[(b0+.12,*p) for p in A],[p for p in A],[tuple(range(6,-1,-1))])
        elif cargo=='box':M.box('hull',(b0+b1)/2,0,1.09,b1-b0-.1,2.24,2.,top='steel');[M.box('steel',b0+i*(b1-b0)/5+.1,0,1.1,.08,2.32,2.02) for i in range(6)]
def solar(K,x,y,z,rot=0,w=1.7,d=1.,tilt=.5):
    with K.M.at(x,y,z,rot):sheet(K,'solar',(-w/2,-d/2,.12),(w/2,-d/2,.12),(w/2,d/2*.8,.12+d*tilt),(-w/2,d/2*.8,.12+d*tilt));[K.M.beam('steel',(e*w*.45,d*.38,0),(e*w*.45,d*.38,.1+d*tilt),.04,caps=False) for e in(-1,1)]
def sit(K,x,y,z,rot=0,c='coatd',hr='hair2',arm=.25,k=1.,leg='dark',down=True):
    """坐着的人：z 是座面高度，面朝本地 +x。"""
    M=K.M
    with M.at(x,y,z,rot,scale=k):
        for e in(-1,1):M.tube(leg,[(0,e*.1,.1),(.44,e*.13,.12),(.48,e*.13,-.42 if down else .05),(.6,e*.13,-.44 if down else .05)],[.1,.085,.06,.05],5)
        M.tube(c,[(-.02,0,0),(0,0,.3),(.04,0,.56),(.04,0,.66)],[.2,.18,.22,.08],7)
        for e in(-1,1):M.tube(c,[(.04,e*.23,.56),(.16+arm*.4,e*.27,.32),(.34+arm*.5,e*.12,.26+arm*.3)],[.075,.06,.05],4)
        M.tube('skin',[(.05,0,.62),(.05,0,.72),(.06,0,.84),(.06,0,.92)],[.06,.105,.105,.04],6);M.tube(hr,[(.02,0,.72),(.025,0,.86),(.04,0,.95)],[.12,.124,.05],6,cap=True)
def kneel(K,x,y,z,rot=0,c='coatd',hr='hair2',k=1.):
    """跪着、两手抱头的人。"""
    M=K.M
    with M.at(x,y,z,rot,scale=k):
        for e in(-1,1):M.tube('dark',[(-.35,e*.11,.07),(.16,e*.11,.1),(-.06,e*.1,.5)],[.06,.08,.1],5)
        M.tube(c,[(-.06,0,.4),(-.02,0,.72),(.05,0,.98),(.09,0,1.06)],[.2,.18,.22,.08],7);M.tube('skin',[(.1,0,1.02),(.15,0,1.14),(.2,0,1.26)],[.06,.105,.05],6);M.tube(hr,[(.08,0,1.12),(.12,0,1.26),(.16,0,1.34)],[.12,.125,.05],6,cap=True)
        for e in(-1,1):M.tube(c,[(.05,e*.22,.97),(.16,e*.36,1.12),(.1,e*.12,1.28)],[.07,.06,.05],4)
def gunner(K,x,y,z=None,rot=0,c='coatd',hr='hair2',mask=None,h=1.78):
    """端枪的人，面朝本地 +x。"""
    K.man(x,y,z,rot,c,hr,h,.75);z=K.gz(x,y) if z is None else z
    with K.M.at(x,y,z,rot):K.M.beam('dark',(.12,.0,1.16),(1.02,.0,1.22),.07,.1);K.M.box('dark',.42,0,.98,.08,.06,.2);K.M.beam('dark',(-.02,.02,1.12),(.2,.0,1.16),.06,.14)
    if mask:
        with K.M.at(x,y,z,rot):K.M.tube(mask,[(.04,0,1.54),(.045,0,1.66)],.115,6)
def poles(K,P,h=7.,m='dwood',arm=1.2,sag=.7,rag=None,lines=3):
    """一串电线杆和下垂的电线，rag 给了就挂几块破布。"""
    M,rng=K.M,K.rng;Q=[]
    for (x,y),r in P:
        z=K.gz(x,y);l=rng.normal(0,.15,2);M.tube(m,[(x,y,z-.4),(x+l[0],y+l[1],z+h)],[.15,.1],6,cap=True);a=math.radians(r);d=np.array([C(a),S(a),0]);T=np.array([x+l[0]*.95,y+l[1]*.95,z+h-.5]);M.beam(m,T-d*arm,T+d*arm,.12,.14);[M.tube('white',[T+d*arm*e+[0,0,.06],T+d*arm*e+[0,0,.24]],.05,5) for e in(-.85,0,.85)];M.beam(m,T+d*arm*.6,T-[0,0,.7],.06);Q.append((T+[0,0,.22],d*arm))
    for (a,da),(b,db) in zip(Q,Q[1:]):
        for e in np.linspace(-.85,.85,lines):K.P.cable(a+da*e,b+db*e,sag,5,.045)
        if rag:
            for t in rng.uniform(.2,.8,2):p=a+(b-a)*t-[0,0,sag*4*t*(1-t)];v=(b-a)/np.linalg.norm(b-a)*rng.uniform(.5,1.);g=rng.uniform(.6,1.8);sheet(K,rag,p-v*.5,p+v*.5,p+v*.35+[0,.3,-g],p-v*.4+[0,.25,-g*.7])
def ruin(K,x,y,rot,nx,ny,nf,cell=4.,fh=3.4,wall='conc',keep=.7,z=None,seed=0,slab='rub',win=True,lean=(0,0)):
    """炸塌的水泥框架楼：格子里按概率缺楼板、缺墙，断口露钢筋。北面、角上留得多。"""
    M=K.M;r=np.random.default_rng(seed+5);z=K.gz(x,y) if z is None else z;Ht=np.zeros((nx,ny))
    for i in range(nx):
        for j in range(ny):Ht[i,j]=np.clip(round(nf*(1.15*(j+1)/ny*.6+.55*(1-abs(i-(nx-1)*(.2+.6*(seed%2)))/nx))*keep+r.uniform(-.7,.7)),0,nf)
    X=lambda i:(i-nx/2)*cell;Y=lambda j:(j-ny/2)*cell
    with M.at(x,y,z,rot):
        M.box(wall,0,0,-1.2,nx*cell+.6,ny*cell+.6,1.35,top=slab)
        for i in range(nx+1):
            for j in range(ny+1):
                n=max([Ht[a,b] for a in(i-1,i) for b in(j-1,j) if 0<=a<nx and 0<=b<ny]);q=n*fh+(r.uniform(.4,2.6) if r.random()<.6 else 0)
                if q>.3:M.box(wall,X(i),Y(j),0,.45,.45,q);[M.beam('rust',(X(i)+e*.13,Y(j)+f*.13,q-.05),(X(i)+e*.3+r.uniform(-.2,.2),Y(j)+f*.3,q+r.uniform(.4,1.1)),.045,caps=False) for e in(-1,1) for f in(-1,1)] if q>n*fh+.1 else None
        for i in range(nx):
            for j in range(ny):
                a,b=X(i),Y(j)
                for f in range(int(Ht[i,j])):
                    zz=(f+1)*fh;K.slab(slab,a,a+cell,b,b+cell,zz,.28,wall)
                    for di,dj,p,q in((0,-1,(a,b),(a+cell,b)),(1,0,(a+cell,b),(a+cell,b+cell)),(0,1,(a+cell,b+cell),(a,b+cell)),(-1,0,(a,b+cell),(a,b))):
                        ii,jj=i+di,j+dj;ed=not(0<=ii<nx and 0<=jj<ny)
                        if ed and r.random()<(.78 if f<Ht[i,j]-1 else .5):
                            o=[dict(x=cell/2,z=f*fh+1.,w=1.7,h=1.5,depth=.22,back=None,reveal=wall)] if win and r.random()<.75 else []
                            tq=None if f<Ht[i,j]-1 or r.random()<.4 else (lambda u,A=f*fh+r.uniform(1.,3.),B=f*fh+r.uniform(1.,3.):A+(B-A)*u/cell)
                            if tq:o=[]
                            hh=(f+1)*fh-.28;K.edge(p,q,hh,wall,o,z0=f*fh,top=tq);p_,q_=np.array(p),np.array(q);t=(q_-p_)/cell;nn=np.array([-t[1],t[0]])*.22;o2=[dict(e,x=cell-e['x'],depth=0) for e in o];K.edge(q_+nn,p_+nn,hh,wall,o2,z0=f*fh,top=(lambda u,g=tq:g(cell-u)) if tq else None)
                            if tq:A,B=tq(0),tq(cell);M.quad(wall,(*p_,A),(*q_,B),(*(q_+nn),B),(*(p_+nn),A))
                        elif not ed and Ht[ii,jj]<=f and r.random()<.6:
                            p_,q_=np.array(p),np.array(q);t=(q_-p_)/cell;o=np.array([t[1],-t[0]]);[M.beam('rust',(*(p_+t*u),zz-.14),(*(p_+t*u+o*r.uniform(.3,1.1)),zz-r.uniform(-.2,.7)),.045,caps=False) for u in(.7,1.6,2.5,3.4)]
                if Ht[i,j]<nf and r.random()<.35:c,d=a+cell/2,b+cell/2;t=r.uniform(-.5,.5,3);sheet(K,wall,(c-1.6,d-1.4,.25),(c+1.5,d-1.5,.3+abs(t[0])),(c+1.6,d+1.4,1.6+t[1]),(c-1.4,d+1.5,1.2+t[2]))
def fir(K,x,y,H,mat='fir',bark='bark',n=6,f0=.2,wd=.21,k5=5):
    """层层的冷杉。"""
    M=K.M;z=K.gz(x,y)-.3;M.tube(bark,[(x,y,z),(x,y,z+H*.96)],[H*.022,.03],5)
    for i in range(n):t=i/(n-1);a=x+i*1.1+y;zz=z+H*(f0+(.86-f0)*t);r=H*wd*(1.08-t);V=[(x+r*C(a+k*2*PI/k5),y+r*S(a+k*2*PI/k5),zz-H*.05) for k in range(k5)];[M.add('!'+mat,[V[k],V[(k+1)%k5],(x,y,zz+H*.15)],[(0,0),(1,0),(.5,1)],[(0,1,2),(2,1,0)]) for k in range(k5)]
def lampbulb(K,a,b,n=6,sag=.8,m='glow',r=.1):
    """一串灯泡。"""
    a,b=np.array(a,float),np.array(b,float);K.P.cable(a,b,sag,6,.04)
    for i in range(1,n):t=i/n;p=a+(b-a)*t-[0,0,sag*4*t*(1-t)];K.M.tube(m,[p-[0,0,.32],p-[0,0,.2],p-[0,0,.04]],[r*.5,r,r*.4],6,cap=True)
def fire(K,x,y,z,r=.8,logs=True):
    M,rng=K.M,K.rng
    if logs:[M.beam('dwood',(x+r*C(a),y+r*S(a),z+.06),(x-r*.4*C(a),y-r*.4*S(a),z+.3),.16) for a in(0,1.3,2.6,4.,5.2)]
    for i in range(5):a=rng.uniform(0,6);q=rng.uniform(0,.4)*r;M.spire(('ember','flame')[i%2],M.reg(5,r*rng.uniform(.18,.32),a,x+q*C(a),y+q*S(a)),[(1,0),(1.1,.3*r),(.5,.8*r),(0,rng.uniform(1.1,1.8)*r)],z=z+.12)
def ringstones(K,x,y,z,r,n=9,m='rock'):[K.M.rock(m,x+r*C(i/n*2*PI),y+r*S(i/n*2*PI),z+.08,K.rng.uniform(.16,.26),K.rng) for i in range(n)]
def bike(K,x,y,r,c='red',z=None):
    M=K.M;z=K.gz(x,y) if z is None else z
    with M.at(x,y,z,r):
        for a in(-.85,.85):M.tube('dark',[(a,-.09,.38),(a,.09,.38)],.38,12,cap=True);M.tube('dark',[(a,.09,.38),(a,-.09,.38)],.38,12,cap=True);[M.tube('steel',[(a,e*.09,.38),(a,e*.12,.38)],[.24,.06],8,cap=True) for e in(-1,1)]
        M.box('iron',0,0,.32,.62,.32,.42);M.tube(c,[(-.1,0,.84),(.15,0,.9),(.45,0,.86)],[.1,.19,.1],7,cap=True);M.box('dark',-.42,0,.76,.75,.26,.12);M.beam(c,(-.8,0,.8),(-1.2,0,.72),.2,.06);[M.beam('steel',(.85,e*.12,.38),(.55,e*.12,1.05),.05) for e in(-1,1)];M.beam('iron',(.5,-.38,1.1),(.5,.38,1.1),.05);M.tube('glow',[(.7,0,.92),(.78,0,.92)],.11,8,cap=True);M.tube('steel',[(.1,-.2,.36),(-.5,-.22,.3),(-1.1,-.22,.36)],.06,6,cap=True)
def ground(*L_):
    """地面混色工具：返回 g 用的照片。"""
    return [photo(n,s,2*s,mean=m,sat=sa,flat=.4) for n,s,m,sa in L_]
N1=lambda:fbm(px=1024,seed=3,lo=3,hi=60,beta=1.4)
N2=lambda:fbm(px=1024,seed=9,lo=6,hi=200,beta=1.1)
def tracks(g,m1,d,c,X,col=(96,84,72),w=((.62,.16),),k=.5):
    """车辙：d 是到路中线的距离。"""
    e=d+(g(m1,26)-.5)*1.2;q=np.zeros_like(d)
    for o,s in w:q=np.maximum(q,1-smooth(np.abs(np.abs(e)-o),s*.5,s*1.5))
    return mix(c,rgb(X,col),q*k)
def basetex(T,**o):
    """一套通用材质，o 里可以改颜色：名字=(r,g,b)。"""
    c=lambda n,d:o.get(n,d)
    T.std('corr','corr',(4,4),mean=c('corr',(134,136,132)),k=.55);T.std('corr2','corr',(4,4),mean=c('corr2',(104,124,130)),k=.35);T.std('rust','rust',(4,4),mean=c('rust',(122,96,82)));T.std('steel','metal',(6,6),mean=c('steel',(146,150,152)),rust=c('steelr',.25));T.std('iron','metal',(6,6),mean=c('iron',(74,78,82)),rust=.25)
    T.ph('dwood','weathered_brown_planks',2,4,c('dwood',(92,76,62)),.4);T.ph('wood','weathered_brown_planks',2,4,c('wood',(142,120,96)),.4);T.std('conc','concrete',(12,12),mean=c('conc',(156,154,148)));T.ph('rub','concrete_debris',2,4,c('rub',(136,130,122)),.2);T.std('dark','dark',(4,4));T.std('canvas','canvas',(4,4),mean=c('canvas',(166,152,122)));T.std('bags','bags',(2,2),mean=c('bags',(158,142,114)));T.std('bark','bark',(2,2),mean=c('bark',(92,78,66)))
    T.ph('rock','rock_boulder_dry',3,6,c('rock',(140,130,120)),.3);T.std('cliff','cliff',(24,24),mean=c('cliff',(142,122,104)));T.ph('rocktop','rock_face_04',5,10,c('rocktop',(150,132,112)),.3,.8);T.std('skirt','cliff',(24,24),mean=c('skirt',(118,102,88)))
    for n,d in(('white',(226,226,222)),('red',(170,58,48)),('teal',(84,116,122)),('sheet',(206,196,174)),('hull',(188,184,170)),('brass',(196,166,104)),('black',(44,44,48))):T.clean(n,c(n,d),hash(n)%1+len(n)+3)
    T.flat('ember',(255,122,42));T.flat('flame',(255,196,84));T.win()
    def sol(d,im,w,h):d.rectangle((0,0,w,h),fill=(196,200,204));[d.rectangle((6+i*31,6+j*31,33+i*31,33+j*31),fill=(44,66,112)) for i in range(8) for j in range(4)];[d.line((6+i*31,20+j*31,33+i*31,20+j*31),fill=(110,130,170)) for i in range(8) for j in range(4)]
    T.reg('solar',(1.75,1.2),lambda:_dr(T.D+'/solar.png',256,132,sol))
def _dr(p,w,h,f):im=Image.new('RGB',(w,h));f(ImageDraw.Draw(im),im,w,h);im.save(p)
