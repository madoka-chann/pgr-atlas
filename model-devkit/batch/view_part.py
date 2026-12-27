# "$BP" batch/view_part.py <零件名>…  把切出来的零件摆在一起看
import sys,os;import game,b4
from b4 import *
T=b4.Tex(os.path.abspath('_cache/part'));M=Mesh(T.SZ);x=0
for n in sys.argv[1:]:game.tex(T,n);game.put(M,n,x,0,0,k=30/game.R[n]);x+=66
os.makedirs('_cache/part',exist_ok=True);[f() for n,f in T.F];M.save('_cache/part/_model.npz',T.D,meta={'cut':T.cut})
