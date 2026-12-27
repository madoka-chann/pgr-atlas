"""第 2 批出图的调度：显卡和处理器都压在 80% 以内。只管自己开的任务，不碰别人的进程；不是守护进程。用法："$BP" batch/pool.py 3（最多同时几座）
batch/queue/<编号> 里放近景镜头 → 出贴图、模型、渲染、网站格式、近景、拼图 → batch/done/<编号>。
开下一个之前：近 5 秒平均 显卡<65、处理器<70、空闲显存>4.5G、空闲内存>8G。跑的时候显卡近 0.6 秒平均 ≥58 就挂起最晚开的，降到 38 以下再放开。
每个任务一个 Windows 作业对象，关掉就全部结束：调度退出时不会留下被挂起的进程。"""
import ctypes as c,os,sys,time,subprocess,collections,json
from ctypes import wintypes as w
H=os.path.dirname(os.path.abspath(__file__));B=os.path.dirname(H);[os.makedirs(f'{H}/{x}',exist_ok=True) for x in('queue','run','done','log','look')];k=c.WinDLL('kernel32',use_last_error=True);nt=c.WinDLL('ntdll');nv=c.WinDLL('nvml.dll')
k.CreateJobObjectW.restype=w.HANDLE;k.OpenProcess.restype=w.HANDLE;k.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];k.CloseHandle.argtypes=[w.HANDLE];nt.NtSuspendProcess.argtypes=nt.NtResumeProcess.argtypes=[w.HANDLE]
k.SetInformationJobObject.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD];k.QueryInformationJobObject.argtypes=[w.HANDLE,c.c_int,c.c_void_p,w.DWORD,c.c_void_p];k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE];k.TerminateJobObject.argtypes=[w.HANDLE,w.UINT]
class Basic(c.Structure):_fields_=[('a',c.c_int64),('b',c.c_int64),('flags',w.DWORD),('mn',c.c_size_t),('mx',c.c_size_t),('n',w.DWORD),('aff',c.c_size_t),('pri',w.DWORD),('sch',w.DWORD)]
class Ext(c.Structure):_fields_=[('basic',Basic),('io',c.c_uint64*6),('m',c.c_size_t*4)]
class Pids(c.Structure):_fields_=[('n',w.DWORD),('m',w.DWORD),('p',c.c_size_t*256)]
class Mem(c.Structure):_fields_=[('n',w.DWORD),('load',w.DWORD)]+[(x,c.c_uint64) for x in('tot','free','a','b','d','e','f')]
class VM(c.Structure):_fields_=[(x,c.c_uint64) for x in('total','free','used')]
class U(c.Structure):_fields_=[('gpu',c.c_uint),('mem',c.c_uint)]
nv.nvmlInit_v2();gh=c.c_void_p();nv.nvmlDeviceGetHandleByIndex_v2(0,c.byref(gh))
def gpu():u=U();nv.nvmlDeviceGetUtilizationRates(gh,c.byref(u));return u.gpu
def vram():m=VM();nv.nvmlDeviceGetMemoryInfo(gh,c.byref(m));return m.free/2**30
def ram():m=Mem();m.n=c.sizeof(m);k.GlobalMemoryStatusEx(c.byref(m));return m.free/2**30
_t=[0,0]
def cpu():
    a,b,d=(c.c_uint64() for _ in range(3));k.GetSystemTimes(c.byref(a),c.byref(b),c.byref(d));i,t=a.value,b.value+d.value;x=100*(1-(i-_t[0])/max(1,t-_t[1]));_t[:]=[i,t];return x
