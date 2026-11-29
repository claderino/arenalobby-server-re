"""Send format-correct matchmaking requests to the original private daemon."""
import socket, struct, time, glob, os, subprocess

D = r'C:\serverside_re\arenalobby\tests\orig_run'
LOGDIR = D + r'\log'
START = r'C:\serverside_re\arenalobby\tests\start_orig_test.ps1'
SIZES = {'c':1,'Q':8,'h':2,'E':2,'U':2,'C':2,'u':2,'i':4,'d':4,'f':4,'q':8,'o':16}

def restart():
    subprocess.run(['powershell','-NoProfile','-Command',
        "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
        "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | "
        "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',START],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.4)

def build(cmd, fmt, values=None):
    # fmt includes the leading h (command); values are ints per field after it.
    body = struct.pack('<H', cmd)
    chars = fmt[1:]
    vals = values or [0]*len(chars)
    for ch, v in zip(chars, vals):
        n = SIZES.get(ch, 4)
        if ch in ('c','Q'): body += struct.pack('<B', v & 0xff)
        elif ch in ('h','E','U','C','u'): body += struct.pack('<H', v & 0xffff)
        elif ch in ('i','d','f'): body += struct.pack('<I', v & 0xffffffff)
        elif ch == 'q': body += struct.pack('<Q', v)
        else: body += bytes(n)
    return struct.pack('<H', 2+len(body)) + body

def logtail(before):
    out=[]
    for f,n in before.items():
        with open(f,encoding='utf-8',errors='replace') as fh:
            fh.seek(n); out.extend(l.strip() for l in fh)
    return out

def snap():
    fs=[f for f in glob.glob(LOGDIR+r'\*.log') if 'matching' not in f]
    return {f:os.path.getsize(f) for f in fs}

cases=[(56,'hqqqhq'),(60,'hqqqh'),(64,'hqqqhcq'),(68,'hqqqh'),(72,'hqqqhc'),
       (76,'hqqqh'),(83,'hqqqhQ'),(88,'hqqqhq'),(91,'hqqqhq'),(102,'hqiqq'),(104,'hqiqq')]
for cmd,fmt in cases:
    restart(); before=snap()
    try:
        s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.5)
        s.sendall(struct.pack('<HHI',16,1,8)+struct.pack('<II',56,7801))
        try: s.recv(1000)
        except socket.timeout: pass
        pkt=build(cmd,fmt,[1,2,3,4,5,6])
        s.sendall(pkt); out=b''
        try:
            while True:
                b=s.recv(1000)
                if not b: break
                out+=b
        except socket.timeout: pass
        s.close()
    except Exception as e:
        out=repr(e).encode()
    time.sleep(0.2)
    lines=[l for l in logtail(before) if 'ArenaLobbySessionHandler' in l or 'CRASH' in l]
    print('cmd=%d fmt=%s pkt=%s reply=%s' % (cmd,fmt,pkt.hex(),out.hex() if isinstance(out,bytes) else out))
    for l in lines[:4]: print('   ',l)
restart()
