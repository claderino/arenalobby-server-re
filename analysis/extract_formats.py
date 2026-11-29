import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
for rva in [0x97b0, 0xa120, 0xdce0, 0xe430, 0xe600, 0xeba0, 0xed80, 0x101c0]:
    m = re.search(r'(?i)// ===== sub_0*%x\s+(\S+)' % rva, t)
    if not m:
        print('missing', hex(rva)); continue
    nxt = t.find('// ===== sub_', m.start() + 10)
    body = t[m.start():nxt if nxt > 0 else len(t)]
    print('=== sub_%x ===' % rva)
    fmts = []
    for s in re.findall(r'"([chifqsbhQEC;]{2,40})"', body):
        if s not in fmts: fmts.append(s)
    for s in fmts[:12]: print('  fmt', s)
    for s in re.findall(r'L"(\[arena-lobby\],[^"]{20,180})"', body)[:6]:
        print('  log', s)


