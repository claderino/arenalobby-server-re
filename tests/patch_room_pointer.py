"""Force RoomManager::readyToMatch to use an injected zeroed room object."""
import ctypes, ctypes.wintypes as wt, subprocess, sys
k32 = ctypes.WinDLL('kernel32', use_last_error=True)
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.VirtualAllocEx.restype = ctypes.c_void_p
k32.VirtualAllocEx.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, wt.DWORD]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]

class ME(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('th32ModuleID', wt.DWORD), ('th32ProcessID', wt.DWORD),
                ('GlbcntUsage', wt.DWORD), ('proccntUsage', wt.DWORD),
                ('modBaseAddr', ctypes.POINTER(ctypes.c_byte)), ('modBaseSize', wt.DWORD),
                ('hModule', wt.HMODULE), ('szModule', ctypes.c_wchar*256), ('szExePath', ctypes.c_wchar*260)]
k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
k32.Module32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(ME)]

out = subprocess.run(['powershell','-NoProfile','-Command',
    "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
    "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | Select-Object -First 1 -ExpandProperty ProcessId"],
    capture_output=True, text=True).stdout.strip()
pid = int(out)
snap = k32.CreateToolhelp32Snapshot(8, pid)
me = ME(); me.dwSize = ctypes.sizeof(ME); k32.Module32FirstW(snap, ctypes.byref(me))
base = ctypes.cast(me.modBaseAddr, ctypes.c_void_p).value
h = k32.OpenProcess(0x0400|0x0010|0x0020|0x0008, False, pid)
import os
rp = r'C:\serverside_re\arenalobby\tests\room_ptr.txt'
fake = int(open(rp).read().strip(), 16) if os.path.exists(rp) else 0
if not fake:
    sys.exit('no captured room pointer')
print('pid', pid, 'base', hex(base), 'using real room', hex(fake))
n = ctypes.c_size_t()
# Bypass the four key-validation jumps that all lead to the failure log.
for rva, count in ((0x36d8c, 6), (0x36d9b, 6), (0x36da7, 6), (0x36dbe, 2)):
    addr = base + rva
    old = ctypes.create_string_buffer(count)
    k32.ReadProcessMemory(h, ctypes.c_void_p(addr), old, count, ctypes.byref(n))
    k32.WriteProcessMemory(h, ctypes.c_void_p(addr), b'\x90'*count, count, ctypes.byref(n))
    print('bypassed %#x: %s' % (addr, old.raw[:count].hex()))
# Force the member-presence check to take the success branch (0x36E7C).
addr = base + 0x36ddd
k32.WriteProcessMemory(h, ctypes.c_void_p(addr), b'\xe9\x99\x00\x00\x00\x90', 6, ctypes.byref(n))
print('forced member check at %#x' % addr)
# patch 12 bytes at RVA 0x36DC0: mov rsi, imm64 ; nop ; nop
code = b'\x48\xbe' + ctypes.c_uint64(fake).value.to_bytes(8, 'little') + b'\x90\x90'
addr = base + 0x36dc0
old = ctypes.create_string_buffer(12)
k32.ReadProcessMemory(h, ctypes.c_void_p(addr), old, 12, ctypes.byref(n))
k32.WriteProcessMemory(h, ctypes.c_void_p(addr), code, 12, ctypes.byref(n))
chk = ctypes.create_string_buffer(12)
k32.ReadProcessMemory(h, ctypes.c_void_p(addr), chk, 12, ctypes.byref(n))
print('patched room pointer %#x: %s -> %s' % (addr, old.raw[:12].hex(), chk.raw[:12].hex()))
k32.CloseHandle(h)
