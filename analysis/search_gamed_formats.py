import re, os
p = r'C:\serverside_re\game\analysis\decomp\unknown.c'
print('exists', os.path.exists(p))
if not os.path.exists(p): raise SystemExit
t = open(p, encoding='utf-8', errors='replace').read()
print('size', len(t))
for pat in ['matchResult','match result','MatchResult','arena lobby','arena-lobby','ArenaLobby','matched']:
    hits=[m.start() for m in re.finditer(pat,t,re.I)]
    print('===',pat,len(hits))
    for pos in hits[:6]:
        h=t.rfind('// ===== sub_',0,pos)
        print('  line',t.count('\n',0,h)+1, t[max(0,pos-90):pos+130].replace('\n',' ')[:220])
