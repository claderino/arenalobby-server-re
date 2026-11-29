import socket, struct, sys, time, ctypes, ctypes.wintypes as wt
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build
storage,pid=map(int,open(r'C:\serverside_re\arenalobby\tests\room_storage.txt').read().split())
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
h=k32.OpenProcess(0x0400|0x0010,False,pid)
def hello():
    p=struct.pack('<III',56,7801,0)+struct.pack('<QBBH',0,0,0,0)
    p+=struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p
def create(counts,vals):
    body=build(counts,vals)[4:]
    pkt=struct.pack('<HHI',8+len(body),21,len(body))+body
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.15)
    s.sendall(hello())
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt); s.close(); time.sleep(0.12)
def room():
    b=ctypes.create_string_buffer(8); n=ctypes.c_size_t()
    k32.ReadProcessMemory(h,ctypes.c_void_p(storage),b,8,ctypes.byref(n))
    ptr=struct.unpack('<Q',b.raw)[0]
    if not ptr: return None,None
    d=ctypes.create_string_buffer(0x100); k32.ReadProcessMemory(h,ctypes.c_void_p(ptr),d,0x100,ctypes.byref(n))
    return ptr,struct.unpack_from('<I',d.raw,0x60)[0]
cases=[([1,1,1],[1,2,3,1,5,6]),([2,1,1],[1]*8),([1,2,1],[1]*8),([1,1,2],[1]*8),
       ([1,1,1],[1,2,3,2,5,6]),([1,1,1],[1,2,3,1,5,2]),([1,1,1],[1,2,3,1,2,6])]
for counts,vals in cases:
    create(counts,vals)
    print('counts',counts,'vals',vals[:6],'room/team',room())
