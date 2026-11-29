"""Find all plausible wire-format literals in the decompiled image."""
import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
heads=[(int(m.group(1),16),m.start(),m.group(2)) for m in re.finditer(r'(?i)// ===== sub_0*([0-9a-f]+)\s+(\S+)',t)]
heads.sort()
seen={}
for i,(rva,pos,name) in enumerate(heads):
    end=heads[i+1][1] if i+1<len(heads) else len(t)
    body=t[pos:end]
    for s in re.findall(r'"([chifqEQUSuobKP;]{4,120})"', body):
        seen.setdefault(s,[]).append(rva)
for s,rvas in sorted(seen.items(), key=lambda x:-len(x[0])):
    print('%-50s %s' % (s, ','.join('sub_%x'%r for r in rvas[:4])))
print('total',len(seen))
