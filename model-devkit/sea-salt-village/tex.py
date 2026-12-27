# 半成品：第 2 批，没做完，没有接进地图
# 海盐小村：贴图
import b4,kz
from b4 import *
T=b4.Tex(b4.HERE);kz.std(T,(150,138,118))
kz.ashlar(T,'stone',(190,184,172),(152,146,136),4,5,9);T.ph('plast','white_plaster_rough_02',3,6,(232,230,222),.12);T.ph('plastb','plastered_wall_04',3,6,(206,214,214),.2);T.ph('trim','weathered_brown_planks',2,4,(110,136,150),.4);T.ph('wood','weathered_brown_planks',2,4,(172,152,126),.35);T.ph('dwood','dark_wooden_planks',2,4,(106,90,76),.4);T.ph('drift','weathered_plank_siding',2,4,(188,178,162),.25,1.1);T.ph('roof','grey_roof_tiles_02',3,6,(98,122,144),.45);T.ph('roof2','roof_07',3,6,(172,108,84),.45);T.std('conc','concrete',(12,12),mean=(182,184,182));T.std('corr','corr',(12,12),mean=(150,158,162));T.ph('mud','brown_mud_03',2,4,(150,136,116),.3);T.ph('road','worn_asphalt',3,6,(140,142,146),.12)
T.clean('salt',(244,246,248),11,.08);T.clean('brineA',(128,168,186),12,.2);T.clean('brineB',(166,190,196),13,.2);T.clean('brineC',(206,196,190),14,.2);T.clean('sack',(214,202,172),15);T.clean('olive',(108,118,92),16);T.clean('pink',(238,150,170),17);T.clean('hull',(88,130,146),18,.25);T.clean('hull2',(196,92,70),19,.25)
def sign(d,im,w,h):
    """终点站牌：正文没写上面的字，只画线路点和横条。"""
    d.rectangle((0,0,w,h),fill=(222,228,230));d.rectangle((0,0,w,h*.26),fill=(64,116,148));d.line([(24,h*.5),(w-24,h*.5)],fill=(64,116,148),width=7);[d.ellipse((24+i*(w-60)/4-1,h*.5-11,24+i*(w-60)/4+21,h*.5+11),fill=(232,236,238) if i<4 else (206,72,58),outline=(64,116,148),width=5) for i in range(5)];[d.rectangle((26,h*.7+i*18,w*(.7-.16*i),h*.7+8+i*18),fill=(128,138,144)) for i in range(2)];[d.line([(i*41%w,h),(i*41%w+6,h-24-i*7%40)],fill=(142,96,70),width=5) for i in range(8)]
T.draw('sign',256,192,sign)
T.cards('leaf',[(34,58,52),(58,90,70),(98,128,94)],seed=3,stem=(86,78,70));T.cards('leafb',[(48,64,60),(76,98,78),(118,136,104)],seed=6,stem=(86,78,70));T.cards('grass',[(126,130,84),(162,160,108),(192,184,134)],seed=4,n=900,shape='bush');T.cards('flower',[(70,84,96),(96,106,130),(150,140,186)],seed=5,n=700,shape='bush',dots=((186,160,226),60,.014))
SZ=T.SZ
if __name__=='__main__':T.run()
