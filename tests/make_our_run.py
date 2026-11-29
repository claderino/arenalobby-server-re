import os, shutil
D = r'C:\serverside_re\arenalobby\tests\our_run'
ROOT = r'C:\serverside_re\arenalobby'
for sub in ['', r'\config', r'\data', r'\log', r'\transaction']:
    os.makedirs(D + sub, exist_ok=True)
shutil.copy2(ROOT + r'\build\ArenaLobby.exe', D + r'\ArenaLobby.exe')
t = open(ROOT + r'\tests\orig_run\arena-lobby.config.xml', encoding='utf-8').read()
t = t.replace(r'C:\serverside_re\arenalobby\tests\orig_run', r'C:\serverside_re\arenalobby\tests\our_run')
open(D + r'\arena-lobby.config.xml', 'w', encoding='utf-8').write(t)
shutil.copy2(ROOT + r'\ArenaLobby\config\ContentsRule.arenalobby.config.xml', D + r'\ContentsRule.arenalobby.config.xml')
shutil.copy2(ROOT + r'\ArenaLobby\ArenaLobby.man', D + r'\ArenaLobby.man')
for f in ['bsConsole_sv64.dll', 'XmlReader_sv64.dll', 'dbghelp.dll']:
    p = r'C:\serverside_re\postoffice\release\\' + f
    if not os.path.exists(p):
        p = ROOT + r'\analysis\orig\\' + f
    shutil.copy2(p, D + '\\' + f)
for src, dst in [(ROOT + r'\ArenaLobby\config', D + r'\config'), (ROOT + r'\ArenaLobby\data', D + r'\data')]:
    for f in os.listdir(src):
        if f.endswith('.xml'):
            shutil.copy2(src + '\\' + f, dst + '\\' + f)
print('our_run files:', len(os.listdir(D)))
