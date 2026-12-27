# 半成品：第 2 批，没做完，没有接进地图
# 废弃旧天文台：贴图
import b4
from b4 import *
T=b4.Tex(b4.HERE)
T.ph('plast','worn_mossy_plasterwall',3,6,(196,186,172),.3);T.ph('brick','painted_worn_brick',3,6,(172,150,134),.35);T.std('conc','concrete',(12,12),mean=(170,168,162));T.std('steel','metal',(6,6),mean=(150,156,160),rust=.4);T.std('iron','metal',(6,6),mean=(78,80,88),rust=.45);T.std('rust','rust',(4,4),mean=(138,104,84));T.std('dark','dark',(4,4));T.std('rock','rock',(6,6),mean=(136,130,122));T.std('bark','bark',(2,2),mean=(98,86,74));T.std('skirt','cliff',(24,24),mean=(126,116,106));T.std('dome','metal',(6,6),mean=(176,186,190),rust=.3)
T.ph('floor','concrete_floor_worn_001',4,8,(186,182,176),.15,1.1);T.ph('wood','old_wood_floor',2,4,(136,104,78),.45);T.ph('dwood','dark_wooden_planks',2,4,(84,66,54),.4)
for n,c,k in(('white',(230,230,226),7),('trim',(204,196,182),4),('red',(164,60,52),5),('teal',(74,108,116),6),('wax',(240,232,214),8),('herb',(104,128,84),9),('petal',(196,132,150),10),('paper',(232,218,186),11),('hairn',(228,224,232),12),('coat',(66,62,84),13)):T.clean(n,c,k)
T.win()
def circle(d,im,w,h):
    """粉笔画的古怪法阵。正文没写图样：只画圆环、多角星和一圈短划，不写字。"""
    im.paste((0,0,0,0),(0,0,w,h));c=(248,244,234,255);x=w/2;r=np.random.default_rng(5)
    for q,k in((.47,8),(.43,4),(.30,5),(.12,6)):d.ellipse((x-q*w,x-q*w,x+q*w,x+q*w),outline=c,width=k)
    p=lambda a,q:(x+q*w*math.cos(a),x+q*w*math.sin(a))
    for i in range(7):d.line((*p(i*2*PI/7,.43),*p((i+3)*2*PI/7,.43)),fill=c,width=5)
    for i in range(28):a=i*2*PI/28;d.line((*p(a,.44),*p(a+(.03 if i%3 else -.05),.465)),fill=c,width=4);i%4==0 and d.ellipse((p(a,.365)[0]-9,p(a,.365)[1]-9,p(a,.365)[0]+9,p(a,.365)[1]+9),outline=c,width=4)
    for i in range(3):d.line((*p(i*2*PI/3,.12),*p((i+1)*2*PI/3,.12)),fill=c,width=5)
T.draw('circle',512,512,circle,cut=True)
def book(d,im,w,h):d.rectangle((0,0,w,h),fill=(236,224,194));[d.line((w*.05+(i%2)*w*.5,14+i//2*14,w*.05+(i%2)*w*.5+w*(.28+.1*((i*7)%3)),14+i//2*14),fill=(92,74,62),width=3) for i in range(12)];d.ellipse((w*.62,h*.6,w*.84,h*.94),outline=(120,60,60),width=3);d.line((w/2,0,w/2,h),fill=(170,150,120),width=4)
T.draw('book',128,96,book)
T.cards('leaf',[(70,80,48),(108,112,66),(150,140,86)],seed=2,stem=(110,96,76));T.cards('hedge',[(76,84,50),(112,114,66),(152,142,88)],seed=3,n=1300,shape='bush');T.cards('ivy',[(60,82,46),(92,114,62),(136,146,84)],seed=5,n=1000)
SZ=T.SZ
if __name__=='__main__':T.run()
