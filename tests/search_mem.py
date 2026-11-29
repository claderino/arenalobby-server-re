"""Search the process memory image for A2G handshake strings."""
import re

D = r'C:\serverside_re\arenalobby\analysis\mem\image.raw'
data = open(D, 'rb').read()
print('image size', len(data))
pats = [b'A2G', b'PROTOCOL_VERSION', b'protocolVersion', b'ChattingServerChannel',
        b'HandleChatting', b'connect to', b'send server id', b'BNS-CHATTING']
for pat in pats:
    print('===', pat)
    hits = list(re.finditer(re.escape(pat), data))
    print('count', len(hits))
    for m in hits[:20]:
        s = max(0, m.start() - 160)
        e = min(len(data), m.end() + 240)
        seg = data[s:e]
        txt = ''.join(chr(c) if 32 <= c < 127 else '.' for c in seg)
        print(hex(m.start()), txt)
