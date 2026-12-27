# 半成品：第 2 批，没做完，没有接进地图
# 岩壁下的废弃营地：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,cliff=(158,130,106),rock=(156,132,112),rocktop=(172,146,118),skirt=(132,110,90),hull=(170,160,134),canvas=(160,146,122))
T.cards('weed',[(92,96,58),(126,128,76),(168,160,100)],seed=2,n=420,leaf=(.010,.05),shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
