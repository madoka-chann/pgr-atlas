# bash ../lib/draft.sh "名,方位,仰角,x,y,z,距离;…" [spp]   快速看几眼（在地点目录里跑）
. ../lib/env.sh; "$BL" --background --python ../lib/finish.py -- ${N:-_model.npz} . draft "shots=$1" spp=${2:-24} w=${3:-1100} h=${4:-850} $5 2>&1 | grep -E "Error:|Traceback|line [0-9]"
"$BP" - "$1" <<'P'
import sys
from PIL import Image
I=[Image.open(f"_shots/{q.split(',')[0]}.png").convert('RGB') for q in sys.argv[1].split(';')];w,h=I[0].size;k=1 if len(I)==1 else 2;o=Image.new('RGB',(w*k,h*-(-len(I)//k)))
for i,m in enumerate(I):o.paste(m,(i%k*w,i//k*h))
o.save('_shots/_d.jpg',quality=88)
P
