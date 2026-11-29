import re
p = r'D:\log\ArenaLobby\arena-lobby(20261129-102429,02144)20261129-10.log'
lines = open(p, encoding='utf-8').read().splitlines()[:700]
logged = []
for l in lines:
    m = re.search(r'ContentsRuleConfigDefinition.cpp,(\d+),\(notice\),\[[^]]+\], (.+?) : ', l)
    if m:
        logged.append((m.group(1), m.group(2).strip()))
xmltext = open(r'D:\service\ArenaLobby\bin\ContentsRule.arenalobby.config.xml', encoding='utf-8').read()
xml = re.findall(r'name="([^"]+)"', xmltext)
names = [n for _, n in logged]
print('logged', len(logged), 'xml', len(xml))
print('extra logged:', [n for n in names if n not in xml])
print('missing:', [n for n in xml if n not in names])
print('first 8:', logged[:8])
print('distinct lines:', sorted(set(ln for ln, _ in logged)))
