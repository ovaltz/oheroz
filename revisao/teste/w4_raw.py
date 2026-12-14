import sys, ctypes as C
from bot import *
tag=sys.argv[1]; st=sys.argv[2]
e=Emu(); e.load_file(st); e.run(int(sys.argv[3]) if len(sys.argv)>3 else 5)
L=e.lib; v=bytes((C.c_uint8*L.retro_get_memory_size(3)).from_address(L.retro_get_memory_data(3)))
m=lambda r,c: (v[(0x7C00+r*32+c)*2]|(v[(0x7C00+r*32+c)*2+1]<<8))
for r in (5,7,8,10,11,15): print('r%02d'%r, ['%04x'%m(r,c) for c in (0,1,2,3,10,29,30)])
print('tile0@0x1000', v[0x2000:0x2010].hex(), ' tile256@0x1800', v[0x3000:0x3010].hex())
