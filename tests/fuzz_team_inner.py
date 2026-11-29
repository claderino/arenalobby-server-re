import socket, struct, sys, time, glob, os, re
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p=struct.pack('<III',56,7801,0)+struct.pack('<QBBH',0,0,0,0)
    p+=struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def send(values):
    body=build([1,1,1],values)[4:]
    pkt=struct.pack('<HHI',8+len(body),21,len(body))+body
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.1)
    s.sendall(hello())
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt)
    try: s.recv(1000)
    except socket.timeout: pass
    s.close(); time.sleep(0.07)
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    txt=open(f,encoding='utf-8',errors='replace').read()
    m=re.findall(r'team-count:(\d+)|invalid member-count|RoomTask|create room; invalid gameMode|attraction',txt[-2500:])
    return m[-1] if m else '<none>'

for idx in range(6, 19):
    vals=[0]*25; vals[idx]=1
    print('inner values pos',idx,'->',send(vals))
