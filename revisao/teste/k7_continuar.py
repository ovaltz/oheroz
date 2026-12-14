"""13: game over na fase final -> CONTINUAR recomeca na area atual (antes: volta ao 67, area 26)."""
from bot import *
from run_stage import BossBot
OUT = 'shots/k13'
e = Emu(); e.load_file('st_k13m_a27.bin'); e.run(60)
print('antes: area', e.r16('cur_area'), 'vidas', e.r16('p_lives'))
e.w16('p_lives', 1)
b = BossBot(e, None, None, every=0, tag='x')
for i in range(20000):
    e.w16('p_hp', 1); e.w16('p_inv', 0); e.w16('p_dash', 0)
    b.tick()
    if e.r16('phase') == 12: break
print('morreu, quadro', e.frames, 'phase', e.r16('phase'))
e.run(200); e.shot('%s/m_gameover.png' % OUT)
e.press(A, 3, 200)
e.run(100); e.shot('%s/m_continuar.png' % OUT)
print('depois do CONTINUAR: area', e.r16('cur_area'), 'vidas', e.r16('p_lives'), 'cur_stage', e.r16('cur_stage'))
