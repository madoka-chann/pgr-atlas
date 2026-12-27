# 半成品：第 2 批，没做完，没有接进地图
# 森林度假村：贴图。商场那部分的贴图来自游戏 Scene01705a
import b4,game
from b4 import *
T=b4.Tex(b4.HERE)
game.tex(T,'mall',lambda i,a:np.clip(a*1.35+.03,0,1))
T.ph('log','weathered_brown_planks',2,4,(150,116,86),.5,1.15);T.ph('wood','old_wood_floor',2,4,(150,114,82),.45);T.ph('dwood','dark_wooden_planks',2,4,(92,72,58),.45);T.ph('stone','old_stone_wall',3,6,(150,148,138),.25);T.ph('roof','grey_roof_tiles_02',3,6,(98,112,100),.35,1.2);T.ph('plast','worn_mossy_plasterwall',3,6,(206,200,180),.35)
T.std('rock','rock',(6,6),mean=(132,134,126));T.std('steel','metal',(6,6),mean=(140,146,146),rust=.35);T.std('iron','metal',(6,6),mean=(70,76,78),rust=.4);T.std('rust','rust',(4,4),mean=(120,92,76));T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(98,84,70));T.std('conc','concrete',(12,12),mean=(158,160,152));T.std('canvas','canvas',(4,4),mean=(120,132,104));T.std('skirt','skirt',(24,12),mean=(116,102,84))
T.clean('white',(232,234,230),7);T.clean('trim',(214,206,188),4);T.clean('red',(170,54,48),5);T.clean('teal',(74,118,120),6);T.clean('steam',(236,242,244),3,.06);T.clean('water',(116,190,190),9,.14);T.clean('brown',(120,92,72),11);T.win()
T.reg('spruce',1,lambda:sx.spruce(T.D,0));T.cut.append('spruce')
T.cards('leaf',[(48,72,40),(78,106,54),(120,144,78)],seed=2,stem=(98,86,70));T.cards('hedge',[(42,66,38),(64,92,50),(98,122,66)],seed=3,n=1300,shape='bush');T.cards('ivy',[(48,78,42),(76,112,58),(122,150,84)],seed=5,n=1000)
SZ=T.SZ
if __name__=='__main__':T.run()
