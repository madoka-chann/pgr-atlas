"""启动 Blender 前：什么时候能跑由守护进程说了算（见 slot.py），空闲内存不到 4 GB 就等。env.sh 里的 $BL 指到 bl.sh，再到这里。"""
import sys,os,time,ctypes,subprocess
import slot
class S(ctypes.Structure):_fields_=[('n',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in('tot','free','a','b','c','d','e')]
def free():s=S();s.n=ctypes.sizeof(s);ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s));return s.free/2**30
slot.take();t=time.time()
while free()<4 and time.time()-t<1500:time.sleep(5)
os.environ['SLOT_HELD']='1';sys.exit(subprocess.call([os.environ['BL_EXE'],*sys.argv[1:]]))
