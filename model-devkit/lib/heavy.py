"""占处理器的活（切模型、压缩贴图、转格式、跑测试）：python heavy.py <命令…>。等守护进程说显卡和处理器都低于 70% 再启动；它没在跑就一次一个。"""
import sys,os,time,random,subprocess,shutil,slot
if not os.environ.get('HEAVY'):
    f=None;t=time.time();time.sleep(random.uniform(0,2))
    while True:
        g=slot.guard()
        if g is None:f=f or slot._lock('heavy',1)
        if f or g and (g['go'] or g['cpu']<=78 and time.time()-t>300):break     # 一直在 70–78% 之间的话，五分钟后也放行，超了守护进程会减核心
        time.sleep(random.uniform(3,6))
    os.environ['HEAVY']='1';print(f'等了 {time.time()-t:.0f} 秒',file=sys.stderr,flush=True)
a=sys.argv[1:];a[0]=shutil.which(a[0]) or a[0];sys.exit(subprocess.call(a))
