"""Relay a private gamed's ArenaLobby connection while logging raw bytes."""
import socket, threading, sys, time
LISTEN = int(sys.argv[1]) if len(sys.argv) > 1 else 21601
TARGET = int(sys.argv[2]) if len(sys.argv) > 2 else 21600
LOG = sys.argv[3] if len(sys.argv) > 3 else r'C:\serverside_re\arenalobby\tests\gamed_arena_wire.log'
f = open(LOG, 'a')

def pump(a, b, tag):
    try:
        while True:
            d = a.recv(65536)
            if not d: break
            f.write('%s %s %s\n' % (time.strftime('%H:%M:%S'), tag, d.hex()))
            f.flush()
            b.sendall(d)
    except Exception as e:
        f.write('%s %s error %s\n' % (time.strftime('%H:%M:%S'), tag, e)); f.flush()
    finally:
        try: b.shutdown(socket.SHUT_WR)
        except Exception: pass

s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(('127.0.0.1', LISTEN)); s.listen(4)
print('proxy %d -> %d' % (LISTEN, TARGET), flush=True)
while True:
    c, _ = s.accept()
    u = socket.create_connection(('127.0.0.1', TARGET), timeout=5)
    f.write('%s accepted\n' % time.strftime('%H:%M:%S')); f.flush()
    threading.Thread(target=pump, args=(c, u, 'gamed->lobby'), daemon=True).start()
    threading.Thread(target=pump, args=(u, c, 'lobby->gamed'), daemon=True).start()
