"""Read the captured real Room object and list plausible member pcDbIds."""
import ctypes, ctypes.wintypes as wt, struct
ptr=int(open(r'C:\serverside_re\arenalobby\tests\room_ptr.txt').read().strip(),16)
pid=int(open(r'C:\serverside_re\arenalobby\tests\room_storage.txt').read().split()[1])
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
h=k32.OpenProcess(0x0400|0x0010,False,pid)
buf=ctypes.create_string_buffer(0xf18); n=ctypes.c_size_t()
ok=k32.ReadProcessMemory(h,ctypes.c_void_p(ptr),buf,0xf18,ctypes.byref(n))
print('room',hex(ptr),'read',bool(ok),n.value)
if ok:
    d=buf.raw
    print('id',hex(struct.unpack_from('<Q',d,8)[0]),'team',struct.unpack_from('<I',d,0x60)[0])
    cand=[]
    for off in range(0x60,0x200,4):
        v=struct.unpack_from('<I',d,off)[0]
        if 0 < v < 0x10000000: cand.append((off,v))
    print('candidates',cand[:40])
    open(r'C:\serverside_re\arenalobby\tests\room_candidates.txt','w').write('\n'.join('%x %d'%(o,v) for o,v in cand))
