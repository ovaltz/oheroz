#!/usr/bin/env python3
"""Gera todos os graficos, mapas e musica do oHeroz (GBC) -> src/gfx.c / src/gfx.h.

Tudo e desenhado aqui em codigo/ASCII e convertido para o formato do Game Boy
(tiles 2bpp, paletas RGB555, mapa por colunas). Tambem salva previas em PNG.
"""
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art_sprites as S  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
PREV = os.path.join(ROOT, 'build', 'preview')
os.makedirs(SRC, exist_ok=True)
os.makedirs(PREV, exist_ok=True)


def rgb555(c):
    r, g, b = c
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def enc_tile(rows):
    """8 linhas de 8 indices (0-3) -> 16 bytes 2bpp."""
    out = []
    for r in rows:
        lo = hi = 0
        for x, v in enumerate(r):
            lo |= (v & 1) << (7 - x)
            hi |= ((v >> 1) & 1) << (7 - x)
        out += [lo, hi]
    return out


# ============================================================== FONTE 5x7
FONT_SRC = {
    'A': ".###. #...# #...# ##### #...# #...# #...#",
    'B': "####. #...# #...# ####. #...# #...# ####.",
    'C': ".###. #...# #.... #.... #.... #...# .###.",
    'D': "####. #...# #...# #...# #...# #...# ####.",
    'E': "##### #.... #.... ####. #.... #.... #####",
    'F': "##### #.... #.... ####. #.... #.... #....",
    'G': ".###. #...# #.... #.### #...# #...# .###.",
    'H': "#...# #...# #...# ##### #...# #...# #...#",
    'I': ".###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.",
    'J': "..### ...#. ...#. ...#. ...#. #..#. .##..",
    'K': "#...# #..#. #.#.. ##... #.#.. #..#. #...#",
    'L': "#.... #.... #.... #.... #.... #.... #####",
    'M': "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    'N': "#...# ##..# #.#.# #..## #...# #...# #...#",
    'O': ".###. #...# #...# #...# #...# #...# .###.",
    'P': "####. #...# #...# ####. #.... #.... #....",
    'Q': ".###. #...# #...# #...# #.#.# #..#. .##.#",
    'R': "####. #...# #...# ####. #.#.. #..#. #...#",
    'S': ".#### #.... #.... .###. ....# ....# ####.",
    'T': "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    'U': "#...# #...# #...# #...# #...# #...# .###.",
    'V': "#...# #...# #...# #...# #...# .#.#. ..#..",
    'W': "#...# #...# #...# #.#.# #.#.# ##.## #...#",
    'X': "#...# #...# .#.#. ..#.. .#.#. #...# #...#",
    'Y': "#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..",
    'Z': "##### ....# ...#. ..#.. .#... #.... #####",
    '0': ".###. #...# #..## #.#.# ##..# #...# .###.",
    '1': "..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.",
    '2': ".###. #...# ....# ...#. ..#.. .#... #####",
    '3': "####. ....# ....# .###. ....# ....# ####.",
    '4': "...#. ..##. .#.#. #..#. ##### ...#. ...#.",
    '5': "##### #.... ####. ....# ....# #...# .###.",
    '6': ".###. #.... #.... ####. #...# #...# .###.",
    '7': "##### ....# ...#. ..#.. .#... .#... .#...",
    '8': ".###. #...# #...# .###. #...# #...# .###.",
    '9': ".###. #...# #...# .#### ....# ....# .###.",
    '!': "..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..",
    '.': "..... ..... ..... ..... ..... ..... ..#..",
    '-': "..... ..... ..... ##### ..... ..... .....",
    '+': "..... ..#.. ..#.. ##### ..#.. ..#.. .....",
    '?': ".###. #...# ....# ...#. ..#.. ..... ..#..",
    ':': "..... ..#.. ..... ..... ..... ..#.. .....",
    'o': "..... ..... .###. #...# #...# #...# .###.",
    # acentuadas: 8 linhas (acento ocupa o topo)
    'Á': "...#. ..#.. .###. #...# ##### #...# #...# #...#",
    'É': "...#. ..#.. ##### #.... ####. #.... #.... #####",
    'Ó': "...#. ..#.. .###. #...# #...# #...# #...# .###.",
    'Ã': ".##.# #.##. .###. #...# ##### #...# #...# #...#",
    'Ç': ".###. #...# #.... #.... #...# .###. ..#.. .##..",
    'Õ': ".##.# #.##. .###. #...# #...# #...# #...# .###.",
    'Ê': "..#.. .#.#. ##### #.... ####. #.... #.... #####",
    'Ú': "...#. ..#.. #...# #...# #...# #...# #...# .###.",
    ',': "..... ..... ..... ..... ..... ..#.. .#...",
    'Í': "...#. ..#.. .###. ..#.. ..#.. ..#.. ..#.. .###.",
    'Â': "..#.. .#.#. .###. #...# ##### #...# #...# #...#",
    '>': ".#... ..#.. ...#. ....# ...#. ..#.. .#...",
    '<': "...#. ..#.. .#... #.... .#... ..#.. ...#.",
}
GLYPH_ORDER = [' '] + sorted(k for k in FONT_SRC if k != 'o')
GLYPH_IDX = {ch: i for i, ch in enumerate(GLYPH_ORDER)}
NGLYPH = len(GLYPH_ORDER)


def glyph_bits(ch):
    """Matriz 8x8 de 0/1 para o caractere."""
    g = [[0] * 8 for _ in range(8)]
    if ch == ' ':
        return g
    rows = FONT_SRC[ch].split()
    y0 = 1 if len(rows) == 7 else 0
    for y, r in enumerate(rows):
        assert len(r) == 5, (ch, r)
        for x, c in enumerate(r):
            if c == '#':
                g[y0 + y][1 + x] = 1
    return g


