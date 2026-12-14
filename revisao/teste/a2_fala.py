"""Aura x caixa de fala (revisao/11): farmando aura, uma fala abre (say_req); a aura some com a caixa e nao volta sozinha.
uso: python a2_fala.py   (entra na Escola pelo codigo)"""
from bot import *
from a1_aura import aura_info, god, snap, hold
import a1_aura
import pwgen
e = Emu()
boot_to_title(e)
title_code(e, pwgen.code(0x3F, 0x1F, 0, 0))
e.run(60)
e.press(A, 2, 120)
print('na fase:', a1_aura.wait_play(e))
hold(e, 40, 0)
hold(e, 80, Y)
snap(e, 'f_0_aura'); print('aura:', aura_info(e))
e.w16('say_req', 1)                 # SAY_SHOUT ("Meu macarraaao!!")
for i in range(40):
    e.step(Y)
snap(e, 'f_1_caixa'); print('caixa aberta (say_on %d):' % e.r16('say_on'), aura_info(e))
e.run(20)
e.press(A, 2, 10)
for i in range(120):
    if e.r16('say_on') != 1:
        break
    e.press(A, 2, 10)
e.run(20)
snap(e, 'f_2_fechou'); print('fechou (say_on %d):' % e.r16('say_on'), aura_info(e), 'p_charge', e.r16('p_charge'))
