import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
for rva in [0xbbf0, 0xbdc0, 0xc100, 0xc760, 0xc230, 0xcc50, 0xd260]:
    m = re.search(r'(?i)// ===== sub_0*%x\s+(\S+)' % rva, t)
    if not m: continue
    n = t.find('// ===== sub_', m.start() + 10)
    body = t[m.start():n]
    print('=== sub_%x ===' % rva)
    for l in body.splitlines():
        s = l.strip()
        if '44a8c0' in s or '44b730' in s or 'SetFormat' in s or 'L"[' in s or '4554c0' in s:
            print('  ', s[:280])
