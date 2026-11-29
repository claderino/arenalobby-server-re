"""Probe ArenaLobby hello format (u16 version + u16 id) on private test port."""
import socket, struct, sys, time, glob, os

HOST = '127.0.0.1'
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600
LOGDIR = r'C:\serverside_re\arenalobby\tests\orig_run\log'

def frag(cmd, payload, flag=None):
    if flag is None: flag = len(payload)
    return struct.pack('<HHI', 8 + len(payload), cmd, flag) + payload

def logtail():
    fs = [f for f in glob.glob(os.path.join(LOGDIR, '*.log')) if 'matching' not in f]
    if not fs: return ''
    f = max(fs, key=os.path.getmtime)
    return open(f, encoding='utf-8', errors='replace').read()

def probe(name, payload, wait=0.6):
    data = frag(1, payload)
    before = logtail()
    s = socket.create_connection((HOST, PORT), timeout=3)
    s.settimeout(wait)
    try:
        s.sendall(data)
        out = b''
        try:
            while True:
                b = s.recv(65536)
                if not b: break
                out += b
        except socket.timeout: pass
        except ConnectionResetError: out += b'<reset>'
    finally:
        s.close()
    time.sleep(0.15)
    after = logtail()
    new = after[len(before):] if after.startswith(before) else after
    print(f'--- {name}: {data.hex()} recv={out.hex()}')
    for line in new.splitlines():
        if 'arena-lobby' in line or 'error' in line or 'session' in line.lower():
            print('   ' + line)
    return out

for version in (56, 560, 1, 6, 0):
    for ident in (1, 7801, 0):
        probe(f'v{version}_id{ident}', struct.pack('<HH', version, ident))
