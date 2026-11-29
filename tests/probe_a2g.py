#!/usr/bin/env python3
"""Demonstrate the ArenaLobby <-> ChattingServer A2G handshake on private ports.

Safety
------
* Only ArenaLobby.exe processes whose ExecutablePath starts with the chosen
  PRIVATE directory are ever started/stopped.
* Nothing under D:\\service is read-modelled or touched, and no production port
  (21500/31500/10254/10241) is bound.
* Wire endpoints used: chatting A2G 10354 (fake server), daemon internal/manage
  ports taken from the private config (21600/31600 by default).

Usage
-----
    python -u tests\\probe_a2g.py                    # 3 s capture
    python -u tests\\probe_a2g.py --keepalive        # 22 s capture (20 s ping)
    python -u tests\\probe_a2g.py --dir DIR --hold 5
    python -u tests\\probe_a2g.py --cmd 7 --version 65537 --hex 0800070001000100

Prints the exact bytes received from the daemon (hello, keepalive), the exact
reply sent by this fake chatting server, and the relevant daemon log lines.
"""
import argparse
import glob
import os
import re
import socket
import struct
import subprocess
import sys
import threading
import time

TESTS = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIR = os.path.join(TESTS, 'chat_run')
PS = 'powershell'
KILL_PS = os.path.join(TESTS, 'kill_private.ps1')
START_PS = os.path.join(TESTS, 'start_chat_test.ps1')

LOG_KEYS = ('ChattingServerChannel.cpp', 'ArenaLobbySessionHandler.cpp',
            'A2G', 'protocolVersion', 'connect to', '(error)', 'CRASH')


def ps_script(path, directory):
    return subprocess.run([PS, '-NoProfile', '-ExecutionPolicy', 'Bypass',
                           '-File', path, '-Dir', directory],
                          capture_output=True, text=True)


def kill_daemon(directory):
    ps_script(KILL_PS, directory)


def start_daemon(directory):
    r = ps_script(START_PS, directory)
    m = re.search(r'pid=(\d+)', r.stdout)
    if not m:
        raise RuntimeError('daemon start failed: %s %s' % (r.stdout, r.stderr))
    return int(m.group(1))


def log_files(directory):
    return glob.glob(os.path.join(directory, 'log', '*.log'))


def snapshot(directory):
    return {f: os.path.getsize(f) for f in log_files(directory)}


def log_delta(directory, before):
    out = []
    for f in sorted(log_files(directory)):
        off = before.get(f, 0)
        try:
            with open(f, encoding='utf-8', errors='replace') as fh:
                fh.seek(off)
                out.extend(line.rstrip('\n') for line in fh)
        except OSError:
            pass
    return out


class FakeChatting(threading.Thread):
    """Accepts the daemon's hello, replies once, then records bytes for `hold` s."""

    def __init__(self, port, reply, hold):
        super().__init__(daemon=True)
        self.port, self.reply, self.hold = port, reply, hold
        self.ready = threading.Event()
        self.hello = b''
        self.after = b''
        self.error = None

    def run(self):
        try:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(('127.0.0.1', self.port))
            srv.listen(4)
            srv.settimeout(15)
            self.ready.set()
            conn, _ = srv.accept()
            conn.settimeout(0.35)
            deadline = time.time() + 1.0
            while time.time() < deadline and len(self.hello) < 12:
                try:
                    chunk = conn.recv(65536)
                except socket.timeout:
                    continue
                if not chunk:
                    break
                self.hello += chunk
            if self.reply is not None:
                conn.sendall(self.reply)
            deadline = time.time() + self.hold
            while time.time() < deadline:
                try:
                    chunk = conn.recv(65536)
                except socket.timeout:
                    continue
                except OSError:
                    break
                if not chunk:
                    break
                self.after += chunk
            conn.close()
            srv.close()
        except Exception as exc:  # noqa: BLE001 - report any socket problem
            self.error = repr(exc)
            self.ready.set()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--dir', default=os.environ.get('ARENALOBBY_CHAT_DIR', DEFAULT_DIR),
                    help='private chatting-enabled ArenaLobby directory')
    ap.add_argument('--port', type=int, default=10354, help='private chatting A2G port')
    ap.add_argument('--hold', type=float, default=None,
                    help='seconds to capture bytes after reply (default 3, --keepalive 22)')
    ap.add_argument('--keepalive', action='store_true', help='hold 22 s to catch the 20 s ping')
    ap.add_argument('--cmd', type=int, default=7, help='A2G command (7 = PROTOCOL_VERSION)')
    ap.add_argument('--version', type=int, default=65537, help='protocolVersion u32')
    ap.add_argument('--hex', default=None, help='override the whole reply packet (hex)')
    ap.add_argument('--no-reply', action='store_true', help='send no reply (baseline)')
    args = ap.parse_args()

    directory = os.path.abspath(args.dir)
    if not os.path.isdir(directory):
        ap.error('private directory does not exist: ' + directory)
    hold = args.hold if args.hold is not None else (22.0 if args.keepalive else 3.0)

    if args.hex is not None:
        reply = bytes.fromhex(args.hex)
    elif args.no_reply:
        reply = None
    else:
        # [u16 size=8][u16 cmd][u32 protocolVersion]
        reply = struct.pack('<HHI', 8, args.cmd, args.version)

    print('private dir : %s' % directory)
    print('chatting port: %d' % args.port)
    print('reply packet: %s' % (reply.hex() if reply is not None else '<none>'))
    print('capture window: %.1f s' % hold)

    kill_daemon(directory)
    time.sleep(0.25)
    before = snapshot(directory)
    fake = FakeChatting(args.port, reply, hold)
    fake.start()
    if not fake.ready.wait(8):
        print('ERROR: fake chatting server did not bind', file=sys.stderr)
        return 2
    pid = start_daemon(directory)
    fake.join(timeout=hold + 18)
    time.sleep(0.2)

    print('\n--- daemon -> chatting server ---')
    print('hello  : %s' % (fake.hello.hex() or '<none>'))
    print('after  : %s' % (fake.after.hex() or '<none>'))
    print('--- chatting server -> daemon ---')
    print('reply  : %s' % (reply.hex() if reply is not None else '<none>'))

    lines = [l for l in log_delta(directory, before)
             if any(k in l for k in LOG_KEYS)]
    print('\n--- relevant daemon log lines (%d) ---' % len(lines))
    for line in lines[:40]:
        print(line[:300])
    if fake.error:
        print('\nfake server error: ' + fake.error)

    kill_daemon(directory)
    print('\nprivate daemon stopped (pid=%d); production untouched' % pid)
    return 0


if __name__ == '__main__':
    sys.exit(main())
