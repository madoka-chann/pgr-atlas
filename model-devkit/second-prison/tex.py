# 半成品：第 2 批，没做完，没有接进地图
# 第二监狱：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
T.std('hull','metal',(6,6),mean=(92,98,108),rust=.35);T.std('red','metal',(6,6),mean=(156,64,52),rust=.3);T.std('plate','metal',(6,6),mean=(140,146,150),rust=.2);T.std('steel','metal',(6,6),mean=(168,172,176),rust=.15);T.std('iron','metal',(6,6),mean=(78,82,88),rust=.25);T.std('rust','rust',(4,4),mean=(132,96,76))
T.std('conc','concrete',(12,12),mean=(158,160,158));T.ph('cwall','concrete_wall_008',3,6,(176,176,170),.12,1.2,1.);T.std('dark','dark',(4,4));T.std('skirtw','skirtw',(24,12));T.std('skirt','skirtw',(24,12));T.ph('wood','weathered_brown_planks',2,4,(140,104,76),.5);T.ph('dwood','dark_wooden_planks',2,4,(98,62,46),.5);T.ph('roof','roof_3',3,6,(74,104,100),.4,1.1);T.std('canvas','canvas',(4,4),mean=(176,150,112))
def chk(d,im,w,h):
    """防滑花纹钢板。"""
    d.rectangle((0,0,w,h),fill=(120,126,130))
    for i in range(16):
        for j in range(16):x,y=i*32+16,j*32+16;d.line((x-8,y-8,x+8,y+8) if (i+j)%2 else (x-8,y+8,x+8,y-8),fill=(158,164,168),width=5)
    for i in range(0,513,256):d.line((i,0,i,h),fill=(66,70,74),width=6);d.line((0,i,w,i),fill=(66,70,74),width=6)
T.draw('chk',512,512,chk);T.SZ['chk']=(3,3)
for n,c,k in(('white',(226,228,226),7),('sheet',(178,180,170),6),('lac',(178,52,44),4),('gold',(222,176,88),5),('teal',(70,116,116),8),('navy',(54,62,92),9),('robe',(56,58,72),10),('gun',(44,46,52),11)):T.clean(n,c,k)
T.flat('ember',(255,150,70));T.flat('sun',(255,240,206))
def paint(d,im,w,h):
    """水泥墙上的红漆大字（ZX03505BA:27）：正文没说写的什么，油漆也掉了大半，只画认不出的残笔。"""
    r=np.random.default_rng(8)
    for i in range(6):
        x=40+i*160
        for k in range(6):
            a=(x+r.uniform(0,30),40+k*26+r.uniform(-8,8)) if k%2==0 else (x+20+r.uniform(0,70),36+r.uniform(0,30));b=(a[0]+r.uniform(50,96),a[1]+r.uniform(-8,8)) if k%2==0 else (a[0]+r.uniform(-20,20),a[1]+r.uniform(60,130));d.line((a,b),fill=(176,44,36,255),width=17)
    for _ in range(900):x,y,q=r.uniform(0,w),r.uniform(0,h),r.uniform(2,11);d.ellipse((x-q,y-q*.7,x+q,y+q*.7),fill=(0,0,0,0))
T.draw('paint',1000,220,paint,cut=True)
def stripe(d,im,w,h):d.rectangle((0,0,w,h),fill=(226,186,64));[d.polygon([(i*64,h),(i*64+32,h),(i*64+64,0),(i*64+32,0)],fill=(44,44,46)) for i in range(-1,5)]
T.draw('stripe',256,32,stripe)
SZ=T.SZ
if __name__=='__main__':T.run()
