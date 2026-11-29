import re
t=open(r'C:\serverside_re\game\analysis\decomp\unknown.c',encoding='utf-8',errors='replace').read()
m=re.search(r'(?i)// ===== sub_0*86a50\s+(\S+)',t)
print('header:',t[m.start():m.start()+120].split('\n')[0])
n=t.find('// ===== sub_',m.start()+10)
lines=t[m.start():n].splitlines()
for i,l in enumerate(lines[:60]):
    print('%3d %s'%(i,l[:220]))
