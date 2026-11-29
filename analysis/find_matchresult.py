import re
t = open(r'C:\serverside_re\arenalobby\analysis\decomp\unknown.c', encoding='utf-8', errors='replace').read()
patterns = ['matchResult','MatchResult','match result','MatchInfo','arena-info','enemy-info','ArenaLobbyMatch','MatchStart']
for pat in patterns:
    hits = [m.start() for m in re.finditer(pat, t, re.I)]
    print('===', pat, len(hits))
    for pos in hits[:8]:
        h = t.rfind('// ===== sub_', 0, pos)
        line = t.count('\n', 0, h) + 1
        print('  line', line, t[h:h+80].split('\n')[0])
        print('   ', t[max(0,pos-100):pos+160].replace('\n',' ')[:250])
