"""Make an isolated private chatting-enabled copy in the approved temp area."""
import os, shutil

src = r'C:\serverside_re\arenalobby\tests\chat_run_alt'
dst = r'C:\Users\Administrator\AppData\Local\Temp\2\opencode\a2gprobe'
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)
cfg = os.path.join(dst, 'arena-lobby.config.xml')
t = open(cfg, encoding='utf-8').read()
t = t.replace(src, dst)
t = t.replace("name='internal-port' value='21601'", "name='internal-port' value='21602'")
t = t.replace("name='manage-port' value='31601'", "name='manage-port' value='31602'")
open(cfg, 'w', encoding='utf-8').write(t)
print('isolated private dir:', dst)
