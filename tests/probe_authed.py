"""Probe authenticated ArenaLobby commands on private test port."""
import socket, struct, sys, time, glob, os
HOST='127.0.0.1'; PORT=int(sys.argv[1]) if len(sys.argv)>1 else 21600
LOGDIR=r'C:\serverside_re\arenalobby\tests\orig_run\log'
def frag(cmd,payload=b''): return struct.pack('<HHI',8+len(payload),cmd,len(payload))+payload
def logtxt():
    fs=[f for f in glob.glob(os.path.join(LOGDIR,'*.log')) if 'matching' not in f]
    return open(max(fs,key=os.path.getmtime),encoding='utf-8',errors='replace').read() if fs else ''
HELLO=struct.pack('<II',56,7801)
def session(cmds, wait=0.5):
    before=logtxt()
    s=socket.create_connection((HOST,PORT),timeout=3); s.settimeout(wait)
    out=[]
    try:
        out.append(('hello',s.recv(65536)))
    except Exception as e: out.append(('hello_err',str(e)))
    for name,cmd,payload in cmds:
        try:
            s.sendall(frag(cmd,payload))
            r=b''
            try:
                while True:
                    b=s.recv(65536)
                    if not b: break
                    r+=b
            except socket.timeout: pass
            out.append((name,r))
        except Exception as e: out.append((name+'_err',str(e)))
    s.close(); time.sleep(0.2); after=logtxt(); new=after[len(before):] if after.startswith(before) else after
    print('RECV:',[(n,(r.hex() if isinstance(r,bytes) else r)) for n,r in out])
    for l in new.splitlines():
        if 'ArenaLobbySessionHandler' in l or 'error' in l: print('  '+l)

print('=== hello ids ===')
for ident in (7801,7802,1,2,3,4,5,6,7,8,9,10,1000001):
    session([], wait=0.25) if False else None
    before=logtxt(); s=socket.create_connection((HOST,PORT),timeout=3); s.settimeout(0.3)
    s.sendall(frag(1,struct.pack('<II',56,ident)))
    try: r=s.recv(65536)
    except Exception: r=b'<none>'
    s.close(); time.sleep(0.1); after=logtxt(); new=after[len(before):] if after.startswith(before) else after
    logs=[l for l in new.splitlines() if 'ArenaLobbySessionHandler' in l]
    print(f'id={ident}: recv={r.hex()} logs=' + (' | '.join(x.split(']')[-1] for x in logs)))

print('=== commands after auth ===')
cmds=[]
for cmd in [2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,50,100,200,300,1000]:
    cmds.append((f'cmd{cmd}',cmd,b''))
# one command per session to avoid crash cascading
for name,cmd,payload in cmds:
    try: session([(name,cmd,payload)],wait=0.25)
    except Exception as e: print(name,'EXC',e)
