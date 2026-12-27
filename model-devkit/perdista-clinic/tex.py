# 半成品：第 2 批，没做完，没有接进地图
# 珀迪斯塔诊疗中心：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
town.fac(T,'f1',(204,210,214),(104,130,146),.14,(230,236,226),3.4,4.,4,4,'strip',6)
T.clean('white',(236,240,242),7,.1);T.clean('trim',(206,214,220),8,.12);T.clean('wall',(196,208,216),9,.12);T.clean('steel',(160,170,178),10,.14);T.clean('iron',(80,90,102),11,.16);T.clean('conc',(178,180,182),12,.2);T.clean('nwall',(120,134,162),13,.16)
T.grid('floor',(220,228,232),(206,216,222),4,4,.008,.3);T.grid('dfloor',(110,122,134),(98,110,122),4,3,.01,.4);T.ph('rub','concrete_debris',2,4,(170,170,168),.12);T.std('rust','rust',(4,4),mean=(130,100,84));T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(96,88,82));T.std('skirt','cliff',(24,24),mean=(118,120,122));T.std('skirtw','skirtw',(24,12));T.std('rock','rock',(6,6),mean=(132,134,136))
T.ph('stone','stone_brick_wall_001',3,6,(168,166,164),.15);T.ph('plast','plastered_wall_04',3,6,(176,180,186),.15);T.ph('brick','factory_brick',2.5,5,(146,122,112),.3);T.ph('roof','roof_slates_02',4,8,(90,98,112),.2);T.ph('wood','old_wood_floor',2,4,(150,102,70),.5)
for n,c,k in(('blue',(84,120,170),4),('red',(180,62,54),5),('teal',(70,150,170),14),('sheet',(226,226,216),6),('foam',(130,196,236),15),('foam2',(184,226,246),16),('foam3',(84,152,214),17),('navy',(52,66,98),18),('gold',(224,182,104),19)):T.clean(n,c,k)
T.win()
def ekg(d,im,w,h):
    """诊疗中心的牌子：只画一条心跳线，正文没写招牌的样子。"""
    d.rectangle((0,0,w,h),fill=(40,70,92));y=h/2;P=[(20,y),(150,y),(176,y-26),(200,y),(222,y),(244,y+34),(274,y-62),(302,y+44),(326,y),(362,y-14),(392,y),(w-20,y)];d.line(P,fill=(150,230,244),width=12,joint='curve')
T.draw('ekg',512,150,ekg)
def lines(d,im,w,h):
    """办公室墙板上的黑折线（画面 1381）。"""
    d.rectangle((0,0,w,h),fill=(196,204,208));c=(48,56,62);[d.line(p,fill=c,width=6) for p in(((0,60),(120,60),(190,120),(w,120)),((190,120),(110,190),(0,190)),((128,h),(128,230),(w,230)))];d.rectangle((0,0,w-1,h-1),outline=c,width=8)
T.draw('lines',256,256,lines)
def blind(d,im,w,h):
    """病房的百叶窗，外面是夜里的冷光（画面 1264）。"""
    d.rectangle((0,0,w,h),fill=(150,178,192));[d.rectangle((0,i*20,w,i*20+7),fill=(74,92,116)) for i in range(14)];d.rectangle((0,0,w-1,h-1),outline=(96,108,134),width=9)
T.draw('blind',256,256,blind)
def bread(d,im,w,h):
    """面包店的橱窗。"""
    d.rectangle((0,0,w,h),fill=(250,214,140));r=np.random.default_rng(3)
    for j in range(3):
        d.rectangle((0,56+j*62,w,64+j*62),fill=(126,82,52))
        for i in range(6):x,y=26+i*42,36+j*62;c=((206,136,66),(226,164,90),(180,108,54))[int(r.integers(3))];d.ellipse((x-16,y-8,x+16,y+18),fill=c);d.line((x-6,y-4,x-2,y+8),fill=(140,82,40),width=3)
T.draw('bread',256,192,bread)
T.cards('leaf',[(44,64,56),(70,96,74),(108,132,92)],seed=2,stem=(92,86,78));T.cards('hedge',[(38,64,52),(58,94,66),(92,130,86)],seed=3,n=1300,shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
