"""Fuzz the A2G handshake on the PRIVATE test daemon (read-only wrt D:\service).

For every candidate reply packet:
  * kill only private ArenaLobby processes (ExecutablePath under C:\serverside_re\arenalobby)
  * bind a fake chatting server on 10354, accept the daemon's hello, send the candidate
  * capture all bytes received from the daemon and the fresh daemon log lines
  * report whether the daemon survived
"""
import glob
import os
import re
import socket
import struct
import subprocess
import sys
import threading
import time

ROOT = r'C:\serverside_re\arenalobby'
TESTS = ROOT + r'\tests'
CHAT = os.environ.get('ARENALOBBY_CHAT_DIR', TESTS + r'\chat_run')
LOGDIR = CHAT + r'\log'
PORT = 10354
PS = 'powershell'

KILL_PS = TESTS + r'\kill_private.ps1'
START_PS = TESTS + r'\start_chat_test.ps1'

INTEREST = ('ChattingServerChannel.cpp', 'ArenaLobbySessionHandler.cpp',
            'A2G', 'protocolVersion', 'connect to', '(error)', 'CRASH')


def ps_file(path):
    return subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', path,
                           '-Dir', CHAT], capture_output=True, text=True)


def kill_private():
    ps_file(KILL_PS)


def daemon_alive(pid):
    r = subprocess.run([PS, '-NoProfile', '-Command',
                        'Get-Process -Id %d -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Id' % pid],
                       capture_output=True, text=True)
    return str(pid) in r.stdout


def start_daemon():
    r = ps_file(START_PS)
    m = re.search(r'pid=(\d+)', r.stdout)
    if not m:
        raise RuntimeError('start failed: ' + r.stdout + r.stderr)
    return int(m.group(1))


def log_snapshot():
    return {f: os.path.getsize(f) for f in glob.glob(LOGDIR + r'\*.log')}


def log_delta(before):
    out = []
    for f in sorted(glob.glob(LOGDIR + r'\*.log')):
        off = before.get(f, 0)
        try:
            with open(f, encoding='utf-8', errors='replace') as fh:
                fh.seek(off)
                out.extend(l.rstrip('\n') for l in fh)
        except OSError:
            pass
    return out


def pkt(cmd, body=b'', fragmented=True):
    """BloodLib wire format.

    plain:     [u16 size=4+len(body)][u16 cmd][body]
    fragmented:[u16 size=8+len(body)][u16 cmd][u32 total=len(body)][body]
    """
    if fragmented:
        return struct.pack('<HHI', 8 + len(body), cmd, len(body)) + body
    return struct.pack('<HH', 4 + len(body), cmd) + body


class FakeChatting(threading.Thread):
    def __init__(self, reply, hold=1.6, extra_wait=0.0):
        super().__init__(daemon=True)
        self.reply = reply
        self.hold = hold
        self.extra_wait = extra_wait
        self.ready = threading.Event()
        self.hello = b''
        self.received = b''
        self.error = None
        self.conn_time = None

    def run(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(('127.0.0.1', PORT))
            s.listen(4)
            s.settimeout(12)
            self.ready.set()
            c, _ = s.accept()
            self.conn_time = time.time()
            c.settimeout(0.35)
            # hello is 12 bytes; read greedily for a short window
            end = time.time() + 1.0
            while time.time() < end and len(self.hello) < 12:
                try:
                    b = c.recv(65536)
                except socket.timeout:
                    continue
                if not b:
                    break
                self.hello += b
            if self.reply is not None:
                c.sendall(self.reply)
            end = time.time() + self.hold + self.extra_wait
            while time.time() < end:
                try:
                    b = c.recv(65536)
                except socket.timeout:
                    continue
                if not b:
                    break
                self.received += b
            c.close()
            s.close()
        except Exception as e:
            self.error = repr(e)
            self.ready.set()


def run_one(name, reply, hold=1.6, extra_wait=0.0, verbose=True):
    kill_private()
    time.sleep(0.25)
    before = log_snapshot()
    t = FakeChatting(reply, hold=hold, extra_wait=extra_wait)
    t.start()
    if not t.ready.wait(6):
        kill_private()
        return None
    pid = start_daemon()
    t.join(timeout=hold + extra_wait + 16)
    time.sleep(0.25)
    lines = log_delta(before)
    interesting = [l for l in lines if any(k in l for k in INTEREST)]
    alive = daemon_alive(pid)
    kill_private()
    res = dict(name=name, reply=(reply.hex() if reply is not None else '<none>'),
               hello=t.hello.hex(), received=t.received.hex(),
               alive=alive, lines=interesting, error=t.error)
    if verbose:
        print('--- %s reply=%s hello=%s recv_after=%s alive=%s%s' %
              (name, res['reply'], res['hello'], res['received'] or '-', alive,
               (' SERVER_ERR=' + t.error) if t.error else ''))
        for l in interesting[:14]:
            print('    ' + l[:260])
    return res


BODIES = {
    'empty': b'',
    'u32_65537': struct.pack('<I', 65537),            # 01 00 01 00
    'hh_1_1': struct.pack('<HH', 1, 1),               # same bytes as u32_65537
    'u32_1': struct.pack('<I', 1),
    'u32_0': struct.pack('<I', 0),
    'ii_65537_0': struct.pack('<II', 65537, 0),
    'ii_1_1': struct.pack('<II', 1, 1),
    'ii_65537_65537': struct.pack('<II', 65537, 65537),
    'u32_65537_u32_54_u32_20001': struct.pack('<III', 65537, 54, 20001),
    'u16_65535': struct.pack('<H', 65535),
}


def scan(cmds, bodies, fragmented=True, hold=1.6):
    hits = []
    for cmd in cmds:
        for bname in bodies:
            body = BODIES[bname]
            reply = pkt(cmd, body, fragmented)
            name = 'cmd%d/%s/%s' % (cmd, bname, 'frag' if fragmented else 'raw')
            r = run_one(name, reply, hold=hold)
            if r and any('A2G' in l or 'protocolVersion' in l for l in r['lines']):
                hits.append((name, r))
    print('HITS:', [n for n, _ in hits])
    return hits


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'scan1'
    if mode == 'scan1':
        scan(range(1, 11), ('u32_65537', 'empty'), fragmented=True)
    elif mode == 'scan2':
        scan(range(1, 11), ('u32_65537', 'empty'), fragmented=False)
    elif mode == 'one':
        cmd = int(sys.argv[2])
        bname = sys.argv[3] if len(sys.argv) > 3 else 'u32_65537'
        frag = (sys.argv[4] != 'raw') if len(sys.argv) > 4 else True
        hold = float(sys.argv[5]) if len(sys.argv) > 5 else 1.6
        run_one('cmd%d/%s/%s' % (cmd, bname, 'frag' if frag else 'raw'),
                pkt(cmd, BODIES[bname], frag), hold=hold)
    elif mode == 'hex':
        reply = bytes.fromhex(sys.argv[2])
        hold = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
        extra = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
        run_one('hex/' + reply.hex(), reply, hold=hold, extra_wait=extra)
    else:
        print('usage: fuzz_a2g.py [scan1|scan2|one <cmd> <body> <frag|raw> <hold>'
              '|hex <hexbytes> <hold> <extra_wait>]')
