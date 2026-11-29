import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
m = re.search(r'(?i)// ===== sub_0*97b0\s+(\S+)', t)
n = t.find('// ===== sub_', m.start() + 10)
lines = t[m.start():n].splitlines()
for a, b in [(118, 160), (395, 425)]:
    print('===== lines %d..%d =====' % (a, b))
    for i in range(a, min(b, len(lines))):
        print(i, lines[i][:240])
