"""Isolated private chat copy on chatting port 10355 (10354 is used by a sibling test)."""
import os, shutil

src = r'C:\serverside_re\arenalobby\tests\chat_run_alt'
dst = r'C:\serverside_re\arenalobby\tests\chat_run_alt2'
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)
cfg = os.path.join(dst, 'arena-lobby.config.xml')
t = open(cfg, encoding='utf-8').read()
t = t.replace(src, dst)
t = t.replace("name='internal-port' value='21601'", "name='internal-port' value='21603'")
t = t.replace("name='manage-port' value='31601'", "name='manage-port' value='31603'")
t = t.replace("name='chatting-server-port' value='10354'", "name='chatting-server-port' value='10355'")
open(cfg, 'w', encoding='utf-8').write(t)
print('alt2 dir:', dst, 'internal=21603 manage=31603 chatting=10355')
