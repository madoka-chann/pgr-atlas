# 下载 Poly Haven 的 CC0 贴图（1K：颜色、法线、遮蔽）到 assets/ph/<名字>/。用法：python fetch_ph.py 名字…
import sys,json,urllib.request,os,concurrent.futures as cf
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','ph')
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=90).read()
def one(n):
    d=os.path.join(OUT,n);os.makedirs(d,exist_ok=True);want={'Diffuse':'d.jpg','nor_gl':'n.jpg','AO':'a.jpg'}
    if all(os.path.exists(os.path.join(d,f)) for f in want.values()):return n+' 已有'
    try:j=json.loads(get('https://api.polyhaven.com/files/'+n))
    except Exception as e:return n+' 失败 '+str(e)
    r=[]
    for k,f in want.items():
        K=next((q for q in j if q.lower()==k.lower()),None)
        try:open(os.path.join(d,f),'wb').write(get(j[K]['1k']['jpg']['url']));r.append(f)
        except Exception as e:r.append(f+'缺')
    return n+' '+' '.join(r)
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(one,sys.argv[1:]):
        if '缺' in r or '失败' in r:print(r)
print('完成',len(sys.argv)-1)
