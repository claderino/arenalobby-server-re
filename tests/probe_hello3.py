"""Probe ArenaLobby hello: version is u32=56; find daemon type/id fields."""
import socket, struct, sys, time, glob, os

HOST='127.0.0.1'; PORT=int(sys.argv[1]) if len(sys.argv)>1 else 21600
LOGDIR=r'C:\serverside_re\arenalobby\tests\orig_run\log'
def frag(cmd,payload): return struct.pack('<HHI',8+len(payload),cmd,len(payload))+payload
def logtxt():
    fs=[f for f in glob.glob(os.path.join(LOGDIR,'*.log')) if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read() if fs else ''
def probe(name,payload,wait=0.5):
    before=logtxt(); data=frag(1,payload)
    s=socket.create_connection((HOST,PORT),timeout=3); s.settimeout(wait)
    try:
        s.sendall(data); out=b''
        try:
            while True:
                b=s.recv(65536)
                if not b: break
                out+=b
        except socket.timeout: pass
    finally: s.close()
    time.sleep(0.1); after=logtxt(); new=after[len(before):] if after.startswith(before) else after
    print(f'--- {name}: {data.hex()} recv={out.hex()}')
    for l in new.splitlines():
        if 'ArenaLobbySessionHandler' in l or 'PacketBuffer.cpp' in l: print('   '+l)

v=struct.pack('<I',56)
cases={
 'ver_only': v,
 'ver_u32id7801': v+struct.pack('<I',7801),
 'ver_u64id7801': v+struct.pack('<Q',7801),
 'ver_u16id7801': v+struct.pack('<H',7801),
 'ver_u16type_u16id': v+struct.pack('<HH',1,7801),
 'ver_u32type_u32id': v+struct.pack('<II',1,7801),
 'ver_u16type_u64id': v+struct.pack('<HQ',1,7801),
 'ver_u8type_u64id': v+struct.pack('<BQ',1,7801),
 'ver_u32id_u16type': v+struct.pack('<IH',7801,1),
 'ver_u64id_u16type': v+struct.pack('<QH',7801,1),
 'ver_u16id_u64id': v+struct.pack('<HQ',7801,7801),
 'ver_s_id': v+struct.pack('<H',3)+b'7801\x00',
 'ver_2u32_7801_1': v+struct.pack('<II',7801,1),
 'ver_2u32_1_7801': v+struct.pack('<II',1,7801),
}
for n,p in cases.items(): probe(n,p)
