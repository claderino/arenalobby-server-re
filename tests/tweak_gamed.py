p = r'C:\serverside_re\arenalobby\tests\gamed_run\gamed.config.xml'
s = open(p, encoding='utf-8').read()
for name, val in [('worker-thread', '0'), ('dump-type', '2'),
                  ('cert', r'D:\service\DBConfig\Gamed01.cfg')]:
    out = []
    for line in s.splitlines(True):
        if "name='" + name + "'" in line:
            i = line.index("value='") + 7
            j = line.index("'", i)
            line = line[:i] + val + line[j:]
        out.append(line)
    s = ''.join(out)
open(p, 'w', encoding='utf-8').write(s)
print('config tweaked')
