"""13: porta-retrato depois do Sahur (todos os itens): sequestro -> mensagem do pai -> mapa com a fase final.
Tambem: o mesmo porta-retrato ANTES do Sahur so mostra as falas (nao libera nada)."""
import sys, os
from bot import *
from a1_aura import god
OUT = 'shots/k13'
def visit(tag, beaten):
    e = Emu()
    e.load_file('st_k13_a23.bin')
    e.w16('beaten', beaten)
    e.run(90)
    e.w16('px', (1180 + 40 - 16) << 4)
    e.run(30)
    e.press(UP, 2, 60)
    print(tag, 'area', e.r16('cur_area'))
    for i in range(1400):
        if e.r16('say_on') == 1:
            e.run(8); e.shot('%s/%s_%05d.png' % (OUT, tag, e.frames)); e.press(A, 3, 10); continue
        if i % 20 == 0: e.shot('%s/%s_%05d.png' % (OUT, tag, e.frames))
        e.run(4, RIGHT if e.r16('cur_area') == 25 else (A if i % 10 == 0 else 0))
    print(tag, 'kid_mode', e.r16('kid_mode'), 'fin_unl', e.r16('fin_unl'), 'cur_area', e.r16('cur_area'))
    e.save_file('st_k13_%s_fim.bin' % tag)
visit('c_antes', 0x3B)
visit('c_depois', 0x3F)
