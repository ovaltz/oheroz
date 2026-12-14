#!/usr/bin/env python3
"""Graficos do menu de pausa novo (mockup C, "Dossie Neon", revisao/06_menu_pausa.md).

Hoje desenha a arte PROVISORIA no codigo. Quando existirem, le a arte do autor:
  ref/lote5/menu_kit.png       painel, capsula, caixa de texto e aba (fundo magenta)
  ref/lote5/menu_poderes.png   os 5 icones dos poderes, da esquerda para a direita (fundo magenta)
  ref/lote5/menu_detalhes.png  cursor, botao X, botao Y, PAUSA, setas (fundo magenta, da esquerda para a direita)

Saidas (tamanhos FIXOS, para dar para rodar este arquivo sozinho e so o `make` depois):
  menu_font  fonte 2bpp do BG3 (64 tiles)          -> VRAM 0x0800 (tiles 256+ do BG3 com base 0x0000)
  menu_kit   tiles 4bpp do painel no BG2 (256)      -> VRAM 0x1000
  menu_map   mapa do painel 32x28                   -> VRAM 0x7800
  menu_notab pedaco do mapa sem a aba VOLTAR AO MAPA
  menu_pal   cores 0-15 (BG3) + 64-127 (paletas 4-7 do BG2)
  menu_obj   3 faixas de 8 icones 16x16 (mini-roupas + ? + coracao, poderes, letras) -> OBJ linhas 6-7, 10-11 e 12-13
  menu_win   janela por linha (esquerda, direita) do painel chanfrado
  menu_hwin  a mesma janela como tabela de HDMA (canal 4)
  menu_hcol  tabela HDMA do COLDATA (linhas de scanline)

Uso sozinho (depois de um build_snes.py completo): python tools/menu_assets.py
Se a arte nova mudar a quantidade de tiles, os #define do gen.h mudam: rode o build.sh assets.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GFX = os.path.join(ROOT, 'gfx')
LOTE = os.path.join(ROOT, 'ref', 'lote5')

NAMES = ['menu_font', 'menu_kit', 'menu_map', 'menu_notab', 'menu_pal', 'menu_obj', 'menu_win', 'menu_hwin', 'menu_hcol', 'menu_one']

# ------------------------------------------------------------------ geometria (o main.c usa os #define daqui)
PX0, PY0, PX1, PY1 = 8, 8, 247, 215     # painel (pixels, inclusivo)
CH = 24                                  # chanfro dos cantos de cima/esquerda e baixo/direita
CAP = (20, 32, 99, 111)                  # capsula do Dante (x0, y0, x1, y1)
BOX = (20, 152, 235, 191)                # caixa da descricao
TAB = (116, 12, 239, 27)                 # aba VOLTAR AO MAPA
TAB_R0, TAB_R1, TAB_C0, TAB_C1 = 1, 3, 14, 30   # tiles cobertos pela aba (para tirar quando nao vale)
SEP_Y = 30                               # linha embaixo do cabecalho
CODE_SEP_Y = 133                         # linha em cima do codigo


def C(h):
    return tuple((int(h[i:i + 2], 16) >> 3) << 3 for i in (1, 3, 5))


NAVY0, NAVY1, NAVY2, NAVY3 = C('#06061a'), C('#0e1434'), C('#1c2a5c'), C('#2c4488')
MAGD, MAG, PINK = C('#781058'), C('#f830c0'), C('#f890e0')
CYAND, CYAN, WHITE, GRAY, DGRAY = C('#1878a8'), C('#38e8f8'), C('#f8f8f8'), C('#8890a8'), C('#383850')
BLUE, GREEN, BLACK = C('#3858d8'), C('#30a040'), C('#000000')
# paleta 4 (painel) e 5 (o mesmo com o fundo magenta: item escolhido)
P4 = [BLACK, NAVY0, NAVY1, NAVY2, NAVY3, MAGD, MAG, PINK, CYAND, CYAN, WHITE, GRAY, DGRAY, BLUE, GREEN, BLACK]
P5 = list(P4)
P5[1], P5[2], P5[3], P5[4] = C('#300828'), C('#501040'), C('#781058'), MAG
# paleta 6 (barras) e 7 (barras no item escolhido)
BAR_FILL = [GRAY, C('#f85050'), C('#f8a020'), C('#40a8f8'), C('#f87818'), C('#e83030')]
P6 = [BLACK, NAVY0, NAVY1, CYAND, NAVY2, DGRAY, NAVY1] + BAR_FILL + [PINK, WHITE, BLACK]
P7 = list(P6)
P7[1], P7[2], P7[3] = P5[1], P5[2], MAG
# BG3 (2bpp): 4 paletas; tinta = 1, sombra = 2
FONT_PALS = [[C('#283060'), WHITE, NAVY0, WHITE],     # 0 branco (cor 0 = fundo: vira azul-marinho escurecido)
             [BLACK, CYAN, NAVY0, CYAN],             # 1 ciano
             [BLACK, PINK, MAGD, PINK],              # 2 rosa
             [BLACK, GRAY, NAVY0, GRAY]]             # 3 cinza


def rgb555(c):
    return (c[0] >> 3) | ((c[1] >> 3) << 5) | ((c[2] >> 3) << 10)


def pal_bytes(cols):
    out = []
    for c in cols:
        v = rgb555(c)
        out += [v & 255, v >> 8]
    return out


def enc_tile(t, planes):
    out = []
    for p in range(0, planes, 2):
        for y in range(8):
            for q in (p, p + 1):
                b = 0
                for x in range(8):
                    b |= ((int(t[y, x]) >> q) & 1) << (7 - x)
                out.append(b)
    return out


def dec_tile(b, bpp):
    t = np.zeros((8, 8), np.uint8)
    for p in range(0, bpp, 2):
        for y in range(8):
            lo = b[p * 8 + y * 2]
            hi = b[p * 8 + y * 2 + 1]
            for x in range(8):
                t[y, x] |= ((lo >> (7 - x)) & 1) << p
                t[y, x] |= ((hi >> (7 - x)) & 1) << (p + 1)
    return t


def rb(name):
    return np.frombuffer(open(os.path.join(GFX, name + '.bin'), 'rb').read(), np.uint8)


def read_pal(name, off=0):
    d = rb(name)[off * 2:off * 2 + 32]
    w = d[0::2].astype(int) | (d[1::2].astype(int) << 8)
    return [((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3) for v in w]


def tiles_of(data, bpp):
    sz = 8 * bpp
    return [dec_tile(data[i * sz:(i + 1) * sz], bpp) for i in range(len(data) // sz)]


def icon32(name):
    """32x32 gravado em ordem de leitura (4 tiles por linha)"""
    tl = tiles_of(rb(name), 4)
    a = np.zeros((32, 32), np.uint8)
    for r in range(4):
        for c in range(4):
            a[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = tl[r * 4 + c]
    return a


def obj_block(tile0, wt, ht):
    tl = tiles_of(rb('obj'), 4)
    a = np.zeros((ht * 8, wt * 8), np.uint8)
    for r in range(ht):
        for c in range(wt):
            a[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = tl[tile0 + r * 16 + c]
    return a


def card16(ic, pal):
    """(15) card 32x32 (indices) -> 16x16 na mesma paleta: media 2x2 das cores opacas e a cor mais perto"""
    P = np.array(pal, np.float32)
    out = np.zeros((16, 16), np.uint8)
    for y in range(16):
        for x in range(16):
            b = ic[y * 2:y * 2 + 2, x * 2:x * 2 + 2].ravel()
            op = [int(v) for v in b if v]
            if len(op) < 2:
                continue
            c = P[op].mean(0)
            d = ((P[1:] - c) ** 2).sum(1)
            out[y, x] = 1 + int(d.argmin())
    return out


def q16_of(data):
    tl = tiles_of(data, 4)
    return np.vstack([np.hstack([tl[0], tl[1]]), np.hstack([tl[2], tl[3]])])


def nearest(rgb, pal, first=1):
    """imagem RGB -> indices da paleta (so as cores first..15)"""
    p = np.array(pal[first:], int)
    d = ((rgb[:, :, None, :].astype(int) - p[None, None]) ** 2).sum(3)
    return (d.argmin(2) + first).astype(np.uint8)


def magenta_parts(path):
    """componentes que nao sao magenta, da esquerda para a direita: [(x0, y0, x1, y1, rgb)]"""
    from scipy import ndimage
    im = np.array(Image.open(path).convert('RGB')).astype(int)
    mag = (im[:, :, 0] > 170) & (im[:, :, 1] < 90) & (im[:, :, 2] > 170)
    lab, n = ndimage.label(~mag)
    out = []
    for s in ndimage.find_objects(lab):
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if w * h < 200:
            continue
        out.append((s[1].start, s[0].start, s[1].stop, s[0].stop, im[s].astype(np.uint8)))
    out.sort(key=lambda p: (p[0], p[1]))
    return out


def fit(rgb, w, h):
    return np.array(Image.fromarray(rgb).resize((w, h), Image.NEAREST))


# --------------------------------------------------------------- painel provisorio (indices da paleta 4)
def win_lr(y):
    if y < PY0 or y > PY1:
        return None
    return PX0 + max(0, CH - (y - PY0)), PX1 - max(0, CH - (PY1 - y))


def cut_box(a, x0, y0, x1, y1, rim, fill, cut=4):
    for y in range(y0, y1 + 1):
        k = max(0, cut - (y - y0), cut - (y1 - y))
        a[y, x0 + k:x1 - k + 1] = fill
        a[y, x0 + k] = rim
        a[y, x1 - k] = rim
    a[y0, x0 + cut:x1 - cut + 1] = rim
    a[y1, x0 + cut:x1 - cut + 1] = rim


BADGE_LETTERS = {'X': ['.......', '.x...x.', '..x.x..', '...x...', '..x.x..', '.x...x.'],
                 'Y': ['.......', '.x...x.', '..x.x..', '...x...', '...x...', '...x...']}


def badge_letter(a, x, y, ch):
    for yy, row in enumerate(BADGE_LETTERS[ch]):
        for xx, c in enumerate(row):
            if c == 'x':
                a[y + 1 + yy, x + xx] = 10


def badge(a, x, y, col, ch):
    """botao 8x8: circulo da cor + a letra em branco"""
    letters = {'X': ['.......', '.x...x.', '..x.x..', '...x...', '..x.x..', '.x...x.'],
               'Y': ['.......', '.x...x.', '..x.x..', '...x...', '...x...', '...x...']}
    for yy in range(8):
        for xx in range(8):
            if (xx - 3.5) ** 2 + (yy - 3.5) ** 2 <= 15:
                a[y + yy, x + xx] = col
    for yy, row in enumerate(letters[ch]):
        for xx, c in enumerate(row):
            if c == 'x':
                a[y + 1 + yy, x + xx] = 10


def edges(a):
    """bordas do painel: magenta em cima/esquerda, ciano embaixo/direita (2 px), seguindo o chanfro"""
    for y in range(224):
        w = win_lr(y)
        if not w:
            continue
        l, r = w
        a[y, l] = 6
        a[y, l + 1] = 5
        a[y, r] = 9
        a[y, r - 1] = 8
    a[PY0, PX0 + CH:PX1 + 1] = 6
    a[PY0 + 1, PX0 + CH:PX1 - 1] = 5
    a[PY1, PX0:PX1 - CH + 1] = 9
    a[PY1 - 1, PX0 + 2:PX1 - CH + 1] = 8


def panel_idx(with_tab=True):
    a = np.zeros((224, 256), np.uint8)
    for y in range(224):
        w = win_lr(y)
        if not w:
            continue
        l, r = w
        for x in range(l, r + 1):
            a[y, x] = 2 if ((x + y) % 8) == 0 else 1
        a[y, l] = 6
        a[y, l + 1] = 5
        a[y, r] = 9
        a[y, r - 1] = 8
    a[PY0, PX0 + CH:PX1 + 1] = 6
    a[PY0 + 1, PX0 + CH:PX1 - 1] = 5
    a[PY1, PX0:PX1 - CH + 1] = 9
    a[PY1 - 1, PX0 + 2:PX1 - CH + 1] = 8
    for x in range(40, 112, 4):
        a[PY0 + 3, x] = 7
    for x in range(144, 224, 4):
        a[PY1 - 3, x] = 8
    a[SEP_Y, 24:236] = 4
    if with_tab:
        cut_box(a, TAB[0], TAB[1], TAB[2], TAB[3], 4, 2, cut=3)
    # capsula: aro ciano, fundo liso, feixes a cada 8 px, piso
    cut_box(a, CAP[0], CAP[1], CAP[2], CAP[3], 9, 1, cut=5)
    for x in range(CAP[0] + 4, CAP[2] - 3, 8):
        a[CAP[1] + 5:CAP[1] + 54, x] = 3
    a[CAP[1] + 55, CAP[0] + 8:CAP[2] - 7] = 9
    a[CAP[1] + 56, CAP[0] + 12:CAP[2] - 11] = 8
    # caixa da descricao com a faixa magenta e os botoes
    cut_box(a, BOX[0], BOX[1], BOX[2], BOX[3], 4, 1, cut=4)
    a[BOX[1] + 6:BOX[3] - 5, BOX[0] + 1:BOX[0] + 3] = 6
    badge(a, 24, 160, 13, 'X')
    badge(a, 24, 176, 14, 'Y')
    a[CODE_SEP_Y, 104:236] = 4
    return a


KIT_PX = 3.7        # a IA desenhou o kit com ~3,7 px da imagem por pixel de verdade (medido na capsula e nas bordas)


def is_mag(rgb):
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 150) & (g < 110) & (b > 150) & (np.abs(r - b) < 80)


def native(rgb, px=KIT_PX, ox=0.0, oy=0.0):
    """reduz para a grade de verdade: pega o pixel do centro de cada celula (sem misturar cores)"""
    h, w = rgb.shape[:2]
    nh, nw = int((h - oy) / px), int((w - ox) / px)
    ys = np.clip((oy + (np.arange(nh) + 0.5) * px).astype(int), 0, h - 1)
    xs = np.clip((ox + (np.arange(nw) + 0.5) * px).astype(int), 0, w - 1)
    return rgb[ys][:, xs]


def best_grid(rgb, lo=3.4, hi=4.1):
    """acha o tamanho e a fase da grade de pixels que a IA usou: a que deixa cada celula mais lisa"""
    g = rgb.astype(int)
    best = None
    for px in np.arange(lo, hi, 0.05):
        for ox in np.arange(0, px, px / 4):
            for oy in np.arange(0, px, px / 4):
                c = native(g, px, ox, oy)
                d = native(g, px, ox + px * 0.3, oy + px * 0.3)
                hh, ww = min(c.shape[0], d.shape[0]), min(c.shape[1], d.shape[1])
                e = np.abs(c[:hh, :ww] - d[:hh, :ww]).mean()
                if best is None or e < best[0]:
                    best = (e, px, ox, oy)
    return best[1:]


def slice9(rgb, w, h, b, fill=None):
    """estica uma peca (borda b) para w x h: cantos iguais, bordas repetidas a cada 8 px, miolo = fill(x, y)"""
    ph, pw = rgb.shape[:2]
    b = min(b, ph // 2 - 4, pw // 2 - 4)
    out = np.zeros((h, w, 3), np.uint8)
    cy, cx = ph // 2, pw // 2
    for x in range(w):
        if x < b:
            sx = x
        elif x >= w - b:
            sx = pw - (w - x)
        else:
            sx = None
        for y in range(h):
            if y < b:
                sy = y
            elif y >= h - b:
                sy = ph - (h - y)
            else:
                sy = None
            if sx is not None and sy is not None:
                out[y, x] = rgb[sy, sx]
            elif sy is not None:
                out[y, x] = rgb[sy, cx - 4 + (x - b) % 8]
            elif sx is not None:
                out[y, x] = rgb[cy - 4 + (y - b) % 8, sx]
            else:
                out[y, x] = fill(x, y) if fill else rgb[cy, cx]
    return out


def kit_pieces(path):
    """as pecas do kit (fundo magenta), ja na grade de verdade: [(x0, y0, x1, y1, rgb)]"""
    from scipy import ndimage
    im = np.array(Image.open(path).convert('RGB'))
    px, ox, oy = best_grid(im[40:420, 30:700])        # medido no painel (o maior pedaco)
    nat = native(im, px, ox + 30 % px, oy + 40 % px)
    print('menu_kit.png: grade de %.2f px por pixel' % px)
    lab, n = ndimage.label(~is_mag(nat))
    out = []
    for sl in ndimage.find_objects(lab):
        hh = sl[0].stop - sl[0].start
        ww = sl[1].stop - sl[1].start
        if ww * hh < 60:
            continue
        out.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, nat[sl].copy()))
    return out


def panel_from_kit(path):
    """arte do autor (ref/lote5/menu_kit.png): painel, capsula, aba e caixa de texto.
    Cada peca e reduzida para a grade de verdade e esticada em 9 partes ate o tamanho do menu; o miolo do painel
    vira a hachura de periodo 8 com as cores da arte (senao cada tile sai diferente e passa de 256)."""
    parts = kit_pieces(path)
    if len(parts) < 4:
        print('menu_kit.png: achei %d pecas (preciso de 4); fica o provisorio' % len(parts))
        return None
    parts.sort(key=lambda p: -(p[2] - p[0]) * (p[3] - p[1]))
    panel = parts[0]
    rest = parts[1:]
    cap = min(rest, key=lambda p: abs((p[2] - p[0]) / float(p[3] - p[1]) - 1.0))
    rest = [p for p in rest if p is not cap]
    tab = min(rest, key=lambda p: p[1])                     # a aba e a peca mais alta (em cima a direita)
    rest = [p for p in rest if p is not tab]
    box = max(rest, key=lambda p: p[2] - p[0])               # a caixa de texto e a mais larga das que sobram
    prgb = panel[4]
    mid = prgb[prgb.shape[0] // 3:prgb.shape[0] * 2 // 3, prgb.shape[1] // 3:prgb.shape[1] * 2 // 3].reshape(-1, 3)
    mid_i = nearest(mid.reshape(1, -1, 3), P4)[0]
    vals, cnt = np.unique(mid_i, return_counts=True)
    order = list(vals[np.argsort(-cnt)])
    bgi = int(order[0])
    hci = int(order[1]) if len(order) > 1 else bgi
    pw, ph = PX1 - PX0 + 1, PY1 - PY0 + 1
    big = slice9(prgb, pw, ph, 28, lambda x, y: (255, 0, 255))
    pi = nearest(big, P4)
    pm = ~is_mag(big)
    a = np.zeros((224, 256), np.uint8)
    for y in range(ph):
        w = win_lr(PY0 + y)
        if not w:
            continue
        for x in range(w[0], w[1] + 1):
            if pm[y, x - PX0]:
                a[PY0 + y, x] = pi[y, x - PX0]
            else:
                a[PY0 + y, x] = hci if ((x + PY0 + y) % 8) == 0 else bgi
    edges(a)                                                # bordas neon nitidas, no mesmo chanfro da janela
    a[SEP_Y, 24:236] = 4
    a[CODE_SEP_Y, 104:236] = 4
    for (p, r, bd) in ((cap, CAP, 6), (tab, TAB, 4), (box, BOX, 5)):
        w, h = r[2] - r[0] + 1, r[3] - r[1] + 1
        if r is CAP:
            q = fit(p[4], w, h)                             # a capsula ja tem quase o tamanho certo: so ajusta
        else:
            q = slice9(p[4], w, h, bd)
        idx = nearest(q, P4)
        m = ~is_mag(q)
        sub = a[r[1]:r[3] + 1, r[0]:r[2] + 1]
        sub[m] = idx[m]
    a[BOX[1] + 6:BOX[3] - 5, BOX[0] + 1:BOX[0] + 3] = 6
    badge(a, 24, 160, 13, 'X')
    badge(a, 24, 176, 14, 'Y')
    return a


def col_groups(m, gap=18, minw=30):
    """grupos de colunas com desenho separados por gap+ colunas vazias: [(x0, x1)]"""
    colx = m.sum(0) > 2
    groups, x = [], 0
    while x < len(colx):
        if colx[x]:
            x0 = x
            g = 0
            while x < len(colx) and g < gap:
                g = 0 if colx[x] else g + 1
                x += 1
            groups.append((x0, x - g))
        else:
            x += 1
    return [q for q in groups if q[1] - q[0] >= minw]


def cell_idx(rgb, m, w, h, pal):
    """reduz para w x h celulas: cada celula fica com o indice mais comum dela (0 = magenta/vazio).
    Serve para arte em escala livre: nao borra e nao cai so no contorno."""
    H, W = m.shape
    q = nearest(rgb, pal)
    q[~m] = 0
    out = np.zeros((h, w), np.uint8)
    for y in range(h):
        y0, y1 = int(y * H / h), max(int(y * H / h) + 1, int((y + 1) * H / h))
        for x in range(w):
            x0, x1 = int(x * W / w), max(int(x * W / w) + 1, int((x + 1) * W / w))
            v = q[y0:y1, x0:x1].ravel()
            cnt = np.bincount(v, minlength=16)
            if cnt[0] * 2 > len(v):
                continue
            cnt[0] = 0
            out[y, x] = cnt.argmax()
    return out


DETAILS = None


def details():
    """menu_detalhes.png -> pecas (rgb, mascara) da esquerda para a direita: cursor, X, Y, PAUSA, seta esq., seta dir."""
    global DETAILS
    if DETAILS is not None:
        return DETAILS
    DETAILS = []
    path = os.path.join(LOTE, 'menu_detalhes.png')
    if not os.path.exists(path):
        return DETAILS
    im = np.array(Image.open(path).convert('RGB'))
    m = ~is_mag(im)
    gs = col_groups(m, gap=12, minw=20)
    if len(gs) != 6:
        print('menu_detalhes.png: achei %d pecas (preciso de 6); ficam os provisorios' % len(gs))
        return DETAILS
    for (x0, x1) in gs:
        rows = np.nonzero(m[:, x0:x1].sum(1) > 0)[0]
        y0, y1 = rows.min(), rows.max() + 1
        DETAILS.append((im[y0:y1, x0:x1], m[y0:y1, x0:x1]))
    return DETAILS


def details_badges(a):
    """botoes X e Y (8x8) e o titulo PAUSA (52x16) no BG2; devolve 1 se o PAUSA veio da arte"""
    d = details()
    if not d:
        return 0
    for (rgb, m), (x, y) in zip(d[1:3], ((24, 160), (24, 176))):
        idx = cell_idx(rgb, m, 8, 8, P4)
        sub = a[y:y + 8, x:x + 8]
        sub[idx > 0] = idx[idx > 0]
    for (x, y, ch) in ((24, 160, 'X'), (24, 176, 'Y')):      # a letra nao sobrevive a 8x8: desenha por cima, em branco
        badge_letter(a, x, y, ch)
    rgb, m = d[3]
    idx = cell_idx(rgb, m, 52, 16, P4)
    sub = a[12:28, 28:80]
    sub[idx > 0] = idx[idx > 0]
    return 1


def details_obj(misc):
    """cursor (canto 8x8) e as setas (8x12) como icones 16x16 na paleta OBJ 'diversos'; provisorios sem a arte"""
    d = details()
    corner = np.zeros((16, 16), np.uint8)
    al = np.zeros((16, 16), np.uint8)
    ar = np.zeros((16, 16), np.uint8)
    if d:
        corner[0:8, 0:8] = cell_idx(d[0][0], d[0][1], 8, 8, misc)
        al[2:14, 4:12] = cell_idx(d[4][0], d[4][1], 8, 12, misc)
        ar[2:14, 4:12] = cell_idx(d[5][0], d[5][1], 8, 12, misc)
        return [corner, al, ar]
    w = 1                                    # branco da paleta diversos
    pk = 14                                  # rosa
    corner[0, 0:7] = w; corner[0:7, 0] = w; corner[1, 1:6] = pk; corner[1:6, 1] = pk
    for y in range(12):
        n = 6 - abs(y - 5.5) + 0.5
        for x in range(int(n)):
            al[2 + y, 11 - x] = pk if x else w
            ar[2 + y, 4 + x] = pk if x else w
    return [corner, al, ar]


# --------------------------------------------------------------------------- barras (paleta 6)
def bar_tiles():
    """para cada cor (6 roupas + bloqueada): tampa esq., 0/1/2 unidades cheias, tampa dir.
    Fundo com a mesma hachura do painel; barra de 6 px de altura (linhas 1-6)."""
    out = []
    for c in range(7):
        locked = (c == 6)
        frame = 5 if locked else 3
        empty = 6 if locked else 4
        fill = 4 if locked else 7 + c
        for kind in range(5):
            t = np.array([[2 if ((x + y) % 8) == 0 else 1 for x in range(8)] for y in range(8)], np.uint8)
            if kind == 0:                     # tampa esquerda: so a borda na coluna 7
                t[1:7, 7] = frame
            elif kind == 4:                   # tampa direita: borda na coluna 0
                t[1:7, 0] = frame
            else:
                t[1, :] = frame
                t[6, :] = frame
                t[2:6, :] = 1
                for u in range(2):
                    t[2:6, u * 4 + 1:u * 4 + 4] = fill if (kind - 1) > u else empty
            out.append(t)
    return out


# --------------------------------------------------------------------- icones provisorios dos poderes
PW_ART = [
    ['................', '..k.....k...k...', '.kyk...kyk.kyk..', '.kyyk.kyyykyyk..', '..kyykkyyyyyk...',
     '.kkkkkkkkkkkkkk.', 'kwwwwwkkwwwwwwk.', 'kwkkkkk.kkkkwwk.', 'kwwwwwk....kwwk.', 'kwkkkwk...kwwk..',
     'kwk.kwk...kwk...', 'kwwwwwk..kwwk...', '.kkkkk...kkkk...', '..kooooooook....', '...kkkkkkkk.....', '................'],
    ['................', '................', '.........kk.....', '.........kck....', '.kkkkk...kcck...',
     '.......kkkkccck.', '.kkkkkkkwwwwwcck', '......kwwwwwwwck', '.kkkkkkkwwwwwcck', '.......kkkkccck.',
     '.kkkkk...kcck...', '.........kck....', '.........kk.....', '................', '................', '................'],
    ['.......kk.......', '......kcck......', '.....kcwwck.....', '....kcwkkwck....', '...kcwk..kwck...',
     '...kkk.kk.kkk...', '.......kk.......', '......kcck......', '.....kcwwck.....', '....kcwkkwck....',
     '...kcwk..kwck...', '...kkk....kkk...', '................', '..kkkkkkkkkkkk..', '..kddddddddddk..', '..kkkkkkkkkkkk..'],
    ['....kkkkkk......', '...kwwwwwwk.....', '...kwkkkkwk.....', '...kwwwwwwkk....', '....kkkkkkkk....',
     '.......kk.......', '......kmmk......', '......kmmk......', '....kkkmmkkk....', '.....kmmmmk.....',
     '......kmmk......', '....kkkkkkkk....', '...kggggggggk...', '..kgwgggggwggk..', '..kggggggggggk..', '...kkkkkkkkkk...'],
    ['.....kkkkkk.....', '.....kcwwck.....', '.....kcwwck.....', '.....kcwwck.....', '..kkkkcwwckkkk..',
     '...kcwwwwwwck...', '....kcwwwwck....', '.....kcwwck.....', '......kcck......', '.......kk.......',
     '................', 'kk...........kk.', 'kck.kk...kk.kck.', '.kckcck.kcckck..', '..kk.kckck.kk...', '......kkk.......'],
]
PW_RGB = {'k': (16, 8, 24), 'c': (160, 192, 240), 'd': (48, 80, 192), 'm': (248, 144, 144), 'w': (248, 248, 248),
          'y': (248, 232, 96), 'o': (248, 144, 48), 'g': (144, 152, 168)}


def power_icons(misc):
    """5 icones 16x16 em indices da paleta OBJ 'diversos' (obj_pal 3), a mesma das letras e do coracao"""
    path = os.path.join(LOTE, 'menu_poderes.png')
    icons = []
    if os.path.exists(path):
        im = np.array(Image.open(path).convert('RGB'))
        m = ~is_mag(im)
        colx = m.sum(0) > 2
        groups, x = [], 0
        while x < len(colx):                     # grupos de colunas com desenho, separados por 18+ px de magenta
            if colx[x]:
                x0 = x
                gap = 0
                while x < len(colx) and gap < 18:
                    gap = 0 if colx[x] else gap + 1
                    x += 1
                groups.append((x0, x - gap))
            else:
                x += 1
        groups = [g for g in groups if g[1] - g[0] > 30]
        if len(groups) == 5:
            for (x0, x1) in groups:
                rows = np.nonzero(m[:, x0:x1].sum(1) > 0)[0]
                y0, y1 = rows.min(), rows.max() + 1
                crop = im[y0:y1, x0:x1]
                cm = m[y0:y1, x0:x1]
                side = max(x1 - x0, y1 - y0)
                sq = np.zeros((side, side, 3), np.uint8)
                sq[:] = (255, 0, 255)
                sm = np.zeros((side, side), bool)
                oy, ox = (side - (y1 - y0)) // 2, (side - (x1 - x0)) // 2
                sq[oy:oy + y1 - y0, ox:ox + x1 - x0] = crop
                sm[oy:oy + y1 - y0, ox:ox + x1 - x0] = cm
                ic = np.zeros((16, 16), np.uint8)    # 12x12 no meio do quadro: a 16x16 um icone encostava no outro
                ic[2:14, 2:14] = cell_idx(sq, sm, 12, 12, misc)
                icons.append(ic)
            return icons
        print('menu_poderes.png: achei %d icones (preciso de 5); ficam os provisorios' % len(groups))
    for rows in PW_ART:
        rgb = np.zeros((16, 16, 3), np.uint8)
        m = np.zeros((16, 16), bool)
        for y, r in enumerate(rows):
            for x, ch in enumerate(r.ljust(16, '.')[:16]):
                if ch != '.':
                    rgb[y, x] = PW_RGB[ch]
                    m[y, x] = True
        idx = nearest(rgb, misc)
        idx[~m] = 0
        icons.append(idx)
    return icons


def strip(icons):
    """ate 8 icones 16x16 -> 2 linhas de 16 tiles da tabela de OBJ (1024 bytes)"""
    rows = [[np.zeros((8, 8), np.uint8) for _ in range(16)] for _ in range(2)]
    for i, ic in enumerate(icons[:8]):
        for r in range(2):
            for c in range(2):
                rows[r][i * 2 + c] = ic[r * 8:r * 8 + 8, c * 8:c * 8 + 8]
    out = []
    for r in range(2):
        for t in rows[r]:
            out += enc_tile(t, 4)
    return out


# ----------------------------------------------------------------------------------------- montagem
def dedupe(a, pal_bits, tiles, index):
    """imagem de indices 256x224 -> mapa 32x28 (tiles repetidos e espelhados viram um so)"""
    m = []
    for ty in range(28):
        for tx in range(32):
            t = a[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            ent = None
            for flip, v in ((0, t), (0x4000, t[:, ::-1]), (0x8000, t[::-1]), (0xC000, t[::-1, ::-1])):
                k = v.tobytes()
                if k in index:
                    ent = index[k] | flip
                    break
            if ent is None:
                index[t.tobytes()] = len(tiles)
                ent = len(tiles)
                tiles.append(t.copy())
            m.append(ent | pal_bits)
    return m


def build(put=None):
    def out(name, data):
        data = bytes(data)
        if put:
            put(name, data)
        else:
            open(os.path.join(GFX, name + '.bin'), 'wb').write(data)

    # fonte 2bpp: tinta 1, sombra 2 (a font4 ja e assim)
    f4 = tiles_of(rb('font4'), 4)
    font = [t & 3 for t in f4] + [np.zeros((8, 8), np.uint8)] * (64 - len(f4))
    out('menu_font', [b for t in font for b in enc_tile(t, 2)])

    kit = os.path.join(LOTE, 'menu_kit.png')
    a = panel_from_kit(kit) if os.path.exists(kit) else None
    if a is None:
        a = panel_idx(True)
    logo = details_badges(a)
    b = a.copy()                                    # sem a aba: o mesmo painel com a hachura no lugar
    clean = panel_idx(False)
    b[TAB[1]:TAB[3] + 1, TAB[0]:TAB[2] + 1] = clean[TAB[1]:TAB[3] + 1, TAB[0]:TAB[2] + 1]
    tiles, index = [], {}
    pmap = dedupe(a, 4 << 10, tiles, index)
    nmap = dedupe(b, 4 << 10, tiles, index)
    notab = [nmap[r * 32 + c] for r in range(TAB_R0, TAB_R1 + 1) for c in range(TAB_C0, TAB_C1 + 1)]
    hatch = pmap[14 * 32 + 20]                      # um tile do meio da lista (so hachura)
    boxfill = pmap[21 * 32 + 20]                    # um tile liso do meio da caixa
    bar0 = len(tiles)
    tiles += bar_tiles()
    assert len(tiles) <= 256, 'painel do menu com %d tiles (max 256)' % len(tiles)
    kitb = [x for t in tiles for x in enc_tile(t, 4)]
    kitb += [0] * (8192 - len(kitb))
    out('menu_kit', kitb)
    out('menu_map', [v for e in pmap for v in (e & 255, e >> 8)])
    out('menu_notab', [v for e in notab for v in (e & 255, e >> 8)])
    out('menu_pal', pal_bytes([c for p in FONT_PALS for c in p]) + pal_bytes(P4 + P5 + P6 + P7))

    # sprites: mini-roupas (recortadas dos icones 32x32), ? e coracao | poderes | letras
    icons = [obj_block(8 * 16 + 12, 4, 4)] + [icon32(n) for n in ('tr_icon', 'pi_icon', 'mm_icon', 'db_icon', 'ch_icon')]
    # (15) o card inteiro do HUD (moldura + rosto, 32x32) reduzido para 16x16, no lugar do recorte do rosto
    cpals = [read_pal('obj_pal', 0)] + [read_pal(n) for n in ('tr_pal', 'pi_pal', 'mm_pal', 'db_pal', 'ch_pal')]
    minis = [card16(ic, pl) for ic, pl in zip(icons, cpals)]
    q = q16_of(rb('icon_q16'))
    heart = obj_block(10 * 16, 2, 2)
    misc = read_pal('obj_pal', 3 * 16)
    lt = tiles_of(rb('letters_gfx'), 4)
    letters = [np.vstack([np.hstack([lt[k * 4], lt[k * 4 + 1]]), np.hstack([lt[k * 4 + 2], lt[k * 4 + 3]])]) for k in range(6)]
    out('menu_obj', strip(minis + [q, heart]) + strip(power_icons(misc) + details_obj(misc)) + strip(letters))

    # janela por linha e scanline: linha 0 do HDMA e a linha 0 do PPU (escondida); a tela comeca na 1
    wl = []
    for y in range(224):
        w = win_lr(y)
        wl += [w[0], w[1]] if w else [255, 0]
    out('menu_win', wl)
    hw = []                                      # a mesma janela pronta para o HDMA (modo 1: WH0, WH1 por linha)
    for part, n in ((0, 113), (113, 112)):
        hw.append(0x80 | n)
        for v in range(part, part + n):
            hw += [255, 0] if v == 0 else wl[(v - 1) * 2:(v - 1) * 2 + 2]
    hw.append(0)
    out('menu_hwin', hw)
    hc = []
    for part, n in ((0, 113), (113, 112)):
        hc.append(0x80 | n)
        for v in range(part, part + n):
            y = v - 1
            hc += [0x26, 0x44] if (y & 1) == 0 else [0x28, 0x46]   # R e G da cor fixa (subtrai): linha sim, linha nao
    hc.append(0)
    out('menu_hcol', hc)
    out('menu_one', [1, 1])                      # byte 0x01 na ROM: o DMA enche o mapa do BG3 com 0x0101 (espaco)

    h = '/* menu de pausa (tools/menu_assets.py) */\n'
    h += '#define MN_PX0 %d\n#define MN_PX1 %d\n#define MK_LOGO %d\n' % (PX0, PX1, logo)
    h += '#define MK_HATCH 0x%04X\n#define MK_BOXFILL 0x%04X\n#define MK_BAR %d\n#define MK_NTILES %d\n' % (hatch, boxfill, bar0, len(tiles))
    h += '#define MN_TAB_R0 %d\n#define MN_TAB_C0 %d\n#define MN_TAB_W %d\n#define MN_TAB_H %d\n' % (TAB_R0, TAB_C0, TAB_C1 - TAB_C0 + 1, TAB_R1 - TAB_R0 + 1)
    print('menu: %d tiles no painel (%d com as barras)' % (bar0, len(tiles)))
    return h


if __name__ == '__main__':
    print(build())
