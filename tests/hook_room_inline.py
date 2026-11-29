"""Inline hook: store Room* at sub_30F10 entry with no code cave."""
import ctypes, ctypes.wintypes as wt, subprocess, struct, sys
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.VirtualAllocEx.restype=ctypes.c_void_p
k32.VirtualAllocEx.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_size_t,wt.DWORD,wt.DWORD]
k32.WriteProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
k32.ReadProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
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
h=k32.OpenProcess(0x0400|0x0010|0x0020|0x0008,False,pid); n=ctypes.c_size_t()
storage=k32.VirtualAllocEx(h,None,8,0x1000|0x2000,0x04)
# 10 original bytes are a complete instruction prefix (ends just before a call).
# store rcx (7 bytes) + short jmp +1 (2 bytes) + nop = 10 bytes.
code=b'\x48\x89\x0c\x25'+struct.pack('<I',storage & 0xffffffff)+b'\xeb\x01\x90'
addr=base+0x30f10
old=ctypes.create_string_buffer(10)
k32.ReadProcessMemory(h,ctypes.c_void_p(addr),old,10,ctypes.byref(n))
k32.WriteProcessMemory(h,ctypes.c_void_p(addr),code,10,ctypes.byref(n))
chk=ctypes.create_string_buffer(10)
k32.ReadProcessMemory(h,ctypes.c_void_p(addr),chk,10,ctypes.byref(n))
print('pid',pid,'base',hex(base),'storage',hex(storage))
print('hook %#x: %s -> %s'%(addr,old.raw[:10].hex(),chk.raw[:10].hex()))
open(r'C:\serverside_re\arenalobby\tests\room_storage.txt','w').write(str(storage)+' '+str(pid))
k32.CloseHandle(h)
