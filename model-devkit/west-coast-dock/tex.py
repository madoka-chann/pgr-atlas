# 半成品：第 2 批，没做完，没有接进地图
# 西海岸废弃码头：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(112,112,112),conc=(156,158,156),rust=(128,92,74),dwood=(98,86,76),wood=(136,118,98),steel=(120,142,150),steelr=.6,hull=(150,154,150),canvas=(140,134,118),rock=(120,122,120))
T.std('cont','cont',(1,1));T.std('skirtw','skirtw',(24,12));T.ph('brick','painted_worn_brick',2.5,5,(168,150,132),.3,1.,damp=1.);T.ph('plas','damaged_plaster',3,6,(182,180,168),.2,1.,damp=1.);T.ph('stone','stone_brick_wall_001',2.5,5,(146,142,134),.2);T.std('crane','metal',(6,6),mean=(196,140,60),rust=.55);T.ph('shipr','rusty_painted_metal',4,8,(120,72,60),.45);T.std('shipb','metal',(6,6),mean=(62,84,104),rust=.7);T.clean('green',(94,118,96),5);T.clean('brown',(112,92,72),4);T.clean('mask',(226,222,210),4);T.clean('foam',(222,232,236),4,.06)
def haz(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(206,170,66));[d.polygon([(i*64-32,h),(i*64,h),(i*64+32,0),(i*64,0)],fill=(44,44,46)) for i in range(-1,10)];[d.line((i*47%w,0,(i*71+20)%w,h),fill=(130,92,66),width=3) for i in range(12)]
T.draw('haz',512,64,haz)
T.cards('weed',[(74,88,60),(104,116,74),(142,142,96)],seed=2,n=420,leaf=(.010,.05),shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
