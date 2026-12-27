"""圆盘地形：高度函数 → 三角网 + N×N 格不重复的地表贴图 + 侧面土层。"""
import numpy as np,math,numba as nb
from PIL import Image
from scipy.spatial import Delaunay
from scipy import ndimage as nd
import texkit as tk
MARG=4   # 每格贴图四周多烘几个像素，免得接缝串色
class Disc:
    def __init__(s,R,N,h,step,base,px=256):s.R,s.N,s.h,s.base,s.px=R,N,h,base,px;s.c=2*R/N;s.step=s.c/max(1,round(s.c/step))
    def used(s):
        o=[]
        for j in range(s.N):
            for i in range(s.N):
                x0,y0=-s.R+i*s.c,-s.R+j*s.c;x=min(max(0,x0),x0+s.c);y=min(max(0,y0),y0+s.c)
                if math.hypot(x,y)<s.R-.02*s.c:o.append((i,j))
        return o
    def mesh(s,M,name='t',hide=None,ring=None,extra=None,skirt='skirt',nr=None):
        """hide(x,y)->bool：建筑底下的面不要。extra：额外加密的点 (n,2)。"""
        R,st=s.R,s.step;g=np.arange(-R,R+st/2,st);X,Y=np.meshgrid(g,g);P=np.c_[X.ravel(),Y.ravel()];P=P[np.hypot(*P.T)<R-st*.55];nr=nr or int(2*math.pi*R/st);t=np.arange(nr)/nr*2*math.pi;C=np.c_[np.cos(t),np.sin(t)]*R
        P=np.r_[C,P]
        if extra is not None and len(extra):
            from scipy.spatial import cKDTree
            e=np.asarray(extra);e=e[np.hypot(*e.T)<R-st*.3];d,_=cKDTree(P).query(e);P=np.r_[P,e[d>st*.22]]
        T=Delaunay(P).simplices;a=P[T];ar=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);T=np.where(ar[:,None]<0,T[:,::-1],T);T=T[np.abs(ar)>1e-6];H=s.h(P[:,0],P[:,1]);polys={}
        k=1-2*MARG/s.px
        for q in T:
            p=np.c_[P[q],H[q]]
            if hide is not None and all(hide(*v[:2]) for v in p) and hide(*p[:,:2].mean(0)):continue
            i0,j0=np.floor((p[:,:2].min(0)+R)/s.c+1e-6).astype(int);i1,j1=np.ceil((p[:,:2].max(0)+R)/s.c-1e-6).astype(int)-1
            for i in range(max(0,i0),min(s.N-1,i1)+1):
                for j in range(max(0,j0),min(s.N-1,j1)+1):
                    f=p if i0==i1 and j0==j1 else _clip(p,-R+i*s.c,-R+(i+1)*s.c,-R+j*s.c,-R+(j+1)*s.c)
                    if len(f)>2:polys.setdefault((i,j),[]).append(f)
        for (i,j),L in polys.items():
            V=np.concatenate(L);U=np.c_[((V[:,0]+R)/s.c-i),((V[:,1]+R)/s.c-j)]*k+MARG/s.px;F=[];o=0
            for f in L:F+=[(o,o+e,o+e+1) for e in range(1,len(f)-1)];o+=len(f)
            V2,ix=np.unique(np.round(V,4),axis=0,return_inverse=True);U2=np.zeros((len(V2),2));U2[ix.ravel()]=U;M.add(f'!{name}{i}{j}',V2,U2,ix.ravel()[np.array(F)])
        if skirt:
            zc=s.h(C[:,0],C[:,1]);V=[];U=[];F=[];top=zc.max()
            for a in range(nr+1):
                q=a%nr;l=a/nr*2*math.pi*R;V+=[(*C[q],s.base),(*C[q],zc[q])];U+=[(l,s.base),(l,zc[q])]
            F=[(2*a,2*a+2,2*a+3,2*a+1) for a in range(nr)];M.add(skirt,V,U,F)
    def bake(s,fn,out,name='t',ss=2,sharp=.5):
        """fn(X,Y)->rgb，X Y 是米；整张算好再切格。"""
        n=s.px*ss;k=1-2*MARG/s.px
        def one(ij):
            i,j=ij;u=((np.arange(n)+.5)/n-MARG/s.px)/k;X=-s.R+(i+u)*s.c;Y=-s.R+(j+u[::-1])*s.c;X,Y=np.meshgrid(X.astype('f4'),Y.astype('f4'));a=fn(X,Y);b=tk.resize(a,s.px,mode=Image.BOX if ss>1 else Image.LANCZOS)
            if sharp:lo=np.stack([nd.gaussian_filter(b[...,q],.9,mode='nearest') for q in range(3)],-1);b=b+(b-lo)*sharp
            Image.fromarray((np.clip(b,0,1)*255+.5).astype('u1')).save(f'{out}/{name}{i}{j}.png')
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8) as ex:list(ex.map(one,s.used()))
def _clip(p,x0,x1,y0,y1):
    for ax,v,sg in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        o=[]
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)];da,db=(a[ax]-v)*sg,(b[ax]-v)*sg
            if da>=-1e-9:o.append(a)
            if (da>1e-9 and db<-1e-9) or (da<-1e-9 and db>1e-9):o.append(a+(b-a)*(da/(da-db)))
        p=np.array(o)
        if len(p)<3:return []
    return p
