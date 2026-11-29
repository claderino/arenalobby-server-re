import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
m = re.search(r'(?i)// ===== sub_0*bdc0\s+(\S+)', t)
n = t.find('// ===== sub_', m.start() + 10)
lines = t[m.start():n].splitlines()
for i, l in enumerate(lines[:90]):
    print('%3d %s' % (i, l[:260]))
