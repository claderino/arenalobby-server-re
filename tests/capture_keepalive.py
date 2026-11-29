"""Capture the raw 20 s chatting-channel keepalive from the daemon (private dir only)."""
import os
import socket
import struct
import subprocess
import threading
import time

D = r'C:\Users\Administrator\AppData\Local\Temp\2\opencode\a2gprobe'
EXE = os.path.join(D, 'ArenaLobby.exe')
PORT = 10354
REPLY = struct.pack('<HHI', 8, 7, 65537)   # 0800070001000100
HOLD = 24.0

events = []
ready = threading.Event()


def fake_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(('127.0.0.1', PORT))
    srv.listen(4)
    srv.settimeout(20)
    ready.set()
    c, addr = srv.accept()
    t0 = time.monotonic()
    c.settimeout(0.4)
    # hello
    hello = b''
    end = time.time() + 1.0
    while time.time() < end and len(hello) < 12:
        try:
            b = c.recv(65536)
        except socket.timeout:
            continue
        if not b:
            break
        hello += b
    events.append((round(time.monotonic() - t0, 3), 'HELLO', hello.hex()))
    c.sendall(REPLY)
    events.append((round(time.monotonic() - t0, 3), 'REPLY', REPLY.hex()))
    end = time.monotonic() + HOLD
    while time.monotonic() < end:
        try:
            b = c.recv(65536)
        except socket.timeout:
            continue
        except OSError as e:
            events.append((round(time.monotonic() - t0, 3), 'SOCKET_ERR', repr(e)))
            break
        if not b:
            events.append((round(time.monotonic() - t0, 3), 'EOF', ''))
            break
        events.append((round(time.monotonic() - t0, 3), 'RECV', b.hex()))
    c.close()
    srv.close()


t = threading.Thread(target=fake_server, daemon=True)
t.start()
ready.wait(5)
out = open(os.path.join(D, 'stdout_cap.txt'), 'wb')
err = open(os.path.join(D, 'stderr_cap.txt'), 'wb')
p = subprocess.Popen([EXE, '--text', '--conf=' + D], cwd=D,
                     stdout=out, stderr=err, creationflags=subprocess.CREATE_NO_WINDOW)
print('daemon pid', p.pid, 'private dir', D)
t.join(timeout=HOLD + 25)
p.kill()
p.wait(timeout=10)
out.close()
err.close()
for when, what, data in events:
    print('%7.3fs %-10s %s' % (when, what, data))
print('daemon killed; production untouched')
