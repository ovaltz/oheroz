"""13: efeitos novos. uso: python k4_fx.py escola|chefe|bloco|carga|roupa"""
import sys, os
from bot import *
from a1_aura import oam, god
from run_stage import BossBot
OUT = 'shots/k13'
os.makedirs(OUT, exist_ok=True)
what = sys.argv[1]

def vis(e, n):
    return oam(e, n)[0]

if what == 'escola':
    e = Emu(); e.load_file('st_k13e_a02.bin'); e.run(90)
    e.w16('px', (840 - 16) << 4); e.run(30)
    k = 0
    for i in range(400):
        god(e); e.step(0)
        if vis(e, 58) and k < 6 and i % 2 == 0:
            e.shot('%s/e_brilho_%04d.png' % (OUT, i)); k += 1
    e.shot('%s/e_portao.png' % OUT)
    # entra na sala pelo portao novo
    e.w16('px', (924 - 16) << 4); e.run(20); e.press(UP, 3, 60)
    print('in_room', e.r16('in_room')); e.shot('%s/e_sala.png' % OUT)
    # inimigos: combo
    e = Emu(); e.load_file('st_k13e_a02.bin'); e.run(90)
    b = Bot(e, None, None, every=0, tag='x'); n = 0; hits = []
    last = None
    for i in range(1500):
        god(e)
        hp = [e.r16('e_hp+%d' % (2 * j)) for j in range(8)]
        if last and hp != last: hits.append((e.frames, [a - c for a, c in zip(last, hp)]))
        last = hp
        b.tick()
        if vis(e, 5) and n < 8: e.shot('%s/e_faisca_%05d.png' % (OUT, e.frames)); n += 1
    print('acertos em inimigos (quadro, dano por inimigo):', hits[:20])

if what == 'chefe':
    e = Emu(); e.load_file('st_k13e_boss.bin')
    b = BossBot(e, print, OUT, every=0, tag='c')
    hits = []; hp0 = e.r16('et_hp'); n = m = 0; t = 0
    for i in range(3000):
        god(e)
        if i in (60, 400, 800) and e.r16('outfit') != 5 and e.r16('say_on') != 1: e.press(L, 3, 40)   # veste o Chapolin (fraqueza do 67)
        b.tick()
        hp = e.r16('et_hp')
        if hp < hp0: hits.append((e.frames, hp0 - hp, e.r16('outfit'))); hp0 = hp
        if vis(e, 57) and oam(e, 57)[3] == 232 and n < 10 and e.frames % 2 == 0:
            e.shot('%s/c_icone_%05d.png' % (OUT, e.frames)); n += 1
        if vis(e, 5) and m < 10 and e.frames % 3 == 0:
            e.shot('%s/c_faisca_%05d.png' % (OUT, e.frames)); m += 1
        if e.r16('phase') != 3: break
    print('acertos no chefe (quadro, dano, roupa):', hits)
    d = [hits[k + 1][0] - hits[k][0] for k in range(len(hits) - 1)]
    print('intervalos entre acertos (quadros do emulador, 2 por quadro do jogo):', d)

if what == 'bloco':
    e = Emu(); e.load_file('st_k13c_a19.bin'); e.run(90)
    e.w16('px', (100 - 16) << 4); e.run(20)
    e.shot('%s/b_bloco_inteiro.png' % OUT)
    print('anda contra o bloco'); e.run(90, RIGHT); print('px', e.r16('px') >> 4, '(bloco em 160)')
    e.run(4); e.run(2, Y)
    for i in range(10):
        e.run(2); e.shot('%s/b_tink_%02d.png' % (OUT, i))
    e.run(20, LEFT); e.run(4)
    print('bk_st', e.r16('bk_st'))
    e.run(30)
    e.run(14, B); e.run(4)                      # pulo e pisao
    e.run(6, DOWN | Y); e.run(30, DOWN)
    for i in range(12):
        e.run(3); e.shot('%s/b_pisao_%02d.png' % (OUT, i))
    print('bk_st', e.r16('bk_st'), 'itens', [e.r16('it_k+%d' % (2 * k)) for k in range(4)], [e.r16('it_t+%d' % (2 * k)) for k in range(4)])
    e.run(60); e.shot('%s/b_milkshake.png' % OUT)

if what == 'carga':
    e = Emu(); e.load_file('st_k13e_a02.bin'); e.run(90); e.w16('big_ok', 1); e.run(4)
    seen = []
    for i in range(110):
        e.step(Y if i < 100 else 0)
        god(e)
        c = e.r16('p_charge')
        if i % 6 == 0: e.shot('%s/g_carga_%03d_c%03d.png' % (OUT, i, c))
        seen.append(c)
    print('p_charge ao longo do tempo (a cada 10 quadros do emulador):', seen[::10], 'p_lvl', e.r16('p_lvl'), 'pj_lvl', e.r16('pj_lvl'))

if what == 'roupa':
    e = Emu(); e.load_file('st_k13e_a02.bin'); e.run(90)
    e.press(L, 3, 60); print('vestida', e.r16('outfit'))
    e.w16('p_hp', 1); e.w16('p_inv', 0)
    b = Bot(e, None, None, every=0, tag='x')
    for i in range(3000):
        b.tick()
        if e.r16('phase') == 1 and e.r16('p_lives') < 3 and e.r16('p_hp') > 1: break
    print('depois de morrer: vidas', e.r16('p_lives'), 'outfit', e.r16('outfit'))
    e.run(20); e.shot('%s/r_depois_morte.png' % OUT)
