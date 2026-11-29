"""Probe the original's ping command on the private test port (auto-restarts after crashes)."""
import socket, struct, time, glob, os, subprocess, sys

D = r'C:\serverside_re\arenalobby\tests\orig_run'
LOGDIR = D + r'\log'
START = r'C:\serverside_re\arenalobby\tests\start_orig_test.ps1'

def frag(cmd, payload):
    return struct.pack('<HHI', 8 + len(payload), cmd, len(payload)) + payload

def logtxt():
    fs = [f for f in glob.glob(LOGDIR + r'\*.log') if 'matching' not in f]
    return open(max(fs, key=os.path.getmtime), encoding='utf-8', errors='replace').read() if fs else ''

def restart():
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', START],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.4)

candidates = [
    ('u32count', struct.pack('<I', 1)),
    ('h_i_i', struct.pack('<HII', 0, 7801, 1)),
    ('c_i_i', struct.pack('<BII', 0, 7801, 1)),
    ('i_i_i', struct.pack('<III', 0, 7801, 1)),
    ('h_i', struct.pack('<HI', 0, 7801)),
    ('i_i', struct.pack('<II', 0, 7801)),
    ('h_h_i_i', struct.pack('<HHII', 0, 7801, 1, 0)),
    ('s_i', struct.pack('<H', 3) + b'abc\x00'),
]
for name, body in candidates:
    restart()
    before = logtxt()
    try:
        s = socket.create_connection(('127.0.0.1', 21600), timeout=3)
        s.settimeout(0.4)
        s.sendall(frag(1, struct.pack('<II', 56, 7801)))
        try: s.recv(1000)
        except socket.timeout: pass
        s.sendall(frag(4, body))
        out = b''
        try:
            while True:
                b = s.recv(1000)
                if not b: break
                out += b
        except socket.timeout: pass
        s.close()
    except Exception as e:
        out = repr(e).encode()
    time.sleep(0.2)
    after = logtxt()
    new = after[len(before):] if after.startswith(before) else after
    interesting = [l for l in new.splitlines()
                   if 'ArenaLobbySessionHandler' in l or 'ping received' in l or 'CRASH' in l]
    print('%s body=%s reply=%s' % (name, body.hex(), out.hex() if isinstance(out, bytes) else out))
    for l in interesting[:4]:
        print('   ', l)
