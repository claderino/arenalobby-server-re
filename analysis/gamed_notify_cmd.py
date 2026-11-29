import re
t=open(r'C:\serverside_re\game\analysis\decomp\unknown.c',encoding='utf-8',errors='replace').read()
pat='HandleArenaLobbyArenaCreateRoomNotify'
for m in list(re.finditer(pat,t))[:6]:
    h=t.rfind('// ===== sub_',0,m.start())
    print('line',t.count('\n',0,h)+1,'header',t[h:h+90].split('\n')[0])
# search for function-pointer tables mentioning the handler's RVA
m=re.search(r'(?i)// ===== sub_0*286b0\s+(\S+)',t)
print('handler rva 0x286b0 mapping?')
formm='hqqQqhihhcccQCc;CCoqqqqhQQiiccccccsqqbCQi;;;'
for m in list(re.finditer(re.escape(formm),t))[:6]:
    h=t.rfind('// ===== sub_',0,m.start())
    print('format at line',t.count('\n',0,h)+1,t[h:h+90].split('\n')[0])
