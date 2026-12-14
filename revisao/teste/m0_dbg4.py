from bot import *
import pwgen
e=Emu(); boot_to_title(e); title_code(e,pwgen.code(0x3F,0x1F,0x3F,0x1F,1,1)); e.run(60)
e.press(START,2,60); e.press(UP,2,12)
print('cur',e.r16('mn_cur'),'chr',e.r16('chr'),'pad',hex(e.r16('mn_pad')))
for i in range(30):
    e.step(RIGHT if i<3 else 0)
    print(i,'cur',e.r16('mn_cur'),'chr',e.r16('chr'),'padn',hex(e.r16('padn')),'mn_pad',hex(e.r16('mn_pad')),'t',e.r16('mn_t'))
