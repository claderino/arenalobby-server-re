import re
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw','rb').read()
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c',encoding='utf-8',errors='replace').read()
heads=[(int(m.group(1),16),m.start(),m.group(2)) for m in re.finditer(r'(?i)// ===== sub_0*([0-9a-f]+)\s+(\S+)',t)]
heads.sort()
def ascii_at(rva,n=64):
    if not (0<=rva<len(D)): return ''
    b=D[rva:rva+n].split(b'\x00')[0]
    try: return b.decode('ascii') if all(32<=c<127 for c in b) else ''
    except Exception: return ''
for i,(rva,pos,name) in enumerate(heads):
    if not (0x1fb00<=rva<=0x289e0): continue
    end=heads[i+1][1] if i+1<len(heads) else len(t)
    body=t[pos:end]
    dats=sorted(set(int(x,16) for x in re.findall(r'&DAT_7ff6534([0-9a-f]+)',body)))
    vals=[(hex(d),ascii_at(d)) for d in dats]
    vals=[x for x in vals if x[1]]
    if vals:
        print('sub_%x %s'%(rva,name))
        for a,s in vals[:12]: print('  ',a,repr(s[:70]))
