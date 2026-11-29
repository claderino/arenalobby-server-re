p = r'C:\serverside_re\arenalobby\tests\gamed_run\gamed.config.xml'
s = open(p, encoding='utf-8').read()
out = []
for line in s.splitlines(True):
    if "name='dump-type'" in line:
        i = line.index("value='") + 7
        j = line.index("'", i)
        line = line[:i] + '0' + line[j:]
    out.append(line)
open(p, 'w', encoding='utf-8').write(''.join(out))
print('dump-type=0')
