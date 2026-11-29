"""Assemble release/ from the verified build output and byte-identical production data."""
import os, shutil, hashlib
ROOT = r'C:\serverside_re\arenalobby'
REL = ROOT + r'\release'
if os.path.isdir(REL):
    shutil.rmtree(REL)
for sub in ['', r'\config', r'\data']:
    os.makedirs(REL + sub, exist_ok=True)

BIN = ROOT + r'\build'
for name in ['ArenaLobby.exe', 'arena-lobby.config.xml', 'ContentsRule.arenalobby.config.xml', 'ArenaLobby.man']:
    shutil.copy2(BIN + '\\' + name, REL + '\\' + name)
for name in ['arena-lobby-iplist.xml', 'arena-lobby-arenalist.xml']:
    shutil.copy2(BIN + r'\config\\' + name, REL + r'\config\\' + name)
for name in os.listdir(BIN + r'\data'):
    if name.endswith('.xml'):
        shutil.copy2(BIN + r'\data\\' + name, REL + r'\data\\' + name)

# ABI-compatible rebuilt companion DLLs (same export sets as the production ones).
for name in ['bsConsole_sv64.dll', 'XmlReader_sv64.dll']:
    shutil.copy2(r'C:\serverside_re\postoffice\release\\' + name, REL + '\\' + name)
shutil.copy2(ROOT + r'\analysis\orig\dbghelp.dll', REL + r'\dbghelp.dll')

# Verify config/data are byte-identical to the read-only production install.
pairs = [
    (r'D:\service\ArenaLobby\bin\arena-lobby.config.xml', REL + r'\arena-lobby.config.xml'),
    (r'D:\service\ArenaLobby\bin\ContentsRule.arenalobby.config.xml', REL + r'\ContentsRule.arenalobby.config.xml'),
    (r'D:\service\ArenaLobby\bin\ArenaLobby.man', REL + r'\ArenaLobby.man'),
]
for sub in ['arena-lobby-iplist.xml', 'arena-lobby-arenalist.xml']:
    pairs.append((r'D:\service\ArenaLobby\config\\' + sub, REL + r'\config\\' + sub))
for name in os.listdir(r'D:\service\ArenaLobby\data'):
    pairs.append((r'D:\service\ArenaLobby\data\\' + name, REL + r'\data\\' + name))
for a, b in pairs:
    ha = hashlib.sha256(open(a, 'rb').read()).hexdigest()
    hb = hashlib.sha256(open(b, 'rb').read()).hexdigest()
    assert ha == hb, (a, b, ha, hb)
print('release assembled; %d byte-identical config/data files verified' % len(pairs))
