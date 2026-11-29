"""Isolated private chat_run copy on alternate private ports (avoids sibling agents)."""
import os, shutil

src = r'C:\serverside_re\arenalobby\tests\chat_run'
dst = r'C:\serverside_re\arenalobby\tests\chat_run_alt'
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)
cfg = os.path.join(dst, 'arena-lobby.config.xml')
t = open(cfg, encoding='utf-8').read()
t = t.replace("name='internal-port' value='21600'", "name='internal-port' value='21601'")
t = t.replace("name='manage-port' value='31600'", "name='manage-port' value='31601'")
t = t.replace(src, dst)
open(cfg, 'w', encoding='utf-8').write(t)
print('alt dir:', dst)
print('internal 21601, manage 31601, chatting 10354, enable=yes')
