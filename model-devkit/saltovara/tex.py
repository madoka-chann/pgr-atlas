# 半成品：第 2 批，没做完，没有接进地图
# 索尔特瓦拉聚居区：贴图
import b4
from b4 import *
import bx
T=b4.Tex(b4.HERE)
bx.basetex(T,skirt=(120,126,132),conc=(158,162,164),dwood=(98,84,74),wood=(150,132,112),rock=(136,142,148),rust=(122,92,78),canvas=(140,144,124),hull=(110,122,104),teal=(86,118,132))
T.clean('snow',(236,241,246),4,.08);T.clean('ice',(178,204,220),6,.14)
T.reg('sroof',(8,8),lambda:sx.save(sx.snowon(photo('roof_07',4,8,mean=(108,100,98),sat=.2),.20,21,lo=2,hi=60,w=.17),T.D,'sroof'));T.reg('scorr',(6,6),lambda:sx.save(sx.snowon(photo('corrugated_iron_02',3,6,mean=(128,134,138),sat=.2),.30,23,lo=2,hi=60,w=.17),T.D,'scorr'))
T.ph('brick','factory_brick',2.5,5,(158,104,84),.45,1.1,damp=1.);T.ph('sideg','weathered_plank_siding',2,4,(118,140,124),.35);T.ph('sideb','weathered_plank_siding',2,4,(118,142,162),.35);T.ph('sidey','weathered_plank_siding',2,4,(190,162,108),.4);T.grid('panelw',(186,188,184),(172,176,176),6.4,2,.014,.45);T.clean('coal',(48,48,52),5,.4);T.clean('smoke',(206,210,214),5,.14);T.clean('green',(92,112,84),4);T.clean('brown',(116,88,66),4)
T.cards('fir',[(40,62,54),(66,92,76),(214,226,232),(240,246,250)],seed=2,n=1200,stem=(76,66,60))
SZ=T.SZ
if __name__=='__main__':T.run()
