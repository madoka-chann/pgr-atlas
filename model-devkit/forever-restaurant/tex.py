# 半成品：第 2 批，没做完，没有接进地图
# 永恒餐厅：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
T.grid('black',(74,72,78),(66,64,71),3.2,2,.018,.5);T.clean('blk',(62,60,66),3,.14);T.ph('wood','old_wood_floor',2,4,(150,94,58),.55,1.1);T.ph('dwood','dark_wooden_planks',2,4,(104,66,46),.55,1.1);T.grid('trav',(222,200,168),(206,182,150),4,3,.008,.35);T.ph('brick','castle_brick_02_red',2.5,5,(142,96,82),.4);T.ph('brick2','factory_brick',2.5,5,(150,132,116),.3);T.ph('trim','white_plaster_rough_02',3,6,(206,198,186),.15);T.ph('stone','white_plaster_rough_02',3,6,(176,170,162),.15);T.ph('plast','yellow_plaster_02',3,6,(214,190,150),.4);T.ph('roof','roof_slates_02',4,8,(92,94,102),.2)
T.std('conc','concrete',(12,12),mean=(158,156,152));T.std('iron','metal',(6,6),mean=(66,66,70),rust=.1);T.std('steel','metal',(6,6),mean=(150,152,154),rust=.1);T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(104,88,76));T.std('skirt','skirt',(24,12),mean=(116,98,84))
for n,c,k in(('white',(240,234,222),7),('red',(170,58,44),4),('teal',(58,92,112),5),('brass',(222,176,92),8),('sheet',(232,220,196),6),('leather',(204,98,48),9),('bear',(232,196,206),10),('navy',(58,66,104),11),('green',(66,98,78),12)):T.clean(n,c,k)
T.flat('ember',(255,158,72));T.win()
town.script(T,'sign','永恒餐厅',(255,186,104),bg=(44,42,48),w=1024,h=300,size=220)
def paper(d,im,w,h):
    """办公室的花墙纸（画面 1303）。"""
    d.rectangle((0,0,w,h),fill=(222,204,160))
    for i in range(5):
        for j in range(5):x,y=(i+.5*(j%2))*w/4,j*h/4;[d.ellipse((x-a,y-b,x+a,y+b),outline=(196,170,116),width=3) for a,b in((26,30),(14,18))];d.ellipse((x-5,y-7,x+5,y+7),fill=(186,158,104));d.line((x,y+30,x,y+34),fill=(196,170,116),width=3)
T.draw('paper',256,256,paper);T.SZ['paper']=(1.6,1.6)
def rack(d,im,w,h):
    """吧台后面的格子酒架：斜方格和横放的酒瓶（画面 1186）。"""
    d.rectangle((0,0,w,h),fill=(120,74,44));r=np.random.default_rng(4);n=8;c=w//n
    for i in range(n):
        for j in range(n):
            x,y=i*c,j*c;d.rectangle((x+4,y+4,x+c-4,y+c-4),fill=(62,38,28))
            if (i//2+j//2)%3==0:d.line((x+4,y+4,x+c-4,y+c-4),fill=(150,96,58),width=5);d.line((x+c-4,y+4,x+4,y+c-4),fill=(150,96,58),width=5)
            if r.random()<.8:q=((54,92,62),(116,40,40),(188,146,74),(46,58,82))[int(r.integers(4))];d.ellipse((x+17,y+17,x+c-17,y+c-17),fill=q);d.ellipse((x+25,y+25,x+c-25,y+c-25),fill=(228,196,128))
T.draw('rack',512,512,rack)
def rug(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(150,72,48));d.rectangle((10,10,w-11,h-11),outline=(226,184,110),width=6);d.rectangle((24,24,w-25,h-25),fill=(176,128,74),outline=(92,48,40),width=5);r=np.random.default_rng(5)
    for _ in range(90):x,y=r.uniform(36,w-36),r.uniform(36,h-36);d.arc((x-12,y-10,x+12,y+10),r.uniform(0,300),r.uniform(300,400),fill=(118,58,44),width=4)
    d.ellipse((w*.3,h*.25,w*.7,h*.75),outline=(92,48,40),width=7)
T.draw('rug',256,192,rug)
def pict(d,im,w,h):d.rectangle((0,0,w,h),fill=(190,140,70));d.rectangle((14,14,w-15,h-15),fill=(70,80,84));d.polygon([(14,h*.72),(w*.35,h*.42),(w*.6,h*.66),(w-15,h*.5),(w-15,h-15),(14,h-15)],fill=(52,56,48));d.ellipse((w*.6,h*.2,w*.72,h*.42),fill=(224,206,160))
T.draw('pict',192,128,pict)
def cam(d,im,w,h):
    """六个监控画面（ZX06206BA:221–227）：最后一格里有一团马赛克。"""
    d.rectangle((0,0,w,h),fill=(70,130,150));r=np.random.default_rng(2)
    for i in range(3):
        for j in range(2):
            x,y=i*w//3+5,j*h//2+5;a,b=w//3-10,h//2-10;d.rectangle((x,y,x+a,y+b),fill=(28,52,62));d.polygon([(x,y+b),(x+a*.3,y+b*.5),(x+a*.8,y+b*.5),(x+a,y+b)],fill=(74,118,126))
            for q in range(2+(i+j)%2):u=x+a*(.25+.2*q);d.rectangle((u,y+b*.42,u+8,y+b*.8),fill=(190,226,230));d.ellipse((u-1,y+b*.3,u+9,y+b*.44),fill=(190,226,230))
            if i==2 and j==1:[d.rectangle((x+a*.6+p*8,y+b*.25+q*8,x+a*.6+p*8+8,y+b*.25+q*8+8),fill=tuple(int(v) for v in r.integers(60,240,3))) for p in range(4) for q in range(8)]
T.draw('cam',384,192,cam)
T.cards('leaf',[(48,66,40),(84,102,52),(134,142,74)],seed=2,stem=(98,86,70));T.cards('hedge',[(36,62,42),(56,92,54),(96,130,76)],seed=3,n=1300,shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
