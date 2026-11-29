import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
heads = [(int(m.group(1),16), m.start(), m.group(2)) for m in
         re.finditer(r'(?i)// ===== sub_0*([0-9a-f]+)\s+(\S+)', t)]
heads.sort()
for i,(rva,pos,name) in enumerate(heads):
    if not (0x1fb00 <= rva <= 0x289e0): continue
    end = heads[i+1][1] if i+1 < len(heads) else len(t)
    body = t[pos:end]
    fmts = []
    for s in re.findall(r'"([chifqEQUSuobKP;]{2,80})"', body):
        if s not in fmts: fmts.append(s)
    calls = len(re.findall(r'4554c0\(', body))  # Session_SendFmt
    if fmts or calls:
        print('sub_%x %s sendfmt_calls=%d fmts=%s' % (rva, name, calls, ','.join(fmts[:10])))