def glyph_rows(ch, bg=0, ink=2):
    return [[ink if v else bg for v in r] for r in glyph_bits(ch)]


# ================================================================ CANVAS BG
class Canvas:
    def __init__(self, wc, hc):
        self.wc, self.hc = wc, hc
        self.w, self.h = wc * 8, hc * 8
        self.p = [[0] * self.w for _ in range(self.h)]
        self.pal = [[0] * wc for _ in range(hc)]
        self.col = [[0] * wc for _ in range(hc)]

    def px(self, x, y, i):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = i

    def rect(self, x, y, w, h, i):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px(xx, yy, i)

    def hline(self, x, y, w, i):
        self.rect(x, y, w, 1, i)

    def vline(self, x, y, h, i):
        self.rect(x, y, 1, h, i)

    def frame(self, x, y, w, h, i):
        self.hline(x, y, w, i)
        self.hline(x, y + h - 1, w, i)
        self.vline(x, y, h, i)
        self.vline(x + w - 1, y, h, i)

    def setpal(self, cx, cy, w, h, p):
        for yy in range(cy, cy + h):
            for xx in range(cx, cx + w):
                if 0 <= xx < self.wc and 0 <= yy < self.hc:
                    self.pal[yy][xx] = p

    def solid(self, cx, cy, w, h, v=1):
        for yy in range(cy, cy + h):
            for xx in range(cx, cx + w):
                if 0 <= xx < self.wc and 0 <= yy < self.hc:
                    self.col[yy][xx] = v

    def tile(self, cx, cy, rows, pal=None):
        """rows: 8 strings de digitos ('.' = nao mexe) ou 8 listas de int."""
        if not (0 <= cx < self.wc and 0 <= cy < self.hc):
            return
        for y in range(8):
            for x in range(8):
                v = rows[y][x]
                if v == '.':
                    continue
                self.p[cy * 8 + y][cx * 8 + x] = int(v)
        if pal is not None:
            self.pal[cy][cx] = pal

    def stamp(self, x, y, art, pal=None, cmap=None):
        for yy, r in enumerate(art):
            for xx, ch in enumerate(r):
                if ch == '.' or ch == ' ':
                    continue
                v = cmap[ch] if cmap else int(ch)
                self.px(x + xx, y + yy, v)
                if pal is not None and 0 <= x + xx < self.w and 0 <= y + yy < self.h:
                    self.pal[(y + yy) // 8][(x + xx) // 8] = pal

    def cell(self, cx, cy):
        return tuple(tuple(self.p[cy * 8 + y][cx * 8:cx * 8 + 8]) for y in range(8))

    def text(self, cx, cy, s, pal, bg=0, ink=2):
        for i, ch in enumerate(s):
            self.tile(cx + i, cy, glyph_rows(ch, bg, ink), pal)

    def render(self, pals):
        img = Image.new('RGB', (self.w, self.h))
        pix = img.load()
        for y in range(self.h):
            for x in range(self.w):
                pix[x, y] = pals[self.pal[y // 8][x // 8]][self.p[y][x]]
        return img

    def extract(self):
        """-> (lista de tiles unicos, mapa[cy][cx] de ids)."""
        tiles, idx, tmap = [], {}, []
        blank = tuple(tuple([0] * 8) for _ in range(8))
        idx[blank] = 0
        tiles.append(blank)
        for cy in range(self.hc):
            row = []
            for cx in range(self.wc):
                t = self.cell(cx, cy)
                if t not in idx:
                    idx[t] = len(tiles)
                    tiles.append(t)
                row.append(idx[t])
            tmap.append(row)
        return tiles, tmap


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither_tile(a, b):
    rows = []
    for y in range(8):
        d = (y + 0.5) / 8 * 16
        rows.append([b if BAYER[y % 4][x % 4] < d else a for x in range(8)])
    return rows


def solid_tile(i):
    return [[i] * 8 for _ in range(8)]


def paint_sky(c, bands, rng, star_rows=(0, 1)):
    """bands: lista por linha de ('s', cor) ou ('d', a, b)."""
    for cy, b in enumerate(bands):
        if cy >= c.hc:
            break
        t = solid_tile(b[1]) if b[0] == 's' else dither_tile(b[1], b[2])
        for cx in range(c.wc):
            c.tile(cx, cy, t, 0)
    # estrelas
    for cy in star_rows:
        for cx in range(c.wc):
            r = rng.random()
            X, Y = cx * 8, cy * 8
            if r < 0.10:
                c.px(X + 2, Y + 3, 3)
            elif r < 0.18:
                c.px(X + 5, Y + 6, 1)
            elif r < 0.22:
                c.px(X + 4, Y + 2, 3)
                c.px(X + 3, Y + 3, 3)
                c.px(X + 4, Y + 3, 3)
                c.px(X + 5, Y + 3, 3)
                c.px(X + 4, Y + 4, 3)


CLOUD = [
    "........................",
    "..........######........",
    "......##############....",
    "..####################..",
    "....################....",
    "........########........",
    "........................",
    "........................",
]
CLOUD_S = [
    "................",
    "......####......",
    "..############..",
    "....########....",
    "................",
    "................",
    "................",
    "................",
]


def cloud(c, cx, cy, idx, small=False):
    c.stamp(cx * 8, cy * 8, CLOUD_S if small else CLOUD, cmap={'#': idx})


def win_tile(fill, lit, kind):
    t = [[fill] * 8 for _ in range(8)]
    spots = {0: [], 1: [(1, 1), (5, 1), (1, 5)], 2: [(5, 1), (5, 5)], 3: [(1, 5)], 4: [(1, 1), (5, 5)]}[kind]
    for (x, y) in spots:
        for dy in range(2):
            for dx in range(2):
                t[y + dy][x + dx] = lit
    return t


def skyline(c, rng, x0, x1, top_lo, top_hi, fill, bottom, lit=0):
    """Predios distantes em silhueta (paleta 1)."""
    x = x0
    while x < x1:
        w = rng.choice([2, 3, 3, 4])
        top = rng.randint(top_lo, top_hi)
        for cx in range(x, min(x + w, x1)):
            for cy in range(top, bottom + 1):
                kind = rng.choice([0, 0, 0, 0, 1, 2, 2, 3, 3, 4])
                c.tile(cx, cy, win_tile(fill, lit, kind), 1)
        # caixa d'agua / antena no topo
        if top > 0 and rng.random() < 0.6 and x + 1 < x1:
            cx, cy = x + rng.randint(0, max(0, min(w, x1 - x) - 1)), top - 1
            cur = c.cell(cx, cy)
            vals = {v for r in cur for v in r}
            ok = True
            if c.pal[cy][cx] == 0:
                if vals <= {2, 3}:
                    remap = {2: 1, 3: 0}
                    for yy in range(8):
                        for xx in range(8):
                            c.p[cy * 8 + yy][cx * 8 + xx] = remap[cur[yy][xx]]
                    c.pal[cy][cx] = 1
                else:
                    ok = False
            if ok:
                X, Y = cx * 8, cy * 8
                if rng.random() < 0.5:
                    c.rect(X + 1, Y + 3, 6, 4, fill)   # caixa d'agua
                    c.vline(X + 2, Y + 7, 1, fill)
                    c.vline(X + 5, Y + 7, 1, fill)
                else:
                    c.vline(X + 3, Y + 1, 7, fill)     # antena
                    c.hline(X + 2, Y + 3, 3, fill)
        x += w


DARK = {0: 0, 1: 3, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 7: 2}


def dpx(c, x, y):
    if 0 <= x < c.w and 0 <= y < c.h:
        c.p[y][x] = DARK[c.pal[y // 8][x // 8]]


# -------------------------------------------------------------- paletas BG
CREAM = (240, 224, 192)
BG_PALS = [
    [(58, 42, 114), (200, 82, 138), (248, 146, 82), (255, 222, 146)],   # 0 ceu
    [(255, 222, 146), (248, 146, 82), (122, 74, 138), (74, 46, 106)],   # 1 silhueta
    [CREAM, (202, 178, 146), (58, 42, 58), (106, 178, 210)],            # 2 predio bege
    [(234, 162, 122), (186, 86, 58), (66, 34, 50), (255, 226, 122)],    # 3 tijolo
    [CREAM, (210, 50, 50), (66, 38, 42), (250, 202, 74)],               # 4 loja
    [(202, 198, 214), (146, 142, 166), (66, 62, 90), (250, 210, 82)],   # 5 chao
    [CREAM, (82, 170, 82), (42, 74, 58), (186, 98, 58)],                # 6 plantas
    [(226, 170, 106), (178, 122, 66), (74, 46, 30), (250, 218, 162)],   # 7 caixote
]
PINK, ORANGE, YELLOW, INDIGO = BG_PALS[0][1], BG_PALS[0][2], BG_PALS[0][3], BG_PALS[0][0]
NIGHT = (40, 26, 74)
TITLE_PALS = [
    BG_PALS[0],
    BG_PALS[1],
    [PINK, (255, 246, 180), (255, 164, 50), NIGHT],                      # 2 logo
    [NIGHT, (122, 74, 138), (250, 250, 242), YELLOW],                    # 3 texto branco
    [NIGHT, (122, 74, 138), YELLOW, (250, 250, 242)],                    # 4 texto amarelo
    BG_PALS[5], BG_PALS[6], BG_PALS[7],
]

# ============================================================== FASE 1: RUA
LEVEL_W = 112
LEVEL_H = 18
GROUND_ROW = 15

PLASTER = [
    ["00000000"] * 8,
    ["00000000", "00000100", "00000000", "00000000", "00000000", "01000000", "00000000", "00000000"],
    ["00000000", "00000000", "00100000", "00000000", "00000000", "00000000", "00000010", "00000000"],
]
BRICK = ["11110111", "11110111", "11110111", "00000000", "01111111", "01111111", "01111111", "00000000"]
SIDEWALK_A = ["00000000", "11111112", "11111112", "11111112", "11111112", "00000000", "11111111", "22222222"]
SIDEWALK_B = ["00000000", "11111111", "11111111", "11111111", "11111111", "00000000", "11111111", "22222222"]
ASPHALT = [
    ["22222222"] * 8,
    ["22222222", "22212222", "22222222", "22222222", "22222222", "22222212", "22222222", "22222222"],
    ["22222222", "22222222", "22222222", "21222222", "22222222", "22222222", "22221222", "22222222"],
]
AWNING = ["22222222", "11110000", "11110000", "11110000", "11110000", "11110000", "21122002", "02200220"]
CRATE = [
    "2222222222222222",
    "2333333333333332",
    "2311111111111132",
    "2312211111122132",
    "2311221111221132",
    "2311122112211132",
    "2311112222111132",
    "2311111221111132",
    "2311112222111132",
    "2311122112211132",
    "2311221111221132",
    "2312211111122132",
    "2311111111111132",
    "2311111111111132",
    "2333333333333332",
    "2222222222222222",
]
LANTERN = [
    "...22...",
    "..2222..",
    ".211112.",
    "21111112",
    "23333332",
    "21111112",
    "21101112",
    "21101112",
    "21101112",
    "21111112",
    "23333332",
    "21111112",
    ".211112.",
    "..2222..",
    "...33...",
    "...33...",
]
BONSAI = [
    "................",
    "......1111......",
    "...1111111111...",
    "..111121111111..",
    ".11111111121111.",
    "..112111111111..",
    "...1111.11111...",
    ".....22..111....",
    "......22.2......",
    "......222.......",
    ".....222........",
    "..333333333333..",
    "..323333333323..",
    "...3333333333...",
    "...3333333333...",
    "....22222222....",
]
CHIME = [
    "...2....",
    "...2....",
    "..333...",
    ".33333..",
    ".33333..",
    "...2....",
    "...2....",
    "..111...",
    "..111...",
    "..111...",
    "..1.1...",
]
ROOF = ["22222222", "11121112", "11121112", "11121112", "11121112", "22222222", "33333333", "22222222"]
SHOJI = ["22222222", "20000000", "20000000", "20000000", "20000000", "20000000", "20000000", "20000000"]
WOODBASE = ["22222222", "33333333", "22222222", "22222222", "22222222", "22222222", "22222222", "22222222"]
NOREN = ["22222222", "11111112", "11111112", "11100112", "11100112", "11111112", "11111112", "11111112"]
GARAGE = ["00000000", "11111111", "11111111", "22222222", "00000000", "11111111", "11111111", "22222222"]


def wall_tile(pal, cx, cy):
    if pal == 3:
        return BRICK
    h = (cx * 7 + cy * 13) % 7
    return PLASTER[1] if h == 0 else PLASTER[2] if h == 3 else PLASTER[0]


def window(c, x, y, dark=False, blinds=False):
    g = 2 if dark else 3
    c.rect(x, y, 16, 15, 2)
    c.rect(x + 1, y + 1, 14, 13, g)
    c.rect(x + 7, y + 1, 2, 13, 2)
    c.hline(x + 1, y + 7, 14, 2)
    hl = 1 if dark else 0
    for (dx, dy) in ((2, 3), (3, 2), (10, 3), (11, 2), (2, 10), (3, 9)):
        c.px(x + dx, y + dy, hl)
    if blinds:
        for dy in (1, 3, 5):
            c.hline(x + 1, y + dy, 6, 1)
            c.hline(x + 9, y + dy, 6, 1)
    c.hline(x, y + 15, 16, 1)


def door(c, x, y):
    c.rect(x, y, 16, 24, 2)
    c.rect(x + 1, y + 1, 14, 23, 1)
    c.rect(x + 2, y + 2, 12, 4, 3)
    c.vline(x + 7, y + 2, 4, 2)
    c.vline(x + 8, y + 2, 4, 2)
    for (dx, dy) in ((2, 8), (9, 8), (2, 16), (9, 16)):
        c.frame(x + dx, y + dy, 5, 6, 2)
    c.rect(x + 12, y + 14, 2, 2, 0)


def building(c, x, w, top, pal, floors, rng, dark_p=0.2):
    X, Y, W, H = x * 8, top * 8, w * 8, (GROUND_ROW - top) * 8
    for cy in range(top, GROUND_ROW):
        for cx in range(x, x + w):
            c.tile(cx, cy, wall_tile(pal, cx, cy), pal)
    c.vline(X, Y, H, 2)
    c.vline(X + W - 1, Y, H, 2)
    if pal == 2:
        c.vline(X + W - 2, Y, H, 1)
        c.vline(X + W - 3, Y, H, 1)
    # cornija
    c.rect(X, Y, W, 2, 2)
    c.rect(X + 1, Y + 2, W - 2, 2, 0)
    c.hline(X, Y + 4, W, 2)
    c.hline(X + 1, Y + 5, W - 2, 1)
    n = (w - 1) // 3
    total = n * 3 - 1
    start = x + (w - total) // 2
    for f in floors:
        for k in range(n):
            wx = (start + k * 3) * 8
            r = rng.random()
            window(c, wx, f * 8, dark=(r < dark_p), blinds=(0.5 < r < 0.7))


def awning(c, cx, cy, w):
    for i in range(w):
        c.tile(cx + i, cy, AWNING, 4)
    c.vline(cx * 8, cy * 8, 7, 2)
    c.vline((cx + w) * 8 - 1, cy * 8, 7, 2)
    c.solid(cx, cy, w, 1, 2)


def sign(c, cx, cy, text, pal=4, board=2, ink=3):
    c.text(cx, cy, text, pal, bg=board, ink=ink)


def vitrine(c, x, y, w, h):
    c.rect(x, y, w, h, 2)
    c.rect(x + 1, y + 1, w - 2, h - 3, 3)
    c.hline(x + 1, y + h - 2, w - 2, 1)
    k = 4
    while k + 8 < w:
        for i in range(6):
            c.px(x + k + i, y + h - 5 - i, 0)
            c.px(x + k + i + 2, y + h - 5 - i, 0)
        k += 14


def crate(c, cx, cy):
    c.stamp(cx * 8, cy * 8, CRATE, pal=7)
    c.solid(cx, cy, 2, 2, 1)


def oriental_shop(c, x):
    """Loja de lamen com fachada de inspiracao oriental (9 tiles de largura)."""
    w = 9
    for cy in range(9, 15):
        for cx in range(x, x + w):
            c.tile(cx, cy, PLASTER[0], 4)
    for i in range(w):
        c.tile(x + i, 8, ROOF, 4)
    X = x * 8
    c.vline(X, 64, 8, 2)
    c.vline(X + w * 8 - 1, 64, 8, 2)
    # placa
    sign(c, x + 1, 9, " LÁMEN ")
    c.hline(X, 72, 8, 2)
    c.hline(X + 64, 72, 8, 2)
    # paineis shoji
    for cy in range(10, 14):
        for cx in list(range(x, x + 3)) + list(range(x + 6, x + 9)):
            c.tile(cx, cy, SHOJI, 4)
    for cx in range(x, x + w):
        c.tile(cx, 14, WOODBASE, 4)
    # entrada
    c.rect(X + 24, 80, 24, 40, 2)
    for i in range(3):
        c.tile(x + 3 + i, 10, NOREN, 4)
    c.rect(X + 27, 104, 18, 2, 3)       # luz do balcao
    c.rect(X + 29, 99, 3, 5, 3)
    c.rect(X + 39, 100, 4, 4, 1)
    c.rect(X + 26, 112, 20, 8, 2)
    c.hline(X + 24, 119, 24, 3)
    # colunas
    for px_ in (X, X + 1, X + 22, X + 23, X + 48, X + 49, X + 70, X + 71):
        c.vline(px_, 80, 40, 2)
    # lanternas e sino de vento
    c.stamp(X + 12, 80, LANTERN)
    c.stamp(X + 52, 80, LANTERN)
    c.stamp(X + 3, 81, CHIME)
    # bonsai num banquinho
    for cy in (12, 13):
        for cx in (x + 7, x + 8):
            c.tile(cx, cy, PLASTER[0], 6)
    c.stamp(X + 56, 96, BONSAI)
    c.vline(X + 56, 96, 16, 2)
    c.vline(X + 70, 96, 16, 2)
    c.vline(X + 71, 96, 16, 2)


def pole(c, x, top=42):
    for y in range(top, 120):
        dpx(c, x, y)
        dpx(c, x + 1, y)
    for (yy, half) in ((top + 3, 7), (top + 9, 5)):
        for xx in range(x - half, x + half + 2):
            dpx(c, xx, yy)
            dpx(c, xx, yy + 1)
        for xx in (x - half, x + half + 1):
            dpx(c, xx, yy - 1)
            dpx(c, xx, yy - 2)


def wires(c, top=42):
    for y in (top, top + 6):
        for x in range(c.w):
            if c.pal[y // 8][x // 8] in (0, 1):
                dpx(c, x, y)


def build_level():
    rng = random.Random(16)
    c = Canvas(LEVEL_W, LEVEL_H)
    bands = ([('s', 0)] * 2 + [('d', 0, 1)] + [('s', 1)] * 2 + [('d', 1, 2)] + [('s', 2)] * 2
             + [('d', 2, 3)] + [('s', 3)] * 9)
    paint_sky(c, bands, rng)
    for (cx, cy, small) in ((3, 3, 0), (14, 4, 1), (26, 3, 1), (38, 3, 0), (52, 4, 1), (66, 3, 0),
                            (80, 4, 1), (93, 3, 0), (104, 4, 1)):
        cloud(c, cx, cy, 2, small)
    for (cx, cy, small) in ((9, 6, 1), (30, 7, 0), (57, 6, 1), (76, 7, 0), (99, 6, 0)):
        cloud(c, cx, cy, 3, small)
    skyline(c, rng, 0, LEVEL_W, 7, 10, 2, 14)
    skyline(c, rng, 0, LEVEL_W, 10, 12, 3, 14, lit=1)
    wires(c)

    # ---- predios (x, largura, topo, paleta, andares com janela)
    building(c, 0, 9, 4, 2, [5, 8], rng)          # casa do Dante
    building(c, 11, 8, 7, 3, [8], rng)
    building(c, 19, 10, 6, 2, [7], rng)           # lanchonete
    building(c, 32, 8, 5, 3, [6, 9], rng)
    building(c, 40, 7, 8, 2, [9], rng)
    oriental_shop(c, 47)
    building(c, 59, 9, 4, 3, [5, 8], rng)         # padaria
    building(c, 68, 8, 7, 2, [8], rng)
    building(c, 79, 9, 6, 3, [7], rng)
    building(c, 88, 8, 5, 2, [6, 9], rng)

    # casa do Dante: porta e varanda
    door(c, 2 * 8, 96)
    bx, by = 4 * 8 + 4, 9 * 8 + 4
    c.rect(bx, by + 10, 34, 3, 2)
    c.hline(bx, by, 34, 2)
    for i in range(0, 34, 3):
        c.vline(bx + i, by, 10, 2)
    # predio de tijolo 1
    door(c, 12 * 8, 96)
    crate(c, 16, 13)
    # lanchonete
    sign(c, 20, 10, "LANCHES")
    awning(c, 20, 11, 7)
    for cy in (12, 13, 14):
        for cx in range(20, 27):
            c.tile(cx, cy, PLASTER[0], 2)
    door(c, 20 * 8, 96)
    vitrine(c, 23 * 8, 98, 30, 18)
    # predio de tijolo 2 + caixotes em escada
    door(c, 33 * 8, 96)
    crate(c, 36, 13)
    crate(c, 38, 13)
    crate(c, 38, 11)
    # predio bege pequeno
    door(c, 41 * 8, 96)
    vitrine(c, 44 * 8, 99, 18, 15)
    # padaria
    sign(c, 60, 10, "PADARIA")
    awning(c, 60, 11, 7)
    door(c, 60 * 8, 96)
    for cy in (12, 13):
        for cx in range(63, 67):
            c.tile(cx, cy, BRICK, 3)
    vitrine(c, 63 * 8, 98, 30, 18)
    c.setpal(63, 12, 4, 3, 3)
    # predio bege 3
    door(c, 69 * 8, 96)
    crate(c, 73, 13)
    # garagem
    for cy in (12, 13, 14):
        for cx in range(81, 85):
            c.tile(cx, cy, GARAGE, 5)
    c.frame(81 * 8 - 1, 96 - 1, 34, 25, 2)
    crate(c, 86, 13)
    crate(c, 86, 11)
    # ultimo predio
    door(c, 89 * 8, 96)
    vitrine(c, 92 * 8, 99, 26, 15)
    # muro da pracinha final
    for cy in (12, 13, 14):
        for cx in range(96, LEVEL_W):
            c.tile(cx, cy, BRICK, 3)
    c.rect(96 * 8, 96, 128, 2, 2)
    c.rect(96 * 8, 98, 128, 2, 0)
    c.hline(96 * 8, 100, 128, 2)
    c.vline(96 * 8, 96, 24, 2)

    # postes nos becos
    for px_ in (9 * 8 + 6, 30 * 8 + 3, 57 * 8 + 3, 77 * 8 + 3, 101 * 8 + 3):
        pole(c, px_)

    # chao
    for cx in range(LEVEL_W):
        c.tile(cx, 15, SIDEWALK_A if cx % 2 else SIDEWALK_B, 5)
        for cy in (16, 17):
            h = (cx * 5 + cy * 3) % 6
            c.tile(cx, cy, ASPHALT[1] if h == 0 else ASPHALT[2] if h == 2 else ASPHALT[0], 5)
        if cx % 4 in (0, 1):
            c.hline(cx * 8, 17 * 8 + 3, 8, 3)
            c.hline(cx * 8, 17 * 8 + 4, 8, 3)
    c.solid(0, 15, LEVEL_W, 3, 1)
    return c


# inimigos: (x inicial, y do topo do sprite, x minimo, x maximo) em pixels
G = GROUND_ROW * 8 - 16
ENEMIES = [
    (200, G, 168, 240),
    (256, G, 232, 270),
    (400, G, 376, 440),
    (500, 11 * 8 - 16, 480, 520),
    (536, G, 472, 562),
    (648, G, 632, 668),
    (736, G, 704, 760),
]
UFO_X, UFO_Y = 824, 44
END_X = 776
START_X, START_Y = 24, G


# ============================================================ TELA DE TITULO
def logo_mask(text, scale=3, gap=3):
    cols = []
    for ch in text:
        g = glyph_bits(ch)
        cols.append([[g[y][1 + x] for x in range(5)] for y in range(1, 8)])
    w = len(text) * 5 * scale + (len(text) - 1) * gap
    h = 7 * scale
    m = [[0] * w for _ in range(h)]
    for i, g in enumerate(cols):
        x0 = i * (5 * scale + gap)
        for y in range(7):
            for x in range(5):
                if g[y][x]:
                    for dy in range(scale):
                        for dx in range(scale):
                            m[y * scale + dy][x0 + x * scale + dx] = 1
    return m


def build_title():
    rng = random.Random(7)
    c = Canvas(20, 18)
    bands = ([('s', 0)] * 2 + [('d', 0, 1)] + [('s', 1)] * 4 + [('d', 1, 2)] + [('s', 2)] * 2
             + [('d', 2, 3)] + [('s', 3)] * 7)
    paint_sky(c, bands, rng)
    cloud(c, 1, 8, 3, 1)
    cloud(c, 13, 9, 3, 0)
    skyline(c, rng, 0, 20, 8, 10, 2, 12)
    skyline(c, rng, 0, 20, 10, 11, 3, 12, lit=1)
    # faixa escura do chao
    for cy in range(13, 18):
        for cx in range(20):
            c.tile(cx, cy, solid_tile(0), 3)
    c.hline(0, 104, 160, 1)
    c.hline(0, 105, 160, 1)
    # logo
    m = logo_mask("oHEROZ")
    mw, mh = len(m[0]), len(m)
    x0, y0 = (160 - mw) // 2, 28
    # celulas do logo usam a paleta 2 (fundo rosa = indice 0)
    for cy in range(3, 7):
        for cx in range((x0 - 3) // 8, (x0 + mw + 4) // 8 + 1):
            for yy in range(8):
                for xx in range(8):
                    assert c.p[cy * 8 + yy][cx * 8 + xx] == 1
                    c.p[cy * 8 + yy][cx * 8 + xx] = 0
            c.pal[cy][cx] = 2

    def at(x, y):
        return 0 <= x < mw and 0 <= y < mh and m[y][x]
    # sombra, contorno, preenchimento
    for y in range(-2, mh + 5):
        for x in range(-2, mw + 5):
            if any(at(x - dx - sh, y - dy - sh) for sh in (2, 3)
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                c.px(x0 + x, y0 + y, 3)
    for y in range(-1, mh + 1):
        for x in range(-1, mw + 1):
            if any(at(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                c.px(x0 + x, y0 + y, 3)
    for y in range(mh):
        for x in range(mw):
            if m[y][x]:
                c.px(x0 + x, y0 + y, 1 if y < 11 else 2)
    c.text(4, 14, "APERTE START", 3)
    c.text(3, 16, "PROTÓTIPO V0.1", 4)
    return c


TITLE_TEXT_ROW = 14

# ================================================================== SPRITES
class SpriteBank:
    def __init__(self):
        self.pairs = []
        self.idx = {}

    def add(self, px16):
        flat = tuple(tuple(r) for r in px16)
        if all(v == 0 for r in flat for v in r):
            return 0xFF
        if flat not in self.idx:
            self.idx[flat] = len(self.pairs)
            self.pairs.append(flat)
        return self.idx[flat] * 2

    def cols(self, art, cmap):
        assert len(art) == 16
        out = []
        for cx in range(0, len(art[0]), 8):
            px = [[cmap.get(art[y][x], 0) for x in range(cx, cx + 8)] for y in range(16)]
            out.append(self.add(px))
        return out

    def data(self):
        out = []
        for p in self.pairs:
            out += enc_tile(p[:8]) + enc_tile(p[8:])
        return out


# ================================================================== MUSICA
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']


def note_num(name):
    """'A4' -> indice (C2 = 0)."""
    n, o = name[:-1], int(name[-1])
    return NOTE_NAMES.index(n) + (o - 2) * 12


def freq_reg(idx):
    f = 65.40639 * (2 ** (idx / 12))
    return int(round(2048 - 131072 / f))


LEAD = """
A4 - C5 - E5 - - A5 - - G5 - E5 - - -
F5 - - E5 - - C5 - D5 - - - C5 - A4 -
G4 - C5 - E5 - - G5 - - E5 - C5 - - -
D5 - - E5 - - D5 - B4 - - - G4 - B4 -
A4 - C5 - E5 - - A5 - - C6 - A5 - - -
A5 - - G5 - - F5 - E5 - - - F5 - A5 -
G5 - - E5 - - C5 - E5 - - - G5 - - -
D5 - - E5 - - G5 - B5 - - - - - . -
"""
BASS_BARS = ['A2', 'F2', 'C3', 'G2', 'A2', 'F2', 'C3', 'G2']


def build_music():
    lead = []
    for tok in LEAD.split():
        lead.append(0 if tok == '-' else 1 if tok == '.' else note_num(tok) + 2)
    assert len(lead) == 128, len(lead)
    bass = []
    for root in BASS_BARS:
        r = note_num(root)
        pat = [r, r, r + 12, r, r, r + 12, r, r + 12]
        for n in pat:
            # canal de onda toca uma oitava abaixo -> +12
            bass += [n + 12 + 2, 0]
    assert len(bass) == 128
    table = [freq_reg(i) for i in range(64)]
    return lead, bass, table


# ================================================================ EMISSAO C
def c_array(name, data, ctype='uint8_t', per=16):
    s = 'const %s %s[] = {\n' % (ctype, name)
    for i in range(0, len(data), per):
        s += '    ' + ', '.join(('0x%02X' % v) if ctype == 'uint8_t' else ('0x%04X' % v)
                                 for v in data[i:i + per]) + ',\n'
    return s + '};\n\n'


def main():
    # ---------------- sprites
    sb = SpriteBank()
    dante_tbl = []
    for name, art in S.DANTE_FRAMES:
        dante_tbl.append(sb.cols(art, S.MAP_A) + sb.cols(art, S.MAP_B))
    toilet_tbl = [sb.cols(a, S.MAP_ENEMY) for a in S.TOILET_FRAMES]
    slash_tbl = [sb.cols(S.SLASH0, S.MAP_FX), sb.cols(S.SLASH1, S.MAP_FX)]
    poof_tbl = [sb.cols(S.POOF0, S.MAP_FX), sb.cols(S.POOF1, S.MAP_FX)]
    heart_full = sb.cols(S.HEART_FULL, S.MAP_FOOD)[0]
    heart_empty = sb.cols(S.HEART_EMPTY, S.MAP_FOOD)[0]
    ufo_tbl = sb.cols(S.UFO, S.MAP_UFO)
    lamen_tbl = sb.cols(S.LAMEN, S.MAP_FOOD)
    spr_data = sb.data()
    n_spr_tiles = len(sb.pairs) * 2

    # ---------------- fase
    lv = build_level()
    lv_tiles, lv_map = lv.extract()
    ti = build_title()
    ti_tiles, ti_map = ti.extract()

    font_base = 128   # banco 1 da VRAM (so no GBC)
    print('tiles de sprite: %d | tiles da fase: %d | tiles do titulo: %d | fonte: %d (base %d)'
          % (n_spr_tiles, len(lv_tiles), len(ti_tiles), NGLYPH, font_base))
    assert len(lv_tiles) <= 256 and len(ti_tiles) <= 256
    assert n_spr_tiles <= 128, 'sprites invadem a area de tiles do cenario'

    def win_glyph(ch):
        """Letra num bloco 8x16 (dois tiles): borda no topo, letra no meio."""
        g = glyph_bits(ch)
        rows = [[0] * 8 for _ in range(16)]
        rows[0] = [2] * 8
        rows[15] = [1] * 8
        for y in range(8):
            for x in range(8):
                if g[y][x]:
                    rows[4 + y][x] = 2
        return rows[:8], rows[8:]
    win_font = []
    for half in (0, 1):
        for ch in GLYPH_ORDER:
            win_font += enc_tile(win_glyph(ch)[half])

    def enc_text(s):
        return ([font_base + GLYPH_IDX[ch] for ch in s]
                + [font_base + NGLYPH + GLYPH_IDX[ch] for ch in s])

    texts = {
        'TXT_SHOUT': "   MEU LÁAAMEN!!    ",
        'TXT_HELP': "  A PULA - B ATACA  ",
        'TXT_END1': "  O LÁMEN ESCAPOU!  ",
        'TXT_END2': "    CONTINUA...     ",
        'TXT_OVER': "    FIM DE JOGO     ",
        'TXT_START': "    APERTE START    ",
        'TXT_PAUSE': "       PAUSA        ",
    }
    for k, v in texts.items():
        assert len(v) == 20, (k, len(v))

    lead, bass, ftable = build_music()

    # ---------------- gfx.c
    out = '/* GERADO por tools/build_assets.py - nao edite a mao */\n'
    out += '#include <stdint.h>\n#include "gfx.h"\n\n'
    out += c_array('spr_tiles', spr_data)
    out += c_array('level_tiles', [b for t in lv_tiles for b in enc_tile(t)])
    out += c_array('title_tiles', [b for t in ti_tiles for b in enc_tile(t)])
    out += c_array('font_tiles', win_font)

    # mapa da fase por colunas; atributo = paleta | 0x40 solido | 0x80 plataforma
    lmap, lattr = [], []
    for cx in range(LEVEL_W):
        for cy in range(LEVEL_H):
            lmap.append(lv_map[cy][cx])
            lattr.append(lv.pal[cy][cx] | (0x40 if lv.col[cy][cx] == 1 else 0)
                         | (0x80 if lv.col[cy][cx] == 2 else 0))
    out += c_array('level_map', lmap, per=18)
    out += c_array('level_attr', lattr, per=18)
    out += c_array('title_map', [ti_map[cy][cx] for cy in range(18) for cx in range(20)], per=20)
    out += c_array('title_attr', [ti.pal[cy][cx] for cy in range(18) for cx in range(20)], per=20)

    def pal_words(pals, sprite=False):
        w = []
        for p in pals:
            cols = ([(0, 0, 0)] + list(p)) if sprite else list(p)
            w += [rgb555(cc) for cc in cols]
        return w
    out += c_array('bg_pals', pal_words(BG_PALS), 'uint16_t', 4)
    out += c_array('title_pals', pal_words(TITLE_PALS), 'uint16_t', 4)
    out += c_array('spr_pals', pal_words(S.SPR_PALS, True), 'uint16_t', 4)

    out += c_array('dante_frames', [v for f in dante_tbl for v in f], per=4)
    out += c_array('toilet_frames', [v for f in toilet_tbl for v in f], per=2)
    out += c_array('slash_frames', [v for f in slash_tbl for v in f], per=2)
    out += c_array('poof_frames', [v for f in poof_tbl for v in f], per=2)
    out += c_array('ufo_frame', ufo_tbl, per=4)
    out += c_array('lamen_frame', lamen_tbl, per=2)
    out += c_array('enemy_defs', [v for e in ENEMIES for v in e], 'uint16_t', 4)
    for k, v in texts.items():
        out += c_array(k.lower(), enc_text(v), per=20)
    out += c_array('mus_lead', lead)
    out += c_array('mus_bass', bass)
    out += c_array('note_freq', ftable, 'uint16_t', 12)
    open(os.path.join(SRC, 'gfx.c'), 'w').write(out)

    # ---------------- gfx.h
    h = '/* GERADO por tools/build_assets.py - nao edite a mao */\n#ifndef GFX_H\n#define GFX_H\n#include <stdint.h>\n\n'
    h += '#define LEVEL_W %d\n#define LEVEL_H %d\n#define GROUND_Y %d\n' % (LEVEL_W, LEVEL_H, GROUND_ROW * 8)
    h += '#define SPR_NTILES %d\n#define LEVEL_NTILES %d\n#define TITLE_NTILES %d\n' % (
        n_spr_tiles, len(lv_tiles), len(ti_tiles))
    h += '#define FONT_BASE %d\n#define FONT_NTILES %d\n' % (font_base, NGLYPH * 2)
    h += '#define N_ENEMIES %d\n' % len(ENEMIES)
    h += '#define UFO_X %d\n#define UFO_Y %d\n#define END_X %d\n#define START_X %d\n#define START_Y %d\n' % (
        UFO_X, UFO_Y, END_X, START_X, START_Y)
    h += '#define HEART_FULL %d\n#define HEART_EMPTY %d\n' % (heart_full, heart_empty)
    h += '#define MUS_LEN %d\n#define TITLE_TEXT_ROW %d\n\n' % (len(lead), TITLE_TEXT_ROW)
    for i, (name, _) in enumerate(S.DANTE_FRAMES):
        h += '#define F_%s %d\n' % (name, i)
    h += '\n'
    for name in ('spr_tiles', 'level_tiles', 'title_tiles', 'font_tiles', 'level_map', 'level_attr',
                 'title_map', 'title_attr', 'dante_frames', 'toilet_frames', 'slash_frames',
                 'poof_frames', 'ufo_frame', 'lamen_frame', 'mus_lead', 'mus_bass'):
        h += 'extern const uint8_t %s[];\n' % name
    for k in texts:
        h += 'extern const uint8_t %s[];\n' % k.lower()
    for name in ('bg_pals', 'title_pals', 'spr_pals', 'enemy_defs', 'note_freq'):
        h += 'extern const uint16_t %s[];\n' % name
    h += '\n#endif\n'
    open(os.path.join(SRC, 'gfx.h'), 'w').write(h)

    # ---------------- previas
    def paste_sprite(img, art, layers, x, y):
        px = S.render_layers(art, layers)
        for yy, row in enumerate(px):
            for xx, cc in enumerate(row):
                if cc[3] and 0 <= x + xx < img.width and 0 <= y + yy < img.height:
                    img.putpixel((x + xx, y + yy), cc[:3])
    DL = [(S.MAP_A, 0), (S.MAP_B, 1)]
    img = lv.render(BG_PALS)
    paste_sprite(img, S.DANTE_FRAMES[0][1], DL, START_X, START_Y)
    for (ex, ey, _, _) in ENEMIES:
        paste_sprite(img, S.TOILET0, [(S.MAP_ENEMY, 2)], ex, ey)
    paste_sprite(img, S.UFO, [(S.MAP_UFO, 4)], UFO_X, UFO_Y)
    paste_sprite(img, S.LAMEN, [(S.MAP_FOOD, 5)], UFO_X + 8, UFO_Y + 14)
    img.save(os.path.join(PREV, 'level_1x.png'))
    for i in range(0, LEVEL_W * 8, 320):
        part = img.crop((i, 0, min(i + 336, img.width), 144))
        part.resize((part.width * 3, part.height * 3), Image.NEAREST).save(
            os.path.join(PREV, 'level_%d.png' % (i // 320)))
    timg = ti.render(TITLE_PALS)
    paste_sprite(timg, S.DANTE_FRAMES[0][1], DL, 20, 88)
    paste_sprite(timg, S.UFO, [(S.MAP_UFO, 4)], 112, 58)
    paste_sprite(timg, S.LAMEN, [(S.MAP_FOOD, 5)], 120, 72)
    timg.resize((480, 432), Image.NEAREST).save(os.path.join(PREV, 'title.png'))
    S.preview(os.path.join(PREV, 'sprites.png'))


if __name__ == '__main__':
    main()
