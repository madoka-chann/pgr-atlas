# 半成品：第 2 批，没做完，没有接进地图
# 克索斯·无名渔村：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T,(150,138,116));kz.frond_tex(T)
kz.ashlar(T,'stone',(176,174,170),(142,142,142),4,4,8);T.ph('trim','weathered_brown_planks',2,4,(196,186,170),.25);T.ph('wood','weathered_brown_planks',2,4,(168,148,122),.35);T.ph('dwood','dark_wooden_planks',2,4,(108,90,74),.4);T.ph('drift','weathered_plank_siding',2,4,(188,176,158),.25,1.1);T.ph('thatch','withered_grass',2,4,(176,156,112),.4,1.3);T.ph('plast','plastered_wall_04',3,6,(206,198,182),.25);T.ph('roof','grey_roof_tiles_02',3,6,(112,118,126),.3);T.ph('rub','concrete_debris',2,4,(150,146,138),.2);kz.ashlar(T,'brick',(164,160,158),(124,122,124),4,5,9)
T.clean('hull',(92,132,142),11,.25);T.clean('hull2',(176,88,68),12,.25);T.clean('hull3',(206,196,172),13,.25);T.clean('fish',(176,192,204),14,.3);T.clean('nut',(134,98,66),15);T.clean('soup',(206,190,140),16);T.clean('leafb',(104,144,80),17,.25);T.clean('kare',(196,74,52),18);kz.flame_tex(T);T.flat('sun',(255,214,120));T.clean('smoke',(196,198,204),5,.2)
def net(d,im,w,h):
    for i in range(-16,33):d.line([(i*16,0),(i*16+h,h)],fill=(122,112,92,255),width=2);d.line([(i*16,0),(i*16-h,h)],fill=(122,112,92,255),width=2)
T.draw('net',256,256,net,cut=True);T.cards('grass',[(120,128,72),(158,158,96),(188,178,122)],seed=4,n=900,shape='bush');T.cards('leaf',[(48,78,56),(78,112,70),(122,146,92)],seed=3,stem=(98,86,72));T.cards('ivy',[(46,72,52),(74,104,66),(112,134,84)],seed=2,n=700)
SZ=T.SZ
if __name__=='__main__':T.run()
