"""Fuzz the fragmented CreateRoom payload to locate attraction/gameMode fields."""
import socket, struct, time, glob, os, re, sys
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p = struct.pack('<III', 56, 7801, 0)
    p += struct.pack('<QBBH', 0, 0, 0, 0)
    p += struct.pack('<IHIQII', 0, 0, 0, 0, 0, 0)
    p += struct.pack('<HH', 0, 0)
    return struct.pack('<HHI', 8+len(p), 1, len(p)) + p

def frag(payload):
    return struct.pack('<HHI', 8+len(payload), 21, len(payload)) + payload

def send(payload):
    s = socket.create_connection(('127.0.0.1',21600), timeout=3); s.settimeout(0.15)
    s.sendall(hello())
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(frag(payload))
    try: s.recv(1000)
    except socket.timeout: pass
    s.close(); time.sleep(0.05)

def tail():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    return open(f,encoding='utf-8',errors='replace').read()

base = build([1,1,1], [1,2,3,1,5,6])[4:]
pat = re.compile(r'cannot create room; invalid attraction, session:0x[0-9a-f]+, requesterPcDbId:0x[0-9a-f]+, attraction:(\d+)')
for val in (1, 2):
    hits=[]
    for idx in range(len(base)):
        b=bytearray(base); b[idx]=val
        before=tail(); send(bytes(b)); after=tail()
        m=pat.findall(after[len(before):]) if after.startswith(before) else []
        if m and int(m[-1])>0:
            hits.append((idx,int(m[-1])))
    print('value',val,'attraction hits',hits[:30])
