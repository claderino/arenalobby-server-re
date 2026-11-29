"""Drive the patched private ArenaLobby CreateRoom success path."""
import socket, struct, sys, time, glob, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build

def hello():
    p = struct.pack('<III',56,7801,0) + struct.pack('<QBBH',0,0,0,0)
    p += struct.pack('<IHIQII',0,0,0,0,0,0) + struct.pack('<HH',0,0)
    return struct.pack('<HHI',8+len(p),1,len(p)) + p

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read()

before = logs()
body = build([1,1,1], [1,2,3,1,5,6])[4:]
frag = struct.pack('<HHI',8+len(body),21,len(body)) + body
s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.8)
s.sendall(hello()); print('hello reply',s.recv(100).hex())
time.sleep(0.2); s.sendall(frag)
try:
    while True:
        d=s.recv(4000)
        if not d: break
        print('create wire',d.hex())
except socket.timeout: print('create reply <none>')
s.close(); time.sleep(0.5)
after=logs(); new=after[len(before):] if after.startswith(before) else after
for l in new.splitlines():
    if any(k in l for k in ['ArenaLobbySessionHandler','Room','arena','create','CRASH']):
        print(l)
