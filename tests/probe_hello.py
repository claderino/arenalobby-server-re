"""Probe ArenaLobby session hello format on the private test port."""
import socket, struct, sys, time, glob, os

HOST = '127.0.0.1'
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600
LOGDIR = r'C:\serverside_re\arenalobby\tests\orig_run\log'

def frag(cmd, payload, flag=None):
    if flag is None: flag = len(payload)  # FIRST single-fragment
    size = 8 + len(payload)
    return struct.pack('<HHI', size, cmd, flag) + payload

def tail(n=12):
    fs = [f for f in glob.glob(os.path.join(LOGDIR, '*.log')) if 'matching' not in f]
    f = max(fs, key=os.path.getmtime)
    lines = open(f, encoding='utf-8', errors='replace').read().splitlines()
    return '\n'.join(lines[-n:])

def probe(name, data, wait=0.5):
    s = socket.create_connection((HOST, PORT), timeout=3)
    s.settimeout(wait)
    before = tail(0)
    try:
        s.sendall(data)
        out = b''
        try:
            while True:
                b = s.recv(65536)
                if not b: break
                out += b
        except socket.timeout: pass
    finally:
        s.close()
    after = tail(20)
    new = after[len(before):] if after.startswith(before) else after
    print(f'--- {name}: {data.hex()} recv={out.hex()}')
    for line in new.splitlines():
        if 'ArenaLobbySessionHandler' in line or 'Packet' in line or 'error' in line:
            print('   LOG ' + line)

candidates = [
    ('empty_payload', b''),
    ('u32_1', struct.pack('<I', 1)),
    ('u32_0', struct.pack('<I', 0)),
    ('u16_1', struct.pack('<H', 1)),
    ('2xu32', struct.pack('<II', 0, 1)),
    ('u32_1_u32_7801', struct.pack('<II', 1, 7801)),
    ('u8_1', struct.pack('<B', 1)),
    ('u16_54_u32_20001', struct.pack('<HI', 54, 20001)),
    ('str_7801', b'7801\x00'),
    ('c2_1_7801', struct.pack('<BB', 1, 0x79)),
    ('u32_7801', struct.pack('<I', 7801)),
    ('u64_1', struct.pack('<Q', 1)),
]
for name, payload in candidates:
    probe(name, frag(1, payload))
