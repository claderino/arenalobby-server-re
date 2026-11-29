import socket, struct, time, glob, os
D=r'C:\serverside_re\arenalobby\tests\orig_run'
def frag(cmd,payload): return struct.pack('<HHI',8+len(payload),cmd,len(payload))+payload
def probe(ident, typ, extra=b''):
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.4)
    p=struct.pack('<II',56,ident)+struct.pack('<I',typ)+extra
    s.sendall(frag(1,p))
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    s.close(); time.sleep(0.1)
    fs=[f for f in glob.glob(D+r'\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    lines=open(f,encoding='utf-8',errors='replace').read().splitlines()
    new=[l for l in lines[-12:] if 'ArenaLobbySessionHandler' in l]
    print('id',ident,'type',typ,'reply',r.hex(),'logs',[l.split('],')[-1] for l in new])
for ident,typ in [(7801,0),(7801,1),(7802,0),(7802,1),(7801,2)]:
    probe(ident,typ)
