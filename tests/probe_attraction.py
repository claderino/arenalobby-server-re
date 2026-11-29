import socket, struct, time
def send(h):
    s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.4)
    s.sendall(struct.pack('<HHI',16,1,8)+struct.pack('<II',56,7801))
    try: s.recv(1000)
    except socket.timeout: pass
    pkt=struct.pack('<HH',38,56)+struct.pack('<QQQ',1,2,3)+struct.pack('<H',h)+struct.pack('<Q',5)
    s.sendall(pkt); out=b''
    try:
        while True:
            b=s.recv(1000)
            if not b: break
            out+=b
    except socket.timeout: pass
    s.close(); return out.hex()
for h in range(0,13):
    print('attraction',h,'reply',send(h))
