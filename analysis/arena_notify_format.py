import re
t=open(r'C:\serverside_re\game\analysis\decomp\unknown.c',encoding='utf-8',errors='replace').read()
for pat in ['HandleArenaLobbyArenaCreateRoomNotify','HandleArenaLobbyArenaCreateRoomFail']:
    for m in list(re.finditer(pat,t))[:3]:
        h=t.rfind('// ===== sub_',0,m.start())
        nxt=t.find('// ===== sub_',m.start())
        body=t[h:nxt if nxt>0 else len(t)]
        print('===',pat,'at line',t.count('\n',0,h)+1)
        fmts=[]
        for s in re.findall(r'"([chifqEQUSuobKP;]{4,120})"',body):
            if s not in fmts: fmts.append(s)
        print('formats:',fmts[:20])
        lines=body.splitlines()
        for i,l in enumerate(lines):
            if '44a8c0' in l or '44b730' in l or 'Decompose' in l:
                print(' ',i,l.strip()[:240])
