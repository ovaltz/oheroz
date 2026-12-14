"""Aura feita pelo jogo (revisao/11): parado segurando Y em cada roupa, andando, menu de pausa.

uso: python a1_aura.py [tag]     (OHEROZ_ROM / OHEROZ_SYM escolhem a ROM)
Saidas: shots/aura/<tag>/*.png e um resumo no terminal (sprites 91-102, aura_ld, altura do personagem).
"""
import sys
from bot import *
import pwgen

TAG = sys.argv[1] if len(sys.argv) > 1 else 'depois'
OUT = 'shots/aura/' + TAG
os.makedirs(OUT, exist_ok=True)


def snap(e, n):
    e.shot('%s/%s.png' % (OUT, n), scale=1)


def oam(e, n):
    b = e.addr('oamMemory') + n * 4
    r = e.ram
    x, y, t, a = r[b], r[b + 1], r[b + 2], r[b + 3]
    return y < 224, x, y, t, (a >> 1) & 7


def aura_info(e):
    vis = [n for n in range(91, 103) if oam(e, n)[0]]
    pal = set(oam(e, n)[4] for n in vis)
    try:
        ld = e.r16('aura_ld')
    except Exception:
        ld = -1
    return 'aura: %d sprites visiveis (91-102), paletas %s, aura_ld %s, p_mode %d, f %d' % (
        len(vis), sorted(pal), hex(ld) if ld >= 0 else '-', e.r16('p_mode'), e.r16('dante_cur'))


def god(e):
    e.w16('p_hp', e.r16('p_max'))
    e.w16('p_inv', 0)


def hold(e, n, btn, name=None, every=8, shots=0):
    k = 0
    for i in range(n):
        god(e)
        e.step(btn)
        if name and shots and i >= n - every * shots and (i - (n - every * shots)) % every == 0:
            snap(e, '%s_%d' % (name, k)); k += 1


def wait_play(e, n=900):
    for i in range(n):
        if e.r16('phase') in (1, 3) and e.r16('say_on') != 1 and e.r16('vbl_on') == 1 and e.r16('tf_t') == 0:
            return True
        if e.r16('say_on') == 1:
            e.press(A, 2, 6)
        else:
            god(e)
            e.step(0)
    return False


def outfit_next(e, want):
    for i in range(8):
        if e.r16('outfit') == want:
            return
        e.press(R, 2, 4)
        for j in range(60):
            god(e); e.step(0)
            if e.r16('tf_t') == 0:
                break
        e.run(10)


def test_outfit(e, nm, release=True):
    hold(e, 20, 0)
    snap(e, nm + '_0_parado')
    hold(e, 70, Y, nm + '_1_aura', every=4, shots=8)       # 8 prints seguidos (pulso)
    print(nm, 'segurando Y:', aura_info(e), 'outfit', e.r16('outfit'), 'ssj_t', e.r16('ssj_t'), 'p_charge', e.r16('p_charge'))
    if release:
        hold(e, 30, 0)
        print(nm, 'soltou:', aura_info(e), 'ssj_t', e.r16('ssj_t'), 'p_charge', e.r16('p_charge'))
        snap(e, nm + '_2_soltou')


def main():
    e = Emu()
    boot_to_title(e)
    code = pwgen.code(0x3F, 0x1F, 0, 0)          # todas as fases e poderes (todas as roupas), sem pos-jogo
    title_code(e, code)
    e.run(60)
    e.press(A, 2, 120)                            # Escola
    print('na fase:', wait_play(e), 'stage', e.r16('cur_stage'), 'outfits', hex(e.r16('outfit_unlocked')))
    hold(e, 40, 0)
    e.save_file('st_a11_escola_%s.bin' % TAG)
    # roupa normal
    test_outfit(e, 'n0_normal')
    # andando com Y segurado: sem aura
    hold(e, 40, Y)
    hold(e, 12, Y | RIGHT)
    snap(e, 'n0_3_andando_y'); print('andando com Y:', aura_info(e))
    hold(e, 30, 0)
    # menu de pausa com a aura ligada
    hold(e, 60, Y)
    snap(e, 'n0_4_antes_menu'); print('antes do menu:', aura_info(e))
    e.step(Y | START); e.step(Y | START)
    for i in range(40):
        e.step(Y)
    snap(e, 'n0_5_menu'); print('menu aberto:', aura_info(e))
    e.press(B | Y, 2, 2)
    for i in range(60):
        e.step(Y)
        if e.r16('vbl_on') == 1:
            break
    hold(e, 30, Y)
    snap(e, 'n0_6_depois_menu'); print('depois do menu (Y segurado):', aura_info(e))
    hold(e, 30, 0)
    for o, nm in ((1, 'o1_treinador'), (2, 'o2_pirata'), (3, 'o3_megaman'), (5, 'o5_chapolin'), (4, 'o4_dragonball')):
        outfit_next(e, o)
        print('roupa', e.r16('outfit'))
        e.w16('p_pow', 16)
        test_outfit(e, nm)
    # o Dragon Ball soltou a carga: deve estar loiro
    print('loiro? ssj_t', e.r16('ssj_t'))
    if e.r16('ssj_t'):
        test_outfit(e, 'o6_loiro', release=False)
    e.save_file('st_a11_fim_%s.bin' % TAG)


if __name__ == "__main__":
    main()
