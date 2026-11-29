import socket, struct, time, glob, os, sys
PORT=int(sys.argv[1]) if len(sys.argv)>1 else 21600
LOGDIR=r'C:\serverside_re\arenalobby\tests\orig_run\log'
def frag(cmd,payload=b''): return struct.pack('<HHI',8+len(payload),cmd,len(payload))+payload
def log():
    fs=[f for f in glob.glob(os.path.join(LOGDIR,'*.log')) if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read() if fs else ''
def probe(cmd,payload=b''):
    before=log(); s=socket.create_connection(('127.0.0.1',PORT),timeout=3); s.settimeout(0.4)
    s.sendall(frag(1,struct.pack('<II',56,7801)))
    try: hello=s.recv(65536)
    except socket.timeout: hello=b'<none>'
    s.sendall(frag(cmd,payload)); out=b''
    try:
        while True:
            b=s.recv(65536)
            if not b: break
            out+=b
    except socket.timeout: pass
    except ConnectionResetError: out+=b'<reset>'
    s.close(); time.sleep(0.1); after=log(); new=after[len(before):] if after.startswith(before) else after
    lines=[l.split('],',1)[-1] for l in new.splitlines() if 'ArenaLobbySessionHandler' in l]
    print(f'cmd={cmd} hello={hello.hex()} reply={out.hex()} logs={lines}')
for cmd in (2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20):
    probe(cmd)
