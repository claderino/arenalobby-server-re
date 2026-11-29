"""Patch the CreateRoom attraction validation in a PRIVATE ArenaLobby process only."""
import ctypes, ctypes.wintypes as wt, subprocess, sys

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010
PROCESS_VM_WRITE = 0x0020
PROCESS_VM_OPERATION = 0x0008
TH32CS_SNAPMODULE = 0x00000008
k32 = ctypes.WinDLL('kernel32', use_last_error=True)

class MODULEENTRY32W(ctypes.Structure):
    _fields_ = [('dwSize', wt.DWORD), ('th32ModuleID', wt.DWORD), ('th32ProcessID', wt.DWORD),
                ('GlbcntUsage', wt.DWORD), ('proccntUsage', wt.DWORD),
                ('modBaseAddr', ctypes.POINTER(ctypes.c_byte)), ('modBaseSize', wt.DWORD),
                ('hModule', wt.HMODULE), ('szModule', ctypes.c_wchar*256),
                ('szExePath', ctypes.c_wchar*260)]

k32.CreateToolhelp32Snapshot.restype = wt.HANDLE
k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
k32.Module32FirstW.argtypes = [wt.HANDLE, ctypes.POINTER(MODULEENTRY32W)]
k32.Module32NextW.argtypes = [wt.HANDLE, ctypes.POINTER(MODULEENTRY32W)]
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]

def find_pid():
    out = subprocess.run(['tasklist','/FI','IMAGENAME eq ArenaLobby.exe','/FO','CSV','/NH'],
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if 'ArenaLobby.exe' in line and 'serverside_re' in line:
            return int(line.split('","')[1])
    return None

def base_of(pid):
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPMODULE, pid)
    me = MODULEENTRY32W(); me.dwSize = ctypes.sizeof(MODULEENTRY32W)
    ok = k32.Module32FirstW(snap, ctypes.byref(me))
    while ok:
        if me.szModule.lower() == 'arenalobby.exe':
            k32.CloseHandle(snap)
            return ctypes.cast(me.modBaseAddr, ctypes.c_void_p).value
        ok = k32.Module32NextW(snap, ctypes.byref(me))
    k32.CloseHandle(snap)
    return None

if len(sys.argv) > 1:
    pid = int(sys.argv[1])
else:
    out = subprocess.run(['powershell','-NoProfile','-Command',
        "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
        "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | "
        "Select-Object -First 1 -ExpandProperty ProcessId"],
        capture_output=True, text=True).stdout.strip()
    pid = int(out) if out.isdigit() else None
if not pid:
    sys.exit('no private ArenaLobby process')
base = base_of(pid)
print('private pid', pid, 'base', hex(base))
h = k32.OpenProcess(PROCESS_QUERY_INFORMATION|PROCESS_VM_READ|PROCESS_VM_WRITE|PROCESS_VM_OPERATION, False, pid)
if not h:
    sys.exit('OpenProcess failed %d' % ctypes.get_last_error())

# NOP the attraction-validity branch, the attraction==1 branch, and the
# gameMode<1 failure jump; keep the `jl 0xbf6b` that enters the success path.
for rva, count in ((0xbeb7, 6), (0xbec0, 2), (0xbec9, 2), (0x2bb14, 6)):
    addr = base + rva
    old = ctypes.create_string_buffer(count)
    n = ctypes.c_size_t()
    k32.ReadProcessMemory(h, ctypes.c_void_p(addr), old, count, ctypes.byref(n))
    new = b'\x90' * count
    k32.WriteProcessMemory(h, ctypes.c_void_p(addr), new, count, ctypes.byref(n))
    chk = ctypes.create_string_buffer(count)
    k32.ReadProcessMemory(h, ctypes.c_void_p(addr), chk, count, ctypes.byref(n))
    print('patched %#x (%d bytes): %s -> %s' % (addr, count, old.raw[:count].hex(), chk.raw[:count].hex()))
# Force the task dispatcher (sub_8DA0) to take the attraction=1 queue branch.
addr = base + 0x8dad
old = ctypes.create_string_buffer(2); n = ctypes.c_size_t()
k32.ReadProcessMemory(h, ctypes.c_void_p(addr), old, 2, ctypes.byref(n))
k32.WriteProcessMemory(h, ctypes.c_void_p(addr), b'\xeb\x5b', 2, ctypes.byref(n))
chk = ctypes.create_string_buffer(2)
k32.ReadProcessMemory(h, ctypes.c_void_p(addr), chk, 2, ctypes.byref(n))
print('patched dispatcher %#x: %s -> %s' % (addr, old.raw[:2].hex(), chk.raw[:2].hex()))
k32.CloseHandle(h)
