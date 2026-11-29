import socket, struct, sys, time, ctypes, ctypes.wintypes as wt, subprocess, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_gamedfmt import build
storage,pid=map(int,open(r'C:\serverside_re\arenalobby\tests\team_storage.txt').read().split())
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
def openh(): return k32.OpenProcess(0x0400|0x0010,False,pid)
def readteam():
    h=openh(); b=ctypes.create_string_buffer(8); n=ctypes.c_size_t()
    k32.ReadProcessMemory(h,ctypes.c_void_p(storage),b,8,ctypes.byref(n))
    return struct.unpack('<I',b.raw[:4])[0]
def hello(t):
 p=struct.pack('<III',56,7801,t)+struct.pack('<QBBH',0,0,0,0)+struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
 return struct.pack('<HHI',8+len(p),1,len(p))+p
def send(body):
 s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.12)
 s.sendall(hello(0))
 try: s.recv(1000)
 except socket.timeout: pass
 s.sendall(struct.pack('<HHI',8+len(body),21,len(body))+body)
 try: s.recv(1000)
 except socket.timeout: pass
 s.close(); time.sleep(0.06)
base=bytearray(build([1,1,1,1],[1,2,3,4,1,1,1,1,1,1,1,1])[4:])
for val in (1,2):
    for idx in range(min(len(base),60)):
        b=bytearray(base); b[idx]=val
        try: send(bytes(b))
        except Exception:
            print('crash at idx',idx,'val',val); break
        t=readteam()
        if t>0: print('TEAM HIT idx',idx,'val',val,'team',t)
print('done, final team',readteam())
