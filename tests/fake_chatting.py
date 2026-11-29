"""Fake ChannelChattingServer A2G endpoint on a private test port."""
import socket, sys, time, os

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 10354
OUT = sys.argv[2] if len(sys.argv) > 2 else r'C:\serverside_re\arenalobby\tests\chat_run\peer.log'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(('127.0.0.1', PORT))
srv.listen(8)
print('fake chatting server listening on', PORT, flush=True)
with open(OUT, 'w') as log:
    while True:
        c, addr = srv.accept()
        print('accepted', addr, flush=True)
        c.settimeout(1.0)
        while True:
            try:
                data = c.recv(65536)
            except socket.timeout:
                continue
            except OSError:
                break
            if not data:
                break
            log.write('%s %s\n' % (time.strftime('%H:%M:%S'), data.hex()))
            log.flush()
            print('recv', data.hex(), flush=True)
        c.close()
