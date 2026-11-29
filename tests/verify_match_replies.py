"""Differential check: matchmaking replies captured from the original vs our daemon."""
import socket, struct, sys
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600
EXPECTED = {
 56: '16003a00020000000000000003000000000000005100',
 60: '16003e00020000000000000003000000000000005a00',
 64: '16004200020000000000000003000000000000005d00',
 68: '16004600020000000000000003000000000000007600',
 72: '16004a00020000000000000003000000000000008400',
 76: '16004e00020000000000000003000000000000008a00',
 88: '1e005a000200000000000000030000000000000005000000000000009800',
 91: '1e005d000200000000000000030000000000000005000000000000009c00',
 110:'0c006f000700000000000000',
}
PKTS = {
 56: struct.pack('<HH',38,56)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4)+struct.pack('<Q',5),
 60: struct.pack('<HH',30,60)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4),
 64: struct.pack('<HH',39,64)+struct.pack('<QQQ',1,2,3)+struct.pack('<HB',4,5)+struct.pack('<Q',6),
 68: struct.pack('<HH',30,68)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4),
 72: struct.pack('<HH',31,72)+struct.pack('<QQQ',1,2,3)+struct.pack('<HB',4,5),
 76: struct.pack('<HH',30,76)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4),
 88: struct.pack('<HH',38,88)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4)+struct.pack('<Q',5),
 91: struct.pack('<HH',38,91)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',4)+struct.pack('<Q',5),
 110:struct.pack('<HHQ',12,110,7),
}
def probe(pkt):
    s=socket.create_connection(('127.0.0.1',PORT),timeout=3); s.settimeout(0.5)
    s.sendall(struct.pack('<HHI',16,1,8)+struct.pack('<II',56,7801))
    try: s.recv(1000)
    except socket.timeout: pass
    s.sendall(pkt); out=b''
    try:
        while True:
            b=s.recv(1000)
            if not b: break
            out+=b
    except socket.timeout: pass
    s.close(); return out.hex()
ok=0
for cmd, want in EXPECTED.items():
    got=probe(PKTS[cmd])
    status='PASS' if got==want else 'FAIL'
    ok += got==want
    print('cmd %3d %s want=%s got=%s' % (cmd,status,want,got))
print('%d/%d replies byte-identical' % (ok,len(EXPECTED)))
sys.exit(0 if ok==len(EXPECTED) else 1)
