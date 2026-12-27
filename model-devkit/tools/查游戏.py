"""在游戏场景里按拼音名找原模型。用法：$BP tools/查游戏.py dengta zhonglou jingyu …（不分大小写，可用正则）。只读。第一次跑会建索引，场景放在哪由 PGR_SCENES 指定。"""
import json,struct,glob,os,re,sys
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','_cache','scene-nodes.json')
if not os.path.exists(B):
    D={}
    for r in filter(None,os.environ.get('PGR_SCENES','').split(';')):
        for f in glob.glob(r+'/**/*.glb',recursive=True):
            with open(f,'rb') as h:
                h.read(12);n=struct.unpack('<I',h.read(4))[0];h.read(4)
                try:j=json.loads(h.read(n))
                except Exception:continue
            D[os.path.basename(f)[:-4]]=sorted({x.get('name','') for x in j.get('nodes',[]) if x.get('name')})
    json.dump(D,open(B,'w',encoding='utf8'),ensure_ascii=False)
D=json.load(open(B,encoding='utf8'));print(len(D),'个场景')
for q in sys.argv[1:]:
    H=[(s,[n for n in v if re.search(q,n,re.I)]) for s,v in D.items()];H=[h for h in H if h[1]];print(f'## {q}：{len(H)} 个场景')
    for s,v in H[:10]:print("  ",s,len(v),v[0].split("/",2)[-1][:70])
