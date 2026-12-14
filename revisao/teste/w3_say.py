# fala dentro da fase (say): abertura "Meu macarraaao!!" a partir de st_w1_intro_<tag>.bin + conferencia do mapa do BG3
import sys, ctypes as C
from bot import *
tag=sys.argv[1]
e=Emu(); e.load_file('st_w1_intro_%s.bin'%tag); e.run(5)
e.shot('shots/w1/%s/say_shout.png'%tag)
L=e.lib; v=bytes((C.c_uint8*L.retro_get_memory_size(3)).from_address(L.retro_get_memory_data(3)))
m=lambda r,c: (v[(0x7C00+r*32+c)*2]|(v[(0x7C00+r*32+c)*2+1]<<8))&0x3ff
print('say_on',e.r16('say_on'))
for r in range(1,23): print('r%02d'%r, ['%03x'%m(r,c) for c in (1,2,3,7,28,29,30)])
