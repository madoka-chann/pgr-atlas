# 给每座写 glow.json：模型里真用到的发光材质，转网页格式时不吃接触阴影
import numpy as np,json,os,sys
sys.stdout.reconfigure(encoding='utf8')
FULL='glow glowb glowr glowg lampg ember sun sun2 lit sky'.split()
for i in sys.argv[1:]:
    z=np.load(f'{i}/_model.npz',allow_pickle=True);ks=[k for k in z.files if not k[1:].isdigit()];n=None
    for k in ks:
        a=z[k]
        if a.dtype.kind in 'UO' or a.dtype.kind=='S':n=str(a.tolist())
    names=[x for x in FULL if n and f"'{x}'" in n or n and f'"{x}"' in n];print(i,ks,names);json.dump(names,open(f'{i}/glow.json','w')) if names else None
