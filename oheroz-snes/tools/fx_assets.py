"""Efeitos de jogo novos (13_finalizacao): faisca de impacto, '!' da fraqueza, escudo e 'tink' do golpe bloqueado,
brilho da porta secreta e bloco rachado do Minecraft. Tambem o portao unico da sala secreta da Escola (stage2.py).

A arte (ref/lote5/*.png, 1376x768, fundo magenta) nao esta na grade de pixel: cada quadro e medido (caixa do objeto),
reduzido para 16x16 pela media das celulas e levado para a paleta OBJ fixa (3 = diversos, 6 = energia translucida).

Saida (build_snes.py chama build(put)): 'fx_gfx' = 16 quadros 16x16 de 128 bytes (2 tiles de cima + 2 de baixo),
na ordem de FX_ORDER. O jogo copia um quadro por vez para um dos 3 lugares livres da 1a tabela de OBJ (tiles 202/232/234).
Tambem roda sozinho: python tools/fx_assets.py (grava gfx/fx_gfx.bin e revisao/.../fx_prev.png se existir a pasta)."""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOTE = os.path.join(ROOT, 'ref', 'lote5')
GFX = os.path.join(ROOT, 'gfx')

# paletas OBJ fixas (iguais em todas as fases): 3 = diversos (itens/letras), 6 = energia (translucida)
PAL3 = [(0, 0, 0), (248, 248, 248), (248, 232, 96), (248, 144, 48), (144, 88, 48), (80, 40, 24), (48, 80, 192),
        (160, 192, 240), (72, 192, 80), (24, 112, 48), (232, 48, 56), (248, 240, 192), (40, 24, 40), (168, 32, 48),
        (248, 144, 144), (144, 152, 168)]
PAL6 = [(0, 0, 0), (232, 248, 248), (168, 248, 248), (144, 136, 232), (64, 208, 232), (24, 224, 240), (8, 232, 232),
        (160, 64, 208), (8, 160, 232), (8, 120, 208), (72, 56, 200), (0, 88, 192), (88, 8, 136), (40, 0, 96),
        (0, 24, 96), (0, 16, 72)]

# (nome, arquivo, faixas x dos quadros, paleta, cores permitidas, tamanho maximo, ancora)
SHEETS = [
    ('SPARK', 'faisca_impacto', [(100, 300), (300, 700), (700, 1060), (1060, 1340)], PAL6,
     [1, 2, 4, 5, 8, 9, 11, 14, 15], 15.5, 'center'),
    ('TINK', 'icones_fraqueza', [(620, 800), (800, 1080), (1080, 1300)], PAL3, [1, 7, 15, 12], 13.0, 'center'),
    ('EXCL', 'icones_fraqueza', [(150, 300)], PAL3, [1, 2, 3, 5, 12], 15.0, 'center'),
    ('SHIELD', 'icones_fraqueza', [(300, 620)], PAL3, [1, 7, 15, 12], 15.0, 'center'),
    ('GLINT', 'brilho_porta', [(80, 300), (400, 620), (700, 1050), (1100, 1310)], PAL6,
     [1, 2, 4, 6, 8, 9, 11], 14.0, 'center'),
    ('BLOCK', 'bloco_rachado', [(60, 470), (480, 900), (920, 1340)], PAL3, 'stone', 16.0, 'foot'),
]
FX_ORDER = ['SPARK0', 'SPARK1', 'SPARK2', 'SPARK3', 'TINK0', 'TINK1', 'TINK2', 'EXCL0', 'SHIELD0',
            'GLINT0', 'GLINT1', 'GLINT2', 'GLINT3', 'BLOCK0', 'BLOCK1', 'BLOCK2']


