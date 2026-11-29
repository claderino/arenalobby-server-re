"""Private, non-conflicting copy of GameDaemon01 for ArenaLobby success-path tests."""
import os, shutil
SRC = r'D:\service\GameDaemon01\bin'
D = r'C:\serverside_re\arenalobby\tests\gamed_run'
if os.path.isdir(D):
    shutil.rmtree(D)
os.makedirs(D + r'\log', exist_ok=True)
os.makedirs(D + r'\config', exist_ok=True)

# copy binaries only (data path stays read-only production)
for f in os.listdir(SRC):
    if f.endswith('.bak') or '.bak-' in f or f.endswith('.pdb'):
        continue
    src = os.path.join(SRC, f)
    if os.path.isfile(src):
        shutil.copy2(src, os.path.join(D, f))

cfg_path = D + r'\gamed.config.xml'
t = open(cfg_path, encoding='utf-8', errors='replace').read()

def setval(text, name, value):
    out = []
    for line in text.splitlines(True):
        if ("name='%s'" % name) in line:
            i = line.index("value='") + 7
            j = line.index("'", i)
            line = line[:i] + str(value) + line[j:]
        out.append(line)
    return ''.join(out)

repl = {
    'root-path': D + '\\',
    'log-path': D + r'\log\\',
    'config-path': D + r'\config\\',
    'cert': D + r'\cert-test.cfg',
    'public-port': '11100', 'internal-port': '21910', 'manage-port': '31910',
    'builder-port': '41910', 'alert-send-address': '127.0.0.1:22112',
    'managementd-port': '21912', 'petitiond-port': '5197',
    'lobby-port': '21810', 'cached-port': '20211',
    'arena-lobby-port': '21600', 'arena-lobby-address': '127.0.0.1',
    'arena-listen-port': '20111', 'chatting-server-port': '10354',
    'chatting-server-client-port': '10341', 'craft-agent-port': '21010',
    'postoffice-agent-port': '20511', 'market-dealer-agent-port': '20610',
    'market-reader-agent-port': '20710', 'proxyd-auth-port': '21610',
    'sns-writerd-game-port': '9013', 'account-inventory-port': '21711',
    'smartcoupond-port': '22010', 'achievementd-port': '22210',
    'duelbotd-port': '22410', 'ranking-port': '22511', 'mobile-gate-port': '20113',
    'worker-thread': '1', 'dump-type': '0',
}
for k, v in repl.items():
    t = setval(t, k, v)
open(cfg_path, 'w', encoding='utf-8').write(t)

# test cert: trusted connection to the existing *_RE test database (no secrets)
open(D + r'\cert-test.cfg', 'w', encoding='ascii').write(
    'DRIVER={ODBC Driver 17 for SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=BlGame01_RE;Trusted_Connection=yes;')
print('gamed_run ready:', D)
