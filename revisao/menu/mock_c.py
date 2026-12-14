"""Mockup C - DOSSIE NEON: Modo 1, fase congelada escurecida; painel de pecas 4bpp no BG2,
texto no BG3, icones em sprites. Janela por HDMA recorta o painel chanfrado."""
from mock_lib import *
import mock_b as MB


def mini(k):
    """icone 16x16 recortado do 32x32 que o jogo ja tem (feito no build, sem arte nova)"""
    a = A['icons'][k][5:21, 8:24].copy()
    return a


def win(y):
    """janela 1 por linha (tabela HDMA de WH0/WH1): painel com 2 cantos chanfrados"""
    if y < 14 or y > 211:
        return None
    l = 14 + max(0, 22 - (y - 14))
    r = 241 - max(0, 22 - (211 - y))
    return l, r


def panel(img):
    for y in range(224):
        w = win(y)
        if not w:
            continue
        l, r = w
        # BG2: hachura diagonal com periodo 8 (todo tile de dentro e igual: 1 tile so)
        for x in range(l, r + 1):
            img[y, x] = NAVY1 if ((x + y) % 8) == 0 else NAVY0
        img[y, l] = MAG; img[y, l + 1] = MAGD
        img[y, r] = CYAN; img[y, r - 1] = CYAND
    hline(img, 36, 14, 205, MAG); hline(img, 14, 211, 205, CYAN)
    # marcas de canto (pecas do kit)
    for x in range(40, 120, 4):
        img[16, x] = PINK
    for x in range(140, 236, 4):
        img[209, x] = CYAND


def build(st=ST, posjogo=False, chr_=0):
    img = dim_stage(stage(320, sky=False, dante=False))
    panel(img)
    # cabecalho
    text(img, 44, 20, 'PAUSA', ink=PINK, shadow=MAGD)
    if st['back']:                                    # cursor sobe da lista ate aqui
        MB.cut_frame(img, 118, 17, 118, 13, NAVY3, NAVY1, cut=3)
        text(img, 120, 20, 'VOLTAR AO MAPA', ink=GRAY, shadow=None)
    hline(img, 36, 31, 196, NAVY3)
    # capsula com o Dante na roupa escolhida (ou quem joga, no pos-jogo)
    MB.cut_frame(img, 22, 36, 78, 76, CYAN, NAVY0, cut=5)
    for x in range(28, 96, 6):                       # feixe da capsula (BG2)
        rect(img, x, 40, 1, 60, NAVY2)
    if posjogo:
        faces = [A['icons'][0], A['mae_icon'], A['pai_icon']]
        names = ['ODANTZ', 'A MÃE', 'O PAI']
        for i in range(3):
            if i == chr_:
                continue
        big = A['icons'][0] if chr_ == 0 else (A['mae_icon'] if chr_ == 1 else A['pai_icon'])
        blit(img, big, 45, 44)
        text(img, 26, 80, '<', ink=MAG, shadow=None); text(img, 88, 80, '>', ink=MAG, shadow=None)
        for i, f in enumerate(faces):
            sm = f[::2, ::2]
            if i != chr_:
                sm = gray_icon(sm)
        tcenter(img, 61, 80, ['ODANTZ', 'MÃE', 'PAI'][chr_], ink=WHITE)
        text(img, 26, 98, 'QUEM JOGA', ink=PINK, shadow=MAGD)
    else:
        blit(img, A['dante'][st['sel']], 37, 46)
        hline(img, 30, 94, 62, CYAN); hline(img, 34, 95, 54, CYAND)
        tcenter(img, 61, 100, 'VIDAS X%d' % st['lives'], ink=WHITE)
    # poderes: 3 + 2 embaixo da capsula
    text(img, 26, 118, 'PODERES', ink=GRAY, shadow=None)
    for k in range(5):
        x = 26 + (k % 3) * 24 + (12 if k >= 3 else 0); y = 128 + (k // 3) * 18
        blit(img, PW_ICON[k] if st['powers'][k] else gray_icon(PW_ICON[k]), x, y)
    # lista de roupas (tela de armas): mini-icone, nome, barra com a cor da roupa
    off = posjogo and chr_ != 0
    for k in range(6):
        y = 38 + k * 18
        sel = (k == st['sel']) and not off
        if sel:
            rect(img, 106, y - 1, 128, 18, MAGD)
            rect(img, 106, y - 1, 2, 18, MAG)
        if st['outfits'][k]:
            ic = mini(k)
            blit(img, gray_icon(ic) if off else ic, 110, y)
            text(img, 130, y, OF_NAME[k][:12], ink=DGRAY if off else (WHITE if sel else CYAN), shadow=None if off else NAVY0)
            if k == 0:
                bar(img, 130, y + 10, 25, mx=25, col=NAVY3 if off else GRAY, unit=4, h=5)
            else:
                bar(img, 130, y + 10, (st['energy'][k] * 25) // 16, mx=25, col=DGRAY if off else (PINK if sel else BAR_COL[k]), edge=MAG if sel else CYAND, unit=4, h=5)
        else:
            blit(img, A['q16'], 110, y)
            text(img, 130, y, '??????', ink=DGRAY, shadow=None)
            bar(img, 130, y + 10, 0, mx=25, unit=4, h=5, locked=True)
    y = 38 + 6 * 18 + 2                              # codigo de save (fora do cursor)
    hline(img, 106, y - 4, 128, NAVY3)
    text(img, 106, y, 'CÓD', ink=GRAY, shadow=None)
    text(img, 138, y, st['code'], ink=CYAN, shadow=NAVY0)
    # descricao
    MB.cut_frame(img, 22, 164, 214, 30, NAVY3, NAVY0, cut=4)
    if off:
        tcenter(img, 129, 175, 'OS PAIS NÃO USAM ROUPAS', ink=GRAY, shadow=None)
    else:
        MB.badge(img, 28, 168, 'X', C('#3858d8')); text(img, 42, 169, OF_X[st['sel']], ink=WHITE)
        MB.badge(img, 28, 181, 'Y', C('#30a040')); text(img, 42, 182, OF_C[st['sel']], ink=WHITE)
    # letras + coracoes (somem depois de zerar, como hoje) e o codigo
    if not posjogo:
        for k in range(6):
            blit(img, A['letters'][k] if st['letters'][k] else A['letters_off'][k], 24 + k * 15, 194)
        for k in range(5):
            blit(img, A['heart'] if st['hearts'][k] else A['heart_off'], 160 + k * 15, 194)
    else:
        tcenter(img, 128, 198, 'JOGO ZERADO', ink=YEL, shadow=MAGD)
    return img


if __name__ == '__main__':
    save(build(), 'mockup_C_dossie_neon')
    st2 = dict(ST); st2['outfits'] = [1] * 6; st2['energy'] = [16, 16, 10, 16, 8, 14]; st2['powers'] = [1] * 5
    st2['letters'] = [1] * 6; st2['hearts'] = [1] * 5; st2['code'] = '9073 3318 64'
    save(build(st2, posjogo=True, chr_=1), 'mockup_C_posjogo_mae')
