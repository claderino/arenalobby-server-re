"""Extract reproducible data tables from the ORIGINAL's production startup log (read-only)."""
import re, os

SRC = r'D:\log\ArenaLobby\arena-lobby(20261129-102429,02144)20261129-10.log'
OUT = r'C:\serverside_re\arenalobby\ArenaLobby\src\Generated\MatchingBands.h'
PAT = re.compile(
    r'loadHiddenFieldFromArenaMatchingRuleParameters; type: (\d+), '
    r'bandIndex:\s*(\d+)\[\s*(-?\d+)-\s*(\d+)\], count: (\d+)'
)
rows = []
for line in open(SRC, encoding='utf-8'):
    m = PAT.search(line)
    if m:
        rows.append(tuple(int(x) for x in m.groups()))
assert len(rows) == 515, len(rows)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
types = sorted({r[0] for r in rows})
with open(OUT, 'w', encoding='utf-8') as f:
    f.write('// Generated from the original ArenaLobby startup log (read-only capture).\n')
    f.write('// 515 records: 5 parameter types x 103 rating bands.\n')
    f.write('#pragma once\n#include <stdint.h>\n\n')
    f.write('struct MatchingBand { int32_t type, band, low, high, count; };\n\n')
    f.write('static const MatchingBand kMatchingBands[] = {\n')
    for r in rows:
        f.write('    { %d, %d, %d, %d, %d },\n' % r)
    f.write('};\nstatic const int kMatchingBandCount = %d;\n' % len(rows))
print('rows=%d types=%s -> %s' % (len(rows), types, OUT))
