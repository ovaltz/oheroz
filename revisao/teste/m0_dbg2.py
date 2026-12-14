from bot import *
import pwgen
e=Emu(); boot_to_title(e); title_code(e,pwgen.code(0x0B,0x07,0x0B,0x07)); e.run(60)
e.press(A,2,120)
for i in range(300):
    if e.r16('say_on')==1: e.press(A,2,6)
    else: e.step(0)
e.step(START); e.step(START)
a=e.syms['mn_hwin']; g=e.syms['mn_hglt']
for i in range(30):
    e.step(0)
    print(i, 'hwin', bytes(e.ram[a:a+12]).hex(' '), 'hglt', bytes(e.ram[g:g+9]).hex(' '))
    e.shot('shots/menu/dbg_%02d.png'%i, scale=1)
