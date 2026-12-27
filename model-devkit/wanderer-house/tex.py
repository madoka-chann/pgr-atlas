# 半成品：第 2 批，没做完，没有接进地图
# 流浪者宅邸：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T,(96,98,104));kz.flame_tex(T)
kz.ashlar(T,'stone',(176,170,162),(136,130,126),5,4,8,.04);kz.ashlar(T,'brick',(168,140,122),(134,112,102),4,6,12,.03,seed=4);T.ph('plast','plastered_wall_04',3,6,(196,186,168),.3,1.1,damp=.8);T.ph('trim','white_plaster_rough_02',3,6,(188,182,172),.15);T.ph('roof','grey_roof_tiles_02',3,6,(104,110,122),.3)
T.ph('wood','weathered_brown_planks',2,4,(158,132,104),.45);T.ph('dwood','dark_wooden_planks',2,4,(98,78,64),.45);T.ph('drift','weathered_plank_siding',2,4,(166,152,134),.3,1.1);T.ph('floor','old_wood_floor',2,4,(144,112,84),.45);T.ph('rub','concrete_debris',2,4,(146,142,136),.2);T.std('corr','corr',(12,12),mean=(134,134,132));T.std('corrb','corr',(12,12),mean=(96,118,130))
T.clean('kare',(196,74,52),18);T.clean('lab',(232,236,238),19);T.clean('priest',(224,206,150),20);T.clean('priest2',(74,56,82),21);T.clean('fur',(168,120,82),22);T.clean('sea',(120,206,214),23);T.flat('sun',(255,232,170));T.flat('lit',(255,226,160))
T.cards('ivy',[(38,62,50),(62,94,66),(98,124,86)],seed=2,n=760);T.cards('grass',[(74,94,66),(104,124,82),(138,150,98)],seed=4,n=900,shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
