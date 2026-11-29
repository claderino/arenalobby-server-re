import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
m = re.search(r'(?i)// ===== sub_0*97b0\s+(\S+)', t)
n = t.find('// ===== sub_', m.start() + 10)
body = t[m.start():n]
print('body chars', len(body))
for i, l in enumerate(body.splitlines()):
    s = l.strip()
    if any(k in s for k in ['44a8c0', 'L"[', '4554c0', '0x68)', '0x70)', '0xc0)']):
        print(i, s[:300])
