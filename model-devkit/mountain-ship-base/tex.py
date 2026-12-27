# 半成品：第 2 批，没做完，没有接进地图
# 飞船据点：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(118,106,96),cliff=(142,128,116),rocktop=(150,136,122),rock=(138,126,114),steel=(168,174,180),steelr=.2,iron=(70,76,84),hull=(206,208,206),rust=(116,94,82))
T.grid('plate',(170,174,176),(150,155,160),9,3,.008,.5);T.grid('plate2',(92,98,108),(80,86,96),6,3,.010,.5);T.grid('wroom',(214,216,218),(200,203,206),4,3,.012,.4);T.grid('dwall',(74,84,100),(62,72,88),4,3,.016,.5);T.grid('dfloor',(98,110,126),(84,96,112),5,4,.02,.5);T.clean('orange',(206,128,70),5);T.flat('holo',(110,200,255));T.flat('purple',(206,150,255));T.clean('hairb',(120,170,214),4);T.clean('ash',(96,90,86),5,.3)
def gate(d,im,w,h):
    """舱门：画面 1265，两扇厚钢门，中缝立柱，八角加强筋，红色指示灯。"""
    d.rectangle((0,0,w,h),fill=(54,57,62))
    for s in(0,1):
        f=lambda x,y:(w-1-x if s else x,y);P=lambda q,c:d.polygon([f(*p) for p in q],fill=c)
        P([(18,18),(w/2-26,18),(w/2-26,h-18),(18,h-18)],(104,108,114));P([(46,70),(110,30),(w/2-44,30),(w/2-44,h-30),(110,h-30),(46,h-70)],(134,138,144))
        [d.line([f(*a),f(*b)],fill=(70,74,80),width=16) for a,b in(((40,80),(120,h-24)),((40,h-80),(120,24)),((120,24),(w/2-30,24)),((120,h-24),(w/2-30,h-24)))];P([(w/2-60,60),(w/2-40,60),(w/2-40,110),(w/2-60,110)],(236,70,60))
    d.rectangle((w/2-14,0,w/2+14,h),fill=(82,86,92));d.rectangle((w/2-4,0,w/2+4,h),fill=(36,38,42));d.rectangle((w/2-8,h-40,w/2+8,h-24),fill=(230,236,240))
T.draw('gate',512,288,gate)
def face(d,im,w,h):
    """切尔诺夫脸谱：用五官大小表示数据的统计图脸，四种表情。"""
    r=np.random.default_rng(4)
    for k in range(4):
        x=w*(k+.5)/4;y=h/2;c=(130,214,255,255);a,b=w/8*r.uniform(.62,.86),h*r.uniform(.36,.46);d.ellipse((x-a,y-b,x+a,y+b),outline=c,width=6);e=r.uniform(6,13)
        for s in(-1,1):d.ellipse((x+s*a*.42-e,y-b*.25-e*.6,x+s*a*.42+e,y-b*.25+e*.6),outline=c,width=4);d.line((x+s*a*.2,y-b*.52+r.uniform(-8,8),x+s*a*.66,y-b*.52+r.uniform(-8,8)),fill=c,width=5)
        d.line((x,y-b*.12,x-4,y+b*.16),fill=c,width=4);q=r.uniform(-22,14);d.line([(x-a*.45,y+b*.5+q*.5),(x,y+b*.5-q*.5),(x+a*.45,y+b*.5+q*.5)],fill=c,width=6)
T.draw('face',512,160,face,cut=True)
def star(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(18,40,70));r=np.random.default_rng(6);[d.ellipse((x-s,y-s,x+s,y+s),fill=(190,232,255)) for x,y,s in zip(r.uniform(0,w,90),r.uniform(0,h,90),r.uniform(.6,2.6,90))];[d.ellipse((w*.4-q,h*.5-q*.42,w*.4+q,h*.5+q*.42),outline=(100,190,240),width=2) for q in(40,80,120,160)];d.ellipse((w*.4-12,h*.5-12,w*.4+12,h*.5+12),fill=(230,246,255));[d.line((w*.78,30+i*22,w*(.84+.1*(i%3)/2),30+i*22),fill=(150,220,250),width=5) for i in range(8)]
T.draw('star',512,256,star)
T.cards('weed',[(92,90,66),(122,118,82),(154,142,104)],seed=2,n=300,leaf=(.010,.05),shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
