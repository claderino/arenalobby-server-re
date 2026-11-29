"""Probe the original ArenaLobby internal port on test ports only."""
import socket, struct, sys, time

HOST = '127.0.0.1'
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 21600

def pkt(cmd, body=b''):
    # [u16 size incl size+cmd][u16 cmd][body]
    size = 4 + len(body)
    return struct.pack('<HH', size, cmd) + body

def probe(name, data, wait=0.6):
    s = socket.create_connection((HOST, PORT), timeout=3)
    s.settimeout(wait)
    try:
        s.sendall(data)
        out = b''
        try:
            while True:
                b = s.recv(65536)
                if not b: break
                out += b
        except socket.timeout:
            pass
        print(f'{name}: sent={data.hex()} recv={out.hex()}')
    finally:
        s.close()

print(f'connect to {HOST}:{PORT}')
probe('empty', b'', 0.2)
probe('cmd0', pkt(0), 0.3)
probe('cmd1', pkt(1), 0.3)
probe('cmd2', pkt(2), 0.3)
probe('cmd3', pkt(3), 0.3)
probe('cmd10', pkt(10), 0.3)
probe('hello_u32', pkt(1, struct.pack('<I', 1)), 0.3)
probe('hello_2u32', pkt(1, struct.pack('<II', 1, 7801)), 0.3)
