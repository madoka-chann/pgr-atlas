# 四张图拼成 preview.jpg：python four.py <输出目录> [标题…]
import sys,os
from PIL import Image
d=sys.argv[1];I=[Image.open(f'{d}/_shots/{t}.png').convert('RGB') for t in('s','w','n','top')];w,h=I[0].size;o=Image.new('RGB',(w*2+8,h*2+8),(255,255,255))
for i,m in enumerate(I):o.paste(m,(i%2*(w+8),i//2*(h+8)))
o.save(f'{d}/preview.jpg',quality=90);print(o.size)
