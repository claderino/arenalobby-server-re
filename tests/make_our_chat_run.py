import os, shutil
src = r'C:\serverside_re\arenalobby\tests\chat_run'
d = r'C:\serverside_re\arenalobby\tests\our_chat_run'
if os.path.exists(d):
    shutil.rmtree(d)
shutil.copytree(src, d)
shutil.copy2(r'C:\serverside_re\arenalobby\build\ArenaLobby.exe', d + r'\ArenaLobby.exe')
t = open(d + r'\arena-lobby.config.xml', encoding='utf-8').read()
t = t.replace(r'C:\serverside_re\arenalobby\tests\chat_run', r'C:\serverside_re\arenalobby\tests\our_chat_run')
open(d + r'\arena-lobby.config.xml', 'w', encoding='utf-8').write(t)
print('our_chat_run ready')