class Job:
    def __init__(s,id,shots):
        s.id=id;s.t=time.time();s.off=False;s.h=k.CreateJobObjectW(None,None);e=Ext();e.basic.flags=0x2000|0x10|0x20;n=min(64,os.cpu_count());e.basic.aff=((1<<n)-1)^((1<<n//2)-1);e.basic.pri=0x4000   # 关掉就结束、只用后一半线程、低优先级
        if not k.SetInformationJobObject(s.h,9,c.byref(e),c.sizeof(e)):raise OSError(c.get_last_error())
        env=dict(os.environ,SLOT_HELD='1',HEAVY='1',CPU='6');s.log=open(f'{H}/log/{id}.log','w',encoding='utf8')
        s.p=subprocess.Popen([os.environ.get('BASH_EXE','C:/Program Files/Git/bin/bash.exe'),f'{H}/one.sh',id,shots],cwd=B,env=env,stdout=s.log,stderr=subprocess.STDOUT,creationflags=0x08004000|4)
        if not k.AssignProcessToJobObject(s.h,int(s.p._handle)):s.p.kill();raise OSError(c.get_last_error())
        nt.NtResumeProcess(int(s.p._handle))
    def pids(s):q=Pids();k.QueryInformationJobObject(s.h,3,c.byref(q),c.sizeof(q),None);return [q.p[i] for i in range(q.m)]
    def hold(s,on):
        for p in s.pids():
            h=k.OpenProcess(0x800,False,p)
            if h:(nt.NtSuspendProcess if on else nt.NtResumeProcess)(h);k.CloseHandle(h)
        s.off=on
    def end(s):k.TerminateJobObject(s.h,1);k.CloseHandle(s.h);s.log.close()
def main():
    N=int(sys.argv[1]) if len(sys.argv)>1 else 2;J=[];G=collections.deque(maxlen=50);P=collections.deque(maxlen=50);last=0;idle=time.time();mx=n=su=0;hist=open(f'{H}/usage.tsv','a');sec=[];cpu();ls=time.time()
    try:
        while True:
            time.sleep(.1);G.append(gpu());sec.append(G[-1])
            if time.time()-ls>=1:
                P.append(cpu());g=sum(sec)/len(sec);sec=[];ls=time.time()
                if J:hist.write(f'{int(ls)}\t{g:.0f}\t{P[-1]:.0f}\t{len(J)}\t{sum(j.off for j in J)}\n');hist.flush()
            two=sum(list(G)[-3:])/min(3,len(G));five=sum(G)/len(G);on=[j for j in J if not j.off]
            if two>=(42 if len(on)>1 else 62) and on and time.time()-last>.05:on[-1].hold(True);last=time.time()
            elif five<34 and two<30 and any(j.off for j in J) and time.time()-last>.5:next(j for j in J if j.off).hold(False);last=time.time()
            for j in J[:]:
                if j.p.poll() is not None or time.time()-j.t>1500:
                    r=j.p.poll();j.end();J.remove(j);open(f'{H}/done/{j.id}','w').write(f'退出码 {r} 用时 {time.time()-j.t:.0f} 秒\n');os.path.exists(f'{H}/run/{j.id}') and os.remove(f'{H}/run/{j.id}');idle=time.time()
            try:N=int(open(f'{H}/max').read())
            except Exception:pass
            if os.path.exists(f'{H}/stop') and not J:break
            q=sorted((f for f in os.listdir(H+'/queue')),key=lambda f:os.path.getmtime(f'{H}/queue/{f}')) if int(time.time()*10)%10==0 else []
            q=[f for f in q if all(j.id!=f for j in J)]
            if q and len(J)<N and not any(j.off for j in J) and len(P)>4 and len(G)>=50 and five<65 and sum(list(P)[-5:])/5<70 and vram()>4.5 and ram()>8 and time.time()-idle>-1 and (not J or time.time()-J[-1].t>5) and not os.path.exists(f'{H}/stop'):
                i=q[0];s=open(f'{H}/queue/{i}').read().strip();os.path.exists(f'{H}/done/{i}') and os.remove(f'{H}/done/{i}');os.replace(f'{H}/queue/{i}',f'{H}/run/{i}');J.append(Job(i,s))
    finally:
        for j in J:j.end()
main()
