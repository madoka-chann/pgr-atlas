"""常用贴图，写到地点自己的 _tex/。用法：import stdtex as sx; sx.spruce(D); sx.metal(D,'steel') …
颜色只是起点，请按地点调。网页会把贴图压暗、去饱和，贴图要比预览想要的亮一档。"""
import math,numpy as np
from texkit import photo,fbm,mix,smooth,srgb,streaks,yy,xx,lum
import texkit as t
from PIL import Image,ImageDraw,ImageFilter
W=t.WORK
def save(a,D,n,lift=.88,**k):a=np.clip(a,0,1);a=np.concatenate([a[...,:3]**lift,a[...,3:]],-1);t.out(a,f'{D}/{n}.png',**k)
def damp(a,k=1.,seed=5):s=streaks(seed=seed,dens=.5)*.5*k;return mix(a,a*srgb(70,70,68)*2.4,s)
def snowon(a,thr,seed,lo=4,hi=260,beta=1.2,w=.07,col=(222,229,236)):n=fbm(seed=seed,lo=lo,hi=hi,beta=beta);return mix(a,srgb(*col)*(.93+.1*fbm(seed=seed+9,lo=8,hi=300,beta=.9))[...,None],smooth(n,thr-w,thr+w))
def metal(D,n='steel',mean=(128,130,130),rust=.45,seed=47,size=3,cell=6):
    """涂漆钢材，带锈斑和流痕。rust 0–1。M 里 sizes[n]=(cell,cell)"""
    a=photo('rusty_metal_04',size,cell,mean=mean,sat=.3,contrast=.35);r=photo('rusty_metal_04',size,cell,mean=(104,80,66),sat=.5,contrast=.6);save(mix(a,r,smooth(fbm(seed=seed,lo=10,hi=300,beta=.9)*.6+streaks(seed=seed+6,dens=.4)*.4,.72-.4*rust,.98-.4*rust)*.8),D,n)
def rust(D,n='rust',mean=(112,86,72)):save(photo('rusty_metal_02',2,4,mean=mean,sat=.5),D,n)
def concrete(D,n='conc',mean=(140,140,136),cell=12):c=photo('concrete_wall_006',cell/3,cell,mean=mean,sat=.3,contrast=1.2);j=np.minimum((yy()*4)%1,1-(yy()*4)%1);save(damp(c*(1-.3*smooth(-j,-.025,0))[...,None],1.3,44),D,n)
def corr(D,n='corr',mean=(120,126,128),k=.7):cr=photo('corrugated_iron_02',3,12,mean=mean,sat=.3,contrast=1.5);rs=photo('rusty_metal_02',4,12,mean=(112,86,72),sat=.5);save(mix(cr,cr*srgb(132,98,80)*1.9,smooth(fbm(seed=46,lo=8,hi=300,beta=.9,ax=3.,ay=.7)*.6+streaks(seed=52,dens=.45)*.4,.42,.75)*k),D,n)
def planks(D,n='wood',mean=(104,92,80),dark=False):save(photo('dark_wooden_planks' if dark else 'weathered_brown_planks',2,4,mean=mean,sat=.45,contrast=1.2),D,n)
def bark(D,n='bark',mean=(84,72,62)):save(photo('bark_brown_02',1,2,mean=mean,sat=.5,contrast=1.1),D,n)
def rock(D,n='rock',mean=(108,106,104),snow=None):a=photo('gray_rocks',3,6,mean=mean,sat=.25,contrast=1.3);save(a if snow is None else snowon(a,snow,63,lo=3,hi=90,beta=1.5),D,n)
def cliff(D,n='cliff',mean=(98,99,101),snow=.0):
    """24 米一格的崖壁。snow>0 时岩棱积雪。"""
    from scipy import ndimage as nd
    a=photo('cliff_side',24,24,mean=mean,sat=.25,contrast=1.05,relief=.8,flat=.6);a=damp(mix(a,photo('rock_face_03',12,24,mean=tuple(q*.94 for q in mean),sat=.25,relief=.7,flat=.6),smooth(fbm(seed=61,lo=2,hi=20),.45,.7)*.8),.8,64)
    if snow:g=nd.gaussian_filter(lum(a),5,mode='wrap');dy=np.roll(g,-9,0)-np.roll(g,9,0);dy=dy/dy.std();a=mix(a,srgb(204,212,220),smooth(dy*.16+fbm(seed=62,lo=3,hi=120,beta=1.3,ax=.6,ay=2.),.80,.93)*snow)
    save(a,D,n,sharp=.7)
