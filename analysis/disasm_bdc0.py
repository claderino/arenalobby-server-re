from capstone import Cs, CS_ARCH_X86, CS_MODE_64
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw', 'rb').read()
BASE = 0x7ff653400000
RVA = 0xBDC0
SIZE = 0x400
md = Cs(CS_ARCH_X86, CS_MODE_64)
for i in md.disasm(D[RVA:RVA+SIZE], BASE + RVA):
    s = i.op_str
    if any(k in s for k in ['fc7','fc8','0xff','cmp','jbe','ja ','jae','jb ']) or i.mnemonic.startswith('j'):
        print('%016x  %-10s %s' % (i.address, i.mnemonic, s))
