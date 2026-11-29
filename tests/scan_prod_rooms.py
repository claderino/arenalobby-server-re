"""Read-only scan of the production ArenaLobby process for real Room objects."""
import ctypes, ctypes.wintypes as wt, struct
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
class MBI(ctypes.Structure):
    _fields_=[('BaseAddress',ctypes.c_void_p),('AllocationBase',ctypes.c_void_p),
              ('AllocationProtect',wt.DWORD),('PartitionId',wt.WORD),('RegionSize',ctypes.c_size_t),
              ('State',wt.DWORD),('Protect',wt.DWORD),('Type',wt.DWORD)]
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.VirtualQueryEx.restype=ctypes.c_size_t
k32.VirtualQueryEx.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.POINTER(MBI),ctypes.c_size_t]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
PID=2144
h=k32.OpenProcess(0x0400|0x0010,False,PID)
print('handle',bool(h))
addr=0; hits=[]; mbi=MBI(); n=ctypes.c_size_t()
MAX=(1<<63)-1
while addr<MAX:
    if not k32.VirtualQueryEx(h,ctypes.c_void_p(addr),ctypes.byref(mbi),ctypes.sizeof(mbi)): break
    b=mbi.BaseAddress or 0; sz=mbi.RegionSize
    if mbi.State==0x1000 and 0<sz<0x8000000:
        buf=ctypes.create_string_buffer(sz)
        if k32.ReadProcessMemory(h,ctypes.c_void_p(b),buf,sz,ctypes.byref(n)) and n.value==sz:
            d=buf.raw
            for off in range(0, len(d)-0x100, 8):
                try:
                    ident=struct.unpack_from('<Q',d,off+8)[0]
                    team=struct.unpack_from('<I',d,off+0x60)[0]
                    attr=d[off+0x41]; mode=d[off+0x4c]; spec=d[off+0x43]
                except Exception: continue
                if 0<ident<100000 and 1<=team<=2 and 1<=attr<=2 and 1<=mode<=8 and spec in (0,1):
                    # member ids live from +0x6c onward; collect plausible u64s
                    cand=[]
                    for mo in range(0x6c,0x160,8):
                        v=struct.unpack_from('<Q',d,off+mo)[0]
                        if 0<v<0x1000000000: cand.append(v)
                    hits.append((b+off,ident,team,attr,mode,cand[:6]))
    addr=b+sz
print('hits',len(hits))
for x in hits[:20]: print(hex(x[0]),'id',x[1],'team',x[2],'attr',x[3],'mode',x[4],'members',[hex(v) for v in x[5]])
