"""Probe cmd 20 (set arena state) then create-room on the original."""
import socket, struct, time, glob, os
exec(open(r'C:\serverside_re\arenalobby\tests\probe_create_room.py').read().split('for vals in')[0])

def hello_full(id_, typ):
    p=struct.pack('<I',56)+struct.pack('<I',id_)+struct.pack('<I',typ)
    p+=struct.pack('<Q',0)+struct.pack('<B',0)+struct.pack('<I',0)+struct.pack('<H',0)
    p+=struct.pack('<I',0)+struct.pack('<H',0)+struct.pack('<I',0)+struct.pack('<I',0)
    p+=struct.pack('<H',0)+struct.pack('<H',0)
    return struct.pack('<HHI',8+len(p),1,len(p))+p

def logs():
    fs=[f for f in glob.glob(r'C:\serverside_re\arenalobby\tests\orig_run\log\*.log') if 'matching' not in f]
    f=max(fs,key=os.path.getmtime)
    return open(f,encoding='utf-8',errors='replace').read()

for typ in (0,1):
    b=logs(); s=socket.create_connection(('127.0.0.1',21600),timeout=3); s.settimeout(0.4)
    s.sendall(hello_full(7801,typ))
    try: print('hello',typ,s.recv(100).hex())
    except socket.timeout: pass
    for enabled in (0,1):
        s.sendall(struct.pack('<HHB',5,20,enabled))
        time.sleep(0.2)
    s.sendall(build(21,[1,2,0,1,0,0]))
    try: r=s.recv(1000)
    except socket.timeout: r=b''
    s.close(); time.sleep(0.3)
    a=logs(); new=a[len(b):] if a.startswith(b) else a
    print('type',typ,'create reply',r.hex())
    for l in new.splitlines():
        if 'set arena state' in l or 'cannot create room' in l:
            print('  ',l.split('],')[-1])
