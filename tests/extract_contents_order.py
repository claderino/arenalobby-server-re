"""Recover the ContentsRule definition order from the ORIGINAL's startup log."""
import re, os
LOG = r'D:\log\ArenaLobby\arena-lobby(20261129-102429,02144)20261129-10.log'
OUT = r'C:\serverside_re\arenalobby\ArenaLobby\src\Generated\ContentsRuleOrder.h'
entries = []
for line in open(LOG, encoding='utf-8'):
    m = re.search(r'ContentsRuleConfigDefinition.cpp,(\d+),\(notice\),\[[^]]+\], (.+?) : ', line)
    if m and m.group(1) in ('871', '874'):
        entries.append((m.group(2).strip(), int(m.group(1))))
assert len(entries) == 65, len(entries)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as f:
    f.write('// Recovered from the ORIGINAL ArenaLobby startup log (read-only capture).\n')
    f.write('// The daemon prints its config definition table in declaration order, not XML order.\n')
    f.write('#pragma once\n\n')
    f.write('struct ContentsRuleEntry { const wchar_t* name; int line; };\n')
    f.write('static const ContentsRuleEntry kContentsRuleOrder[] = {\n')
    for name, line in entries:
        f.write('    { L"%s", %d },\n' % (name, line))
    f.write('};\nstatic const int kContentsRuleOrderCount = %d;\n' % len(entries))
print('entries=%d -> %s' % (len(entries), OUT))
