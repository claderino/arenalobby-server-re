import re
t=open(r'C:\serverside_re\game\analysis\decomp\unknown.c',encoding='utf-8',errors='replace').read()
m=re.search(r'(?i)// ===== sub_0*286b0\s+(\S+)',t)
n=t.find('// ===== sub_',m.start()+10)
b=t[m.start():n]
print('body chars',len(b))
for s in re.findall(r'"([^"\\n]{2,160})"',b)[:60]:
    print(repr(s))
