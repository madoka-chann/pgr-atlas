# 半成品：第 2 批，没做完，没有接进地图
# 蒙塔利国际机场：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
town.fac(T,'f1',(206,212,218),(104,126,142),.12,(236,232,214),3.2,3.6,5,5,'strip',6);town.fac(T,'f2',(188,194,202),(96,120,140),.12,(236,232,214),3.2,3.6,5,5,'curtain',7)
T.clean('white',(236,240,244),7,.08);T.clean('trim',(214,220,226),8,.1);T.clean('conc',(176,180,184),9,.18);T.clean('steel',(162,170,180),10,.12);T.clean('iron',(84,92,104),11,.16);T.clean('blk',(52,58,68),12,.16);T.clean('stone',(196,200,204),13,.14)
T.grid('floor',(226,232,238),(214,222,230),6,3,.005,.25);T.grid('dfloor',(74,82,94),(66,74,86),6,4,.01,.4);T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(100,88,78));T.std('skirt','skirt',(24,12),mean=(112,106,100))
for n,c,k in(('navy',(50,66,108),4),('red',(190,54,48),5),('orange',(236,132,52),6),('yel',(240,200,72),14),('teal',(96,164,186),15),('sheet',(206,196,176),16),('brown',(124,86,60),17),('green',(86,132,96),18)):T.clean(n,c,k)
T.flat('sun',(238,248,255))
def board(d,im,w,h):
    """航班大屏：只画行列和色块，不写字。"""
    d.rectangle((0,0,w,h),fill=(28,44,60));r=np.random.default_rng(4)
    for j in range(8):
        y=16+j*29
        for x,l in((18,46),(80,110),(210,40),(270,60)):d.rectangle((x,y,x+l*r.uniform(.6,1),y+11),fill=(122,206,232))
        d.rectangle((356,y,406,y+11),fill=(240,92,72) if r.random()<.75 else (120,230,150))
    d.rectangle((420,16,496,240),outline=(122,206,232),width=4);d.polygon([(458,40),(480,130),(458,112),(436,130)],fill=(122,206,232))
T.draw('board',512,256,board)
def plan(d,im,w,h):
    """指挥车里的白板：机场结构图和标注点（ZX05308BA:9）。"""
    d.rectangle((0,0,w,h),fill=(240,242,240));c=(60,80,120);d.rectangle((24,70,232,110),outline=c,width=5);d.arc((78,24,178,120),180,360,fill=c,width=5);[d.line((x,70,x,30),fill=c,width=4) for x in(50,100,156,206)];d.rectangle((40,126,140,160),outline=c,width=4);[d.ellipse((x-7,y-7,x+7,y+7),fill=(214,54,48)) for x,y in((44,90),(128,92),(214,88),(90,142))];d.line([(44,90),(90,100),(128,92),(214,88)],fill=(214,54,48),width=4);d.arc((170,130,236,170),160,420,fill=(40,40,60),width=4)
T.draw('plan',256,180,plan)
def stripe(d,im,w,h):d.rectangle((0,0,w,h),fill=(240,200,64));[d.polygon([(i*64,h),(i*64+32,h),(i*64+64,0),(i*64+32,0)],fill=(46,46,50)) for i in range(-1,5)]
T.draw('stripe',256,32,stripe)
def pwin(d,im,w,h):
    d.rectangle((0,0,w,h),fill=(236,240,244));[d.rounded_rectangle((i*32+8,10,i*32+24,40),6,fill=(44,58,74)) for i in range(16)]
T.draw('pwin',512,50,pwin)
T.cards('leaf',[(44,72,50),(70,106,62),(116,146,84)],seed=2,stem=(98,86,72));T.cards('hedge',[(38,70,48),(58,102,60),(98,142,82)],seed=3,n=1300,shape='bush')
T.win()
SZ=T.SZ
if __name__=='__main__':T.run()
