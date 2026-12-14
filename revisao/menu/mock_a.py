"""Mockup A - TERMINAL: Modo 1, fase congelada e escurecida, painel so no BG3 (2bpp) + sprites."""
from mock_lib import *


def build(st=ST):
    img = dim_stage(stage(320, dante=False))
    # painel = janela (BG1/BG2 mascarados dentro); fundo do painel = cor 0 com linhas por HDMA
    # visor: buraco na janela (x 176-247, y 32-127) onde a fase escurecida aparece
    for y in range(8, 216):
        for (x0, x1) in ([(8, 248)] if not (32 <= y < 128) else [(8, 176)]):
            rect(img, x0, y, x1 - x0, 1, NAVY0 if (y & 1) == 0 else NAVY1)
    # moldura BG3: ciano fino + canto chanfrado magenta
    frame(img, 8, 8, 240, 208, CYAND)
    rect(img, 8, 8, 64, 2, MAG); rect(img, 200, 214, 48, 2, MAG)
    frame(img, 175, 31, 74, 98, CYAN)
    # cabecalho
    text(img, 16, 14, 'PAUSA', ink=PINK, shadow=MAGD)
    text(img, 64, 14, '//', ink=MAG, shadow=None)
    text(img, 96, 14, 'C|DIGO'.replace('|', 'Ó'), ink=GRAY)
    text(img, 152, 14, st['code'], ink=WHITE)
    hline(img, 16, 25, 224, NAVY2)
    # lista de roupas (estilo tela de armas do MMX)
    for k in range(6):
        y = 34 + k * 14
        sel = (k == st['sel'])
        if sel:
            rect(img, 12, y - 3, 162, 14, MAGD)
            text(img, 14, y, '>', ink=WHITE, shadow=None)
        if st['outfits'][k]:
            text(img, 26, y, OF_NAME[k], ink=WHITE if sel else CYAN, shadow=NAVY0)
            if k == 0:
                text(img, 122, y, 'ILIM.', ink=GRAY)
            else:
                bar(img, 116, y + 1, st['energy'][k], col=PINK if sel else CYAN, empty=NAVY2, edge=MAG if sel else CYAND, unit=3)
        else:
            text(img, 26, y, '??????', ink=DGRAY, shadow=None)
            bar(img, 116, y + 1, 0, locked=True)
    # visor: o Dante na roupa escolhida, numa linha neon
    blit(img, A['dante'][st['sel']], 188, 62)
    hline(img, 180, 110, 64, CYAN); hline(img, 184, 111, 56, CYAND)
    text(img, 180, 116, 'VIDAS', ink=GRAY, shadow=None); text(img, 224, 116, 'X%d' % st['lives'], ink=WHITE, shadow=None)
    if st['back']:                                   # 7o item da lista, como o EXIT do MMX
        y = 34 + 6 * 14
        hline(img, 26, y - 3, 140, NAVY2)
        text(img, 26, y, 'VOLTAR AO MAPA', ink=GRAY, shadow=None)
    # descricao
    frame(img, 14, 132, 230, 32, NAVY3)
    rect(img, 14, 132, 4, 32, MAG)
    text(img, 24, 137, 'X', ink=PINK, shadow=MAGD); text(img, 40, 137, OF_X[st['sel']], ink=WHITE)
    text(img, 22, 151, 'CARREGADO', ink=PINK, shadow=MAGD); text(img, 96, 151, OF_C[st['sel']], ink=WHITE)
    # poderes, letras, coracoes
    text(img, 16, 172, 'PODERES', ink=GRAY, shadow=None)
    for k in range(5):
        ic = PW_ICON[k] if st['powers'][k] else gray_icon(PW_ICON[k])
        blit(img, ic, 80 + k * 20, 168)
    n = sum(st['powers']); text(img, 188, 172, '%d DE 5' % n, ink=CYAN, shadow=None)
    for k in range(6):
        blit(img, A['letters'][k] if st['letters'][k] else A['letters_off'][k], 16 + k * 16, 188)
    for k in range(5):
        blit(img, A['heart'] if st['hearts'][k] else A['heart_off'], 152 + k * 16, 188)
    text(img, 48, 205, 'A VESTE   B VOLTA', ink=DGRAY, shadow=None)
    return img


if __name__ == '__main__':
    save(build(), 'mockup_A_terminal')
