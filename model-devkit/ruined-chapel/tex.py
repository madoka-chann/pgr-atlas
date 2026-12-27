# 半成品：第 2 批，没做完，没有接进地图
# 洛城外的残破教堂：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T);kz.rays_tex(T)
kz.ashlar(T,'stone',(190,182,168),(160,152,142),4,4,8);T.ph('plast','plastered_wall_04',3,6,(182,174,160),.25,1.1,damp=.8);T.ph('trim','white_plaster_rough_02',3,6,(200,194,182),.15);T.ph('roof','roof_slates_02',4,8,(92,98,108),.3,1.2);T.ph('dwood','dark_wooden_planks',2,4,(96,76,60),.45);T.ph('wood','old_wood_floor',2,4,(138,106,78),.45);T.ph('rub','concrete_debris',2,4,(150,144,134),.2);T.std('conc','concrete',(12,12),mean=(164,162,156));T.std('corr','corr',(12,12),mean=(140,140,136))
T.cards('ivy',[(52,72,44),(84,108,60),(122,142,82)],seed=2,n=700);T.cards('leaf',[(88,86,48),(128,120,66),(164,150,88)],seed=3,stem=(98,86,72));T.cards('grass',[(104,104,60),(146,138,84),(178,166,110)],seed=4,n=900,shape='bush')
def tile(d,im,w,h):
    """中间走道的地砖：照画面 506，大方砖里套尖角星。"""
    a,b,c=(206,204,198),(92,100,114),(150,150,150);d.rectangle((0,0,w,h),fill=a);m=w/2
    [d.polygon([(m,m),(m+dx*m,m+dy*m),(m+ex*m*.42,m+ey*m*.42)],fill=b) for dx,dy,ex,ey in((0,-1,1,-1),(1,0,1,1),(0,1,-1,1),(-1,0,-1,-1))];[d.polygon([(x,y),(x+(m*.5 if x==0 else -m*.5),y),(x,y+(m*.5 if y==0 else -m*.5))],fill=c) for x in(0,w) for y in(0,h)];d.rectangle((0,0,w-1,h-1),outline=(70,74,82),width=5);r=np.random.default_rng(3)
    for _ in range(9):
        x,y=r.uniform(0,w,2);P=[(x,y)]
        for _ in range(4):x+=r.normal(0,34);y+=r.normal(0,34);P.append((x,y))
        d.line(P,fill=(70,68,66),width=2)
T.draw('tile',256,256,tile);T.SZ['tile']=(3.,3.)
def glass(d,im,w,h):
    """旧花窗：褪色的菱格玻璃，缺了好几块。没有图案。"""
    d.rectangle((0,0,w,h),fill=(150,176,196));r=np.random.default_rng(6);c=((156,186,206),(186,204,206),(208,196,160),(122,152,184),(176,150,146),(44,50,58))
    for i in range(-1,9):
        for j in range(-1,17):
            x,y=(i+.5*(j%2))*32,j*32;d.polygon([(x,y),(x+16,y-32),(x+32,y),(x+16,y+32)],fill=c[int(r.choice(6,p=(.28,.24,.14,.14,.06,.14)))],outline=(52,54,58))
    [d.line([(w*q,0),(w*q,h)],fill=(196,190,178),width=12) for q in(0,.5,1)];[d.line([(0,h*q),(w,h*q)],fill=(196,190,178),width=9) for q in(.33,.66)]
T.draw('glass',256,512,glass)
T.flat('lit',(255,244,214));T.ph('crop','leafy_grass',2,4,(112,136,74),.5)
SZ=T.SZ
if __name__=='__main__':T.run()
