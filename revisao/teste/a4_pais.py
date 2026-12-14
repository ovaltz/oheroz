"""Aura com a mae e o pai (pos-jogo, quadro 48x64: as copias da cabeca vao em 116-119).
uso: python a4_pais.py"""
from bot import *
import pwgen
import a1_aura
from a1_aura import aura_info, god, hold, snap, oam

e = Emu()
boot_to_title(e)
title_code(e, pwgen.code(0x3F, 0x1F, 0x3F, 0x1F, 1, 1))
e.run(60)
e.press(START, 2, 60)
e.press(UP, 2, 12)
e.press(RIGHT, 2, 20)
print('chr', e.r16('chr'))
e.press(A, 2, 60)
e.run(40)
e.press(DOWN, 2, 10); e.press(LEFT, 2, 10); e.press(UP, 2, 10); e.press(UP, 2, 10)
e.press(A, 2, 120)
print('na fase:', a1_aura.wait_play(e), 'chr', e.r16('chr'), 'stage', e.r16('cur_stage'))
for nm in ('p1_mae', 'p2_pai'):
    hold(e, 30, 0)
    snap(e, nm + '_0_parado')
    hold(e, 70, Y, nm + '_1_aura', every=4, shots=8)
    print(nm, aura_info(e), 'cabecas 116-119:', [oam(e, n)[0] and oam(e, n)[4] for n in range(116, 120)],
          'cabeca do jogador 13-14:', [oam(e, n)[0] and oam(e, n)[4] for n in (13, 14)])
    hold(e, 30, 0)
    print(nm, 'soltou:', aura_info(e), 'cabecas 116-119 visiveis:', [oam(e, n)[0] for n in range(116, 120)])
    if nm == 'p1_mae':          # menu dentro da fase: troca para o pai
        e.step(START); e.step(START)
        for i in range(32):
            e.step(0)
        e.run(10)
        e.press(RIGHT, 2, 20)
        e.press(B, 2, 2)
        for i in range(80):
            e.step(0)
            if e.r16('vbl_on') == 1:
                break
        e.run(40)
        print('chr', e.r16('chr'))
