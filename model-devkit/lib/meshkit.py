"""网格构件。单位米，x 东 y 北 z 上；墙的“外面”在行进方向右手边。贴图坐标 = 米 / 每格米数。"""
import numpy as np,math,json,os
from contextlib import contextmanager
PI=math.pi
def rotz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def tr(x,y,z=0):m=np.eye(4);m[:3,3]=x,y,z;return m
class Mesh:
    def __init__(s,sizes):s.sz=sizes;s.d={};s.T=np.eye(4)
    @contextmanager
    def at(s,x=0,y=0,z=0,rot=0,scale=1,mat=None):
        o=s.T;M=tr(x,y,z)@rotz(math.radians(rot));
        if scale!=1:M=M@np.diag([scale,scale,scale,1.])
        if mat is not None:M=M@mat
        s.T=o@M
        try:yield s
        finally:s.T=o
    def add(s,mat,V,UV,F):
        """F：每行 3 或 4 个点号，从外面看逆时针。UV 单位是米（由 sz 换算），传 raw 前缀 '!' 的材质名表示已经是 0..1。"""
        raw=mat[0]=='!';mat=mat.lstrip('!');V=np.asarray(V,float).reshape(-1,3);V=V@s.T[:3,:3].T+s.T[:3,3];UV=np.asarray(UV,float).reshape(-1,2)
        if not raw:UV=UV/np.array(s.sz[mat],float)
        T=[]
        for f in F:
            T.append((f[0],f[1],f[2]))
            if len(f)==4:T.append((f[0],f[2],f[3]))
            for k in range(3,len(f)-1) if len(f)>4 else ():T.append((f[0],f[k-1],f[k]))
            if len(f)>4:T.append((f[0],f[-2],f[-1]))
        s.d.setdefault(mat,[]).append((V,UV,np.array(T,int).reshape(-1,3)))
    def tris(s):return {k:sum(len(q[2]) for q in v) for k,v in s.d.items()}
    # ── 基本形 ──
    def quad(s,mat,a,b,c,d,uv=None):
        a,b,c,d=[np.array(p,float) for p in(a,b,c,d)];
        if uv is None:w=np.linalg.norm(b-a);h=np.linalg.norm(d-a);uv=[(0,0),(w,0),(w,h),(0,h)]
        s.add(mat,[a,b,c,d],uv,[(0,1,2,3)])
    def poly(s,mat,P,uv=None,z=None,ou=0,ov=0):
        P=[(*p,z) if z is not None else p for p in P];s.add(mat,P,uv or [(p[0]+ou,p[1]+ov) for p in P],[tuple(range(len(P)))])
    def box(s,mat,x,y,z,w,d,h,rot=0,top=None,bot=False,taper=1.,tz=0,ou=0,ov=0,ends=None):
        """x y 是中心，z 是底。taper 上面收多少。"""
        with s.at(x,y,z,rot):
            a,b=w/2,d/2;A,B=a*taper,b*taper;P=[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-A,-B,h),(A,-B,h),(A,B,h),(-A,B,h)]
            for i,j,L in((0,1,w),(1,2,d),(2,3,w),(3,0,d)):s.add(ends if ends and L==d else mat,[P[i],P[j],P[j+4],P[i+4]],[(ou,ov),(ou+L,ov),(ou+L,ov+h),(ou,ov+h)],[(0,1,2,3)])
            s.add(top or mat,P[4:],[(ou,ov),(ou+w,ov),(ou+w,ov+d),(ou,ov+d)],[(0,1,2,3)])
            if bot:s.add(mat,P[:4],[(0,0),(w,0),(w,d),(0,d)],[(3,2,1,0)])
    def beam(s,mat,a,b,w,h=None,up=(0,0,1),caps=True):
        """两点之间一根方木。"""
        a,b=np.array(a,float),np.array(b,float);h=h or w;t=b-a;L=np.linalg.norm(t)
        if L<1e-6:return
        t/=L;up=np.array(up,float);
        if abs(t@up)>.98:up=np.array([1.,0,0])
        r=np.cross(t,up);r/=np.linalg.norm(r);u=np.cross(r,t);c=[-r*w/2-u*h/2,r*w/2-u*h/2,r*w/2+u*h/2,-r*w/2+u*h/2];V=[a+q for q in c]+[b+q for q in c];v=0
        for i in range(4):
            j=(i+1)%4;l=w if i%2==0 else h;s.add(mat,[V[j],V[i],V[i+4],V[j+4]],[(v,0),(v+l,0),(v+l,L),(v,L)],[(0,1,2,3)]);v+=l
        if caps:s.add(mat,V[:4],[(0,0),(w,0),(w,h),(0,h)],[(0,1,2,3)]);s.add(mat,V[4:],[(0,0),(w,0),(w,h),(0,h)],[(3,2,1,0)])
    def tube(s,mat,P,R,n=6,cap=False,ou=0):
        """沿折线的圆管，R 可逐点变化。"""
        P=np.array(P,float);R=np.broadcast_to(np.array(R,float),(len(P),));t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-12;ref=np.array([0,0,1.]) if abs(t[0][2])<.9 else np.array([1.,0,0]);r=np.cross(t[0],ref);r/=np.linalg.norm(r);V=[];U=[];L=0
        for i in range(len(P)):
            if i:L+=np.linalg.norm(P[i]-P[i-1]);r=r-t[i]*(r@t[i]);r/=np.linalg.norm(r)+1e-12
            b=np.cross(t[i],r)
            for k in range(n+1):a=k/n*2*PI;V.append(P[i]+(r*math.cos(a)+b*math.sin(a))*R[i]);U.append((ou+k/n*2*PI*max(R.max(),.05),L))
        F=[(i*(n+1)+k,i*(n+1)+k+1,(i+1)*(n+1)+k+1,(i+1)*(n+1)+k) for i in range(len(P)-1) for k in range(n)];s.add(mat,V,U,F)
        if cap:i=(len(P)-1)*(n+1);s.add(mat,V[i:i+n],[(math.cos(k/n*2*PI)*R[-1],math.sin(k/n*2*PI)*R[-1]) for k in range(n)],[tuple(range(n))])
    # ── 墙 ──
    def panel(s,mat,W,H,opens=(),f=None,seg=None,cuts=(),top=None,ou=0,ov=0,z0=0,skip=()):
        """一面墙，宽 W 高 H。f(u,d,v)->xyz，d 向外。默认沿 +x 走，外面朝 -y。
        opens：dict(x 中心, z 底, w, h, arch None|round|point|seg, depth, back 材质, uvr 贴图范围, reveal 材质, frame 外框(材质,宽,凸出))。
        top(u)：墙头高度（断墙）。seg：额外竖向分段的 u 列表。"""
        f=f or (lambda u,d,v:(u,-d,v));X={0.,float(W)}|{float(x) for x in(seg if seg is not None else ())}
        for o in opens:X|={o['x']-o['w']/2,o['x']+o['w']/2}
        X=sorted(x for x in X if -1e-6<=x<=W+1e-6);X=[x for i,x in enumerate(X) if i==0 or x-X[i-1]>1e-4]
        V=[];U=[];F=[]
        def q(u0,u1,a0,a1,b0,b1):
            if a1-a0<1e-4 and b1-b0<1e-4:return
            i=len(V);V.extend([f(u0,0,a0),f(u1,0,b0),f(u1,0,b1),f(u0,0,a1)]);U.extend([(ou+u0,ov+a0),(ou+u1,ov+b0),(ou+u1,ov+b1),(ou+u0,ov+a1)]);F.append((i,i+1,i+2,i+3))
        for u0,u1 in zip(X,X[1:]):
            m=(u0+u1)/2;H0,H1=(top(u0+1e-5),top(u1-1e-5)) if top else (H,H);Z={z0}|{c for c in cuts if z0<c<min(H0,H1)-.3}
            holes=sorted((o['z'],o['z']+o['h']) for o in opens if o['x']-o['w']/2<m<o['x']+o['w']/2)
            for a,b in holes:Z|={a,b}
            Z=sorted(z for z in Z if z<min(H0,H1)-1e-4)
            for k,a in enumerate(Z):
                last=k==len(Z)-1;b=Z[k+1] if not last else None;mid=(a+(b if b is not None else a+.01))/2
                if any(x0-1e-6<=mid<=x1+1e-6 for x0,x1 in holes):continue
                if last:q(u0,u1,a,H0,a,H1)
                else:q(u0,u1,a,b,a,b)
        if F:s.add(mat,V,U,F)
        for o in opens:
            if top and min(top(o['x']-o['w']/2),top(o['x']+o['w']/2),top(o['x']))<o['z']+o['h']:s._open(mat,o,f,ou,ov,True,top);continue
            s._open(mat,o,f,ou,ov)
    def outline(s,o):
        x0,x1,z0,z1=o['x']-o['w']/2,o['x']+o['w']/2,o['z'],o['z']+o['h'];w=o['w'];k=o.get('arch');n=o.get('n',6);xc=o['x']
        if not k:return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[(x1,z1)],[(x0,z1)]
        if k=='round':sp=z1-w/2;A=[(xc+w/2*math.cos(t),sp+w/2*math.sin(t)) for t in np.linspace(0,PI,n+1)]
        elif k=='seg':r=w*.72;c=z1-r;t0=math.asin(w/2/r);A=[(xc+r*math.sin(t),c+r*math.cos(t)) for t in np.linspace(t0,-t0,n+1)]
        else:
            h=w*.92;sp=z1-h;r=(h*h+w*w/4)/w;m=max(2,n//2);t1=math.asin(min(1,h/r));R=[(x1-r+r*math.cos(t),sp+r*math.sin(t)) for t in np.linspace(0,t1,m+1)];A=R+[(2*xc-x,z) for x,z in R[::-1][1:]]
        i=max(range(len(A)),key=lambda j:A[j][1]);return [(x0,z0),(x1,z0)]+A,A[:i+1],A[i:]
    def _open(s,mat,o,f,ou,ov,broken=False,top=None):
        P,R,L=s.outline(o);x0,x1,z0,z1=o['x']-o['w']/2,o['x']+o['w']/2,o['z'],o['z']+o['h'];dp=o.get('depth',.35);rv=o.get('reveal') or mat
        if broken:P=[(x,min(z,top(x))) for x,z in P]
        if o.get('arch') and not broken:
            for A,c in((R,(x1,z1)),(L,(x0,z1))):
                V=[f(c[0],0,c[1])]+[f(x,0,z) for x,z in A];U=[(ou+c[0],ov+c[1])]+[(ou+x,ov+z) for x,z in A];s.add(mat,V,U,[(0,i+1,i) for i in range(1,len(A))])
        n=len(P);l=0
        for i in range(n):
            if broken and i==n-2 and not o.get('arch'):continue
            a,b=P[i],P[(i+1)%n];w=math.dist(a,b)
            if w<1e-5:continue
            s.add(rv,[f(a[0],0,a[1]),f(a[0],-dp,a[1]),f(b[0],-dp,b[1]),f(b[0],0,b[1])],[(l,0),(l,dp),(l+w,dp),(l+w,0)],[(3,2,1,0)]);l+=w
        if o.get('back'):
            u0,v0,u1,v1=o.get('uvr',(0,0,1,1));bm=o['back'];V=[f(x,-dp,z) for x,z in P]
            if bm[0]=='!':U=[(u0+(u1-u0)*(x-x0)/(x1-x0),v0+(v1-v0)*(z-z0)/(z1-z0)) for x,z in P]
            else:U=[(ou+x,ov+z) for x,z in P]
            s.add(bm,V,U,[tuple(range(n))])
        fr=o.get('frame')
        if fr and not broken:
            fm,fw,fd=fr;c=P[1:]+[P[0]] if o.get('arch') else [P[1],P[2],P[3],P[0]];xc=o['x'];G=[]
            for i,(x,z) in enumerate(c):
                a=np.array(c[max(0,i-1)]);b=np.array(c[min(len(c)-1,i+1)]);t=b-a;t=t/np.linalg.norm(t);nn=np.array([t[1],-t[0]])
                if not o.get('arch') and i in(1,2):nn=np.array([1.,1.]) if i==1 else np.array([-1.,1.])
                G.append((x+nn[0]*fw,z+nn[1]*fw))
            l=0
            for i in range(len(c)-1):
                a,b,A,B=c[i],c[i+1],G[i],G[i+1];w=math.dist(a,b);s.add(fm,[f(a[0],fd,a[1]),f(A[0],fd,A[1]),f(B[0],fd,B[1]),f(b[0],fd,b[1])],[(0,l),(fw,l),(fw,l+w),(0,l+w)],[(0,1,2,3)])
                if fd>.12:s.add(fm,[f(A[0],fd,A[1]),f(A[0],0,A[1]),f(B[0],0,B[1]),f(B[0],fd,B[1])],[(fw,l),(fw+fd,l),(fw+fd,l+w),(fw,l+w)],[(0,1,2,3)]);l+=w
        sl=o.get('sill')
        if sl:
            m2,ex,th,pr=sl;xa,xb=x0-ex,x1+ex;V=[f(xa,pr,z0),f(xb,pr,z0),f(xb,-dp,z0+.03),f(xa,-dp,z0+.03),f(xa,pr,z0-th),f(xb,pr,z0-th),f(xb,0,z0-th),f(xa,0,z0-th)];w=xb-xa;s.add(m2,V[:4],[(0,0),(w,0),(w,pr+dp),(0,pr+dp)],[(0,1,2,3)]);s.add(m2,[V[4],V[5],V[1],V[0]],[(0,0),(w,0),(w,th),(0,th)],[(0,1,2,3)])
    def walls(s,mat,path,H,opens=None,closed=True,seg=None,cuts=(),top=None,ou=0,ov=0,z0=0):
        """沿平面折线立墙（逆时针走外面朝外）。opens[i] 是第 i 段的洞。返回各段长。"""
        n=len(path);L=[]
        for i in range(n if closed else n-1):
            a,b=np.array(path[i],float),np.array(path[(i+1)%n],float);w=np.linalg.norm(b-a);t=(b-a)/w;o=np.array([t[1],-t[0]])
            s.panel(mat,w,H,(opens or {}).get(i,()),f=lambda u,d,v,a=a,t=t,o=o:(*(a+t*u+o*d),v),seg=(seg or {}).get(i),cuts=cuts,top=(top or {}).get(i),ou=ou,ov=ov,z0=z0);ou+=w;L.append(w)
        return L
    def mould(s,mat,path,prof,z=0,closed=True,ou=0,ends=True):
        """线脚：prof 是 [(向外, 高)…] 从下往上，沿 path 走并斜接转角。"""
        P=[np.array(p,float) for p in path];n=len(P);D=[]
        for i in range(n):
            a=P[i-1] if closed or i else None;b=P[(i+1)%n] if closed or i<n-1 else None;ns=[]
            for u,v in((a,P[i]),(P[i],b)):
                if u is not None and v is not None:t=(v-u)/np.linalg.norm(v-u);ns.append(np.array([t[1],-t[0]]))
            m=sum(ns);m=m/np.linalg.norm(m);D.append(m/max(.35,m@ns[0]))
        pl=[0]
        for a,b in zip(prof,prof[1:]):pl.append(pl[-1]+math.dist(a,b))
        u=ou
        for i in range(n if closed else n-1):
            j=(i+1)%n;w=np.linalg.norm(P[j]-P[i])
            for k in range(len(prof)-1):
                (d0,h0),(d1,h1)=prof[k],prof[k+1];s.add(mat,[(*(P[i]+D[i]*d0),z+h0),(*(P[j]+D[j]*d0),z+h0),(*(P[j]+D[j]*d1),z+h1),(*(P[i]+D[i]*d1),z+h1)],[(u,pl[k]),(u+w,pl[k]),(u+w,pl[k+1]),(u,pl[k+1])],[(0,1,2,3)])
            u+=w
        if not closed and ends:
            for i,sg in((0,1),(n-1,-1)):
                V=[(*(P[i]+D[i]*d),z+h) for d,h in prof]+[(*P[i],z+prof[-1][1]),(*P[i],z+prof[0][1])];U=[(d,h) for d,h in prof]+[(0,prof[-1][1]),(0,prof[0][1])];s.add(mat,V,U,[tuple(range(len(V)))[::-sg]])
    def reg(s,n,r,rot=0,cx=0,cy=0):return [(cx+r*math.cos(rot+2*PI*i/n),cy+r*math.sin(rot+2*PI*i/n)) for i in range(n)]
    # ── 屋顶 ──
    def spire(s,mat,path,rings,z=0,tip=None,ou=0,skip=()):
        """多边形尖顶。rings [(缩放, 高)…]，最后缩放 0 是尖。每面瓦片单独对正。skip 里的 (面,圈) 不做，露出骨架。"""
        P=np.array(path,float);c=P.mean(0);n=len(P)
        for i in range(n):
            a,b=P[i]-c,P[(i+1)%n]-c;w=np.linalg.norm(b-a);v=0;hw=w/2
            for k in range(len(rings)-1):
                (s0,h0),(s1,h1)=rings[k],rings[k+1];m0,m1=np.linalg.norm((a+b)/2)*s0,np.linalg.norm((a+b)/2)*s1;l=math.hypot(m1-m0,h1-h0)
                if (i,k) not in skip:
                    V=[(*(c+a*s0),z+h0),(*(c+b*s0),z+h0),(*(c+b*s1),z+h1),(*(c+a*s1),z+h1)];o=ou+i*1.7;U=[(o-hw*s0,v),(o+hw*s0,v),(o+hw*s1,v+l),(o-hw*s1,v+l)]
                    s.add(mat,V,U,[(0,1,2)] if s1<1e-6 else [(0,1,2,3)])
                v+=l
    def gable(s,mat,x0,x1,y0,y1,z,h,wall=None,over=.5,seg=None,skip=(),fascia=None,th=.18,sag=0.,hip0=0,hip1=0,ou=0):
        """双坡屋顶，脊沿 x。hip0/hip1 >0 时那一头收成歇坡（收进多少米）。wall 给了就封山墙。skip 是要露洞的 (坡,段)。"""
        ym=(y0+y1)/2;hw=(y1-y0)/2;k=h/hw;xs=sorted({x0-(over if not hip0 else over),x1+over}|set(seg or ()));ze=z-over*k;L=math.hypot(hw+over,h+over*k)
        def zr(x):return z+h-sag*math.sin(PI*(x-x0)/(x1-x0))**2 if x0<x<x1 else z+h
        def lim(x):
            a=1.
            if hip0:a=min(a,(x-(x0-over))/(hip0+over))
            if hip1:a=min(a,((x1+over)-x)/(hip1+over))
            return max(0,a)
        if hip0:xs=sorted(set(xs)|{x0+hip0})
        if hip1:xs=sorted(set(xs)|{x1-hip1})
        for sd in(0,1):
            for i,(a,b) in enumerate(zip(xs,xs[1:])):
                if (sd,i) in skip:continue
                la,lb=lim(a),lim(b);y=lambda t:(y0-over)+(hw+over)*t if sd==0 else (y1+over)-(hw+over)*t;Z=lambda x,t:ze+(zr(x)-ze)*t
                V=[(a,y(0),ze),(b,y(0),ze),(b,y(lb),Z(b,lb)),(a,y(la),Z(a,la))];U=[(ou+a,0),(ou+b,0),(ou+b,L*lb),(ou+a,L*la)];F=[(0,1,2,3)] if la>1e-6 and lb>1e-6 else ([(0,1,2)] if la<=1e-6 else [(0,1,3)])
                if sd:F=[q[::-1] for q in F]
                s.add(mat,V,U,F)
                if th:
                    V=[(a,y(0),ze-th),(b,y(0),ze-th),(b,y(0),ze),(a,y(0),ze)];s.add(fascia or mat,V,[(a,0),(b,0),(b,th),(a,th)],[(0,1,2,3) if sd==0 else (3,2,1,0)])
        for hp,x,xe,sg in((hip0,x0-over,x0+hip0,1),(hip1,x1+over,x1-hip1,-1)):
            if hp:
                V=[(x,y1+over,ze),(x,y0-over,ze),(xe,ym,z+h)];w=2*(hw+over);U=[(0,0),(w,0),(w/2,math.hypot(hp+over,h+over*k))];s.add(mat,V,U,[(0,1,2) if sg>0 else (2,1,0)])
                if th:s.add(fascia or mat,[(x,y1+over,ze-th),(x,y0-over,ze-th),(x,y0-over,ze),(x,y1+over,ze)],[(0,0),(w,0),(w,th),(0,th)],[(0,1,2,3) if sg>0 else (3,2,1,0)])
            else:
                if wall:
                    X=x0 if sg>0 else x1;V=[(X,y1,z),(X,y0,z),(X,ym,z+h)];s.add(wall,V,[(0,z),(2*hw,z),(hw,z+h)],[(0,1,2) if sg>0 else (2,1,0)])
                if th:
                    for y,sd in((y0-over,1),(y1+over,-1)):
                        V=[(x,y,ze-th),(x,ym,z+h-th),(x,ym,z+h),(x,y,ze)];s.add(fascia or mat,V,[(0,0),(L,0),(L,th),(0,th)],[(0,1,2,3) if sg*sd<0 else (3,2,1,0)])
    def ridge(s,mat,a,b,w=.36,h=.16):
        a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);r=np.cross(t,[0,0,1.]);r/=np.linalg.norm(r);L=np.linalg.norm(b-a);z=np.array([0,0,h])
        for sg in(1,-1):
            V=[a+r*sg*w/2-z*.6,b+r*sg*w/2-z*.6,b+z*.6,a+z*.6];s.add(mat,V,[(0,0),(L,0),(L,w/2),(0,w/2)],[(0,1,2,3) if sg>0 else (3,2,1,0)])
    # ── 石块、瓦砾 ──
    def rock(s,mat,x,y,z,r,rng,sq=(1,1,.7),n=1,uvs=1.):
        V,F=_ico(n);k=rng.uniform(.72,1.18,len(V));P=V*k[:,None]*np.array(sq)*r;a=rng.uniform(0,2*PI);c,q=math.cos(a),math.sin(a);P=P@np.array([[c,-q,0],[q,c,0],[0,0,1]]).T+np.array([x,y,z])
        for f in F:
            p=P[list(f)];nn=np.abs(np.cross(p[1]-p[0],p[2]-p[0]));ax=int(nn.argmax());ij=[(1,2),(0,2),(0,1)][ax];s.add(mat,p,p[:,ij]*uvs,[(0,1,2)])
    def save(s,path,texdir,meta=None):
        out={};info=[]
        for i,(m,L) in enumerate(sorted(s.d.items())):
            o=0;V=[];U=[];F=[]
            for v,u,f in L:V.append(v);U.append(u);F.append(f+o);o+=len(v)
            V,U,F=np.concatenate(V),np.concatenate(U),np.concatenate(F);A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);F=F[A>1e-7]
            out[f'v{i}'],out[f'u{i}'],out[f'f{i}']=V.astype('f4'),U.astype('f4'),F.astype('i4');info.append(m)
        out['meta']=np.array(json.dumps({'mats':info,'tex':os.path.abspath(texdir),**(meta or {})}));np.savez(path,**out);t=s.tris();print('三角面',sum(t.values()),'材质',len(t));return t
_ic={}
def _ico(n):
    if n in _ic:return _ic[n]
    p=(1+5**.5)/2;V=np.array([(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)],float);V/=np.linalg.norm(V[0]);F=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n-1):
        V=list(V);c={};G=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c:q=(V[a]+V[b])/2;V.append(q/np.linalg.norm(q));c[k]=len(V)-1
            return c[k]
        for a,b,d in F:x,y,z=mid(a,b),mid(b,d),mid(d,a);G+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        F=G;V=np.array(V)
    _ic[n]=(np.array(V),F);return _ic[n]
