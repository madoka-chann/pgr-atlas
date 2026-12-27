"""出图用显卡还是处理器。batch/pool.py 调度时由它放行；单独出图时一次只跑一个，免得电脑卡。
另有守护进程管使用率的话，把它的状态文件路径写进环境变量 PGR_GUARD（JSON：time、gpu、cpu、go），这里就听它的。
显存不够就等（WAIT 秒，被暂停的时间不算），实在等不到才用处理器，之后每张图之前重新看显存，够了就换回显卡。
每张图的设备、耗时、原因记在 _cache/render/log.tsv。CPU_ONLY=1 强制用处理器。"""
import os,time,ctypes,msvcrt
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','_cache','render');NEED=3000;WAIT=600;_f=None;_g=None;_n=None
def _lock(name,n):
    os.makedirs(D,exist_ok=True)
    for i in range(n):
        f=open(f'{D}/{name}{i}.lock','a+')
        try:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1);return f
        except OSError:f.close()
STATE=os.environ.get('PGR_GUARD','')
def guard():
    """守护进程的最新状态（gpu、cpu、go…）；它没在跑就返回 None。"""
    import json
    try:
        d=json.load(open(STATE,encoding='utf8'));return d if time.time()-d['time']<40 else None
    except Exception:return None
def take(n=1,wait=0):
    """守护进程在跑：不排队，直接启动，由它放行或暂停。它没在跑：退回一次一个，免得电脑卡。"""
    if os.environ.get('SLOT_HELD'):return
    global _f
    k=ctypes.windll.kernel32;k.GetCurrentProcess.restype=ctypes.c_void_p;k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()),0x4000);t=time.time()
    while not _f and not guard():
        _f=_lock('',1)
        if not _f:time.sleep(2)
        else:print('守护进程没在跑，先按一次一个来',flush=True)
    print(f'渲染名额，等了 {time.time()-t:.0f} 秒',flush=True)
class _Mem(ctypes.Structure):_fields_=[(k,ctypes.c_ulonglong) for k in('total','free','used')]
def vram():
    """空闲显存，单位 MB；查不到就当没有。先直接问驱动（几毫秒），不行再开 nvidia-smi（忙时要一秒多）。"""
    global _n
    try:
        if _n is None:
            l=ctypes.WinDLL('nvml.dll');h=ctypes.c_void_p()
            if l.nvmlInit_v2() or l.nvmlDeviceGetHandleByIndex_v2(0,ctypes.byref(h)):raise OSError
            _n=(l,h)
        m=_Mem()
        if _n[0].nvmlDeviceGetMemoryInfo(_n[1],ctypes.byref(m)):raise OSError
        return m.free>>20
    except Exception:
        _n=None;import subprocess
        try:return int(subprocess.run(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],capture_output=True,text=True,timeout=10,creationflags=0x08000000).stdout.split()[0])
        except Exception:return 0
def _drop():
    global _g
    if _g:_g.close();_g=None
def forced():return bool(os.environ.get('CPU_ONLY'))
def gpu(need=NEED,late=False):
    """现在能不能用显卡，不等。能就占住进门锁（一个一个进，免得几个同时看到同一块空闲显存），画完一张用 entered() 放开。late：等锁太久了，不拿锁直接进。"""
    global _g
    if forced() or vram()<need:return False
    f=_lock('gate',1)
    if not f:
        if late:_drop()
        return late
    if vram()<need:f.close();return False
    _drop();_g=f;return True
def cpu():
    """拿处理器名额，不等；没有就返回 False。"""
    global _g
    c=_lock('cpu',3)
    if not c:return False
    _drop();_g=c;return True
def device(need=NEED,wait=WAIT):
    """这次用显卡还是处理器：空闲显存有 need MB 就用显卡；不够先等 wait 秒，还不够才排处理器的队（最多三个），排队时显存空出来也会改用显卡。
    进门锁最多等 20 秒：拿着锁的那个可能被别的程序暂停了，一直等会两边都不动。"""
    n=g=0# 数自己真正等了几秒，不看钟：被暂停的时间不算
    while True:
        ok=vram()>=need;g=g+1 if ok else 0
        if gpu(need,g>20):return True
        if (forced() or not ok and n>=wait) and cpu():return False
        time.sleep(1);n+=1
def entered():
    """画完一张，显存已经占上了，放下一个进来。"""
    if _g and 'gate' in _g.name:_drop()
def log(*a):
    try:
        with open(D+'/log.tsv','a',encoding='utf8') as f:f.write('\t'.join([time.strftime('%m-%d %H:%M:%S'),str(os.getpid()),*map(str,a)])+'\n')
    except OSError:pass
