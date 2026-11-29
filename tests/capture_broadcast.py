"""Capture ArenaLobby's room-create broadcast on an arena-daemon peer."""
import socket, struct, sys, time, glob, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello(typ, ident=7801):
    p=struct.pack('<III',56,ident,typ)+struct.pack('<QBBH',0,0,0,0)
    p+=struct.pack('<IHIQII',0,0,0,0,0,0)+struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read()

before=logs()
arena=socket.create_connection(('127.0.0.1',21600),timeout=3); arena.settimeout(2.5)
arena.sendall(hello(1))
print('arena hello',arena.recv(100).hex())
game=socket.create_connection(('127.0.0.1',21600),timeout=3); game.settimeout(0.5)
game.sendall(hello(0))
print('game hello',game.recv(100).hex())
time.sleep(0.2)
body=build([1,1,1],[1,2,3,1,5,6])[4:]
game.sendall(struct.pack('<HHI',8+len(body),21,len(body))+body)
time.sleep(0.4)
try:
    data=arena.recv(65536)
    print('BROADCAST',data.hex())
except socket.timeout:
    print('BROADCAST <none>')
arena.close(); game.close(); time.sleep(0.4)
after=logs(); new=after[len(before):] if after.startswith(before) else after
for l in new.splitlines():
    if 'Room' in l or 'arena' in l.lower() or 'CRASH' in l:
        print(l[:220])
