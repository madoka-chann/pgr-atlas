# 半成品：第 2 批，没做完，没有接进地图
# 羽琴酒店：贴图
import b4,town
from b4 import *
T=b4.Tex(b4.HERE)
town.fac(T,'fhot',(222,204,168),(98,112,126),.42,(250,220,160),3.,3.6,5,5,'grid',5,(196,152,84))
town.fac(T,'f1',(170,174,180),(104,120,134),.26,(236,220,180),3.2,3.4,5,5,'curtain',6);town.fac(T,'f2',(176,168,160),(92,102,112),.30,(240,214,164),3.2,3.4,5,5,'grid',7);town.fac(T,'f3',(158,164,172),(110,128,142),.30,(224,226,218),3.2,3.4,5,5,'strip',8)
T.ph('stone','white_plaster_rough_02',3,6,(226,216,198),.2);T.clean('trim',(222,212,194),16,.12);T.clean('gold',(232,188,98),4,.2);T.clean('bronze',(150,112,72),5,.2);T.grid('tile',(206,186,154),(120,104,92),6,3,.006,.4,True);T.grid('plaza',(196,190,180),(178,172,164),4,2,.012,.35);T.grid('deck',(150,146,142),(136,132,130),4,4,.012,.4);T.ph('wood','old_wood_floor',2,4,(156,92,62),.5);T.ph('dwood','dark_wooden_planks',2,4,(112,60,46),.55)
T.clean('conc',(172,172,170),14,.2);T.clean('steel',(158,164,172),15,.16);T.std('iron','metal',(6,6),mean=(70,72,78),rust=.05);T.std('dark','dark',(4,4));T.std('bark','bark',(2,2),mean=(104,90,78));T.std('skirt','skirt',(24,12),mean=(112,100,92))
for n,c,k in(('white',(238,234,226),7),('red',(176,44,50),8),('sheet',(120,132,160),9),('teal',(70,150,170),10),('black',(58,58,66),11),('plum',(120,66,116),12),('blue',(96,120,190),13)):T.clean(n,c,k)
T.win()
def facet(d,im,w,h):
    """大厅墙上的多面体铜板（画面 1019）。"""
    r=np.random.default_rng(6);n=4;p=[[(i*w/n+(r.uniform(-.32,.32)*w/n if 0<i<n else 0),j*h/n+(r.uniform(-.32,.32)*h/n if 0<j<n else 0)) for j in range(n+1)] for i in range(n+1)]
    for i in range(n):
        for j in range(n):
            a,b,c,e=p[i][j],p[i+1][j],p[i+1][j+1],p[i][j+1];T_=((a,b,c),(a,c,e)) if (i+j)%2 else ((a,b,e),(b,c,e))
            for t in T_:k=r.uniform(.55,1.3);d.polygon(t,fill=tuple(min(255,int(q*k)) for q in (182,132,82)),outline=(92,66,50))
T.draw('facet',256,256,facet)
def rug(d,im,w,h):
    """客房的红地毯（画面 1197）。"""
    d.rectangle((0,0,w,h),fill=(150,34,42));d.rectangle((6,6,w-7,h-7),outline=(226,206,190),width=5);d.rectangle((20,20,w-21,h-21),outline=(226,206,190),width=3);r=np.random.default_rng(5)
    for _ in range(80):x,y=r.uniform(34,w-34),r.uniform(34,h-34);a=r.uniform(0,300);d.arc((x-13,y-11,x+13,y+11),a,a+230,fill=(232,212,198),width=4)
T.draw('rug',256,192,rug)
def banner(d,im,w,h):
    """庆祝横幅。正文只说写着庆祝签署流程开始，没给原句，所以只画花边和看不清的字块。"""
    d.rectangle((0,0,w,h),fill=(182,40,48));d.rectangle((8,8,w-9,h-9),outline=(244,208,122),width=5)
    for i in range(9):
        x=70+i*(w-140)/8.6;r=np.random.default_rng(i);[d.line((x+r.uniform(0,34),32+r.uniform(0,60),x+r.uniform(0,34),32+r.uniform(0,60)),fill=(250,220,140),width=6) for _ in range(6)]
T.draw('banner',768,128,banner)
def fire(col,seed):
    def f(d,im,w,h):
        r=np.random.default_rng(seed);c=w/2
        for i in range(46):
            a=i/46*2*math.pi+r.uniform(-.05,.05);l=r.uniform(.30,.48)*w
            for k in range(11):q=l*(.12+.88*k/10);s=2.2+3.4*(k/10);x,y=c+q*math.cos(a),c+q*math.sin(a)+w*.05*(k/10)**2;b=(255,244,214) if k>8 else col;d.ellipse((x-s,y-s,x+s,y+s),fill=(*b,255))
        d.ellipse((c-12,c-12,c+12,c+12),fill=(255,250,230,255))
    return f
for n,c,s in(('fwa',(255,196,92),3),('fwb',(120,196,255),4),('fwc',(255,120,130),5)):T.draw(n,384,384,fire(c,s),cut=True)
T.cards('leaf',[(40,66,46),(66,100,58),(112,140,80)],seed=2,stem=(98,86,70));T.cards('hedge',[(34,66,44),(54,98,56),(96,140,78)],seed=3,n=1300,shape='bush')
SZ=T.SZ
if __name__=='__main__':T.run()
