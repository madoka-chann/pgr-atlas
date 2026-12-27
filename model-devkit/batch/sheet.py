# 每座一张大图：俯视、南、北 + 近景 a b c
import sys
from PIL import Image
for i in sys.argv[2:]:
    o=Image.new('RGB',(1950,960))
    for k,t in enumerate(('s','n','top','a','b','c')):o.paste(Image.open(f'{i}/_shots/{t}.png').convert('RGB').resize((650,477)),(k%3*650,k//3*480))
    o.save(f'{sys.argv[1]}/{i}.jpg',quality=88)
