# revalida item 1: HUD certo entrando pelo CODIGO (sem passar por nenhuma fala)
from bot import *
e=Emu(); boot_to_title(e)
title_code(e,'2973538764')
e.shot('shots/fix/v2_mapa.png'); e.save_file('st_map_c1.bin')
e.press(A,2,10); e.run(250)
print('say_on',e.r16('say_on'),'bar_pending',e.r16('bar_pending'),'area',e.r16('cur_area'),'phase',e.r16('phase'))
e.shot('shots/fix/v2_escola_hud.png')
