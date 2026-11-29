"""Build a CreateRoom packet with correct nested C-blocks from the recovered format."""
import struct
FMT = 'hqqQcQQCCoqqqqhQQiiccccccsqqbCQi;;;'
W = {'c':1,'Q':1,'h':2,'E':2,'U':2,'C':2,'u':2,'i':4,'d':4,'f':4,'q':8,'o':16}

def fields(fmt, counts, values, pos=0, depth=0):
    """Return (bytes, new_pos) for one block, consuming counts/values lists."""
    out = b''
    i = 0
    while i < len(fmt):
        ch = fmt[i]
        if ch == ';':
            return out, pos
        if ch == 'C':
            # find matching ';' for this block
            level = 1; j = i + 1
            while j < len(fmt) and level:
                if fmt[j] == 'C': level += 1
                elif fmt[j] == ';': level -= 1
                j += 1
            inner = fmt[i+1:j-1]
            n = counts[pos] if pos < len(counts) else 1
            pos += 1
            out += struct.pack('<H', n)
            for _ in range(n):
                b, pos = fields(inner, counts, values, pos, depth+1)
                out += b
            i = j
            continue
        if ch == 's':
            n = counts[pos] if pos < len(counts) else 0; pos += 1
            out += struct.pack('<H', n) + b'\x00' * (n*2)
            i += 1; continue
        if ch == 'b':
            n = counts[pos] if pos < len(counts) else 0; pos += 1
            out += struct.pack('<H', n) + b'\x00' * n
            i += 1; continue
        v = values[pos] if pos < len(values) else 0
        pos += 1
        width = W[ch]
        if ch == 'c': out += struct.pack('<B', v & 0xff)
        elif ch == 'h': out += struct.pack('<H', v & 0xffff)
        elif ch == 'i': out += struct.pack('<I', v & 0xffffffff)
        elif ch == 'q': out += struct.pack('<Q', v)
        elif ch == 'o': out += bytes(16)
        else: out += bytes(width)
        i += 1
    return out, pos

def build(counts, values):
    body, _ = fields(FMT[1:], counts, values)
    return struct.pack('<H', 2 + len(body)) + body

if __name__ == '__main__':
    # all C counts = 1, six scalar values = 1..6, remaining values default 0
    pkt = build([1,1,1], [1,2,3,4,5,6])
    print('size', len(pkt), pkt.hex())
