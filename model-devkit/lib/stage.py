"""地形和底座的公用函数（从瑞文图勒抽出来的）。R 是圆盘半径，米。"""
import math,numpy as np
from scipy import ndimage as nd
from shapely.geometry import LineString
from PIL import Image,ImageDraw
import terrain as tn
PI=math.pi
def rough(P,step,amp,seed):
    """把折线弄成自然的岸线。"""
    r=np.random.default_rng(seed);L=LineString(P);n=int(L.length/step);Q=np.array([L.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]);k=np.sin(np.linspace(0,PI,n+1))**.35
    w=nd.gaussian_filter1d(r.normal(0,1,(n+1,2)),1.1,axis=0)*1.9+nd.gaussian_filter1d(r.normal(0,1,(n+1,2)),4,axis=0)*3.4;return Q+w*(amp*k)[:,None]
def polys(g):return [q for h in(g if isinstance(g,(list,tuple)) else [g]) for q in(h.geoms if hasattr(h,'geoms') else [h]) if not q.is_empty]
def raster(gs,R,n=2048):
    """shapely 多边形 → 0/1 图，给 tn.grid(图,R,X,Y) 取值。"""
    k=(n-1)/(2*R);im=Image.new('L',(n,n),0);d=ImageDraw.Draw(im)
    for q in polys(gs):
        d.polygon([((x+R)*k,(y+R)*k) for x,y in q.exterior.coords],fill=255)
        for h in q.interiors:d.polygon([((x+R)*k,(y+R)*k) for x,y in h.coords],fill=0)
    return np.asarray(im,'f4')/255
def dist(gs,R,n=1281):
    """到多边形边界的距离图，里面为正，单位米。"""
    a=raster(gs,R,n)>.5;k=(n-1)/(2*R);return ((nd.distance_transform_edt(a)-nd.distance_transform_edt(~a))/k).astype('f4')
def sc(f):
    """让只吃数组的取样函数也吃标量（map_coordinates 传标量会报错）。"""
    def g(x,y):x,y=np.asarray(x,float),np.asarray(y,float);return f(np.atleast_1d(x),np.atleast_1d(y)).reshape(np.broadcast(x,y).shape)
    return g
def sampler(img,R):return sc(lambda x,y:tn.grid(img,R,x,y))
def noise(img,size):return sc(lambda x,y:tn.samp(img,x,y,size))
def skirt(M,R,gz,base,n=200,water=None,mat='skirt',wmat='skirtw'):
    """圆盘侧面。water(x,y) 返回 True 的一段用水的侧面贴图。v=0 对应地表，往下为负。"""
    for i in range(n):
        a,b=[(R*math.cos(q/n*2*PI),R*math.sin(q/n*2*PI)) for q in(i,i+1)];z0,z1=gz(*np.array(a)*.9995),gz(*np.array(b)*.9995);l=2*PI*R/n;m=wmat if water and water(*np.array(a)*.999) and water(*np.array(b)*.999) else mat
        M.add(m,[(*a,base),(*b,base),(*b,z1),(*a,z0)],[(i*l,base-z0),(i*l+l,base-z1),(i*l+l,-.02),(i*l,-.02)],[(0,1,2,3)])
def clampbase(M,base):
    """沉在水下、埋在地里的零件不许伸到底座外面。存盘前调用。"""
    for L in M.d.values():
        for v,u,f in L:v[:,2]=np.maximum(v[:,2],base)
def inside(M,R):
    """检查有没有零件伸出圆盘，返回 {材质: 最远半径}。"""
    return {k:round(float(max(np.hypot(v[:,0],v[:,1]).max() for v,u,f in L)),1) for k,L in M.d.items() if max(np.hypot(v[:,0],v[:,1]).max() for v,u,f in L)>R*1.004}
