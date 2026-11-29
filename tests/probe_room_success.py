"""Drive match requests against a patched-oracle daemon with a live room."""
import socket, struct, sys, time, glob, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p=struct.pack('<III',56,7801,0)+struct.pack('<QBBH',0,0,0,0)
    p+=struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def connect():
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.5)
    s.sendall(hello())
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    return s,r

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read()

# create the room on the existing patched daemon
s1,_=connect()
body=build([1,1,1],[1,2,3,1,5,6])[4:]
s1.sendall(struct.pack('<HHI',8+len(body),21,len(body))+body)
time.sleep(0.4); s1.close()

for cmd, fmt, vals in [(56,'hqqqhq',[1,2,3,4,5,6]), (88,'hqqqhq',[1,2,3,4,5,6]),
                       (72,'hqqqhc',[1,2,3,4,5]), (64,'hqqqhcq',[1,2,3,4,5,6])]:
    b=logs(); s,r=connect()
    body=struct.pack('<H',cmd)
    for ch,v in zip(fmt[1:],vals):
        if ch=='q': body+=struct.pack('<Q',v)
        elif ch=='i': body+=struct.pack('<I',v)
        elif ch=='h': body+=struct.pack('<H',v)
        elif ch=='c': body+=struct.pack('<B',v)
    s.sendall(struct.pack('<H',2+len(body))+body)
    try: reply=s.recv(4000)
    except socket.timeout: reply=b''
    s.close(); time.sleep(0.3)
    a=logs(); new=a[len(b):] if a.startswith(b) else a
    print('cmd',cmd,'reply',reply.hex())
    for l in new.splitlines():
        if 'ArenaLobbySessionHandler' in l or 'Room' in l or 'match' in l.lower():
            print('   ',l.split('],')[-1][:200])
