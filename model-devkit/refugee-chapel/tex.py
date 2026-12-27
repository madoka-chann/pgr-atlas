# 半成品：第 2 批，没做完，没有接进地图
# 难民集会的废弃教堂：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T);kz.flame_tex(T)
T.std('skirt','cliff',(24,24),mean=(122,122,124))
kz.ashlar(T,'stone',(176,168,158),(128,122,116),4,6,11,.05,.5);T.ph('inner','rough_plaster_brick_04',3,6,(186,176,160),.25,1.1);T.ph('trim','white_plaster_rough_02',3,6,(178,174,168),.1);T.ph('cap','rock_ground_02',2,4,(148,142,134),.2);T.ph('slab','rock_wall_08',4,8,(96,100,110),.15);T.ph('floor','cobblestone_floor_04',3,6,(158,152,144),.2);T.ph('roof','roof_slates_03',3,6,(104,104,108),.2)
T.ph('dwood','dark_wooden_planks',2,4,(96,80,68),.4);T.ph('wood','weathered_brown_planks',2,4,(152,130,106),.4);T.ph('rub','concrete_debris',2,4,(146,142,136),.15);T.std('cliff','cliff',(24,24),mean=(134,134,136));T.std('snow','snow',(6,6))
for n,c,k in(('rag1',(142,120,96),11),('rag2',(110,104,100),12),('rag3',(156,146,126),13),('rag4',(104,82,72),14),('rag5',(92,102,108),15),('rag6',(150,98,76),16),('bun',(206,170,116),17)):T.clean(n,c,k,.25)
def script(d,im,w,h):
    """石碑上的字：正文说看不懂，和楔形文字只有一点像。这里是随手排的小楔子，没有意思。"""
    d.rectangle((0,0,w,h),fill=(104,108,118));r=np.random.default_rng(12)
    for _ in range(500):x,y=r.uniform(0,w),r.uniform(0,h);c=int(r.uniform(-14,14));d.ellipse((x-9,y-6,x+9,y+6),fill=(104+c,108+c,118+c))
    ink=(222,226,230)
    for row in range(11):
        y=26+row*(h-50)/11;x=26
        while x<w-40:
            for _ in range(int(r.integers(2,5))):
                a=(0,1.57,.8)[int(r.integers(3))];ox,oy=r.uniform(-5,15),r.uniform(-7,11);l=r.uniform(11,19);c,s=math.cos(a),math.sin(a);p=(x+ox,y+oy+8);d.polygon([(p[0]-s*4.4,p[1]+c*4.4),(p[0]+s*4.4,p[1]-c*4.4),(p[0]+c*l,p[1]+s*l)],fill=ink)
            x+=r.uniform(27,38)
    for _ in range(7):
        x,y=r.uniform(0,w),r.uniform(0,h);P=[(x,y)]
        for _ in range(5):x+=r.normal(0,30);y+=r.uniform(4,34);P.append((x,y))
        d.line(P,fill=(62,64,72),width=3)
T.draw('script',384,512,script)
T.cards('grass',[(120,112,80),(154,144,104),(182,172,132)],seed=4,n=800,shape='bush');T.cards('pine',[(40,58,50),(62,84,68),(150,166,170),(224,230,234)],seed=3,n=900,stem=(84,74,66))
SZ=T.SZ
if __name__=='__main__':T.run()
