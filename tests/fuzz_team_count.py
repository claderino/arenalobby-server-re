import socket, struct, sys, time, glob, os, re
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p=struct.pack('<III',56,7801,0)+struct.pack('<QBBH',0,0,0,0)
    p+=struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def send(counts, values):
    body=build(counts,values)[4:]
    pkt=struct.pack('<HHI',8+len(body),21,len(body))+body
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.12)
    s.sendall(hello())
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt)
    try: s.recv(1000)
    except socket.timeout: pass
    s.close(); time.sleep(0.08)
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    txt=open(f,encoding='utf-8',errors='replace').read()
    m=re.findall(r'(cannot create room; invalid team count, session:0x[0-9a-f]+, team-count:(\d+)|cannot create room; invalid member|RoomTask|create room)',txt[-3000:])
    return m[-1][0] if m else '<none>'

for i in range(6):
    vals=[0]*6; vals[i]=1
    print('values pos',i,'->',send([1,1,1],vals))
for i in range(3):
    counts=[0,0,0]; counts[i]=1
    print('counts pos',i,'->',send(counts,[1]*6))
