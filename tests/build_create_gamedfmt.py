"""Build CreateRoom using the format found in the GameDaemon sender (sub_86A50)."""
import struct, sys
sys.path.insert(0, r'C:\serverside_re\arenalobby\tests')
from build_create_full import fields
FMT='hqqQqhihhcccQCc;CCoqqqqhQQiiccccccsqqbCQi;;;'

def build(counts, values):
    body,_ = fields(FMT[1:], counts, values)
    return struct.pack('<H',2+len(body))+body

if __name__=='__main__':
    p=build([1,1,1,1],[1,2,3,4,1,1,1,1,1,1,1,1])
    print('size',len(p),p.hex())
