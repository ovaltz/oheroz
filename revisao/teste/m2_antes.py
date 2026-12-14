"""print do menu ANTIGO (ROM de rom_fix/) para o relatorio 10: no mapa e dentro da Escola"""
from bot import *
import pwgen
e=Emu(); boot_to_title(e); title_code(e,pwgen.code(0x0B,0x07,0x0B,0x07)); e.run(60)
e.press(START,2,90); e.shot('shots/menu/antes_mapa.png',scale=1)
e.press(B,2,90); e.press(A,2,120)
for i in range(400):
    if e.r16('say_on')==1: e.press(A,2,6)
    else: e.step(0)
e.shot('shots/menu/antes_fase.png',scale=1)
e.step(START); e.step(START); e.run(90); e.shot('shots/menu/antes_fase_menu.png',scale=1)