def samp(a,X,Y,size,rot=0.,ox=0.,oy=0.):
    """把可重复贴图按 size 米一张铺到地面坐标，双线性。"""
    if rot:c,q=math.cos(rot),math.sin(rot);X,Y=X*c-Y*q,X*q+Y*c
    h,w=a.shape[:2];u=((X+ox)/size)%1*w-.5;v=((-(Y+oy))/size)%1*h-.5
    f=lambda c:nd.map_coordinates(c,[v,u],order=1,mode='grid-wrap')
    return f(a) if a.ndim==2 else np.stack([f(a[...,i]) for i in range(a.shape[2])],-1)
def grid(a,R,X,Y,order=1):
    """在 -R..R 的方阵（第 0 行 y=-R）里取值。"""
    n=a.shape[0];return nd.map_coordinates(a,[(Y+R)/(2*R)*(n-1),(X+R)/(2*R)*(n-1)],order=order,mode='nearest')
@nb.njit(cache=True)
def _ras(P,Z,R,zmax):
    n=Z.shape[0]
    for t in range(P.shape[0]):
        ax,ay,az,bx,by,bz,cx,cy,cz=P[t];k=(n-1)/(2*R);ax=(ax+R)*k;bx=(bx+R)*k;cx=(cx+R)*k;ay=(ay+R)*k;by=(by+R)*k;cy=(cy+R)*k;A=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
        if abs(A)<1e-9:continue
        for y in range(max(0,int(math.ceil(min(ay,by,cy)))),min(n-1,int(max(ay,by,cy)))+1):
            for x in range(max(0,int(math.ceil(min(ax,bx,cx)))),min(n-1,int(max(ax,bx,cx)))+1):
                w1=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/A;w2=((bx-ax)*(y-ay)-(by-ay)*(x-ax))/A;w0=1-w1-w2
                if w0<-1e-6 or w1<-1e-6 or w2<-1e-6:continue
                z=w0*az+w1*bz+w2*cz
                if z>Z[y,x] and z<zmax:Z[y,x]=z
@nb.njit(parallel=True,cache=True)
def _ao(G,Z,cell,nd_,rad):
    n=G.shape[0];o=np.zeros((n,n),np.float32);m=int(rad/cell)
    for y in nb.prange(n):
        for x in range(n):
            s=0.
            for d in range(nd_):
                a=(d+.5)/nd_*2*math.pi;dx,dy=math.cos(a),math.sin(a);h=0.;k=1.
                while k<m:
                    X=int(x+dx*k+.5);Y=int(y+dy*k+.5)
                    if X<0 or Y<0 or X>=n or Y>=n:break
                    t=(Z[Y,X]-G[y,x])/(k*cell)
                    if t>h:h=t
                    k=k*1.12+.6
                s+=1/(1+h*h)
            o[y,x]=s/nd_
    return o
def occlusion(M,R,h,n=512,skip=(),rad=26,nd_=24,zmax=1e9):
    """建筑和树压在地上的遮蔽，0..1。返回 (AO, 物体高度图, 地面高度图)。"""
    g=np.linspace(-R,R,n);X,Y=np.meshgrid(g,g);G=h(X,Y).astype('f8');Z=G.copy();P=[]
    for m,L in M.d.items():
        if any(m.startswith(k) for k in skip):continue
        for v,u,f in L:P.append(v[f].reshape(-1,9))
    if P:_ras(np.concatenate(P),Z,R,zmax)
    return _ao(G,Z,2*R/(n-1),nd_,rad),Z,G
