# 半成品：第 2 批，没做完，没有接进地图
# 康斯塔雷耶水上游乐场：贴图。摩天轮和过山车轨道的贴图来自游戏 Scene01302
import b4,game
from b4 import *
T=b4.Tex(b4.HERE)
game.tex(T,'w1302',lambda i,a:np.clip(a*1.15+.03,0,1));game.tex(T,'c1302',lambda i,a:np.clip(a*1.2+.03,0,1))
T.std('steel','metal',(6,6),mean=(206,212,218),rust=0);T.std('iron','metal',(6,6),mean=(78,86,98),rust=0);T.std('dark','dark',(4,4));T.std('conc','concrete',(12,12),mean=(214,214,208));T.std('rock','rock',(6,6),mean=(176,170,156));T.std('bark','bark',(2,2),mean=(150,130,104))
T.ph('wood','old_wood_floor',2,4,(196,160,116),.45);T.std('skirt','skirt',(24,12),mean=(190,170,136));T.std('skirtw','skirtw',(24,12),a=(74,150,170),b=(38,96,122))
T.grid('pool',(150,214,226),(138,204,220),2,8,.02,.8);T.grid('glass',(120,176,196),(104,162,186),6,3,.03,1.5)
for n,c,k in(('white',(244,246,246),7),('trim',(232,236,238),4),('red',(226,82,76),5),('yellow',(250,204,84),6),('pink',(248,150,176),8),('blue',(62,140,214),9),('teal',(60,186,190),10),('navy',(46,72,128),11),('water',(86,192,212),12),('cream',(250,236,206),13)):T.clean(n,c,k,.1)
def hz(a,b,n=8):
    def f(d,im,w,h):d.rectangle((0,0,w,h),fill=a);[d.rectangle((i*w//n,0,i*w//n+w//n//2,h),fill=b) for i in range(n)]
    return f
T.draw('strp',256,64,hz((248,248,246),(226,82,76)));T.draw('strb',256,64,hz((248,248,246),(74,150,214)));T.draw('chk',128,128,lambda d,im,w,h:[d.rectangle((i*16,j*16,i*16+16,j*16+16),fill=(30,34,42) if (i+j)%2 else (246,246,244)) for i in range(8) for j in range(8)])
def wing(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(150,196,232));[d.polygon([(i*w//4+6,8),((i+1)*w//4-6,8),((i+1)*w//4-6,h-8),(i*w//4+6,h-8)],fill=(222,236,246)) for i in range(4)];[d.line((0,j*h//3,w,j*h//3),fill=(52,86,140),width=7) for j in range(4)];[d.line((i*w//4,0,i*w//4,h),fill=(52,86,140),width=7) for i in range(5)]
T.draw('wing',256,256,wing);T.cards('leaf',[(64,120,60),(104,160,84),(150,190,104)],seed=2,stem=(120,110,80));T.win()
SZ=T.SZ
if __name__=='__main__':T.run()
