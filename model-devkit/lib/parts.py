"""公用零件。p=Parts(M,gz,rng)，gz(x,y) 返回地面高度。每个零件都能传材质名，默认名和 stdtex.py 里的贴图对应。
面数大致：spruce 34，rubble 每块 20，container 10，car 约 60，tent 约 30，drum 24，lattice 每节 12，gantry 约 300。"""
import math,numpy as np
from contextlib import nullcontext
PI=math.pi;hyp=np.hypot
class Parts:
    def __init__(s,M,gz,rng):s.M,s.gz,s.rng=M,gz,rng
    # ── 自然 ──
    def spruce(s,x,y,h,trunk='bark',mat='spruce',z=None):
        """云杉。mat 是带透明的 !spruce 贴图（stdtex.spruce），存盘时要写进 meta['cut']。"""
        M,rng=s.M,s.rng;z=(s.gz(x,y) if z is None else z)-.3;n=5;a0=rng.uniform(0,6);k=4 if h>10 else 3;M.tube(trunk,[(x,y,z),(x,y,z+h*.3)],h*.022,4)
        for i in range(k):
            f0=.12+.78*i/k;r0=h*.235*(1-.82*i/k)*rng.uniform(.9,1.1);r1=r0*.12;z0=z+h*f0;z1=z+h*min(1.02,f0+.78/k*1.5);a1=a0+i*.6;V=[];U=[];u=rng.uniform(0,1)
            for j in range(n+1):a=a1+j/n*2*PI;w=rng.uniform(.88,1.1) if j<n else 1;V+=[(x+r0*w*math.cos(a),y+r0*w*math.sin(a),z0),(x+r1*math.cos(a),y+r1*math.sin(a),z1)];U+=[(u+j/n,0.02),(u+j/n,.98)]
            V[-2],V[-1]=V[0],V[1];M.add('!'+mat,V,U,[(2*j,2*j+2,2*j+3,2*j+1) for j in range(n)])
    def heap(s,x,y,r,h,z=None,m='rock',n=9):
        M,rng=s.M,s.rng;z=s.gz(x,y) if z is None else z;V=[(x,y,z+h)];U=[(x,y)]
        for i,(f,hh) in enumerate(((.42,.62),(.78,.22),(1.05,-.05))):
            for k in range(n):a=k/n*2*PI+i*.3;q=r*f*rng.uniform(.85,1.15);V.append((x+q*math.cos(a),y+q*math.sin(a),z+h*hh*rng.uniform(.75,1.2)));U.append(V[-1][:2])
        M.add(m,V,U,[(0,1+k,1+(k+1)%n) for k in range(n)]+[(1+i*n+k,1+(i+1)*n+k,1+(i+1)*n+(k+1)%n,1+i*n+(k+1)%n) for i in(0,1) for k in range(n)])
    def rubble(s,x,y,r,n,z=None,m=('rock',),size=(.35,.9)):
        for _ in range(n):a=s.rng.uniform(0,2*PI);q=r*math.sqrt(s.rng.random());X,Y=x+q*math.cos(a),y+q*math.sin(a);s.M.rock(m[int(s.rng.integers(0,len(m)))],X,Y,(s.gz(X,Y) if z is None else z)+.1,s.rng.uniform(*size),s.rng)
    # ── 钢构 ──
    def wire(s,a,b,h=.1,m='iron'):
        a,b=np.array(a,float),np.array(b,float);v=np.array([0,0,h]) if hyp(*(b-a)[:2])>.3 else np.array([h,0,0]);s.M.quad(m,a,b,b+v,a+v)
    def cable(s,a,b,sag=1.,n=4,h=.08,m='iron'):
        a,b=np.array(a,float),np.array(b,float);P=[a+(b-a)*i/n-[0,0,sag*4*i/n*(1-i/n)] for i in range(n+1)]
        for p,q in zip(P,P[1:]):s.wire(p,q,h,m)
    def lattice(s,A,B,w0,w1,n,m='steel',t=.22,x=.16):
        """四棱格构杆：起重臂、塔身、发射架都能用。返回 pt(节,角)。"""
        A,B=np.array(A,float),np.array(B,float);d=(B-A)/np.linalg.norm(B-A);r=np.cross(d,[0,0,1.]) if abs(d[2])<.9 else np.array([1.,0,0]);r/=np.linalg.norm(r);u=np.cross(r,d);pt=lambda i,k:A+(B-A)*i/n+(r*(1 if k in(0,3) else -1)+u*(1 if k<2 else -1))*(w0+(w1-w0)*i/n)/2
        for k in range(4):s.M.beam(m,pt(0,k),pt(n,k),t,caps=False)
        for i in range(n):
            for k in range(4):s.wire(pt(i,k),pt(i+1,(k+1)%4),x,m)
        return pt
    def deck(s,m,P,w=1.2,rail=1.05,post=2.4,rm=None):
        """沿折线 P 的走道，带栏杆。"""
        for a,b in zip(P,P[1:]):
            a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);t=(b-a)/L;o=np.cross(t,[0,0,1.]);o/=np.linalg.norm(o);s.M.beam(m,a,b,w,.14)
            for e in(-1,1):
                q=o*e*w/2;s.wire(a+q+[0,0,rail],b+q+[0,0,rail],.07,rm or m);s.wire(a+q+[0,0,rail*.5],b+q+[0,0,rail*.5],.05,rm or m)
                for i in range(int(L//post)+1):c=a+t*min(L,i*post)+q;s.wire(c,c+[0,0,rail],.06,rm or m)
    def gantry(s,x0,x1,y,z,H,m='steel',foot='iron'):
        for x in(x0,x1):
            for e in(-1,1):s.M.beam(m,(x,y+e*4.6,z+.8),(x,y+e*1.1,z+H),.8);s.M.box(foot,x,y+e*4.6,z,1.1,2.6,.9)
            s.M.beam(m,(x,y-4.3,z+2.4),(x,y+4.3,z+2.4),.6);s.M.beam(m,(x,y-2.9,z+H*.5),(x,y+2.9,z+H*.5),.5)
        for e in(-1,1):s.lattice((x0-5,y+e*1.4,z+H+1.),(x1+5,y+e*1.4,z+H+1.),1.9,1.9,10,m,t=.3,x=.17)
    # ── 物件 ──
    def rod(s,m,a,b,r,n=6):
        """两头都封口的圆棍。M.tube 的 cap 只封终点。"""
        a,b=np.array(a,float),np.array(b,float);s.M.tube(m,[a,b],r,n,cap=True);d=(b-a)/np.linalg.norm(b-a);s.M.tube(m,[a+d*.01,a],r,n,cap=True)
    def container(s,x,y,z,rot,c,top=None):
        """6.1 米集装箱。c 取 0–3 选颜色，用 !cont 贴图。"""
        with s.M.at(x,y,z,rot):
            a,b,h=3.05,1.22,2.6;u=(c%2)*.5+.01;v=1-(c//2+1)*.5+.01;q=[(-a,-b),(a,-b),(a,b),(-a,b)]
            for i in range(4):p,r=q[i],q[(i+1)%4];w=.48 if i%2==0 else .2;s.M.add('!cont',[(*p,0),(*r,0),(*r,h),(*p,h)],[(u,v),(u+w,v),(u+w,v+.48),(u,v+.48)],[(0,1,2,3)])
            if top:s.M.poly(top,q,z=h)
            else:s.M.add('!cont',[(*p,h) for p in q],[(u,v),(u+.48,v),(u+.48,v+.2),(u,v+.2)],[(0,1,2,3)])
    def drum(s,x,y,z=None,m='rust',lie=False,r=.32,h=.9):
        z=s.gz(x,y) if z is None else z
        if lie:a=s.rng.uniform(0,6);d=np.array([math.cos(a),math.sin(a),0])*h/2;s.rod(m,np.array([x,y,z+r])-d,np.array([x,y,z+r])+d,r,7)
        else:s.M.tube(m,[(x,y,z),(x,y,z+h)],r,7,cap=True)
    def car(s,x,y,rot,m='rust',glass='dark',z=None,roll=0.,burnt=True,L=4.4,B=1.8):
        """弃车：车身、车舱、轮子。roll 是侧翻弧度（1.57 侧躺，3.14 底朝天）。"""
        z=s.gz(x,y) if z is None else z;c,k=math.cos(roll),math.sin(roll)
        with s.M.at(x,y,z+abs(k)*B/2+max(0,-c)*1.5,rot,mat=np.array([[1,0,0,0],[0,c,-k,0],[0,k,c,0],[0,0,0,1.]])):
            pr=[(-L/2,.35),(-L/2,.95),(-L*.30,1.02),(-L*.20,1.5),(L*.10,1.52),(L*.24,1.0),(L/2-.1,.85),(L/2,.35)]
            for a,b in zip(pr,pr[1:]):
                gl=glass if (a[1]>=1.0 and b[1]>=1.0 and abs(a[1]-b[1])>.3) else m;w=B/2;f=lambda q:w*(.84 if q[1]>1.3 else 1);s.M.quad(gl,(a[0],-f(a),a[1]),(a[0],f(a),a[1]),(b[0],f(b),b[1]),(b[0],-f(b),b[1]))
            for e in(-1,1):
                w=B/2*e;V=[(p[0],w*(.84 if p[1]>1.3 else 1),p[1]) for p in pr];s.M.add(m,V,[(p[0],p[1]) for p in pr],[tuple(range(8)) if e<0 else tuple(range(7,-1,-1))]);s.M.add(glass,[(-L*.27,w*1.005,1.05),(L*.20,w*1.005,1.05),(L*.09,w*.86,1.46),(-L*.19,w*.86,1.46)],[(0,0),(2,0),(2,.5),(0,.5)],[(0,1,2,3) if e<0 else (3,2,1,0)])
                for X in(-L*.31,L*.31):s.M.tube(glass,[(X,w*.86,.33),(X,w*1.04,.33)],.33,7,cap=True)
    def tent(s,x,y,rot,L=6.,B=4.,H=2.6,m='canvas',z=None,open_=True,pole='wood'):
        """人字顶帆布帐篷，两侧有矮墙，带拉绳。"""
        z=s.gz(x,y) if z is None else z
        with s.M.at(x,y,z,rot):
            w,h=B/2,H*.42;n=4;X=[-L/2+i*L/n for i in range(n+1)];sg=[0,.07,.1,.07,0]
            for i in range(n):
                for e in(-1,1):
                    q=[(X[i],e*w,0),(X[i+1],e*w,0),(X[i+1],e*w*.94,h),(X[i],e*w*.94,h)];s.M.add(m,q,[(p[0],p[2]) for p in q],[(0,1,2,3) if e<0 else (3,2,1,0)]);q=[(X[i],e*(w+.22),h-.08),(X[i+1],e*(w+.22),h-.08),(X[i+1],0,H-sg[i+1]*2),(X[i],0,H-sg[i]*2)];s.M.add(m,q,[(p[0],abs(p[1])+2) for p in q],[(0,1,2,3) if e<0 else (3,2,1,0)])
            for e in(-1,1):
                a=e*L/2;V=[(a,-w,0),(a,w,0),(a,w*.94,h),(a,0,H),(a,-w*.94,h)];s.M.add(m,V,[(p[1],p[2]) for p in V],[(0,1,2,3,4) if e>0 else (4,3,2,1,0)])
                if open_ and e>0:s.M.add('dark',[(a+.03,-.7,0),(a+.03,.7,0),(a+.03,.25,H*.74),(a+.03,-.25,H*.74)],[(0,0),(1,0),(1,2),(0,2)],[(0,1,2,3)])
                for q in(-1,1):s.wire((a,q*w,h),(a+e*.9,q*(w+1.1),0),.05,pole)
    def sandbags(s,P,h=1.1,w=.75,m='bags',closed=False):
        """沿折线堆的沙袋墙，截面是梯形，顶面高低不平。"""
        P=[np.array(p,float) for p in P];P=P+[P[0]] if closed else P
        for a,b in zip(P,P[1:]):
            L=np.linalg.norm(b-a);n=max(1,int(L/1.6));t=(b-a)/L;o=np.array([t[1],-t[0]]);H=h*s.rng.uniform(.82,1.08,n+1)
            for i in range(n):
                p,q=a+t*L*i/n,a+t*L*(i+1)/n;zp,zq=s.gz(*p),s.gz(*q);V=[(*(p+o*w*.62),zp-.1),(*(q+o*w*.62),zq-.1),(*(q+o*w*.3),zq+H[i+1]),(*(p+o*w*.3),zp+H[i]),(*(q-o*w*.3),zq+H[i+1]),(*(p-o*w*.3),zp+H[i]),(*(q-o*w*.62),zq-.1),(*(p-o*w*.62),zp-.1)];u0,u1=L*i/n,L*(i+1)/n;s.M.add(m,V,[(u0,0),(u1,0),(u1,h),(u0,h),(u1,h+w*.6),(u0,h+w*.6),(u1,2*h+w*.6),(u0,2*h+w*.6)],[(0,1,2,3),(3,2,4,5),(5,4,6,7)])
            for e,k in((0,0),(L,n)):   # 两头封口；中间的拐角多伸一点盖住缝
                c=a+t*e;g=-1 if e==0 else 1;c=c+t*g*.12;z=s.gz(*c);q=[(*(c+o*w*.62),z-.1),(*(c-o*w*.62),z-.1),(*(c-o*w*.3),z+H[k]*.97),(*(c+o*w*.3),z+H[k]*.97)];c0=a+t*e;z0=s.gz(*c0);p0=[(*(c0+o*w*.62),z0-.1),(*(c0-o*w*.62),z0-.1),(*(c0-o*w*.3),z0+H[k]),(*(c0+o*w*.3),z0+H[k])];uv=[(0,0),(w,0),(w*.8,h),(w*.2,h)]
                s.M.add(m,q,uv,[(0,1,2,3) if g>0 else (3,2,1,0)])
                for i,j in((1,2),(2,3),(3,0)):s.M.add(m,[p0[i],p0[j],q[j],q[i]],[(0,0),(h,0),(h,.12),(0,.12)],[(3,2,1,0) if g<0 else (0,1,2,3)])
    def fence(s,P,h=1.1,step=2.,m='wood',rails=2,miss=.05,t=.12):
        """木桩横杆围栏。miss 是缺一段的概率。"""
        for a,b in zip(P,P[1:]):
            a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(1,round(L/step));Q=[a+(b-a)*i/n for i in range(n+1)]
            for i,q in enumerate(Q):
                z=s.gz(*q);l=s.rng.normal(0,.04,2);s.M.beam(m,(*q,z-.3),(q[0]+l[0],q[1]+l[1],z+h+.1),t)
                if i<n and s.rng.random()>miss:
                    z2=s.gz(*Q[i+1])
                    for k in range(rails):e=h*(k+1)/rails-.08;s.M.beam(m,(*q,z+e),(*Q[i+1],z2+e+s.rng.normal(0,.03)),t*.75,caps=False)
    def mast(s,x,y,h,m='steel',z=None,r=.1,arms=0,guy=0):
        """旗杆、天线、电线杆。arms 横担数，guy 拉线数。"""
        z=s.gz(x,y) if z is None else z;s.M.tube(m,[(x,y,z),(x,y,z+h)],[r,r*.5],5)
        for i in range(arms):Z=z+h*(.95-.09*i);w=h*.12*(1-.15*i);s.M.beam(m,(x-w,y,Z),(x+w,y,Z),r*.8)
        for i in range(guy):a=i/guy*2*PI+.5;q=(x+h*.45*math.cos(a),y+h*.45*math.sin(a));s.wire((x,y,z+h*.8),(*q,s.gz(*q)),.05,m)
    def logs(s,x,y,rot,n=4,L=3.,r=.22,m='bark',z=None):
        """木料堆，三角码放。"""
        z=s.gz(x,y) if z is None else z
        with s.M.at(x,y,z,rot):
            for k in range(n):
                for i in range(n-k):c=(i-(n-k-1)/2)*r*2.02;l=L*s.rng.uniform(.94,1.04);s.rod(m,(-l/2,c,r+k*r*1.74),(l/2,c,r+k*r*1.74),r)
