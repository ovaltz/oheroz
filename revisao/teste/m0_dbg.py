from bot import *
import pwgen
e=Emu(); boot_to_title(e); title_code(e,pwgen.code(0x0B,0x07,0x0B,0x07)); e.run(60)
e.press(A,2,120)
for i in range(400):
    if e.r16('say_on')==1: e.press(A,2,6)
    else: e.step(0)
e.save_file('st_m_escola.bin')
print('phase',e.r16('phase'),'vbl_on',e.r16('vbl_on'),'pause_ok?',e.r16('tf_t'),e.r16('in_room'))
for i in range(30):
    e.step(START if i<2 else 0)
    print(i,'vbl_on',e.r16('vbl_on'),'mn_t',e.r16('mn_t'),'mn_cur',e.r16('mn_cur'))
e.run(30)
for i in range(40):
    e.step(B if i<2 else 0)
    if i%4==0: print('B',i,'vbl_on',e.r16('vbl_on'),'mn_t',e.r16('mn_t'))
