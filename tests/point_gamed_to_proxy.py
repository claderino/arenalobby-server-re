import shutil
shutil.copy2(r'C:\serverside_re\game\GameDaemon\build\GameDaemon.exe',
             r'C:\serverside_re\arenalobby\tests\gamed_run\GameDaemon.exe')
p = r'C:\serverside_re\arenalobby\tests\gamed_run\gamed.config.xml'
s = open(p, encoding='utf-8').read()
for name, val in [('arena-lobby-port', '21601'), ('arena-lobby-adress', '127.0.0.1')]:
    out = []
    for line in s.splitlines(True):
        if "name='" + name + "'" in line:
            i = line.index("value='") + 7
            j = line.index("'", i)
            line = line[:i] + val + line[j:]
        out.append(line)
    s = ''.join(out)
open(p, 'w', encoding='utf-8').write(s)
print('gamed -> proxy 21601')
