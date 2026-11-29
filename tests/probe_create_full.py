import socket, struct, time, glob, os, sys
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def send(pkt):
    s = socket.create_connection(('127.0.0.1', 21600), timeout=3); s.settimeout(0.4)
    s.sendall(struct.pack('<HHI', 16, 1, 8) + struct.pack('<II', 56, 7801))
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt)
    try: r = s.recv(1000)
    except socket.timeout: r = b''
    s.close(); time.sleep(0.15); return r

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    return open(f,encoding='utf-8',errors='replace').read()

for vals in ([1,2,3,1,5,6],[1,2,3,2,5,6],[1,2,3,0,5,6]):
    b=logs(); pkt=build([1,1,1], vals)
    r=send(pkt); a=logs(); new=a[len(b):] if a.startswith(b) else a
    print('values',vals,'size',len(pkt),'reply',r.hex())
    for l in new.splitlines():
        if 'ArenaLobbySessionHandler' in l or 'CRASH' in l or 'ArenaLobby.cpp' in l:
            print('   ',l.split('],')[-1])
