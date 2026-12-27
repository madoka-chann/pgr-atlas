"""光秃的树：枝干是真几何，末梢用镂空的枝条贴图。twig() 画枝条贴图。"""
import numpy as np,math
from PIL import Image,ImageDraw
def twig(path,seed=3,col=(66,58,52),px=256,ss=6,snow=0,dens=1.,birch=False,depth=3):
    r=np.random.default_rng(seed);W=px*ss;im=Image.new('RGBA',(W,W),(*col,0));d=ImageDraw.Draw(im)
    def go(x,y,a,l,w,k):
        n=max(3,int(l/(W*.03)));P=[(x,y)]
        for i in range(n):
            a+=r.normal(0,.10)-(.03*math.sin(a+math.pi/2) if birch and k<3 else 0);x+=math.cos(a)*l/n;y+=math.sin(a)*l/n;P.append((x,y))
            if k>0 and i>0 and r.random()<.85*dens:
                s=1 if (i%2) else -1;go(x,y,a+s*r.uniform(.45,.95),l*r.uniform(.38,.62)*(1-i/n*.45),max(ss*.95,w*.6),k-1)
        c=tuple(int(q*r.uniform(.85,1.15)) for q in col);d.line(P,fill=(*c,255),width=max(1,int(w)),joint='curve')
        if snow and k>0:d.line([(p[0],p[1]-w*.45) for p in P],fill=(226,232,238,255),width=max(1,int(w*.5*snow)))
    for q in range(3):go(W*(.5+.03*(q-1)),W*.995,-math.pi/2+(q-1)*.5+r.normal(0,.05),W*(.86 if q==1 else .7),ss*2.6,depth)
    a=np.asarray(im,dtype='f4')/255;al=a[...,3:];rgb=a[...,:3]*al;f=lambda x:x.reshape(px,ss,px,ss,-1).mean((1,3));A=f(al);C=f(rgb)/np.maximum(A,1e-4);C=np.where(A>1e-3,C,np.array(col)/255);A=np.clip(A*1.9,0,1);Image.fromarray((np.concatenate([C,A],-1)*255).clip(0,255).astype('u1'),'RGBA').save(path)
def bare(M,x,y,z,H,rng,bark='bark',tw='twig',lean=.06,n1=7,spread=.75,sides=5,cards=2,trunk=.028):
    """一棵落叶树，约 200~300 面。"""
    a=rng.uniform(0,6.28);top=np.array([math.cos(a),math.sin(a),0])*lean*H;P=[np.array([x,y,z-.3])];m=5
    for i in range(1,m+1):t=i/m;P.append(np.array([x,y,z])+top*t*t+np.array([*rng.normal(0,.012*H,2),H*.72*t]))
    R=[H*trunk*(1.35 if i==0 else 1-.78*i/m) for i in range(m+1)];M.tube(bark,P,R,sides);az=rng.uniform(0,6.28)
    def at(t):k=t*m;i=min(m-1,int(k));return P[i]+(P[i+1]-P[i])*(k-i),R[i]+(R[i+1]-R[i])*(k-i)
    def card(p,d,L,w):
        d=d/np.linalg.norm(d);s=np.cross(d,rng.normal(0,1,3));s/=np.linalg.norm(s)
        for k in range(cards):
            b=s if k==0 else np.cross(d,s);M.add('!'+tw,[p-b*w/2,p+b*w/2,p+b*w/2+d*L,p-b*w/2+d*L],[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3)])
    for i in range(n1):
        t=.34+.62*(i+.3)/n1;p,r=at(t);az+=2.4+rng.normal(0,.3);L=H*spread*(.52-.34*t)*rng.uniform(.85,1.15);el=.35+.75*t+rng.normal(0,.1);d=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]);q1=p+d*L*.5+[0,0,L*.03];q2=p+d*L+np.array([0,0,L*.16]);M.tube(bark,[p,q1,q2],[r*.62,r*.4,r*.16],3);card(p+d*L*.42,d+[0,0,.25],L*.95,L*.9)
        e=np.cross(d,[0,0,1.])*(1 if i%2 else -1);card(q1,d*.6+e*.75+np.array([0,0,.3]),L*.7,L*.65)
    p,r=at(1.);card(p-[0,0,H*.05],P[-1]-P[-2],H*.33,H*.3)
