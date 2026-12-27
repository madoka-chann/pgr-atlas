"""贴图合成。所有图都是 float32 (H,W,3|4)，sRGB 数值 0..1，第 0 行在上。结果都能左右上下无缝重复。"""
import os,numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));PH=os.path.join(HERE,'..','assets','ph')
WORK=1024
_c={}
def _im(n,f):
    k=(n,f)
    if k not in _c:
        p=os.path.join(PH,n,f)
        if not os.path.exists(p):_c[k]=None
        else:_c[k]=np.asarray(Image.open(p).convert('RGB'),dtype='f4')/255
    return _c[k]
USED=set()
def resize(a,w,h=None,mode=Image.LANCZOS):
    h=h or w
    if a.ndim==2:return np.asarray(Image.fromarray(a.astype('f4'),'F').resize((w,h),mode))
    return np.stack([np.asarray(Image.fromarray(a[...,i].astype('f4'),'F').resize((w,h),mode)) for i in range(a.shape[2])],-1)
def lum(a):return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def srgb(r,g,b):return np.array([r,g,b],'f4')/255
def smooth(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    t=t[...,None] if np.ndim(t)==np.ndim(a)-1 and np.ndim(t)>0 else t
    return a*(1-t)+b*t
def photo(name,size,cell,px=WORK,relief=.55,ao=.6,sat=.6,tint=(1,1,1),gain=1.,contrast=1.,mean=None,rot=False,flat=0.,py=None):
    """实拍材质铺满 cell 米见方；size 是这张照片代表多少米。relief 把法线起伏烘成从左上方来的柔光。mean 指定平均色。flat 去掉照片里的大块深浅。"""
    USED.add(name);d,n,a=_im(name,'d.jpg'),_im(name,'n.jpg'),_im(name,'a.jpg')
    k=max(1,round(cell/size));q=max(8,px//k)
    d=d.copy()
    if flat:
        L=lum(d);lo=nd.gaussian_filter(L,d.shape[0]/9,mode='wrap');d*=(1-flat+flat*L.mean()/np.maximum(lo,.02))[...,None]
    if n is not None and relief:
        nn=n*2-1;s=nn[...,0]*-.38+nn[...,1]*.62+nn[...,2]*.69;s=s/.69;d=d*(1+(np.clip(s,.2,1.9)-1)*relief)[...,None]
    if a is not None and ao:d=d*(1-ao+ao*a)
    if rot:d=np.rot90(d).copy()
    d=resize(d,q);out=np.tile(d,(k,k,1))
    if out.shape[0]!=px:out=resize(out,px)
    L=lum(out)[...,None];out=L+(out-L)*sat
    if mean is not None:
        m=np.array(mean,'f4')
        if m.max()>1:m=m/255
        g=out.reshape(-1,3).mean(0);out=out*(m/np.maximum(g,.01))
    if contrast!=1:
        g=out.reshape(-1,3).mean(0);out=g+(out-g)*contrast
    return np.clip(out*np.array(tint,'f4')*gain,0,1)
_fb={}
def fbm(px=WORK,lo=2,hi=200,beta=1.8,seed=0,ax=1.,ay=1.):
    """可无缝重复的分形噪声，0..1（按分位拉平）。lo/hi 是每边的起止频率；ax ay 拉长方向。"""
    k=(px,lo,hi,beta,seed,ax,ay)
    if k in _fb:return _fb[k]
    r=np.random.default_rng(seed);fx=np.fft.rfftfreq(px)*px*ax;fy=np.fft.fftfreq(px)[:,None]*px*ay;f=np.hypot(fx,fy)
    A=np.where((f>=lo)&(f<=hi),np.maximum(f,1e-6)**(-beta),0);F=np.fft.rfft2(r.standard_normal((px,px)))*A
    a=np.fft.irfft2(F,s=(px,px)).astype('f4');a=(a-a.mean())/a.std();a=.5+.5*np.tanh(a*.8);_fb[k]=a.astype('f4');return _fb[k]
def yy(px=WORK):return (np.arange(px,dtype='f4')[:,None]+.5)/px*np.ones((1,px),'f4')   # 0 在上
def xx(px=WORK):return yy(px).T
def streaks(px=WORK,seed=1,dens=.55):
    """从上往下的雨水污痕。"""
    a=fbm(px,6,240,1.1,seed,1.,9.);return smooth(a,dens,dens+.3)
def out(a,path,px=256,sharp=.55,w=None):
    """缩到最终尺寸，轻微锐化，存 png。"""
    b=resize(a,w or px,px)
    if sharp:
        rgb=b[...,:3];lo=np.stack([nd.gaussian_filter(rgb[...,i],.9,mode='wrap') for i in range(3)],-1);b=np.concatenate([rgb+(rgb-lo)*sharp,b[...,3:]],-1)
    im=(np.clip(b,0,1)*255+.5).astype('u1');os.makedirs(os.path.dirname(path),exist_ok=True)
    Image.fromarray(im,'RGBA' if im.shape[2]==4 else 'RGB').save(path)
def sheet(d,path,c=200,K=8):
    from PIL import ImageDraw
    f=sorted(x for x in os.listdir(d) if x.endswith('.png'));im=Image.new('RGB',(K*c,-(-len(f)//K)*(c+13)),(90,20,90));q=ImageDraw.Draw(im)
    for i,n in enumerate(f):
        t=Image.open(os.path.join(d,n)).convert('RGBA').resize((c-2,c-2));im.paste(t,(i%K*c,i//K*(c+13)+13),t);q.text((i%K*c+2,i//K*(c+13)),n[:-4],fill=(255,255,0))
    im.save(path,quality=90)
