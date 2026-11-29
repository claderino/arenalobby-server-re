"""Locate the real Room object in the private oracle's memory after room creation."""
import ctypes, ctypes.wintypes as wt, subprocess, sys, struct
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

out=subprocess.run(['powershell','-NoProfile','-Command',
    "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
    "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | Select-Object -First 1 -ExpandProperty ProcessId"],
    capture_output=True,text=True).stdout.strip()
pid=int(out); h=k32.OpenProcess(0x0400|0x0010,False,pid)
addr=0; hits=[]; mbi=MBI(); n=ctypes.c_size_t()
MAX=(1<<63)-1
while addr < MAX:
    if not k32.VirtualQueryEx(h,ctypes.c_void_p(addr),ctypes.byref(mbi),ctypes.sizeof(mbi)): break
    b=mbi.BaseAddress or 0; sz=mbi.RegionSize
    if mbi.State==0x1000 and sz and sz < 0x4000000:
        buf=ctypes.create_string_buffer(sz)
        if k32.ReadProcessMemory(h,ctypes.c_void_p(b),buf,sz,ctypes.byref(n)) and n.value==sz:
            data=buf.raw
            pos=0
            while True:
                pos=data.find(struct.pack('<Q',1),pos)
                if pos<0: break
                if pos+0x60 < len(data):
                    try:
                        band=struct.unpack_from('<I',data,pos+0x18)[0]
                        mode=struct.unpack_from('<I',data,pos+0x4c)[0]
                        attr=data[pos+0x41]; spec=data[pos+0x43]
                        reserve=struct.unpack_from('<Q',data,pos+0x58)[0]
                        team=struct.unpack_from('<I',data,pos+0x60)[0]
                        if band==0 and mode==0 and attr==0 and spec==1 and reserve==0 and 0<=team<=10:
                            hits.append((b+pos,band,mode,attr,spec,team))
                    except Exception: pass
                pos+=1
    addr=b+sz
print('pid',pid,'hits',len(hits))
for x in hits[:20]: print(hex(x[0]),'band',x[1],'mode',x[2],'attr',x[3],'spec',x[4],'team',x[5])


