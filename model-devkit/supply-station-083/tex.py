# 半成品：第 2 批，没做完，没有接进地图
# 083 号物资配给站：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(134,112,90),steel=(152,160,166),hull=(196,194,184),canvas=(176,160,126),rock=(150,130,110),rocktop=(168,146,120))
T.std('cont','cont',(1,1));T.std('wallo','corr',(4,4),mean=(150,158,160),k=.35);T.ph('wallin','concrete_wall_008',3,6,(176,178,176),.12);T.grid('gfloor',(158,164,168),(142,148,154),6,5,.022,.4);T.std('shut','corr',(2,2),mean=(168,136,84),k=.4);T.clean('sand',(206,174,134),5,.14);T.clean('green',(96,122,92),6);T.clean('blue',(74,104,146),7);T.clean('blood',(126,28,28),4);T.clean('pill',(236,214,150),4)
def haz(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(214,176,64));[d.polygon([(i*64-32,h),(i*64,h),(i*64+32,0),(i*64,0)],fill=(40,40,42)) for i in range(-1,10)]
T.draw('haz',512,64,haz)
T.cards('weed',[(98,96,60),(132,126,78),(172,158,100)],seed=2,n=420,leaf=(.010,.05),shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
