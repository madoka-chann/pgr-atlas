# 半成品：第 2 批，没做完，没有接进地图
# 先遣队基地：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(96,78,80),steel=(196,202,208),steelr=.06,iron=(74,82,94),conc=(150,146,148),rub=(126,112,112),rock=(112,92,94),rocktop=(120,98,98),hull=(222,226,230),teal=(86,120,136))
T.grid('panel',(222,228,232),(206,214,220),6,4,.010,.42);T.grid('inwall',(150,164,178),(136,152,168),4,3,.012,.45);T.grid('mfloor',(104,118,132),(92,106,120),6,5,.02,.5);T.clean('orange',(214,128,62),5);T.clean('mist',(206,70,70),5,.3);T.clean('mist2',(168,44,52),6,.3);T.flat('crys',(232,40,52));T.flat('crysd',(150,22,36));T.flat('field',(170,226,255));T.flat('yellow',(255,214,60));T.clean('green',(104,170,92),6);T.clean('soil',(110,84,62),4)
def hexa(d,im,w,h):
    """力场：六角格的亮线，中间是空的。"""
    s=w/6;import math as m
    for i in range(-1,8):
        for j in range(-1,9):
            x=(i+.5*(j%2))*s;y=j*s*.866*1.0
            p=[(x+s*.577*m.cos(m.radians(60*k+30)),y+s*.577*m.sin(m.radians(60*k+30))) for k in range(7)];d.line(p,fill=(178,232,255,255),width=max(3,int(w*.012)))
            if (i*7+j*3)%11==0:d.polygon(p,fill=(150,214,250,255))
T.draw('hexa',512,443,hexa,cut=True)
def scr(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(24,74,96));[d.line((10,20+i*13,10+(i*37%70)+30,20+i*13),fill=(130,236,250),width=4) for i in range(8)];d.ellipse((w*.55,h*.2,w*.92,h*.75),outline=(150,240,255),width=5);[d.line((w*.5+i*9,h*.9-(i*31%22),w*.5+i*9+8,h*.9-((i+1)*31%22)),fill=(255,150,110),width=4) for i in range(12)]
T.draw('scr',256,128,scr)
SZ=T.SZ
if __name__=='__main__':T.run()