def canvas(D,n='canvas',mean=(150,142,122),cell=4):
    """帆布：折痕和水渍，没有照片素材，用噪声做。"""
    g=fbm(seed=31,lo=3,hi=60,beta=1.6,ax=2.2,ay=.7);w=fbm(seed=32,lo=120,hi=420,beta=.3);save(damp(np.ones((W,W,3),'f4')*srgb(*mean)*(.80+.30*g+.10*w)[...,None],.7,33),D,n)
def bags(D,n='bags',mean=(142,130,106)):
    """沙袋墙：2 米一格，6 层错缝。"""
    y=yy()*6;r=np.floor(y);x=xx()*4+.5*(r%2);u,v=np.abs(x%1-.5)*2,np.abs(y%1-.5)*2;d=np.clip(1-(u**5+v**3),0,1)**.45;k=np.sin(np.floor(x)*12.9+r*78.2)*43758.5;k=k-np.floor(k);save(photo('brown_mud_03',1,2,mean=mean,sat=.4,contrast=.6)*((.35+.65*d)*(.86+.24*k))[...,None],D,n)
def dark(D,n='dark'):save(np.ones((W,W,3),'f4')*srgb(30,33,37)*(.8+.4*fbm(seed=35,lo=3,hi=80))[...,None],D,n)
def glow(D,n='glow',col=(255,206,130)):save(np.ones((W,W,3),'f4')*srgb(*col)*(.88+.14*fbm(seed=36,lo=2,hi=20))[...,None],D,n,lift=1)
def snow(D,n='snow'):save(photo('snow_02',3,6,mean=(218,224,231),sat=.3,contrast=.8),D,n,lift=1)
def skirt(D,n='skirt',ph='excavated_soil_wall',mean=(98,88,78),top=None):
    """底座侧面，24 米宽 12 米高，v=1 是地表。"""
    a=photo(ph,12,24,mean=mean,sat=.45,contrast=1.2);save(a,D,n)
def skirtw(D,n='skirtw',a=(92,108,117),b=(42,52,60)):
    dep=yy();c=mix(np.ones((W,W,3),'f4')*srgb(*a),np.ones((W,W,3),'f4')*srgb(*b),dep**.7);save(c*(.92+.16*fbm(seed=72,lo=2,hi=80,ay=3.))[...,None],D,n)
