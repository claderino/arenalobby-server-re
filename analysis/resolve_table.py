"""Resolve a handler-pointer table in the dumped image to function names and log strings."""
import struct, re, sys
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw', 'rb').read()
TXT = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
BASE = 0x7ff653400000
START = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0xc9928
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 24
headers = [(int(m.group(1), 16), m.start(), m.group(2)) for m in
           re.finditer(r'// ===== sub_([0-9A-Fa-f]+)\s+(\S+)', TXT)]
headers.sort()
for i in range(COUNT):
    off = START + i * 8
    ptr = struct.unpack_from('<Q', D, off)[0]
    rva = ptr - BASE
    if not (0 <= rva < len(D)):
        print('%2d %s -> null/other %#x' % (i, hex(off), ptr)); continue
    # locate function body
    body = ''
    name = ''
    for j, (rv, pos, nm) in enumerate(headers):
        if rv == rva:
            end = headers[j + 1][1] if j + 1 < len(headers) else len(TXT)
            body = TXT[pos:end]; name = nm; break
    strings = []
    for m in re.finditer(r'L"([^"\n]{10,160})"', body):
        s = m.group(1)
        if '[' in s or 'failed' in s or 'recv' in s or 'handle' in s.lower():
            strings.append(s)
    print('%2d %s -> %#x sub_%x %s' % (i, hex(off), ptr, rva, name))
    for s in strings[:3]:
        print('     ', s)

