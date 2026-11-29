"""Fake A2G peer that answers the daemon hello with a PROTOCOL_VERSION notify."""
import socket, struct, sys, time
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 10355
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('127.0.0.1', PORT)); s.listen(4)
print('fake A2G version peer on', PORT, flush=True)
c, a = s.accept()
print('accepted', a, flush=True)
hello = c.recv(1000)
print('hello', hello.hex(), flush=True)
# cmd 7, format "hi": u16 cmd + u32 protocolVersion = 65537
ver = struct.pack('<HHI', 8, 7, 65537)
c.sendall(ver)
print('sent version notify', ver.hex(), flush=True)
c.settimeout(1)
try:
    while True:
        b = c.recv(1000)
        if not b: break
        print('recv keepalive', b.hex(), flush=True)
except socket.timeout:
    pass
time.sleep(2)
c.close(); s.close()
