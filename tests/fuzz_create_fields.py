"""Locate the attraction/gameMode bytes in create-room (cmd 21) by single-byte fuzzing."""
import socket, struct, time, glob, os, re
exec(open(r'C:\serverside_re\arenalobby\tests\probe_create_room.py').read().split('for vals in')[0])

def send(pkt):
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.15)
    s.sendall(struct.pack('<HHI',16,1,8)+struct.pack('<II',56,7801))
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt)
    try: s.recv(1000)
    except socket.timeout: pass
    s.close(); time.sleep(0.06)

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    return open(f,encoding='utf-8',errors='replace').read()

base=build(21,[1,2,0,1,0,0])
pat=re.compile(r'cannot create room; invalid attraction, session:0x[0-9a-f]+, requesterPcDbId:0x[0-9a-f]+, attraction:(\d+)')
for idx in range(2, min(len(base),60)):
    pkt=bytearray(base); pkt[idx]=2
    before=logs(); send(bytes(pkt)); after=logs()
    m=pat.findall(after[len(before):]) if after.startswith(before) else []
    if m and m[-1] != '0':
        print('offset',idx,'attraction',m[-1])
