import struct
D = open(r'C:\serverside_re\arenalobby\analysis\mem\image.raw', 'rb').read()
BASE = 0x7ff653400000
def ascii_at(va, n=100):
    rva = va - BASE
    if not (0 <= rva < len(D)): return ''
    b = D[rva:rva+n]
    s = b.split(b'\x00')[0]
    try: return s.decode('ascii') if all(32 <= c < 127 for c in s) else ''
    except Exception: return ''
print('DAT_491fa0 as qwords:')
for off in range(0x91fa0, 0x91fe0, 8):
    v = struct.unpack_from('<Q', D, off)[0]
    print(hex(off), hex(v), repr(ascii_at(v)))
