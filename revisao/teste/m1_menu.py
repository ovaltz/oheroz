"""Menu de pausa novo (revisao/10): testes no mapa, na fase, no chefe, na fase 8 e no pos-jogo.

uso: python m1_menu.py <cenario> [tag]
  mapa     codigo com 3 chefes -> START no mapa -> navega -> veste o Pirata -> volta
  fase     Escola ja vencida -> START na fase -> navega -> fecha; compara a tela e a VRAM antes x depois
  roupa    Escola -> START -> escolhe Mega Man -> transformacao
  voltar   Escola ja vencida -> START -> VOLTAR AO MAPA
  posjogo  codigo de jogo zerado -> START no mapa -> mae -> pai -> volta ao oDantz; entra numa fase com a mae
  state    python m1_menu.py state arquivo.bin tag   (abre e fecha o menu a partir de um save state: chefe, fase 8)
"""
import sys
import ctypes as C
from bot import *
import pwgen

OUT = 'shots/menu'
os.makedirs(OUT, exist_ok=True)


def vram(e):
    p = e.lib.retro_get_memory_data(3)
    return np.frombuffer(bytes((C.c_uint8 * 65536).from_address(p)), np.uint8)


def frame(e):
    return np.array(e.image())


def snap(e, name):
    e.shot('%s/%s.png' % (OUT, name), scale=1)


def wait_play(e, n=600):
    """espera a fase comecar de verdade (fase em PH_PLAY e sem caixa de fala)"""
    for i in range(n):
        if e.r16('phase') in (1, 3) and e.r16('say_on') != 1 and e.r16('vbl_on') == 1:
            return True
        if e.r16('say_on') == 1:
            e.press(A, 2, 6)
        else:
            e.step(0)
    return False


def menu_open(e, tag, film=True):
    """aperta START e filma a abertura quadro a quadro"""
    e.step(START); e.step(START)
    shots = []
    for i in range(32):
        e.step(0)
        if film and (i % 2) == 1:
            snap(e, '%s_abre_%02d' % (tag, i)); shots.append('%s/%s_abre_%02d.png' % (OUT, tag, i))
    e.run(10)
    return shots


def compare(tag, f0, f1, v0, v1):
    d = (np.abs(f0.astype(int) - f1.astype(int)).sum(2) > 0)
    print('%s: pixels diferentes antes x depois: %d' % (tag, int(d.sum())))
    if d.any():
        ys, xs = np.nonzero(d)
        print('   caixa: x %d-%d y %d-%d' % (xs.min(), xs.max(), ys.min(), ys.max()))
    for name, a, b in (('OBJ 1a', 0x0000, 0x2000), ('OBJ 2a', 0x2000, 0x4000), ('HUD', 0x4000, 0x4400),
                       ('fase', 0x4400, 0xE000), ('mapa BG1', 0xE000, 0xF000), ('mapa BG2', 0xF000, 0xF800), ('mapa BG3', 0xF800, 0x10000)):
        n = int((v0[a:b] != v1[a:b]).sum())
        print('   VRAM %-9s bytes diferentes: %d' % (name, n))


def stage_from_map(e, idx_moves):
    for k in idx_moves:
        e.press(k, 2, 10)
    e.press(A, 2, 120)
    return wait_play(e)


