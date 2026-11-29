"""Scan candidate commands for the ping handler (private test port only)."""
import socket, struct, time, glob, os, subprocess

D = r'C:\serverside_re\arenalobby\tests\orig_run'
LOGDIR = D + r'\log'
START = r'C:\serverside_re\arenalobby\tests\start_orig_test.ps1'

def restart():
    subprocess.run(['powershell', '-NoProfile', '-Command',
                    "Get-CimInstance Win32_Process -Filter \"name='ArenaLobby.exe'\" | "
                    "Where-Object {$_.ExecutablePath -like '*serverside_re*'} | "
                    "ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', START],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.5)

def logsize():
    fs = [f for f in glob.glob(LOGDIR + r'\*.log') if 'matching' not in f]
    return {f: os.path.getsize(f) for f in fs}

def tail():
    out = []
    for f, off in logsize().items():
        with open(f, encoding='utf-8', errors='replace') as fh:
            fh.seek(off)
            out.extend(l.strip() for l in fh)
    return out

def probe(cmd):
    s = socket.create_connection(('127.0.0.1', 21600), timeout=3)
    s.settimeout(0.3)
    s.sendall(struct.pack('<HHI', 16, 1, 8) + struct.pack('<II', 56, 7801))
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(struct.pack('<HHQ', 12, cmd, 1))
    out = b''
    try:
        while True:
            b = s.recv(1000)
            if not b: break
            out += b
    except socket.timeout: pass
    s.close()
    return out

for cmd in range(8, 121):
    restart()
    s = socket.create_connection(('127.0.0.1', 21600), timeout=3)
    s.settimeout(0.3)
    s.sendall(struct.pack('<HHI', 16, 1, 8) + struct.pack('<II', 56, 7801))
    try: s.recv(1000)
    except socket.timeout: pass
    before = logsize()
    s.sendall(struct.pack('<HHQ', 12, cmd, 1))
    out = b''
    try:
        while True:
            b = s.recv(1000)
            if not b: break
            out += b
    except socket.timeout: pass
    s.close()
    time.sleep(0.15)
    lines = []
    for f, off in before.items():
        with open(f, encoding='utf-8', errors='replace') as fh:
            fh.seek(off)
            lines.extend(l.strip() for l in fh)
    hit = [l for l in lines if 'ping received' in l or 'ArenaLobbySessionHandler.cpp,2130' in l]
    if hit or out:
        print('cmd', cmd, 'reply', out.hex(), 'hit', hit[:2])
restart()
