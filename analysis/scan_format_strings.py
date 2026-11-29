import re
D=open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw','rb').read()
chars=set(b'hciqQfdoEUCubKsP;')
found=[]
for m in re.finditer(rb'[ -~]{6,200}', D):
    s=m.group()
    if len(s)>=10 and all(c in chars for c in s) and s[0:1] in (b'h',b'q',b'i'):
        found.append((m.start(), s.decode()))
print('found',len(found))
for off,s in sorted(found,key=lambda x:-len(x[1]))[:60]:
    print(hex(off), len(s), s)