def main():
    cen = sys.argv[1]
    tag = sys.argv[-1] if len(sys.argv) > 2 else cen
    e = Emu()
    if cen == 'state':
        e.load_file(sys.argv[2])
        e.run(2)
        tag = sys.argv[3]
        for i in range(3000):                    # espera a fala do chefe fechar e a luta andar
            if e.r16('say_on') == 1:
                e.press(A, 2, 6)
                continue
            e.step(0)
            if i > 200 and e.r16('vbl_on') == 1 and e.r16('phase') in (1, 3):
                break
        e.run(int(sys.argv[4]) if len(sys.argv) > 5 else 60)
        f0 = frame(e); v0 = vram(e); snap(e, tag + '_0_antes')
        print('area', e.r16('cur_area'), 'phase', e.r16('phase'), 'stage', e.r16('cur_stage'), 'chr', e.r16('chr'))
        menu_open(e, tag)
        snap(e, tag + '_1_menu')
        e.press(DOWN, 2, 8); snap(e, tag + '_2_desce')
        e.press(B, 2, 2)
        for i in range(60):
            e.step(0)
            if e.r16('vbl_on') == 1:
                break
        e.run(20)            # fade in (o jogo fica parado ate acabar)
        f1 = frame(e); v1 = vram(e); snap(e, tag + '_3_depois')
        compare(tag, f0, f1, v0, v1)
        e.run(60); snap(e, tag + '_4_depois_1s')
        print('phase', e.r16('phase'), 'et_hp', e.r16('et_hp'), 'p_hp', e.r16('p_hp'))
        return
    boot_to_title(e)
    if cen == 'posjogo':
        code = pwgen.code(0x3F, 0x1F, 0x3F, 0x1F, 1, 1)
    elif cen == 'fase8':
        code = pwgen.code(0x3F, 0x1F, 0x3F, 0x1F, 0, 1)        # fase final liberada (o cursor do mapa comeca nela)
    else:
        code = pwgen.code(0x0B, 0x07, 0x0B, 0x07)         # Escola, Praia e Shopping vencidos
    title_code(e, code)
    e.run(60)
    print('codigo', code, 'beaten', hex(e.r16('beaten')), 'outfits', hex(e.r16('outfit_unlocked')), 'fin_done', e.r16('fin_done'))
    snap(e, tag + '_mapa')
    if cen in ('mapa', 'posjogo'):
        e.press(START, 2, 60)
        snap(e, tag + '_1_menu')
        if cen == 'mapa':
            for k, nm in ((DOWN, '2_baixo'), (DOWN, '3_baixo'), (DOWN, '4_megaman'), (DOWN, '5_db_falta'), (UP, '6_sobe')):
                e.press(k, 2, 12); snap(e, tag + '_' + nm)
            e.press(UP, 2, 12); e.press(UP, 2, 12); snap(e, tag + '_7_pirata')
            e.press(A, 2, 60)
            print('sel_outfit', e.r16('sel_outfit'), '(2 = pirata)')
            e.run(40); snap(e, tag + '_8_volta_mapa')
        else:
            print('chr', e.r16('chr'), 'cur', e.r16('mn_cur'))
            e.press(UP, 2, 12); snap(e, tag + '_2_capsula')
            e.press(RIGHT, 2, 20); snap(e, tag + '_3_mae')
            print('chr', e.r16('chr'))
            e.press(DOWN, 2, 12); snap(e, tag + '_3b_mae_baixo')
            e.press(RIGHT, 2, 20); snap(e, tag + '_4_pai')
            e.press(RIGHT, 2, 20); snap(e, tag + '_5_odantz')
            e.press(RIGHT, 2, 20)
            print('chr', e.r16('chr'), '(1 = mae)')
            e.press(A, 2, 60)
            e.run(40); snap(e, tag + '_6_mapa')
            # entra na Escola com a mae e abre o menu la dentro
            e.press(DOWN, 2, 10); e.press(LEFT, 2, 10); e.press(UP, 2, 10); e.press(UP, 2, 10)
            e.run(10); snap(e, tag + '_7_mapa_escola')
            e.press(A, 2, 120)
            print('na fase:', wait_play(e), 'chr', e.r16('chr'), 'stage', e.r16('cur_stage'))
            e.run(30)
            menu_open(e, tag + '_fase', film=False)
            snap(e, tag + '_8_menu_fase_mae')
            e.press(RIGHT, 2, 20); snap(e, tag + '_9_menu_fase_pai')
            e.press(B, 2, 80); e.run(30); snap(e, tag + '_10_fase_pai')
            print('chr', e.r16('chr'), '(2 = pai)', 'phase', e.r16('phase'))
        return
    # fases: entra na Escola (quadro 0, o cursor comeca nele); fase8: o meio do mapa
    e.press(A, 2, 120)
    if cen == 'fase8':
        cen = 'fase'
    print('na fase:', wait_play(e), 'stage', e.r16('cur_stage'), 'phase', e.r16('phase'))
    b = Bot(e, None, OUT, every=0, tag=tag)
    for i in range(200):
        b.tick()
    e.run(3)
    f0 = frame(e); v0 = vram(e); snap(e, tag + '_0_antes')
    st = e.save()
    shots = menu_open(e, tag)
    snap(e, tag + '_1_menu')
    if cen == 'fase':
        for k, nm in ((DOWN, '2_baixo'), (UP, '3_cima'), (UP, '4_cima'), (UP, '5_voltar')):
            e.press(k, 2, 12); snap(e, tag + '_' + nm)
        e.press(B, 2, 2)
        for i in range(60):
            e.step(0)
            if e.r16('vbl_on') == 1:
                break
        e.run(20)
        f1 = frame(e); v1 = vram(e); snap(e, tag + '_6_depois')
        compare(tag, f0, f1, v0, v1)
        e.run(30); snap(e, tag + '_7_depois_meio_s')
        sheet(shots, '%s/_%s_abrir.png' % (OUT, tag), cols=4)
    elif cen == 'roupa':
        print('outfit antes', e.r16('outfit'))
        e.press(DOWN, 2, 12); e.press(DOWN, 2, 12); e.press(DOWN, 2, 12)
        snap(e, tag + '_2_megaman_falta')
        e.press(A, 2, 12); snap(e, tag + '_2b_megaman_nao_veste')
        e.press(UP, 2, 12); e.press(UP, 2, 12)
        snap(e, tag + '_2c_treinador')
        e.press(A, 2, 2)
        for i in range(60):
            e.step(0)
            if e.r16('vbl_on') == 1:
                break
        for k in range(6):
            e.run(8); snap(e, tag + '_3_transforma_%d' % k)
        e.run(30); snap(e, tag + '_4_depois')
        print('outfit depois', e.r16('outfit'), '(1 = treinador)', 'sel_outfit', e.r16('sel_outfit'))
    elif cen == 'voltar':
        for i in range(6):
            e.press(UP, 2, 8)
        snap(e, tag + '_2_voltar')
        e.press(A, 2, 150)
        snap(e, tag + '_3_mapa')
        print('stage_done', e.r16('stage_done'), 'vbl_on', e.r16('vbl_on'))
        e.press(RIGHT, 2, 30); snap(e, tag + '_4_mapa_anda')


if __name__ == '__main__':
    main()
