# 半成品：第 2 批，没做完，没有接进地图
# 七十七号公路上的小镇：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(136,112,92),dwood=(104,82,64),wood=(158,128,98),canvas=(182,162,124),rock=(152,130,110),rocktop=(166,142,116),cliff=(158,130,106),teal=(88,126,130),hull=(196,186,160))
T.std('cont','cont',(1,1));T.ph('mud','damaged_plaster',3,6,(206,178,142),.4,1.,damp=.8);T.ph('plank','raw_plank_wall',2,4,(162,132,102),.4);T.ph('asph','worn_asphalt',4,8,(128,126,122),.12);T.clean('lamp2',(255,190,104),4,.1);T.clean('green',(92,122,80),5);T.clean('brown',(120,90,66),4);T.clean('cactus',(92,134,84),6,.25)
def film(d,im,w,h):
    """银幕：黑白片里骑在雕塑马背上的人，身上着了火（HD02208BA:32）。"""
    d.rectangle((0,0,w,h),fill=(196,196,192));d.rectangle((14,12,w-15,h-13),fill=(142,142,140));d.rectangle((14,h*.62,w-15,h-13),fill=(92,92,90))
    [d.rectangle((40+i*96,h*.30+(i%3)*10,40+i*96+44,h*.66),fill=(114,114,112)) for i in range(6)]
    c=(30,30,30);x,y=w*.5,h*.46;d.rectangle((x-50,h*.74,x+58,h*.92),fill=(214,214,210));d.rectangle((x-60,h*.71,x+68,h*.75),fill=(230,230,226))
    d.ellipse((x-48,y-14,x+40,y+24),fill=c);d.polygon([(x+26,y+2),(x+60,y-40),(x+74,y-32),(x+82,y-14),(x+68,y-14),(x+46,y+14)],fill=c);[d.line((x+a,y+14,x+b,h*.72),fill=c,width=8) for a,b in((-38,-44),(-22,-18),(22,18),(34,48))];d.line((x-46,y,x-64,y+30),fill=c,width=7)
    d.polygon([(x-14,y-8),(x-8,y-48),(x+8,y-48),(x+12,y-8)],fill=(20,20,20));d.ellipse((x-9,y-66,x+9,y-46),fill=(20,20,20));d.line((x+4,y-40,x+34,y-62),fill=(20,20,20),width=7);d.line((x-4,y-40,x-32,y-58),fill=(20,20,20),width=7)
    for a,b,q in((-24,-92,16),(-6,-112,18),(14,-96,15),(28,-80,11),(-38,-72,11)):d.polygon([(x+a-q,y-30),(x+a,y+b),(x+a+q,y-30)],fill=(250,250,248))
T.draw('film',512,288,film)
T.cards('weed',[(98,100,62),(136,134,80),(178,166,104)],seed=2,n=420,leaf=(.010,.05),shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