def cont(D,n='cont'):
    rg=(.86+.14*np.sign(np.sin(xx()*2*math.pi*44)))[...,None];cl=np.zeros((W,W,3),'f4');H2=W//2
    for i,cc in enumerate(((128,80,70),(82,102,118),(134,136,132),(98,110,96))):cl[(i//2)*H2:(i//2+1)*H2,(i%2)*H2:(i%2+1)*H2]=srgb(*cc)
    save(mix(cl*rg,srgb(110,82,68)*rg,smooth(fbm(seed=51,lo=10,hi=300,beta=.9)*.5+streaks(seed=55,dens=.45)*.5,.45,.75)*.6),D,n)
def spruce(D,snow=.75):
    ss=4;w=256*ss;im=Image.new('RGBA',(w,w),(40,52,46,0));d=ImageDraw.Draw(im);r=np.random.default_rng(3)
    for lay in range(5):
        for k in range(46):
            x=r.uniform(0,w);y1=w*(.30+.17*lay)*r.uniform(.82,1.02);y0=y1-w*r.uniform(.25,.42);c=r.uniform(.65,1.15);gc=(int(46*c),int(60*c),int(52*c),255)
            for ox in(-w,0,w):
                for q in range(17):
                    f=q/16;yy_=y0+(y1-y0)*f;hw=w*.030*(1-f)+w*.006;dx=w*.012*math.sin(q*2.2+k);d.polygon([(x+ox+dx-hw*1.7,yy_+w*.022),(x+ox+dx,yy_-w*.012),(x+ox+dx+hw*1.7,yy_+w*.022)],fill=gc)
    d.rectangle((0,0,w,int(w*.12)),fill=(58,72,64,255));a=np.asarray(im,dtype='f4')/255;al=a[...,3:];rgb=a[...,:3]*al;f=lambda x:x.reshape(256,ss,256,ss,-1).mean((1,3));A=f(al);C=f(rgb)/np.maximum(A,1e-4);C=np.where(A>.02,C,srgb(44,56,50));Y=np.arange(256)[:,None]/255;sn=smooth(fbm(px=256,seed=81,lo=8,hi=110,beta=.8,ax=1.5,ay=.7)+.10*np.cos((Y-.18)/.17*6.283),.60,.82);C=mix(C,srgb(205,214,222),sn*snow*smooth(A[...,0],.3,.8));Image.fromarray((np.concatenate([C,np.clip(A*1.4,0,1)],-1)*255).clip(0,255).astype('u1'),'RGBA').save(D+'/spruce.png')
def birch(D):
    ss=6;w=256*ss;im=Image.new('RGBA',(w,w),(196,190,184,0));d=ImageDraw.Draw(im);r=np.random.default_rng(12)
    def go(x,y,a,l,wd,k,c):
        n=max(3,int(l/(w*.03)));P=[(x,y)]
        for i in range(n):
            a+=r.normal(0,.07);a+=(.05 if math.cos(a)>0 else -.05)*(k==0);a+=.09*math.sin(i*1.7+l);x+=math.cos(a)*l/n;y+=math.sin(a)*l/n;P.append((x,y))
            if k and i>0 and r.random()<.8:s=1 if i%2 else -1;go(x,y,a+s*r.uniform(.4,.8),l*r.uniform(.34,.5)*(1-.4*i/n),max(ss*.8,wd*.5),k-1,(196,190,184))
        d.line(P,fill=(*c,255),width=max(1,int(wd)),joint='curve')
    x=w*.5;y=w*.995;P=[(x,y)]
    for i in range(14):x+=r.normal(0,w*.004);y-=w*.066;P.append((x,y))
    for i in range(4,14):
        for s in(-1,1):
            if r.random()<.7:go(*P[i],-math.pi/2+s*r.uniform(.45,.85),w*.36*(1.15-.05*i),ss*1.7,1,(206,202,196))
    for i in range(14):d.line([P[i],P[i+1]],fill=(222,222,218,255),width=int(w*.030*(1-.05*i)))
    for q in range(34):i=int(r.integers(0,12));X,Y=P[i];d.line([(X-w*.008,Y-r.uniform(0,w*.06)),(X+w*r.uniform(-.002,.008),Y-r.uniform(0,w*.06))],fill=(52,48,46,255),width=int(ss*1.5))
    a=np.asarray(im,dtype='f4')/255;al=a[...,3:];rgb=a[...,:3]*al;f=lambda x:x.reshape(256,ss,256,ss,-1).mean((1,3));A=f(al);C=f(rgb)/np.maximum(A,1e-4);C=np.where(A>.02,C,srgb(196,190,184));Image.fromarray((np.concatenate([C,np.clip(A*1.8,0,1)],-1)*255).clip(0,255).astype('u1'),'RGBA').save(D+'/birch.png')
