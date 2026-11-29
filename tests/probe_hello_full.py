"""Probe the full ArenaLobby hello with daemon type (faction) field."""
import socket, struct, time, glob, os

def hello(id_, typ):
    # format hiiiQcihihiiCcCc;;Cqq; with SetFormat start=2 (skip cmd+version)
    p  = struct.pack('<I', 56)          # i version
    p += struct.pack('<I', id_)         # i daemon-id
    p += struct.pack('<I', typ)         # i daemon type / faction
    p += struct.pack('<Q', 0)           # Q
    p += struct.pack('<B', 0)           # c
    p += struct.pack('<I', 0)           # i
    p += struct.pack('<H', 0)           # h
    p += struct.pack('<I', 0)           # i
    p += struct.pack('<H', 0)           # h
    p += struct.pack('<I', 0)           # i
    p += struct.pack('<I', 0)           # i
    p += struct.pack('<H', 0)           # C count = 0
    p += struct.pack('<H', 0)           # C count = 0
    return struct.pack('<HHI', 8+len(p), 1, len(p)) + p

def probe(id_, typ):
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.4)
    pkt=hello(id_,typ); s.sendall(pkt)
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    s.close(); time.sleep(0.1)
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    lines=open(f,encoding='utf-8',errors='replace').read().splitlines()
    new=[l for l in lines[-10:] if 'ArenaLobbySessionHandler' in l or 'CRASH' in l]
    print('id',id_,'type',typ,'size',len(pkt),'reply',r.hex())
    for l in new: print('   ',l.split('],')[-1])

for ident,typ in [(7801,0),(7801,1),(7802,1),(7802,0)]:
    probe(ident,typ)
