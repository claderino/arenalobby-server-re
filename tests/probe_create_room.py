"""Probe create-room (cmd 21) with the decompiled format string."""
import socket, struct, time, glob, os
FMT = 'hqqQcQQCCoqqqqhQQiiccccccsqqbCQi;;;'
SZ = {'c':1,'Q':8,'h':2,'i':4,'q':8,'o':16,'s':0,'b':0,'C':2,'E':2}

def build(cmd, values, counts=(0,0,0)):
    out = struct.pack('<H', cmd)
    ci = 0
    skip_depth = 0
    for ch in FMT[1:]:
        if ch == 'C':
            out += struct.pack('<H', counts[ci] if ci < len(counts) else 0)
            ci += 1
            continue
        if ch == ';':
            continue
        if ch in ('s','b'):   # counted string/bytes: write zero count
            out += struct.pack('<H', 0)
            continue
        n = SZ.get(ch,4)
        v = values.pop(0) if values else 0
        if ch in ('c',): out += struct.pack('<B', v & 0xff)
        elif ch == 'h': out += struct.pack('<H', v & 0xffff)
        elif ch == 'i': out += struct.pack('<I', v & 0xffffffff)
        elif ch in ('q','Q'): out += struct.pack('<Q', v)
        else: out += bytes(n)
    return struct.pack('<H', 2+len(out)) + out

def probe(vals):
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.5)
    s.sendall(struct.pack('<HHI',16,1,8)+struct.pack('<II',56,7801))
    try: s.recv(1000)
    except socket.timeout: pass
    pkt=build(21,list(vals)); s.sendall(pkt)
    out=b''
    try:
        while True:
            b=s.recv(1000)
            if not b: break
            out+=b
    except socket.timeout: pass
    s.close(); time.sleep(0.1)
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    lines=[l for l in open(f,encoding='utf-8',errors='replace').read().splitlines()[-12:] if 'ArenaLobbySessionHandler' in l or 'CRASH' in l]
    print('vals',vals,'size',len(pkt),'reply',out.hex())
    for l in lines[-3:]: print('   ',l.split('],')[-1])

for vals in [(1,2,0,1,0,0),(1,2,0,2,0,0),(1,2,0,0,0,0),(1,2,0,4,0,0)]:
    probe(vals)