def load(name):
    a = np.array(Image.open(os.path.join(LOTE, name + '.png')).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    fg = ~((r > 170) & (b > 170) & (g < 110))
    return a, fg


def bbox(fg, x0, x1):
    m = fg[:, x0:x1]
    ys = np.nonzero(m.any(axis=1))[0]
    xs = np.nonzero(m.any(axis=0))[0]
    return x0 + xs.min(), ys.min(), x0 + xs.max() + 1, ys.max() + 1


def nearest(c, pal, allowed):
    best, bi = 1e18, allowed[0]
    for i in allowed:
        p = pal[i]
        d = (c[0] - p[0]) ** 2 * 0.3 + (c[1] - p[1]) ** 2 * 0.59 + (c[2] - p[2]) ** 2 * 0.11
        if d < best:
            best, bi = d, i
    return bi


def reduce(a, fg, box, scale, pal, allowed, anchor, size=16):
    """recorte -> indice 16x16: cada pixel de saida e uma celula de 1/scale px da arte (media das cores opacas)"""
    x0, y0, x1, y1 = box
    w = max(1, int(round((x1 - x0) * scale)))
    h = max(1, int(round((y1 - y0) * scale)))
    w, h = min(w, size), min(h, size)
    out = np.zeros((size, size), np.uint8)
    ox = (size - w) // 2
    oy = (size - h) // 2 if anchor == 'center' else size - h
    cw, ch = (x1 - x0) / float(w), (y1 - y0) / float(h)
    for j in range(h):
        for i in range(w):
            sx0, sx1 = int(x0 + i * cw), max(int(x0 + (i + 1) * cw), int(x0 + i * cw) + 1)
            sy0, sy1 = int(y0 + j * ch), max(int(y0 + (j + 1) * ch), int(y0 + j * ch) + 1)
            m = fg[sy0:sy1, sx0:sx1]
            if m.mean() < 0.34:
                continue
            c = a[sy0:sy1, sx0:sx1][m].mean(axis=0)
            if allowed == 'stone':          # pedra: a arte e cinza-escuro; vai por luminancia para nao ficar preta
                l = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
                ouro = c[0] > 150 and c[2] < 90
                out[oy + j, ox + i] = 2 if ouro else 12 if l < 74 else 15 if l < 135 else 1
            else:
                out[oy + j, ox + i] = nearest(c, pal, allowed)
    return out


def frames():
    out = {}
    for name, fn, ranges, pal, allowed, maxd, anchor in SHEETS:
        a, fg = load(fn)
        boxes = [bbox(fg, x0, x1) for x0, x1 in ranges]
        big = max(max(b[2] - b[0], b[3] - b[1]) for b in boxes)
        sc = maxd / float(big)
        for k, b in enumerate(boxes):
            r = reduce(a, fg, b, sc, pal, allowed, anchor)
            if allowed == 'stone':          # contorno escuro (borda do bloco e das pedras soltas)
                op = r > 0
                pad = np.pad(op, 1)
                edge = op & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
                r[edge] = 12
            out['%s%d' % (name, k)] = (r, pal)
    return out


def enc_tile(t, planes):
    out = []
    for p0 in range(0, planes, 2):
        for y in range(8):
            for p in (p0, p0 + 1):
                v = 0
                for x in range(8):
                    if (int(t[y, x]) >> p) & 1:
                        v |= 0x80 >> x
                out.append(v)
    return out


def enc16(a):
    """16x16 -> 128 bytes: tiles (0,0) (8,0) e depois (0,8) (8,8)"""
    b = []
    for ty in (0, 8):
        for tx in (0, 8):
            b += enc_tile(a[ty:ty + 8, tx:tx + 8], 4)
    return b


def build(put=None):
    fr = frames()
    data = []
    for n in FX_ORDER:
        data += enc16(fr[n][0])
    data = bytes(data)
    if put:
        put('fx_gfx', data)
    else:
        open(os.path.join(GFX, 'fx_gfx.bin'), 'wb').write(data)
    return fr


NAMES = ['fx_gfx']


# ------------------------------------------------------------ portao unico da sala secreta da Escola
PORTAO_BOX = (375, 45, 1003, 719)      # o portao com o batente, a placa e a luz azul embaixo (sem as paredes pichadas)
PORTAO_H = 92                          # ~86 px de largura (96 estourava a VRAM da rua por 5 tiles): cabe no lugar do portao antigo (ROOM_COLS e DOOR_X0/X1 iguais)


def portao_escola():
    """(cores, alfa) no formato do stage1.rgba_scaled, para o compose_level do stage2.py"""
    import stage1 as F
    a, fg = load('portao_escola')
    x0, y0, x1, y1 = PORTAO_BOX
    rgb, al = a[y0:y1, x0:x1], fg[y0:y1, x0:x1]
    w = int(round((x1 - x0) * PORTAO_H / float(y1 - y0)))
    return F.rgba_scaled(rgb, al, w, PORTAO_H)


def preview(path, fr):
    cells = [fr[n] for n in FX_ORDER]
    im = Image.new('RGB', (len(cells) * 18 * 8, 18 * 8), (255, 0, 255))
    for k, (a, pal) in enumerate(cells):
        rgb = np.array([pal[i] if i else (255, 0, 255) for i in a.ravel()], np.uint8).reshape(16, 16, 3)
        im.paste(Image.fromarray(rgb).resize((128, 128), Image.NEAREST), (k * 144 + 8, 8))
    im.save(path)


if __name__ == '__main__':
    import sys
    f = build()
    if len(sys.argv) > 1:
        preview(sys.argv[1], f)
