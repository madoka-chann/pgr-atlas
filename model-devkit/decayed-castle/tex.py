# 半成品：第 2 批，没做完，没有接进地图
# 颓败古堡：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T,(92,94,92))
kz.ashlar(T,'stone',(160,166,170),(126,134,140),5,4,8,.04);kz.ashlar(T,'stoneb',(152,156,160),(122,128,134),5,5,9,.04,seed=4);T.ph('trim','white_plaster_rough_02',3,6,(168,172,172),.12);T.ph('roof','roof_slates_02',4,8,(78,88,104),.3,1.2);T.ph('dwood','dark_wooden_planks',2,4,(88,70,58),.45);T.ph('wood','old_wood_floor',2,4,(128,96,72),.45);T.ph('rub','concrete_debris',2,4,(134,134,130),.15);T.ph('soot','castle_brick_07',4,8,(136,130,124),.2)
T.grid('pave',(156,162,160),(128,136,136),5,6,.014,.4,seed=5);T.grid('hall',(150,152,152),(84,92,106),6,4,.012,.4,True);T.clean('bone',(236,228,204),4,.2);T.clean('robe',(98,84,72),6);T.clean('leather',(86,62,48),7);T.clean('herb',(84,96,58),8);T.clean('cloth',(176,164,146),9);T.clean('stain',(120,58,50),10);T.clean('gsmoke',(156,164,136),5,.25);kz.flame_tex(T)
T.cards('ivy',[(38,62,44),(64,94,58),(98,122,78)],seed=2,n=760);T.cards('leaf',[(34,54,46),(58,84,64),(90,112,84)],seed=3,stem=(80,74,68));T.cards('grass',[(56,84,46),(96,124,60),(140,152,82)],seed=4,n=900,shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
