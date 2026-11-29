"""Probe the original's authenticated commands (one fresh private daemon per candidate)."""
import socket, struct, time, glob, os, subprocess

D = r'C:\serverside_re\arenalobby\tests\orig_run'
LOGDIR = D + r'\log'
START = r'C:\serverside_re\arenalobby\tests\start_orig_test.ps1'

def frag(cmd, payload):
    return struct.pack('<HHI', 8 + len(payload), cmd, len(payload)) + payload

def kill_test():
    subprocess.run(['powershell', '-NoProfile', '-Command',
                    "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
                    "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | "
                    "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def start():
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', START],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.6)

def logfiles():
    return [f for f in glob.glob(LOGDIR + r'\*.log') if 'matching' not in f]

candidates = [
    ('u32count', 4, struct.pack('<I', 1)),
    ('h_i_i', 4, struct.pack('<HII', 0, 7801, 1)),
    ('c_i_i', 4, struct.pack('<BII', 0, 7801, 1)),
    ('i_i_i', 4, struct.pack('<III', 0, 7801, 1)),
    ('h_i', 4, struct.pack('<HI', 0, 7801)),
    ('i_i', 4, struct.pack('<II', 0, 7801)),
    ('h_h_i_i', 4, struct.pack('<HHII', 0, 7801, 1, 0)),
    ('empty4', 4, b''),
    ('empty5', 5, b''),
    ('empty6', 6, b''),
    ('empty7', 7, b''),
]
for name, cmd, body in candidates:
    kill_test(); start()
    before = {f: os.path.getsize(f) for f in logfiles()}
    try:
        s = socket.create_connection(('127.0.0.1', 21600), timeout=3)
        s.settimeout(0.5)
        s.sendall(frag(1, struct.pack('<II', 56, 7801)))
        try: s.recv(1000)
        except socket.timeout: pass
        s.sendall(frag(cmd, body))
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
    time.sleep(0.3)
    interesting = []
    for f in logfiles():
        off = before.get(f, 0)
        with open(f, encoding='utf-8', errors='replace') as fh:
            fh.seek(off)
            for line in fh:
                if ('ArenaLobbySessionHandler' in line or 'ping received' in line
                        or 'CRASH' in line):
                    interesting.append(line.strip().split('],')[-1])
    print('%s cmd=%d body=%s reply=%s' % (name, cmd, body.hex(), out.hex() if isinstance(out, bytes) else out))
    for l in interesting[:5]:
        print('   ', l)
kill_test()
