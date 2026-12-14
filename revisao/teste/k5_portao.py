"""13: rua da Escola com o portao novo e o brilho (teleporta e redesenha pela pausa)."""
from bot import *
from a1_aura import oam, god
OUT = 'shots/k13'
e = Emu(); e.load_file('st_k13e_a02.bin'); e.run(90)
e.w16('px', (800 - 16) << 4); e.run(30)
e.press(START, 2, 90); e.press(START, 2, 90)
print('cam', e.r16('cam_x'), 'phase', e.r16('phase'))
e.shot('%s/p_rua_portao.png' % OUT)
k = 0
for i in range(300):
    god(e); e.step(0)
    if oam(e, 58)[0] and k < 8:
        e.shot('%s/p_brilho_%03d.png' % (OUT, i)); k += 1
print('quadros com brilho:', k)
