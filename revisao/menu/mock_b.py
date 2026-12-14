"""Mockup B - FITA VHS: Modo 3, uma imagem cheia nova (como o pic_sel de hoje) + sprites e texto por cima."""
from mock_lib import *


def duotone(img):
    """placeholder da arte nova: a cidade em silhueta azul-marinho/magenta (o Nano Banana desenha a de verdade)"""
    lum = img.astype(int).sum(2) / 3.0
    lv = np.clip((lum / 255.0) * 5, 0, 4).astype(int)
    ramp = [NAVY0, NAVY1, NAVY2, MAGD, MAG]
    out = np.zeros_like(img)
    for i, c in enumerate(ramp):
        out[lv == i] = c
    for y in range(224):
        if y % 2:
            out[y] = (out[y].astype(int) * 3 // 4).astype(np.uint8)
    return out


def cut_frame(img, x, y, w, h, edge, fill, cut=6):
    """painel com cantos chanfrados (desenhado na arte)"""
    for yy in range(h):
        a = max(0, cut - yy, cut - (h - 1 - yy))
        rect(img, x + a, y + yy, w - 2 * a, 1, fill)
        img[y + yy, x + a] = edge; img[y + yy, x + w - 1 - a] = edge
    hline(img, x + cut, y, w - 2 * cut, edge); hline(img, x + cut, y + h - 1, w - 2 * cut, edge)


def big_text(img, x, y, s, ink, sh):
    tmp = np.zeros((8, len(s) * 8, 3), np.uint8);
    mask = np.zeros((8, len(s) * 8), bool)
    for i, ch in enumerate(s):
        g = A['font'].get(ch, A['font'][' '])
        mask[:, i * 8:i * 8 + 8] = (g == 1)
    m2 = mask.repeat(2, 0).repeat(2, 1)
    for dx, c in ((-2, CYAN), (2, MAG), (0, ink)):     # separacao de cor estilo VHS, desenhada na arte
        ys, xs = np.nonzero(m2)
        for yy, xx in zip(ys, xs):
            X = x + xx + dx; Y = y + yy
            if 0 <= X < 256 and 0 <= Y < 224:
                img[Y, X] = c


def badge(img, x, y, ch, col):
    """botao do controle (X azul, Y verde) desenhado na arte"""
    for yy in range(10):
        for xx in range(10):
            if (xx - 4.5) ** 2 + (yy - 4.5) ** 2 <= 22:
                img[y + yy, x + xx] = col
    text(img, x + 1, y + 1, ch, ink=WHITE, shadow=None)


def vbar(img, x, y, val, mx=16):
    """barra de vida vertical como a do HUD"""
    frame(img, x, y, 8, mx * 3 + 4, CYAND, NAVY0)
    for k in range(mx):
        Y = y + mx * 3 + 1 - (k + 1) * 3
        rect(img, x + 2, Y + 1, 4, 2, C('#50f070') if k < val else NAVY2)


def build(st=ST, posjogo=False):
    img = duotone(stage(560, dante=False))
    # faixas neon da arte
    rect(img, 0, 26, 256, 1, MAG); rect(img, 0, 27, 256, 1, MAGD)
    big_text(img, 12, 6, 'PAUSA', WHITE, None)
    # aba VOLTAR AO MAPA no alto (o cursor sobe ate ela)
    if st['back']:
        cut_frame(img, 132, 6, 116, 16, GRAY, NAVY1, cut=4)
        text(img, 134, 10, 'VOLTAR AO MAPA', ink=GRAY, shadow=None)
    # coluna da esquerda: retrato, vida, vidas, coracoes, letras
    cut_frame(img, 6, 32, 92, 128, CYAN, NAVY0)
    frame(img, 13, 38, 52, 52, MAG)
    blit(img, A['portraits'][10], 15, 40)
    vbar(img, 72, 38, 12)
    text(img, 12, 94, 'ODANTZ', ink=PINK, shadow=MAGD)
    text(img, 12, 106, 'VIDAS', ink=GRAY, shadow=None); text(img, 60, 106, 'X%d' % st['lives'], ink=WHITE, shadow=None)
    for k in range(5):
        blit(img, A['heart'] if st['hearts'][k] else A['heart_off'], 12 + k * 16, 118)
    for k in range(6):                     # 6 letras numa linha, passo de 15 px
        blit(img, A['letters'][k] if st['letters'][k] else A['letters_off'][k], 6 + k * 15, 138)
    # cartas das roupas 3x2 (tela de armas)
    for k in range(6):
        cx = 104 + (k % 3) * 48; cy = 32 + (k // 3) * 52
        sel = (k == st['sel'])
        cut_frame(img, cx, cy, 44, 48, MAG if sel else NAVY3, MAGD if sel else NAVY1, cut=4)
        if st['outfits'][k]:
            blit(img, A['icons'][k], cx + 6, cy + 4)
            if k == 0:
                for j in range(3):
                    rect(img, cx + 8 + j * 10, cy + 40, 7, 3, CYAN)
            else:
                bar(img, cx + 3, cy + 38, st['energy'][k] // 2, mx=8, col=BAR_COL[k], unit=4, h=7)
        else:
            blit(img, A['q16'], cx + 14, cy + 12)
            bar(img, cx + 3, cy + 38, 0, mx=8, unit=4, h=7, locked=True)
        if sel:   # cursor: cantos em sprite, piscando por troca de paleta
            for (dx, dy) in ((-2, -2), (40, -2), (-2, 46), (40, 46)):
                rect(img, cx + dx, cy + dy, 6, 2, WHITE); rect(img, cx + dx + (4 if dx > 0 else 0), cy + dy + (-2 if dy > 0 else 0), 2, 4, WHITE)
    # poderes (direita, abaixo das cartas)
    cut_frame(img, 104, 138, 140, 22, NAVY3, NAVY0, cut=4)
    text(img, 108, 145, 'PODER', ink=GRAY, shadow=None)
    for k in range(5):
        blit(img, PW_ICON[k] if st['powers'][k] else gray_icon(PW_ICON[k]), 152 + k * 18, 141)
    # descricao embaixo, largura toda
    cut_frame(img, 6, 164, 244, 38, CYAN, NAVY0)
    rect(img, 6, 170, 3, 26, MAG)
    text(img, 14, 168, OF_NAME[st['sel']], ink=PINK, shadow=MAGD)
    badge(img, 14, 178, 'X', C('#3858d8')); text(img, 28, 179, OF_X[st['sel']], ink=WHITE)
    badge(img, 14, 190, 'Y', C('#30a040')); text(img, 28, 191, OF_C[st['sel']], ink=WHITE)
    # codigo
    text(img, 8, 208, 'CÓDIGO', ink=GRAY, shadow=None); text(img, 64, 208, st['code'], ink=CYAN, shadow=None)
    text(img, 176, 208, 'B VOLTA', ink=DGRAY, shadow=None)
    return img


if __name__ == '__main__':
    save(build(), 'mockup_B_fita_vhs')
