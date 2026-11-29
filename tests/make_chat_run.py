import os, shutil
src = r'C:\serverside_re\arenalobby\tests\orig_run'
d = r'C:\serverside_re\arenalobby\tests\chat_run'
if os.path.exists(d):
    shutil.rmtree(d)
shutil.copytree(src, d)
t = open(d + r'\arena-lobby.config.xml', encoding='utf-8').read()
t = t.replace(r'C:\serverside_re\arenalobby\tests\orig_run', r'C:\serverside_re\arenalobby\tests\chat_run')
t = t.replace("name='chatting-server-enable' value='no'", "name='chatting-server-enable' value='yes'")
open(d + r'\arena-lobby.config.xml', 'w', encoding='utf-8').write(t)
print('chat_run ready, enable=yes:', "value='yes'" in [l for l in t.splitlines() if 'chatting-server-enable' in l][0])
