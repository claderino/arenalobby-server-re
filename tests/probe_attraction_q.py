"""Test the decoded slot hypothesis: attraction/gameMode live in high bytes of the first q."""
import socket, struct, sys, time, glob, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p = struct.pack('<III',56,7801,0) + struct.pack('<QBBH',0,0,0,0)
    p += struct.pack('<IHIQII',0,0,0,0,0,0) + struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p)) + p

def probe(q0):
    body = build([1,1,1], [q0,2,3,1,5,6])[4:]
    pkt = struct.pack('<HHI',8+len(body),21,len(body)) + body
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.2)
    s.sendall(hello());
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt)
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    s.close(); time.sleep(0.12)
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    lines=[l for l in open(f,encoding='utf-8',errors='replace').read().splitlines()[-8:] if 'cannot create room' in l]
    print('q0=%#x reply=%s' % (q0, r.hex()))
    for l in lines: print('   ',l.split('],')[-1])

for q0 in [1<<56, 2<<56, (1<<56)|(1<<48), (2<<56)|(2<<48), (1<<8), 0x0100000000000001]:
    probe(q0)
