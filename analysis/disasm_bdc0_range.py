from capstone import Cs, CS_ARCH_X86, CS_MODE_64
import sys
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw', 'rb').read()
BASE = 0x7ff653400000
start = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0xbe40
end = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0xbf50
md = Cs(CS_ARCH_X86, CS_MODE_64)
for i in md.disasm(D[start:end], BASE + start):
    print('%016x  %-10s %s' % (i.address, i.mnemonic, i.op_str))
