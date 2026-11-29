import re, os, struct
p = r'C:\serverside_re\game\analysis\decomp\unknown.c'
t = open(p, encoding='utf-8', errors='replace').read()
m = re.search(r'(?i)// ===== sub_0*286b0\s+(\S+)', t)
n = t.find('// ===== sub_', m.start()+10)
body = t[m.start():n]
dats = sorted(set(int(x,16) for x in re.findall(r'&DAT_7ff78b([0-9a-f]+)', body)))
print('dats', [hex(d) for d in dats[:40]])
mem = r'C:\serverside_re\game\analysis\mem\image.raw'
print('mem exists', os.path.exists(mem))
if os.path.exists(mem):
    D = open(mem,'rb').read()
    print('size',len(D))
    for d in dats:
        if d < len(D):
            s = D[d:d+80].split(b'\x00')[0]
            try:
                txt=s.decode('ascii')
                if all(32<=c<127 for c in s) and len(s)>2:
                    print(hex(d), repr(txt[:70]))
            except Exception: pass
