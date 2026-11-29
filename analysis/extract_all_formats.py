"""Extract Packet_Decompose/SendFmt format strings from every recovered handler."""
import re
TXT = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
tbl = open(r'C:\serverside_re\arenalobby\analysis\handler_table.txt', encoding='utf-8').read()
entries = []
for m in re.finditer(r'^\s*(\d+)\s+0x[0-9a-f]+ -> \S+ sub_([0-9a-f]+)', tbl, re.M):
    entries.append((int(m.group(1)), int(m.group(2), 16)))
headers = [(int(m.group(1), 16), m.start()) for m in
           re.finditer(r'(?i)// ===== sub_0*([0-9a-f]+)\s+', TXT)]
headers.sort()
by_rva = {r: pos for pos, (r, _) in enumerate(headers)}
out = []
for cmd, rva in entries:
    if cmd == 0 or rva not in by_rva:
        continue
    i = by_rva[rva]
    end = headers[i + 1][1] if i + 1 < len(headers) else len(TXT)
    body = TXT[headers[i][1]:end]
    fmts = []
    for s in re.findall(r'"([chifqEQUCobKP;]{2,60})"', body):
        if s not in fmts:
            fmts.append(s)
    logs = []
    for s in re.findall(r'L"(\[arena-lobby\],[^"]{15,170})"', body):
        if s not in logs:
            logs.append(s)
    out.append((cmd, rva, fmts, logs))
with open(r'C:\serverside_re\arenalobby\analysis\HANDLER_FORMATS.txt', 'w', encoding='utf-8') as f:
    for cmd, rva, fmts, logs in out:
        f.write('cmd=%d rva=0x%x fmts=%s\n' % (cmd, rva, ','.join(fmts)))
        for l in logs[:3]:
            f.write('   log %s\n' % l)
print('handlers with formats:', sum(1 for _, _, f, _ in out if f), 'of', len(out))
