import sys
path = sys.argv[1]
new = sys.argv[2]
t = open(path, encoding='utf-8').read()
lines = []
for l in t.splitlines(True):
    if "name='chatting-server-port'" in l:
        i = l.index("value='") + 7
        j = l.index("'", i)
        l = l[:i] + new + l[j:]
    lines.append(l)
open(path, 'w', encoding='utf-8').write(''.join(lines))
print('chatting-server-port ->', new)
