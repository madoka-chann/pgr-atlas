# 半成品：第 2 批，没做完，没有接进地图
# 康斯塔雷耶附近的过滤塔：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
town.fac(T,'f1',(164,162,154),(70,82,88),0,bay=3.2,fl=3.4,style='grid',seed=6,broken=.6);town.fac(T,'f2',(150,152,152),(80,96,102),0,bay=3.2,fl=3.4,style='strip',seed=7,broken=.55)
T.ph('stone','white_plaster_rough_02',3,6,(222,214,200),.15);T.ph('trim','white_plaster_rough_02',3,6,(206,200,190),.15);T.clean('gold',(214,176,98),4,.3);T.clean('teal',(92,150,150),5,.25);T.std('steel','metal',(6,6),mean=(156,162,164),rust=.35);T.std('iron','metal',(6,6),mean=(92,94,96),rust=.4);T.std('rust','rust',(4,4),mean=(136,98,76));T.std('conc','concrete',(12,12),mean=(164,160,152));T.ph('rub','concrete_debris',2,4,(158,150,138),.2);T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(92,82,74));T.std('skirt','skirt',(24,12),mean=(126,112,96));T.std('rock','rock',(6,6),mean=(140,134,124));T.ph('wood','weathered_brown_planks',2,4,(112,92,76),.4)
for n,c,k in(('white',(236,234,226),7),('red',(188,70,64),8),('lilac',(190,172,220),9),('pink',(230,120,120),10),('navy',(70,82,112),11),('olive',(110,112,88),12),('sheet',(214,206,186),13)):T.clean(n,c,k)
def orn(d,im,w,h):
    """塔身的浮雕花纹：卷草、莲瓣和竖槽。样式是补的，正文只说雕琢得像艺术品。"""
    from PIL import ImageFilter
    d.rectangle((0,0,w,h),fill=(214,206,190));hi,lo=(240,234,220),(150,138,120)
    for j in range(2):
        y0=j*h//2
        for i in range(4):
            x=i*w//4+w//8
            for q,c in((3,lo),(-3,hi)):
                d.ellipse((x-46+q,y0+70+q,x+46+q,y0+162+q),outline=c,width=6);d.ellipse((x-20+q,y0+96+q,x+20+q,y0+136+q),outline=c,width=6)
                for a in range(8):t=a/8*2*math.pi;d.arc((x+32*math.cos(t)-14+q,y0+116+32*math.sin(t)-14+q,x+32*math.cos(t)+14+q,y0+116+32*math.sin(t)+14+q),0,360,fill=c,width=4)
                d.line((x+q,y0+162,x+q,y0+236),fill=c,width=6);d.arc((x-40+q,y0+168,x+q,y0+214),180,360,fill=c,width=6);d.arc((x+q,y0+168,x+40+q,y0+214),180,360,fill=c,width=6);d.line((i*w//4+q,y0+20,i*w//4+q,y0+236),fill=c,width=5)
        for q,c in((3,lo),(-3,hi)):
            d.line((0,y0+12+q,w,y0+12+q),fill=c,width=6);d.line((0,y0+246+q,w,y0+246+q),fill=c,width=6);[d.arc((i*32,y0+14+q,i*32+32,y0+56+q),0,180,fill=c,width=5) for i in range(16)]
T.draw('orn',512,512,orn);T.SZ['orn']=(6.,6.)
def railp(d,im,w,h):
    """扶手上细致的花纹（ZX05804BA:84）。"""
    c=(226,186,104,255);d.rectangle((0,0,w,12),fill=c);d.rectangle((0,h-12,w,h),fill=c)
    for i in range(4):x=i*w/4;d.rectangle((x,0,x+8,h),fill=c);m=x+w/8+4;d.ellipse((m-24,h/2-34,m+24,h/2+14),outline=c,width=7);d.ellipse((m-10,h/2-20,m+10,h/2),fill=c);d.arc((m-34,h/2+4,m,h-4),200,40,fill=c,width=7);d.arc((m,h/2+4,m+34,h-4),140,340,fill=c,width=7)
T.draw('railp',384,128,railp,cut=True)
def stripe(d,im,w,h):d.rectangle((0,0,w,h),fill=(232,190,64));[d.polygon([(i*64,h),(i*64+32,h),(i*64+64,0),(i*64+32,0)],fill=(52,50,50)) for i in range(-1,5)]
T.draw('stripe',256,32,stripe)
def mapd(d,im,w,h):
    """莱娜用树枝在沙土上画的地形图（ZX05804BA:68–70）。"""
    c=(104,84,62,255);d.line([(30,200),(90,150),(170,160),(226,90)],fill=c,width=8);d.line([(60,40),(110,90),(90,150)],fill=c,width=7);d.ellipse((112,92,156,136),outline=c,width=8);[(d.line((x-13,y-13,x+13,y+13),fill=c,width=8),d.line((x+13,y-13,x-13,y+13),fill=c,width=8)) for x,y in((54,92),(196,190))]
T.draw('mapd',256,256,mapd,cut=True)
town.grass(T,'tuft',((112,120,76),(142,140,92),(88,98,64)));town.grass(T,'redg',((178,64,58),(206,92,74),(120,96,70)),seed=6)
T.cards('leaf',[(50,62,48),(80,94,64),(118,126,88)],seed=2,stem=(92,82,72));T.cards('ivy',[(52,72,50),(78,100,62),(112,130,84)],seed=5,n=700)
SZ=T.SZ
if __name__=='__main__':T.run()
