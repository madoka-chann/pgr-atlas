# "$BP" batch/notes.py <编号>…  核对引文，写 补充.md 和 meta.json
import json,sys,os,re
sys.stdout.reconfigure(encoding='utf8');D=os.path.dirname(os.path.abspath(__file__));H=D+'/..';TX={};bad=0
for r in open(os.environ['PGR_TEXT'],encoding='utf8').read().split('\n'):
    c=r.split('\t')
    if len(c)>5 and c[3]!='':TX.setdefault((c[2],c[3]),c[5])
for id in sys.argv[1:]:
    g={};exec(open(f'{D}/notes/{id}.py',encoding='utf8').read(),g);p=g['P'];n=0
    for w,m,l,q in [*p['by'],('卡片',*p['cite'])]:
        t=TX.get((m,str(l)),'')
        if not q or q not in t:n+=1;print('对不上',id,m,l,q,'|',t[:120])
    if not p['note'].startswith('这是玩家自己建的模型，不是游戏原模型，'):n+=1;print('note 开头不对')
    B={};[B.setdefault(m,set()).add(l) for _,m,l,_ in p['by']]
    o=f"# {p['name']} 补充说明\n\n## 先查过游戏里有没有\n自建。"+'；'.join(p['nogame'])+"。\n\n## 照什么做的\n"+''.join(f'- {w}：{m}:{l} “{q}”\n' for w,m,l,q in p['by'])+f"- {p['pics']}。\n\n## 自己补的\n"+''.join(f'- {x}。\n' for x in p['mine'])+'\n## 没把握的\n'+''.join(f'- {x}。\n' for x in p['unsure'])
    open(f'{H}/{id}/补充.md','w',encoding='utf8',newline='\n').write(o)
    json.dump(dict(basis={k:sorted(v) for k,v in B.items()},note=p['note'],row=f"| {p['name']} | {p['row']} | {p['fill']} |",added=p['added'],confidence=p['conf']),open(f'{H}/{id}/meta.json','w',encoding='utf8',newline='\n'),ensure_ascii=False,indent=1)
    print(id,'引文全对上' if not n else f'有 {n} 处不对','说明',len(p['note']),'字，卡片',len(p['desc']),'字');bad+=n
sys.exit(bool(bad))
