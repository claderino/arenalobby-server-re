"""Differential check of full game/arena daemon hello replies."""
import socket, struct, sys
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600
EXPECTED = {(7801,0):'090002000100000000', (7801,1):'090002000100000001',
            (7802,1):'090002000100000002', (7802,0):'060003000300'}

def hello(id_, typ):
    p = struct.pack('<I',56)+struct.pack('<I',id_)+struct.pack('<I',typ)
    p += struct.pack('<Q',0)+struct.pack('<B',0)+struct.pack('<I',0)+struct.pack('<H',0)
    p += struct.pack('<I',0)+struct.pack('<H',0)+struct.pack('<I',0)+struct.pack('<I',0)
    p += struct.pack('<H',0)+struct.pack('<H',0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def probe(id_, typ):
    s=socket.create_connection(('127.0.0.1',PORT),timeout=3); s.settimeout(0.5)
    s.sendall(hello(id_,typ))
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    s.close(); return r.hex()

ok=0
for key,want in EXPECTED.items():
    got=probe(*key); ok += got==want
    print('id=%d type=%d %s want=%s got=%s' % (key[0],key[1],'PASS' if got==want else 'FAIL',want,got))
print('%d/%d full-hello replies byte-identical' % (ok,len(EXPECTED)))
sys.exit(0 if ok==len(EXPECTED) else 1)
