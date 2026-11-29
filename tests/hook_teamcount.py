"""Store the team-count value computed by Room::CreateRoom into allocated memory."""
import ctypes, ctypes.wintypes as wt, subprocess, struct
k32=ctypes.WinDLL('kernel32',use_last_error=True)
k32.OpenProcess.restype=wt.HANDLE
k32.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
k32.VirtualAllocEx.restype=ctypes.c_void_p
k32.VirtualAllocEx.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_size_t,wt.DWORD,wt.DWORD]
k32.WriteProcessMemory.argtypes=[wt.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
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
# mov dword ptr [abs32], r8d
code=b'\x89\x04\x25'+struct.pack('<I',storage & 0xffffffff)
addr=base+0x2bb11
k32.WriteProcessMemory(h,ctypes.c_void_p(addr),code,6,ctypes.byref(n))
print('pid',pid,'base',hex(base),'team storage',hex(storage),'hooked',hex(addr))
open(r'C:\serverside_re\arenalobby\tests\team_storage.txt','w').write(str(storage)+' '+str(pid))
k32.CloseHandle(h)
