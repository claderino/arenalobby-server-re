"""Hook sub_30F10 to capture the real Room* into an allocated storage slot."""
import ctypes, ctypes.wintypes as wt, subprocess, struct, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.VirtualAllocEx.restype = ctypes.c_void_p
k32.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]

class ME(ctypes.Structure):
    _fields_=[('dwSize',wt.DWORD),('th32ModuleID',wt.DWORD),('th32ProcessID',wt.DWORD),
              ('GlbcntUsage',wt.DWORD),('proccntUsage',wt.DWORD),
              ('modBaseAddr',ctypes.POINTER(ctypes.c_byte)),('modBaseSize',wt.DWORD),
              ('hModule',wt.HMODULE),('szModule',ctypes.c_wchar*256),('szExePath',ctypes.c_wchar*260)]
k32.CreateToolhelp32Snapshot.restype=wt.HANDLE
k32.CreateToolhelp32Snapshot.argtypes=[wt.DWORD,wt.DWORD]
k32.Module32FirstW.argtypes=[wt.HANDLE,ctypes.POINTER(ME)]

out=subprocess.run(['powershell','-NoProfile','-Command',
    "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
    "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | Select-Object -First 1 -ExpandProperty ProcessId"],
    capture_output=True,text=True).stdout.strip()
pid=int(out)
snap=k32.CreateToolhelp32Snapshot(8,pid); me=ME(); me.dwSize=ctypes.sizeof(ME)
k32.Module32FirstW(snap,ctypes.byref(me)); base=ctypes.cast(me.modBaseAddr,ctypes.c_void_p).value
h=k32.OpenProcess(0x0400|0x0010|0x0020|0x0008,False,pid)
n=ctypes.c_size_t()
D=open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw','rb').read()
md=Cs(CS_ARCH_X86,CS_MODE_64)
ins=list(md.disasm(D[0x30f10:0x30f40],base+0x30f10))
orig=b''
for i in ins:
    if i.mnemonic.startswith('call') or i.mnemonic.startswith('j'):
        break
    if len(orig) >= 12:
        break
    orig += bytes(i.bytes)
N=len(orig)
storage=k32.VirtualAllocEx(h,None,8,0x1000|0x2000,0x04)
cave=k32.VirtualAllocEx(h,None,0x100,0x1000|0x2000,0x40)  # RWX
print('pid',pid,'base',hex(base),'storage',hex(storage),'cave',hex(cave),'orig bytes',N,orig.hex())
store = b'\x48\x89\x0c\x25' + struct.pack('<I', storage & 0xffffffff)   # mov [abs32], rcx
ret_addr = base + 0x30f10 + N
jmp_back = b'\x48\xb8' + struct.pack('<Q', ret_addr) + b'\xff\xe0'  # absolute jmp
code = store + orig + jmp_back
k32.WriteProcessMemory(h,ctypes.c_void_p(cave),code,len(code),ctypes.byref(n))
patch = b'\x48\xb8' + struct.pack('<Q', cave) + b'\xff\xe0' + b'\x90'*(N-12)
k32.WriteProcessMemory(h,ctypes.c_void_p(base+0x30f10),patch,N,ctypes.byref(n))
print('hook installed')
open(r'C:\serverside_re\arenalobby\tests\hook_info.txt','w').write('%d %d %d' % (pid, storage, cave))
k32.CloseHandle(h)
