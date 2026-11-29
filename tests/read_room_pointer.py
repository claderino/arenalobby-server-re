import ctypes, ctypes.wintypes as wt
pid, storage, cave = map(int, open(r'C:\serverside_re\arenalobby\tests\hook_info.txt').read().split())
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
h=k32.OpenProcess(0x0400|0x0010,False,pid)
buf=ctypes.create_string_buffer(8); n=ctypes.c_size_t()
k32.ReadProcessMemory(h,ctypes.c_void_p(storage),buf,8,ctypes.byref(n))
import struct
ptr = struct.unpack('<Q',buf.raw)[0]
print('room pointer',hex(ptr))
open(r'C:\serverside_re\arenalobby\tests\room_ptr.txt','w').write(hex(ptr))
