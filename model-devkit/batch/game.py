"""把从游戏场景切下来的零件（PGR_PARTS 里的 *.lm，照 parts.json 自己切，仓库不带）放进自建模型。只给写明“借用”的几座用。"""
import json,struct,os,numpy as np
from PIL import Image
D=os.environ.get('PGR_PARTS') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','parts');D+='/'
R=dict(w1302=58,c1302=170,w3903=32,m3903=12,g3903=60,mall=76)
def load(n):
    b=open(D+n+'.lm','rb').read();l=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+l]);o=4+l;N=h['n']
    p=np.frombuffer(b,'<i2',N*4,o).reshape(-1,4);o+=N*8;u=np.frombuffer(b,'<f4',N*2,o).reshape(-1,2);o+=N*8;f=np.frombuffer(b,'<u4' if h['wide'] else '<u2',h['i'],o).reshape(-1,3).astype(int)
    v=p[:,:3]/32767*h['scale']*R[n];return h,np.c_[v[:,0],-v[:,2],v[:,1]],np.c_[u[:,0],1-u[:,1]],f,(p[:,3].astype(int)&65535)>>8
def tex(T,n,fn=None):
    """登记贴图：每层一张。fn(层号,数组 0..1) 可以改颜色（做旧）。"""
    h,*_=load(n);im=Image.open(D+n+'.webp').convert('RGBA');c=h['cell']
    for i in range(h['layers']):
        a=im.crop((i%8*c,i//8*c,i%8*c+c,i//8*c+c));cut=np.asarray(a)[...,3].min()<100;k=f'{n}_{i}'
        def f(a=a,i=i,k=k,cut=cut):
            x=np.asarray(a).astype('f4')/255
            if fn:x[...,:3]=np.clip(fn(i,x[...,:3]),0,1)
            os.makedirs(T.D,exist_ok=True);im=Image.fromarray((x*255).astype('u1'));(im if cut else im.convert('RGB')).save(f'{T.D}/{k}.png')
        T.reg(k,1,f)
        if cut:T.cut.append(k)
def put(M,n,x,y,z,rot=0,k=1.,keep=None,drop=()):
    """keep(面中心数组，零件自己的坐标) 返回要留的面。"""
    h,V,U,F,L=load(n)
    if keep is not None:F=F[keep(V[F].mean(1))]
    with M.at(x,y,z,rot,scale=k):
        for i in np.unique(L[F[:,0]]):
            if i in drop:continue
            f=F[L[F[:,0]]==i];q,g=np.unique(f,return_inverse=True);M.add('!'+f'{n}_{i}',V[q],U[q],g.reshape(-1,3))
