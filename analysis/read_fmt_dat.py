import re
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw', 'rb').read()
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
for rva in [0xbbf0, 0xbdc0, 0xc760, 0xd260]:
    m = re.search(r'(?i)// ===== sub_0*%x\s+(\S+)' % rva, t)
    n = t.find('// ===== sub_', m.start() + 10)
    body = t[m.start():n]
    print('=== sub_%x ===' % rva)
    for add in sorted(set(int(x, 16) for x in re.findall(r'&DAT_7ff6534([0-9a-f]+)', body))):
        off = add
        raw = D[off:off+80]
        s = raw.split(b'\x00')[0]
        if all(32 <= c < 127 for c in s) and 1 < len(s) < 70:
            print('   DAT_%x -> %s' % (off, s.decode()))
