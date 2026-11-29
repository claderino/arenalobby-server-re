"""Differential check: full hello + synthesized fragmented CreateRoom request."""
import socket, struct, sys, time, glob, os
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import build
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600
LOGDIR = sys.argv[2] if len(sys.argv) > 2 else r'C:\serverside_re\arenalobby\tests\our_run\log'

def hello():
    p = struct.pack('<III', 56, 7801, 0)
    p += struct.pack('<QBBH', 0, 0, 0, 0)
    p += struct.pack('<IHIQII', 0, 0, 0, 0, 0, 0)
    p += struct.pack('<HH', 0, 0)
    return struct.pack('<HHI', 8+len(p), 1, len(p)) + p

def logs():
    fs = [f for f in glob.glob(LOGDIR + r'\*.log') if 'matching' not in f]
    return open(max(fs, key=os.path.getmtime), encoding='utf-8', errors='replace').read()

before = logs()
body = build([1, 1, 1], [1, 2, 3, 1, 5, 6])[4:]
frag = struct.pack('<HHI', 8+len(body), 21, len(body)) + body
s = socket.create_connection(('127.0.0.1', PORT), timeout=3); s.settimeout(0.5)
s.sendall(hello())
print('hello reply ', s.recv(100).hex())
time.sleep(0.2)
s.sendall(frag)
try: print('create reply', s.recv(1000).hex())
except socket.timeout: print('create reply <none>')
s.close(); time.sleep(0.4)
after = logs()
new = after[len(before):] if after.startswith(before) else after
lines = [l.split('],')[-1] for l in new.splitlines() if 'ArenaLobbySessionHandler.cpp,988' in l]
print('create log   ', lines[-1] if lines else '<none>')
