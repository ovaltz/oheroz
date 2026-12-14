#!/usr/bin/env python3
"""Gera todos os graficos e dados do oHeroz para Super Nintendo.

Entradas: ref/*.jpg (artes de referencia) + o gerador de cenario do prototipo de Game Boy.
Saidas:   gfx/*.bin (dados para a ROM), data.asm, src/gen.h e previas em build/preview/.
"""
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
os.chdir(ROOT)

import art_sprites as S  # noqa: E402
import gb_assets as B  # noqa: E402
import ref_sprites as R  # noqa: E402
import sheets as SH  # noqa: E402
import stage1 as F1  # noqa: E402
import dialog as DL  # noqa: E402
import stage2 as F2  # noqa: E402
import stage3 as F3  # noqa: E402
import stage4 as F4  # noqa: E402
import stage5 as F5  # noqa: E402
import stage6 as F6  # noqa: E402
import stage7 as F7  # noqa: E402
import stage8 as F8  # noqa: E402
import outfits as OF  # noqa: E402
import menu_assets as MA  # noqa: E402   (menu de pausa)
import fx_assets as FXA  # noqa: E402   (efeitos novos: faisca, fraqueza, brilho da porta, bloco)

GFX = 'gfx'
PREV = os.path.join('build', 'preview')
os.makedirs(GFX, exist_ok=True)
os.makedirs(PREV, exist_ok=True)

FILES = {}   # nome -> bytes


def put(name, data):
    FILES[name] = bytes(data)
    open(os.path.join(GFX, name + '.bin'), 'wb').write(bytes(data))


def rgb555(c):
    r, g, b = [int(v) for v in c]
    return (r >> 3) | ((g >> 3) << 5) | ((b >> 3) << 10)


def pal_bytes(cols, n=16):
    cols = list(cols) + [(0, 0, 0)] * (n - len(cols))
    out = []
    for c in cols[:n]:
        v = rgb555(c)
        out += [v & 255, v >> 8]
    return out


def enc_tile(t, planes):
    """t: 8x8 de indices -> bytes no formato de tile do SNES (2, 4 ou 8 bits por pixel)."""
    out = []
    for p in range(0, planes, 2):
        for y in range(8):
            for q in (p, p + 1):
                b = 0
                row = t[y]
                for x in range(8):
                    b |= ((int(row[x]) >> q) & 1) << (7 - x)
                out.append(b)
    return out


def enc_image(a, planes):
    """a: matriz HxW de indices (multiplos de 8) -> tiles em ordem de leitura."""
    h, w = a.shape
    out = []
    for ty in range(0, h, 8):
        for tx in range(0, w, 8):
            out += enc_tile(a[ty:ty + 8, tx:tx + 8], planes)
    return out


def words(vals):
    out = []
    for v in vals:
        out += [v & 255, (v >> 8) & 255]
    return out


def epx(a):
    """Scale2x/EPX: dobra o tamanho suavizando as diagonais (matriz de indices)."""
    h, w = a.shape
    o = np.zeros((h * 2, w * 2), a.dtype)
    for y in range(h):
        for x in range(w):
            P = a[y, x]
            A = a[y - 1, x] if y > 0 else P
            D = a[y + 1, x] if y < h - 1 else P
            C = a[y, x - 1] if x > 0 else P
            Bq = a[y, x + 1] if x < w - 1 else P
            e1 = e2 = e3 = e4 = P
            if C == A and C != D and A != Bq:
                e1 = A
            if A == Bq and A != C and Bq != D:
                e2 = Bq
            if D == C and D != Bq and C != A:
                e3 = C
            if Bq == D and Bq != A and D != C:
                e4 = D
            o[y * 2, x * 2], o[y * 2, x * 2 + 1], o[y * 2 + 1, x * 2], o[y * 2 + 1, x * 2 + 1] = e1, e2, e3, e4
    return o


def art_to_idx(art, cmap):
    return np.array([[cmap.get(ch, 0) for ch in row] for row in art], np.uint8)


def bevel(a, base, shade, edge):
    """Sombreia: pixels 'base' encostados (a direita/abaixo) em 'edge' ou vazio viram 'shade'."""
    h, w = a.shape
    o = a.copy()
    for y in range(h):
        for x in range(w):
            if a[y, x] != base:
                continue
            r = a[y, x + 1] if x < w - 1 else 0
            d = a[y + 1, x] if y < h - 1 else 0
            if r in edge or d in edge:
                o[y, x] = shade
    return o


# ======================================================================= DANTE
# aura da pose de farmar (feita pelo jogo): por roupa, a cor de dentro e a do contorno de fora.
# Ordem = o indice que o main.c usa (aura_draw): roupas 0-5, o loiro, a mae e o pai.
AURA_COLS = [
    ('normal', (200, 240, 255), (70, 150, 255)),       # energia azul translucida do jogo (azul-claro / branco)
    ('treinador', (255, 215, 140), (255, 120, 30)),     # laranja
    ('pirata', (255, 170, 235), (220, 50, 190)),        # magenta
    ('megaman', (215, 255, 170), (90, 220, 60)),        # verde-limao da carga do canhao
    ('dragonball', (170, 255, 255), (0, 190, 255)),     # azul-ciano
    ('chapolin', (255, 175, 160), (235, 40, 40)),       # vermelho
    ('loiro', (255, 245, 160), (255, 175, 20)),         # dourado
    ('mae', (255, 200, 230), (240, 90, 170)),           # rosa
    ('pai', (215, 190, 255), (140, 80, 255)),           # violeta
]
AURA_PULSE = [0.7, 0.85, 1.0, 0.85]     # 4 tempos do pulso (o main.c troca a cada 4 quadros e aumenta a aura junto)


def aura_palettes(pals):
    """pals: nome -> paleta do Dante (15 cores) da roupa. Para cada roupa, 4 paletas de 16 cores (o pulso).
    As copias usam os tiles do proprio quadro, entao o anel visivel e: o contorno do Dante (a cor mais escura,
    a mesma que R.outline usa) por fora e as outras cores por dentro. O contorno vira a cor de fora, o resto a de dentro."""
    out = []
    for name, cin, cout in AURA_COLS:
        pal = np.array(pals[name], np.float32)
        dark = int(np.argmin(pal.sum(axis=1)))
        for t in AURA_PULSE:
            # a paleta e somada pela metade com o cenario (CGADSUB 0x50): as cores vao fortes para o brilho aparecer
            inner = lerp(tuple(int(v * t) for v in cin), (255, 255, 255), 0.45 if t >= 1.0 else 0.15)
            outer = tuple(min(255, int(v * (0.55 + 0.45 * t))) for v in cout)
            cols = [inner] * 15
            cols[dark] = outer
            out += pal_bytes([(0, 0, 0)] + cols)
    return out


def drop_bg_colors(pal, frames):
    """Remove pixels soltos com a cor do fundo verde que sobram na borda do recorte."""
    bad = [i + 1 for i, (r, g, b) in enumerate(pal) if g > 140 and r < 130 and b < 130]
    for f in frames:
        for i in bad:
            f[f == i] = 0
    return frames


DW = 48     # quadro do Dante: 48x48 (um sprite 32x32 + cinco 16x16)

# (folha, indice do quadro) de cada pose
DANTE_SRC = [
    ('IDLE0', 'f1/dante_base', 0), ('IDLE1', 'f1/dante_base', 0),
    ('RUN0', 'f1/dante_base', 1), ('RUN1', 'f1/dante_base', 2), ('RUN2', 'f1/dante_base', 3), ('RUN3', 'f1/dante_base', 4),
    ('JUMP', 'f1/dante_base', 5), ('JAB', 'combate', 0), ('HURT', 'derrota', 0),
    ('AURA0', 'aura', 0), ('AURA1', 'aura', 1), ('AURA2', 'aura', 2),
    ('AURA3', 'aura', 3), ('AURA4', 'aura', 4), ('AURA5', 'aura', 5),
    ('DANCE', 'jamal_v2_crop', 0),
    ('MED', 'combate', 1), ('BIG', 'combate', 2), ('DASH', 'combate', 3),
    ('SLIDE', 'combate', 4), ('FLIP', 'combate', 5),
    ('KNOCK', 'derrota', 1), ('KO', 'derrota', 2), ('DIZZY', 'derrota', 3),
    ('PHONE', 'cena', 0), ('ANGRYPH', 'cena', 1),
    # 27+ ficam num segundo bloco (dante_x): chutes e rasteira (lote3/dante_chutes)
    ('KICK0', 'chutes', 0), ('KICK1', 'chutes', 1), ('SWEEP0', 'chutes', 2), ('SWEEP1', 'chutes', 3),
    ('AIRK', 'chutes', 4),
    # abertura da fase 1 (ref/f8/dante_comendo): sentado comendo (2), olhando o ceu, com medo segurando o pote
    ('SIT0', 'comendo', 0), ('SIT1', 'comendo', 1), ('SITUP', 'comendo', 2), ('SITFEAR', 'comendo', 3),
]
DANTE_ORDER = [n for n, _, _ in DANTE_SRC]
N_DMAIN = DANTE_ORDER.index('KICK0')
assert len(DANTE_ORDER) <= 54

# folhas novas recortadas por caixas (coordenadas na imagem original)
BOX_SHEETS = {
    'combate': ('lote2/org/dante_combate_b.jpg',
                [(40, 200, 290, 560), (280, 200, 470, 560), (470, 200, 700, 560),
                 (720, 240, 950, 560), (905, 280, 1210, 560), (1140, 120, 1340, 420)], SH.cyan_px),
    'derrota': ('lote2/org/dante_derrotado_a.jpg',
                [(0, 180, 245, 560), (250, 200, 490, 500), (410, 410, 690, 560),
                 (690, 360, 910, 560), (910, 250, 1140, 560), (1140, 250, 1360, 560)], None),
}
CHUTES_BOX = [(40, 200, 245, 560), (245, 200, 505, 560), (505, 280, 738, 560),
              (738, 280, 932, 560), (932, 180, 1160, 560, (1095, 180, 1160, 355))]
FOOT_ANCHOR = {'SIT0', 'SIT1', 'SITUP', 'SITFEAR', 'SLIDE', 'FLIP', 'KO', 'DIZZY', 'KNOCK', 'SWEEP0', 'SWEEP1', 'KICK0', 'KICK1'}   # poses deitadas/no ar: centraliza o corpo


def build_dante():
    sheets = {}
    for _, sh, _ in DANTE_SRC:
        if sh in sheets:
            continue
        if sh == 'cena':                   # poses da cena final (celular)
            sheets[sh] = (F1.frames(F1.CENA), 46.0 / 322)
            continue
        if sh == 'chutes':                 # poses grudadas: recorte por caixa
            sheets[sh] = (SH.cut_clip('ref/lote3/dante_chutes.jpg', CHUTES_BOX), 46.0 / 318)
            continue
        if sh == 'comendo':                # sentado num bloco: menor que de pe
            sheets[sh] = (SH.split_wide(SH.cut_grid('ref/f8/dante_comendo.jpg')), 37.0 / 320)
            continue
        if sh in BOX_SHEETS:
            p, boxes, drop = BOX_SHEETS[sh]
            sheets[sh] = (SH.cut_boxes('ref/' + p, boxes, drop=drop), 46.0 / 318)
            continue
        ext = 'png' if sh.endswith('crop') else 'jpg'
        fr = SH.split_wide(SH.cut_grid('ref/%s.%s' % (sh, ext)))
        if sh.startswith('f1/'):          # folha base: escala pelo quadro parado (o pulo e mais alto)
            sheets[sh] = (fr, 46.0 / fr[0][1].shape[0])
        else:
            sheets[sh] = (fr, (DW - 1) / max(f[1].shape[0] for f in fr))
    used = [(name, sheets[sh][0][i], sheets[sh][1]) for name, sh, i in DANTE_SRC]
    pal = R.source_palette([[(f[0], f[1]) for _, f, _ in used]])
    # a paleta de trabalho sai do recorte de antes (cores travadas); o voto ja vai sem a franja do fundo
    raw = {name: SH.vote(*SH.despill(f[0], f[1]), sc, pal, DW, DW, 'foot' if name in FOOT_ANCHOR else 'head')
           for name, f, sc in used}
    # rasteira: o recorte por caixa pegava o cabelo da pose vizinha. O recorte novo (pose inteira)
    # entra so depois de escolhida a paleta, para as cores do Dante nao mudarem em todos os quadros.
    fix = SH.cut_clip('ref/lote3/dante_chutes.jpg', CHUTES_BOX, whole=(2, 3))
    fix = {DANTE_ORDER.index(n): fix[DANTE_SRC[DANTE_ORDER.index(n)][2]] for n in ('SWEEP0', 'SWEEP1')}
    # BIG sem os pontinhos soltos do efeito (min_px) e DASH sem as linhas de vento atras (x0 720 -> 757)
    p, boxes, drop = BOX_SHEETS['combate']
    fx = SH.cut_boxes('ref/' + p, [boxes[2], (757,) + boxes[3][1:]], drop=drop, min_px=1200)
    fix[DANTE_ORDER.index('BIG')], fix[DANTE_ORDER.index('DASH')] = fx
    extra = {}
    for k, f in fix.items():
        name = DANTE_ORDER[k]
        extra[name] = SH.vote(*SH.despill(f[0], f[1]), 46.0 / 318, pal, DW, DW, 'foot' if name in FOOT_ANCHOR else 'head')
        if name.startswith('SWEEP'):     # BIG e DASH de antes continuam contando na escolha das cores
            del raw[name]
    pal2, out = R.reduce_palette(pal, raw, 15, extra=extra)
    raw.update(extra)
    pal2 = [tuple(int(v) for v in c) for c in pal2]
    frames = {}
    for name in raw:
        f = R.outline(out[name], np.array(pal2))
        drop_bg_colors(pal2, [f])
        frames[name] = f
    i1 = frames['IDLE0'].copy()            # respiracao: desce 1px o corpo do segundo quadro parado
    frames['IDLE1'] = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    frames['IDLE1'][DW - 4:] = i1[DW - 4:]
    return pal2, frames


def ssj_frame(f):
    """Quadro do Dragon Ball com o cabelo loiro (ver acima). Cabelo = escuros acima da linha do rosto (cor de pele 3)."""
    from scipy import ndimage as ndi
    g = f.copy()
    dark = (g == 12) | (g == 14) | (g == 15)
    skin = np.nonzero((g == 3).any(axis=1))[0]
    line = (skin.min() + 6) if len(skin) else 18
    hair = dark.copy()
    hair[line:] = False
    lab, n = ndi.label(hair)
    if n:                                        # so o maior pedaco escuro de cima (o black power)
        sz = ndi.sum(hair, lab, range(1, n + 1))
        hair = lab == (1 + int(np.argmax(sz)))
    solid = g > 0
    edge = solid & ~ndi.binary_erosion(solid)
    g[(g == 12) & ~hair] = 10
    g[(g == 14) & ~hair] = 15
    g[hair & ~edge & (f == 15)] = 14
    g[hair & ~edge & (f == 14)] = 12
    g[hair & ~edge & (f == 12)] = 12
    return g


def build_energy():
    fist = SH.cut_columns('ref/fx_fist.jpg')
    assert len(fist) == 5, len(fist)
    pal, frames, _ = SH.convert(fist, 32, 32, width=32, anchor='center', outline=False)
    return pal, frames


# ============================================================ FOLHA DE SPRITES
FX_PAL = [(255, 255, 255), (236, 204, 255), (204, 136, 255), (156, 76, 236), (100, 44, 176),
          (255, 232, 96), (255, 150, 48), (255, 250, 200)]
ENEMY_PAL = [(244, 247, 251), (186, 198, 218), (244, 190, 150), (40, 30, 60), (206, 142, 112), (120, 132, 160)]
UFO_PAL = [(200, 208, 224), (104, 236, 120), (34, 34, 68), (140, 150, 178), (200, 255, 210), (255, 240, 150)]
FOOD_PAL = [(232, 54, 62), (255, 240, 196), (44, 26, 44), (168, 32, 52), (255, 150, 150)]


def make_slash(frame):
    a = np.zeros((32, 32), np.uint8)
    cx, cy = -4.0, 15.5
    for y in range(32):
        for x in range(32):
            d1 = ((x - cx) ** 2 + ((y - cy) * 1.12) ** 2) ** 0.5
            d2 = ((x - (cx - 14)) ** 2 + ((y - cy) * 0.80) ** 2) ** 0.5
            if d1 <= 33 and d2 > 36:
                t = 33 - d1                      # 0 = borda externa
                if frame == 0:
                    a[y, x] = 1 if t < 3 else 2 if t < 5 else 3 if t < 8 else 4 if t < 12 else 5
                else:
                    if t < 3:
                        a[y, x] = 2 if (x + y) % 2 == 0 else 0
                    elif t < 9:
                        a[y, x] = 4 if (x + y) % 2 == 0 else 0
    return a


# paleta 3 = efeitos + itens + comida (indices: 1-3 efeito, 4-9 itens, 10-14 comida, 15 cinza)
ITEM_PAL = [(150, 92, 52), (84, 46, 30), (52, 84, 196), (160, 196, 244), (72, 192, 84), (30, 112, 52)]
MISC_PAL = [(255, 255, 255), (255, 232, 96), (255, 150, 48)] + ITEM_PAL + FOOD_PAL + [(150, 156, 172)]
ITEM_SRC = [('CHOC', 'itens_a', (412, 48, 647, 316)), ('SHAKE', 'itens_a', (784, 41, 963, 316)),
            ('GUARANA', 'itens_guarana_vidaextra', (179, 96, 537, 688)),
            ('CUP', 'itens_guarana_vidaextra', (770, 124, 1266, 716))]


# copo de miojo desenhado a mao (o recorte da arte perde a tampa com a estrela)
# K escuro, C creme, O laranja, B azul, Y amarelo, W branco, G cinza
CUP_ART = [
    "................",
    "...KKKKKKKKKK...",
    "..KCCCCYCCCCCK..",
    ".KCCCCYYYCCCCCK.",
    ".KCCYYYYYYYCCCK.",
    ".KCCCCYYYCCCCWK.",
    "..KKCYCKCYCKKK..",
    "..KWCCCCCCCCCK..",
    "..KOOOOOOOOOOK..",
    "..KCCCCCCCCCCK..",
    "...KCCCCCCCCK...",
    "...KBBBBBBBBK...",
    "...KCCCCCCCCK...",
    "...KOOOOOOOOK...",
    "....KCCCCCCK....",
    "....KKKKKKKK....",
]
CUP_MAP = {'K': 12, 'C': 11, 'O': 3, 'B': 6, 'Y': 2, 'W': 1, 'G': 15}


# bandeira do checkpoint 16x32: abaixada vermelha (antes) e erguida verde (depois de passar)
FLAG_OFF = [
    "...KK...........", "..KWWK..........", "..KWWK..........", "...KK...........",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KGKKKKKK.....", "...KGRRRRRRKK...", "...KGRRRRRRRRK..", "...KGRRDRRRRRRK.",
    "...KGRDDDRRRRRK.", "...KGRRDRRRRRK..", "...KGRRRRRRKK...", "...KGKKKKKK.....",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KG...........", "...KG...........", "...KG...........", "..KKGK..........",
    ".KGGGGK.........", ".KGGGGGK........", "KGGGGGGGK.......", "KKKKKKKKK.......",
]
FLAG_ON = [
    "...KK...........", "..KYYK..........", "..KYYK..........", "...KKKKKKKK.....",
    "...KGNNNNNNKK...", "...KGNNNNNNNNK..", "...KGNNYNNNNNNK.", "...KGNYYYNNNNNK.",
    "...KGNNYNNNNNK..", "...KGNNNNNNKK...", "...KGMMMMKK.....", "...KGKKKK.......",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KG...........", "...KG...........", "...KG...........", "...KG...........",
    "...KG...........", "...KG...........", "...KG...........", "..KKGK..........",
    ".KGGGGK.........", ".KGGGGGK........", "KGGGGGGGK.......", "KKKKKKKKK.......",
]
FLAG_MAP = {'K': 12, 'G': 15, 'W': 1, 'R': 10, 'D': 13, 'N': 8, 'M': 9, 'Y': 2}


TOTEM_BOXES = [(965, 125, 1085, 350), (1140, 125, 1260, 350)]     # pecas_fase_b: apagado, com o check


def build_totem():
    """Totem do checkpoint 32x48 na paleta 3 (apagado e ligado)."""
    pal = np.array(MISC_PAL, np.float32)
    out = []
    for f in SH.cut_boxes('ref/lote2/org/pecas_fase_b.jpg', TOTEM_BOXES):
        sc = 46.0 / f[1].shape[0]
        a = SH.vote(f[0], f[1], sc, pal, 32, 48, 'foot')
        out.append(R.outline(a, pal))
    return out


def build_award_air():
    """Premio do Bluey Exe: esfera azul com duas setas (dash no ar), 32x32 na paleta 3."""
    a = np.zeros((32, 32), np.uint8)
    for y in range(32):
        for x in range(32):
            d = ((x - 15.5) ** 2 + (y - 15.5) ** 2) ** 0.5
            if d <= 15:
                a[y, x] = 12 if d > 13.5 else 7 if d > 11 else 6
                if ((x - 10) ** 2 + (y - 9) ** 2) ** 0.5 < 3:
                    a[y, x] = 1
    for k in (0, 9):                                  # >> setas
        for i in range(8):
            for t in range(3):
                x0 = 7 + k + i
                a[8 + i + t, x0] = 12 if t == 1 else 1
                a[23 - i - t, x0] = 12 if t == 1 else 1
    return a


def build_award_dj():
    """Premio do Shin: esfera verde com duas setas para cima (pulo duplo), 32x32 na paleta 3."""
    a = np.zeros((32, 32), np.uint8)
    for y in range(32):
        for x in range(32):
            d = ((x - 15.5) ** 2 + (y - 15.5) ** 2) ** 0.5
            if d <= 15:
                a[y, x] = 12 if d > 13.5 else 9 if d > 11 else 8
                if ((x - 10) ** 2 + (y - 9) ** 2) ** 0.5 < 3:
                    a[y, x] = 1
    for k in (0, 9):                                  # duas setas para cima
        for i in range(8):
            for t in range(3):
                y0 = 7 + k + i
                a[y0 + t - 1, 8 + i] = 12 if t == 1 else 1
                a[y0 + t - 1, 23 - i] = 12 if t == 1 else 1
    return a


def build_award_heart():
    """Premio do Skibidi: coracao vermelho grande (mais vida), 32x32 na paleta 3."""
    a = np.zeros((32, 32), np.uint8)
    for y in range(32):
        for x in range(32):
            u, v = (x - 15.5) / 13.0, (14 - y) / 13.0
            f = (u * u + v * v - 1) ** 3 - u * u * v ** 3
            if f <= 0:
                a[y, x] = 10
    m = a > 0
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    a[edge] = 12
    a[(a == 10) & (np.arange(32)[None, :] + np.arange(32)[:, None] > 38)] = 13
    for (x, y) in ((9, 8), (10, 8), (9, 9), (8, 10), (9, 10), (11, 9)):
        a[y, x] = 14 if (x + y) % 2 else 1
    return a


def build_award67():
    """Premio do 67: esfera de energia dourada com "67" (32x32, paleta 3)."""
    a = np.zeros((32, 32), np.uint8)
    for y in range(32):
        for x in range(32):
            d = ((x - 15.5) ** 2 + (y - 15.5) ** 2) ** 0.5
            if d <= 15:
                a[y, x] = 12 if d > 13.5 else 3 if d > 11 else 2
                if ((x - 10) ** 2 + (y - 9) ** 2) ** 0.5 < 3:
                    a[y, x] = 1
    for i, ch in enumerate('67'):
        g = B.glyph_bits(ch)
        for gy in range(8):
            for gx in range(8):
                if g[gy][gx]:
                    for dy in range(2):
                        for dx in range(2):
                            Y, X = 7 + gy * 2 + dy, 5 + i * 11 + (gx - 1) * 2 + dx
                            if 0 <= Y < 32 and 0 <= X < 32:
                                a[Y, X] = 12
    return a


FACE_ART = [
    '....KKKKKKK.....',
    '..KKHHhHHHHKK...',
    '.KHHHHHHHhHHHK..',
    'KHhHHHHHHHHHhHK.',
    'KHHHHHHHHHHHHHHK',
    'KHHHHSSSSSHHHHHK',
    'KHHHSSSSSSSSHHHK',
    '.KHSSKSSSSKSSHK.',
    '.KHSSWSSSSWSSHK.',
    '.KSSSSSSSSSSSSK.',
    '..KSSSSDDSSSSK..',
    '..KSSDWWWWDSSK..',
    '...KSSDDDDSSK...',
    '...KKSSSSSSKK...',
    '..KKKKKKKKKKKK..',
    '.KKKKKKWWKKKKKK.',
]


def product16():
    """Compras que o carrinho joga (16x16, paleta 3 dos itens): caixa de cereal laranja com faixa amarela e rotulo branco."""
    P_ = np.array(MISC_PAL, np.float32)

    def near(c):
        return 1 + int(np.argmin(((P_ - np.array(c, np.float32)) ** 2).sum(1)))
    k, o, y, w, r = near((20, 14, 24)), near((255, 150, 48)), near((255, 232, 96)), near((255, 255, 255)), near((168, 32, 52))
    a = np.zeros((16, 16), np.uint8)
    a[1:15, 3:13] = k                         # contorno
    a[2:14, 4:12] = o                         # caixa
    a[4:6, 4:12] = y                          # faixa
    a[7:11, 5:11] = w                         # rotulo
    a[8:10, 6:10] = r                         # desenho no rotulo
    a[2:14, 11] = near((190, 100, 40)) if False else a[2:14, 11]
    return a


def arrow16():
    """Flecha do esqueleto (16x16, paleta 3 dos itens): haste clara com contorno escuro, ponta cinza, pena branca."""
    P_ = np.array(MISC_PAL, np.float32)

    def near(c):
        return 1 + int(np.argmin(((P_ - np.array(c, np.float32)) ** 2).sum(1)))
    k, b, g, w = near((20, 14, 24)), near((230, 200, 140)), near((150, 156, 172)), near((255, 255, 255))
    a = np.zeros((16, 16), np.uint8)
    a[6:10, 0:12] = k                         # contorno da haste
    a[7:9, 1:12] = b                          # haste clara
    for d in range(4):                        # ponta (triangulo) com contorno
        a[7 - d - 1:9 + d + 1, 15 - d] = k
    for d in range(3):
        a[7 - d:9 + d, 14 - d] = g
    a[4:6, 0:4] = k; a[10:12, 0:4] = k        # pena
    a[5, 1:4] = w; a[10, 1:4] = w
    return a


def face1up():
    m = {'K': 1 + MISC_PAL.index((44, 26, 44)), 'H': 1 + MISC_PAL.index((44, 26, 44)), 'h': 1 + MISC_PAL.index((84, 46, 30)), 'S': 1 + MISC_PAL.index((150, 92, 52)),
         'D': 1 + MISC_PAL.index((168, 32, 52)), 'W': 1 + MISC_PAL.index((255, 255, 255)), 'C': 1 + MISC_PAL.index((150, 156, 172))}
    a = np.zeros((16, 16), np.uint8)
    for y, row in enumerate(FACE_ART):
        for x, ch in enumerate(row):
            if ch in m:
                a[y, x] = m[ch]
    return a


def build_items():
    """Itens 16x16 na paleta fixa 3: chocolate, milk shake, guarana, copo de miojo (vida extra)."""
    pal = np.array(MISC_PAL, np.float32)
    out = {}
    for name, sh, box in ITEM_SRC:
        drop = None
        if name == 'CUP':                  # tira o brilho amarelo em volta do copo
            drop = lambda a: (a[:, :, 0] > 200) & (a[:, :, 1] > 140) & (a[:, :, 2] < 150)
        f = SH.cut_boxes('ref/lote2/org/%s.jpg' % sh, [box], drop=drop)[0]
        sc = 15.0 / max(f[1].shape)
        a = SH.vote(f[0], f[1], sc, pal, 16, 16, 'center')
        out[name] = R.outline(a, pal)
    out['CUP'] = face1up()                 # vida extra: rosto do Dante (1-up, desenhado a mao)
    return out


def build_icon(dpal):
    """Icone da roupa normal (moletom) para o HUD, 32x32 na paleta do Dante."""
    f = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(55, 295, 240, 485)])[0]
    pal = np.array(dpal, np.float32)
    return SH.vote(f[0], f[1], 31.0 / max(f[1].shape), pal, 32, 32, 'center')
FX_MAP = {'W': 1, 'Y': 2, 'O': 3}
UFO_BASE, FOOD_BASE = 3, 9


def build_obj_sheet(dante_pal, dante_frames, energy, ufo, items, icon):
    sheet = np.zeros((16 * 8, 128), np.uint8)
    which = np.full((16, 16), -1, np.int16)

    def place(a, tx, ty, pal):
        h, w = a.shape
        sheet[ty * 8:ty * 8 + h, tx * 8:tx * 8 + w] = a
        which[ty:ty + h // 8, tx:tx + w // 8] = pal

    for i, f in enumerate(energy):
        tx, ty = [(6, 0), (10, 0), (6, 4), (10, 4), (4, 8)][i]
        place(f, tx, ty, 6)
    place(epx(art_to_idx(S.POOF0, FX_MAP)), 0, 6, 3)
    place(epx(art_to_idx(S.POOF1, FX_MAP)), 8, 8, 3)
    food = {'R': 1 + FOOD_BASE, 'C': 2 + FOOD_BASE, 'K': 3 + FOOD_BASE}
    for (n, f), (tx, ty) in zip(items.items(), [(12, 12), (14, 12), (12, 14), (14, 14)]):
        place(f, tx, ty, 3)

    place(ufo, 0, 12, 2)                  # disco voador novo (paleta do ET)
    place(pote32(0, 16), 8, 12, 3)        # pote de macarrao 16x16 (do tamanho da bola), ref/f8/pote_macarrao
    place(icon, 12, 8, 0)
    place(soccer_ball(0), 14, 0, 3)       # bola de futebol (tiles 14 e 46)
    place(soccer_ball(1), 14, 2, 3)
    place(F5.rock16(MISC_PAL), 14, 6, 3)  # pedra do pterodatilo (tile 110)
    place(heart16(), 0, 10, 3)            # coracao escondido (tile 160)
    return sheet, which


def art_item(path, idx, W, H, pal, maxdim, allowed=None, anchor='foot', box=None, green=False):
    """Recorta o objeto idx (da esquerda para a direita) de uma folha com fundo magenta e reduz para WxH na paleta dada.
    allowed: indices (0-based) da paleta que podem ser usados. Contorno com a cor mais escura."""
    from scipy import ndimage as ndi
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    fg = ~((r > 170) & (b > 170) & (g < 110))
    if green:                                   # fundo verde (folhas de retrato)
        fg = ~((g > 150) & (r < 120) & (b < 120))
    fg = ndi.binary_opening(fg, iterations=2)
    if box is not None:
        x0, y0, x1, y1 = box
        m = np.zeros_like(fg)
        m[y0:y1, x0:x1] = fg[y0:y1, x0:x1]
        ys, xs = np.nonzero(m)
        ys, xs = slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1)
        m = m[ys, xs]
    else:
        lab, n = ndi.label(fg)
        sl = ndi.find_objects(lab)
        big = sorted([(s_[1].start, k) for k, s_ in enumerate(sl) if (s_[0].stop - s_[0].start) * (s_[1].stop - s_[1].start) > 20000])
        k = big[idx][1]
        ys, xs = sl[k]
        m = lab[ys, xs] == k + 1
    c = a[ys, xs] * m[..., None]
    h, w = m.shape
    sc = min(float(maxdim) / h, float(maxdim) / w)
    nw, nh = max(1, int(round(w * sc))), max(1, int(round(h * sc)))
    im = np.array(Image.fromarray(c.astype(np.uint8)).resize((nw, nh), Image.BOX)).astype(np.float32)
    mm = np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((nw, nh), Image.BOX)) > 110
    ok = allowed if allowed is not None else list(range(len(pal)))
    P = np.array([pal[i] for i in ok], np.float32)
    out = np.zeros((H, W), np.uint8)
    oy = (H - 1 - nh) if anchor == 'foot' else (H - nh) // 2
    ox = (W - nw) // 2
    for y in range(nh):
        for x in range(nw):
            if mm[y, x]:
                out[oy + y, ox + x] = 1 + ok[int(np.argmin(((P - im[y, x]) ** 2).sum(1)))]
    lum = [sum(c_) for c_ in pal]
    dark = 1 + min(ok, key=lambda i: lum[i])
    sol = out > 0
    out[ndi.binary_dilation(sol) & ~sol] = dark
    return out


NO_BLUE_GREEN = None


def pote32(idx=0, size=32):
    """Pote de macarrao (ref/f8/pote_macarrao.jpg, 4 potes: fechado, abrindo, aberto, dourado) na paleta 3."""
    ok = [i for i, c in enumerate(MISC_PAL) if c not in ((52, 84, 196), (160, 196, 244), (72, 192, 84), (30, 112, 52))]
    return art_item('ref/f8/pote_macarrao.jpg', idx, size, size, MISC_PAL, size - 2, ok)


def hammer16(pal):
    """Marreta bionica do Chapolin (16x16) nas cores da roupa: cabeca vermelha com faixas amarelas, cabo amarelo."""
    P = np.array(pal, np.float32)

    def near(c):
        return 1 + int(np.argmin(((P - np.array(c, np.float32)) ** 2).sum(1)))
    red, red2, yel, out, wht = near((220, 40, 40)), near((140, 20, 30)), near((250, 210, 60)), near((20, 12, 20)), near((255, 255, 255))
    rows = ['................',
            '..oooooooooooo..',
            '.oWRRyRRRRyRRRo.',
            '.oRRRyRRRRyRRRo.',
            '.oRRRyRRRRyRRRo.',
            '.orrryrrrryrrro.',
            '..oooooYYooooo..',
            '.......oYo......',
            '.......oYo......',
            '.......oYo......',
            '.......oYo......',
            '.......oYo......',
            '.......oYo......',
            '.......oYo......',
            '.......ooo......',
            '................']
    m = {'.': 0, 'o': out, 'R': red, 'r': red2, 'y': yel, 'Y': yel, 'W': wht}
    return np.array([[m[ch] for ch in r] for r in rows], np.uint8)


def heart16():
    """Coracao escondido da fase (+2 de vida maxima), 16x16 na paleta 3."""
    a = np.zeros((16, 16), np.uint8)
    for y in range(16):
        for x in range(16):
            u, v = (x - 7.5) / 6.6, (7 - y) / 6.6
            if (u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0:
                a[y, x] = 10
    m = a > 0
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    a[edge] = 12
    a[(a == 10) & (np.arange(16)[None, :] + np.arange(16)[:, None] > 19)] = 13
    a[4, 4] = 1; a[4, 5] = 1; a[5, 4] = 1
    return a


# ---------------------------------------------------------- bola de futebol (item do mapa) e letras do nome
def soccer_ball(rot):
    """16x16 nas cores da paleta 3: 1 branco, 15 cinza, 12 contorno."""
    a = np.zeros((16, 16), np.uint8)
    yy, xx = np.mgrid[0:16, 0:16]
    d = np.hypot(xx - 7.5, yy - 7.5)
    a[d <= 7.6] = 12
    a[d <= 6.6] = 1
    a[(d <= 6.6) & (np.hypot(xx - 5.5, yy - 5.5) > 6.0)] = 15   # sombra em meia-lua
    spots = [(7.5, 7.5), (3, 3), (12, 3), (2.5, 11), (12.5, 12)] if rot == 0 else \
            [(6, 9), (10.5, 3.5), (2.5, 5), (13, 10), (6, 14)]
    for (cx, cy) in spots:
        m = (np.hypot(xx - cx, yy - cy) <= 1.9) & (d <= 6.6)
        a[m] = 12
    return a


LETTER_BITS = {
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'D': ['####.', '#...#', '#...#', '#...#', '#...#', '#...#', '####.'],
    'A': ['.###.', '#...#', '#...#', '#####', '#...#', '#...#', '#...#'],
    'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'],
    'T': ['#####', '..#..', '..#..', '..#..', '..#..', '..#..', '..#..'],
    'Z': ['#####', '....#', '...#.', '..#..', '.#...', '#....', '#####'],
}
NAME = 'ODANTZ'


def letter_glyph(ch):
    """Letra dourada 16x16 (2x a fonte 5x7) com contorno escuro e brilho branco."""
    a = np.zeros((16, 16), np.uint8)
    m = np.zeros((16, 16), bool)
    for r, row in enumerate(LETTER_BITS[ch]):
        for c, v in enumerate(row):
            if v == '#':
                m[1 + r * 2:3 + r * 2, 3 + c * 2:5 + c * 2] = True
    ol = np.zeros_like(m)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            ol |= np.roll(np.roll(m, dy, 0), dx, 1)
    a[ol] = 12
    a[m] = 2
    sh = m & ~np.roll(m, -1, 0)                         # parte de baixo de cada traco: laranja
    a[sh] = 3
    hi = m & ~np.roll(m, 1, 0) & ~np.roll(m, 1, 1)      # quina de cima: brilho
    a[hi] = 1
    return a


def icon_locked():
    """Icone 32x32 de roupa ainda nao ganha: caixa escura com '?' dourado (paleta 3)."""
    a = np.zeros((32, 32), np.uint8)
    a[2:30, 2:30] = 12
    a[2, 2:30] = a[29, 2:30] = 15
    a[2:30, 2] = a[2:30, 29] = 15
    bits = ['.###.', '#...#', '....#', '...#.', '..#..', '.....', '..#..']
    for r, row in enumerate(bits):
        for c, v in enumerate(row):
            if v == '#':
                a[6 + r * 3:9 + r * 3, 9 + c * 3:12 + c * 3] = 2
    return a

# minion 32x48 na segunda tabela: (topo 32x32, perna esq 16x16, perna dir 16x16) em tiles (x, y)
MINION_POS = {'M_W0': ((8, 0), (12, 4), (14, 4)), 'M_W1': ((12, 0), (12, 6), (14, 6)),
              'M_HURT': ((8, 4), (0, 6), (2, 6))}


def build_obj_sheet2(mframes, eframes, ray, totem):
    """Segunda tabela de sprites (tiles 256-511): area do ET (64x48, enviado por DMA), minions, aviao."""
    sheet = np.zeros((128, 128), np.uint8)
    which = np.full((16, 16), -1, np.int16)

    def place(a, tx, ty, pal):
        h, w = a.shape
        sheet[ty * 8:ty * 8 + h, tx * 8:tx * 8 + w] = a
        which[ty:ty + h // 8, tx:tx + w // 8] = pal
    place(eframes['ET_IDLE'], 0, 0, 2)
    for n, (top, l1, l2) in MINION_POS.items():          # minion 32x48: cabeca/corpo 32x32 + pernas 2x 16x16
        f = mframes[n]
        place(f[:32], top[0], top[1], 1)
        place(f[32:, :16], l1[0], l1[1], 1)
        place(f[32:, 16:], l2[0], l2[1], 1)
    place(mframes['PLANE'], 0, 8, 1)
    place(ray, 12, 8, 2)
    place(totem, 12, 10, 3)               # checkpoint (apagado); o ligado entra por DMA
    return sheet, which


OBJ = dict(DANTE=0, FIST0=6, FIST1=10, FIST2=70, FIST3=74, FIST4=132, POOF0=96, POOF1=136,
           TOTEM=428, CHOC=204, SHAKE=206, GUARANA=236, CUP=238, UFO_L=192, UFO_R=196, LAMEN=200, ICON=140,
           ET=256, VZ=264, M_W0=264, M_W1=268, M_W2=328, M_HURT=332, PLANE=384, RAY=396)
ET_ORDER = ['ET_IDLE', 'ET_W0', 'ET_W1', 'ET_SHOOT', 'ET_HURT', 'ET_DEAD']
ET_INTRO = ['ET_JUMP', 'ET_LAND', 'ET_PUNCH', 'ET_GRAB', 'ET_RUN0', 'ET_RUN1']   # so no 'et' da fase 1, depois dos 6


# ===================================================================== FASE 1
TINT = (0.80, 0.68, 0.86)
KEEP = {(3, 3), (4, 3), (4, 1), (5, 3)}       # luzes (janela acesa, dourado, vermelho, faixa) nao escurecem
PALMAP = {2: (1, 1), 6: (1, 5), 7: (1, 9), 3: (2, 1), 4: (2, 5), 5: (2, 9)}


def tinted(p, i):
    c = B.BG_PALS[p][i]
    if (p, i) in KEEP:
        return c
    return tuple(int(c[k] * TINT[k]) for k in range(3))


def gb_layout():
    """Mesma rua do prototipo de Game Boy, com predios mais baixos para o skyline aparecer."""
    rng = random.Random(16)
    c = B.Canvas(B.LEVEL_W, B.LEVEL_H)
    W = B.LEVEL_W
    B.building(c, 0, 9, 7, 2, [8], rng)           # casa do Dante
    B.building(c, 11, 8, 9, 3, [10], rng)
    B.building(c, 19, 10, 9, 2, [], rng)          # lanchonete
    B.building(c, 32, 8, 8, 3, [9], rng)
    B.building(c, 40, 7, 10, 2, [], rng)
    B.oriental_shop(c, 47)
    B.building(c, 59, 9, 9, 3, [], rng)           # padaria
    B.building(c, 68, 8, 8, 2, [9], rng)
    B.building(c, 79, 9, 9, 3, [10], rng)
    B.building(c, 88, 8, 7, 2, [8], rng)
    # casa do Dante: porta e varanda
    B.door(c, 2 * 8, 96)
    bx, by = 4 * 8 + 4, 9 * 8 + 4
    c.rect(bx, by + 10, 34, 3, 2)
    c.hline(bx, by, 34, 2)
    for i in range(0, 34, 3):
        c.vline(bx + i, by, 10, 2)
    B.door(c, 12 * 8, 96)
    B.crate(c, 16, 13)
    # lanchonete
    B.sign(c, 20, 10, "LANCHES")
    B.awning(c, 20, 11, 7)
    for cy in (12, 13, 14):
        for cx in range(20, 27):
            c.tile(cx, cy, B.PLASTER[0], 2)
    B.door(c, 20 * 8, 96)
    B.vitrine(c, 23 * 8, 98, 30, 18)
    B.door(c, 33 * 8, 96)
    B.crate(c, 36, 13)
    B.crate(c, 38, 13)
    B.crate(c, 38, 11)
    B.door(c, 41 * 8, 96)
    B.vitrine(c, 44 * 8, 99, 18, 15)
    # padaria
    B.sign(c, 60, 10, "PADARIA")
    B.awning(c, 60, 11, 7)
    B.door(c, 60 * 8, 96)
    for cy in (12, 13):
        for cx in range(63, 67):
            c.tile(cx, cy, B.BRICK, 3)
    B.vitrine(c, 63 * 8, 98, 30, 18)
    c.setpal(63, 12, 4, 3, 3)
    B.door(c, 69 * 8, 96)
    B.crate(c, 73, 13)
    # garagem
    for cy in (12, 13, 14):
        for cx in range(81, 85):
            c.tile(cx, cy, B.GARAGE, 5)
    c.frame(81 * 8 - 1, 96 - 1, 34, 25, 2)
    B.crate(c, 86, 13)
    B.crate(c, 86, 11)
    B.door(c, 89 * 8, 96)
    B.vitrine(c, 92 * 8, 99, 26, 15)
    # muro da pracinha final
    for cy in (12, 13, 14):
        for cx in range(96, W):
            c.tile(cx, cy, B.BRICK, 3)
    c.rect(96 * 8, 96, 128, 2, 2)
    c.rect(96 * 8, 98, 128, 2, 0)
    c.hline(96 * 8, 100, 128, 2)
    c.vline(96 * 8, 96, 24, 2)
    # chao
    for cx in range(W):
        c.tile(cx, 15, B.SIDEWALK_A if cx % 2 else B.SIDEWALK_B, 5)
        for cy in (16, 17):
            h = (cx * 5 + cy * 3) % 6
            c.tile(cx, cy, B.ASPHALT[1] if h == 0 else B.ASPHALT[2] if h == 2 else B.ASPHALT[0], 5)
        if cx % 4 in (0, 1):
            c.hline(cx * 8, 17 * 8 + 3, 8, 3)
            c.hline(cx * 8, 17 * 8 + 4, 8, 3)
    c.solid(0, 15, W, 3, 1)
    return c


def build_level():
    lv = gb_layout()
    GW, GY0, GH = B.LEVEL_W, 4, 14          # celulas do GB usadas (linhas 4..17)
    W, H = GW * 16, GH * 16                 # 1792 x 224
    idx = np.zeros((H, W), np.uint8)
    cpal = np.zeros((H // 8, W // 8), np.uint8)
    src = np.array(lv.p, np.uint8)
    for cy in range(GH):
        for cx in range(GW):
            gp = lv.pal[GY0 + cy][cx]
            if gp not in PALMAP:
                continue                    # nada pintado: transparente (aparece o skyline)
            sp, base = PALMAP[gp]
            cell = src[(GY0 + cy) * 8:(GY0 + cy) * 8 + 8, cx * 8:cx * 8 + 8]
            big = np.repeat(np.repeat(cell, 2, axis=0), 2, axis=1) + base
            idx[cy * 16:cy * 16 + 16, cx * 16:cx * 16 + 16] = big
            cpal[cy * 2:cy * 2 + 2, cx * 2:cx * 2 + 2] = sp
    pals = {1: [None] * 16, 2: [None] * 16}
    for gp, (sp, base) in PALMAP.items():
        for i in range(4):
            pals[sp][base + i] = tinted(gp, i)
    for sp in pals:
        pals[sp] = [(0, 0, 0) if c is None else c for c in pals[sp]]
    coll = np.zeros((GH, 128), np.uint8)
    for cy in range(GH):
        for cx in range(GW):
            coll[cy, cx] = lv.col[GY0 + cy][cx]
    return idx, cpal, pals, coll


def dedupe_tiles(idx, cpal, flips=True):
    """-> (lista de tiles 8x8, mapa de palavras [linha][coluna])."""
    th, tw = cpal.shape
    tiles, index, tmap = [np.zeros((8, 8), np.uint8)], {}, np.zeros((th, tw), np.uint16)
    index[tiles[0].tobytes()] = 0
    for ty in range(th):
        for tx in range(tw):
            t = idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            found = None
            cands = [(t, 0)]
            if flips:
                cands += [(t[:, ::-1], 0x4000), (t[::-1, :], 0x8000), (t[::-1, ::-1], 0xC000)]
            for v, fl in cands:
                k = v.tobytes()
                if k in index:
                    found = index[k] | fl
                    break
            if found is None:
                index[t.tobytes()] = len(tiles)
                found = len(tiles)
                tiles.append(t.copy())
            tmap[ty, tx] = found | (int(cpal[ty, tx]) << 10)
    return tiles, tmap


# ================================================================ CEU (fundo)
def lerp(a, b, t):
    return tuple(int(round(a[k] + (b[k] - a[k]) * t)) for k in range(3))


SKY_STOPS = [(0, (30, 20, 66)), (56, (70, 34, 106)), (104, (138, 54, 124)), (146, (214, 96, 104)),
             (186, (248, 150, 100)), (224, (255, 196, 128))]
NL = 12
STAR1, STAR2 = (255, 246, 216), (190, 170, 255)
FAR, FARW, NEAR, NEARW = (92, 54, 124), (255, 204, 124), (54, 34, 88), (255, 156, 96)


def sky_color(y):
    for (y0, c0), (y1, c1) in zip(SKY_STOPS, SKY_STOPS[1:]):
        if y <= y1:
            return lerp(c0, c1, (y - y0) / float(y1 - y0))
    return SKY_STOPS[-1][1]


def build_sky():
    rng = random.Random(11)
    W, H = 512, 224
    levels = [sky_color(k * 224.0 / (NL - 1)) for k in range(NL)]
    lev = np.zeros((H, W), np.int16)
    for y in range(H):
        L = y * (NL - 1) / 224.0
        for x in range(W):
            lev[y, x] = min(NL - 1, int(L + (B.BAYER[y % 4][x % 4] + 0.5) / 16.0))
    # nuvens escuras (so acima de y=92)
    for _ in range(5):
        cx, cy = rng.randrange(0, 512, 8), rng.randrange(28, 80)
        rx, ry = rng.randrange(26, 52), rng.randrange(4, 8)
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / float(rx)) ** 2 + ((y - cy) / float(ry)) ** 2
                if d <= 1.0 and 0 <= y < 92:
                    lev[y, x % W] = max(0, lev[y, x % W] - (2 if y < cy + ry * 0.4 else -2))
    lev = np.clip(lev, 0, NL - 1)
    rgb = np.zeros((H, W, 3), np.uint8)
    for k in range(NL):
        rgb[lev == k] = levels[k]
    for _ in range(46):
        x, y = rng.randrange(W), rng.randrange(0, 84)
        rgb[y, x] = STAR1 if rng.random() < 0.6 else STAR2
    sil = np.zeros((H, W), np.uint8)       # 1 = predio distante, 2 = predio proximo

    def layer(code, fill, win, top_lo, top_hi, wmin, wmax, p_lit):
        x = 0
        while x < W:
            w = rng.randrange(wmin, wmax + 1, 8)
            w = min(w, W - x)
            top = rng.randrange(top_lo, top_hi)
            rgb[top:H, x:x + w] = fill
            sil[top:H, x:x + w] = code
            # janelas em grade
            for wy in range(top + 5, H - 4, 8):
                for wx in range(x + 3, x + w - 3, 6):
                    if rng.random() < p_lit:
                        rgb[wy:wy + 3, wx:wx + 2] = win
            r = rng.random()
            if r < 0.3 and w >= 16:                      # caixa d'agua
                tx = x + rng.randrange(2, w - 10)
                rgb[top - 6:top, tx:tx + 8] = fill
                sil[top - 6:top, tx:tx + 8] = code
            elif r < 0.55:                               # antena
                tx = x + rng.randrange(2, w - 2)
                rgb[top - 10:top, tx] = fill
                sil[top - 10:top, tx] = code
                rgb[top - 7, tx - 1:tx + 2] = fill
                sil[top - 7, tx - 1:tx + 2] = code
            x += w
    layer(1, FAR, FARW, 104, 140, 24, 56, 0.22)
    layer(2, NEAR, NEARW, 140, 168, 16, 48, 0.16)
    pal_s = levels + [STAR1, STAR2]
    pal_k = [FAR, FARW, NEAR, NEARW] + levels[4:]
    idx = np.zeros((H, W), np.uint8)
    cpal = np.zeros((H // 8, W // 8), np.uint8)
    for ty in range(H // 8):
        for tx in range(W // 8):
            blk = rgb[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
            use_k = sil[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8].any()
            pal = pal_k if use_k else pal_s
            cpal[ty, tx] = 4 if use_k else 3
            for y in range(8):
                for x in range(8):
                    c = tuple(int(v) for v in blk[y, x])
                    if c in pal:
                        idx[ty * 8 + y, tx * 8 + x] = pal.index(c) + 1
                    else:   # cor fora da paleta deste tile: usa a mais proxima
                        j = min(range(len(pal)), key=lambda i: sum((pal[i][k] - c[k]) ** 2 for k in range(3)))
                        idx[ty * 8 + y, tx * 8 + x] = j + 1
    return idx, cpal, [(0, 0, 0)] + pal_s, [(0, 0, 0)] + pal_k


# ============================================== FUNDO: SKYLINE DO ESBOCO (ref/chase.png)
SKY_COLS, SKY_ROWS = 46, 22
SKY_BOX = (520, 188, 1256, 540)        # recorte do esboco (x0, y0, x1, y1)
SKY_NPAL = 5


def quantize_tiles(rgb, npal, ncol=15, iters=5):
    """Imagem RGB -> indices 1..ncol por pixel + paleta por tile (cada tile 8x8 usa UMA paleta)."""
    h, w, _ = rgb.shape
    th, tw = h // 8, w // 8
    tiles = rgb.reshape(th, 8, tw, 8, 3).transpose(0, 2, 1, 3, 4).reshape(th * tw, 64, 3).astype(np.float32)
    mean = tiles.mean(axis=1)
    # grupos iniciais: k-means simples na cor media do tile
    rng = np.random.RandomState(3)
    cent = mean[rng.choice(len(mean), npal, replace=False)]
    for _ in range(12):
        d = ((mean[:, None] - cent[None]) ** 2).sum(axis=2)
        grp = d.argmin(axis=1)
        for k in range(npal):
            if (grp == k).any():
                cent[k] = mean[grp == k].mean(axis=0)
    pals = [None] * npal
    for it in range(iters):
        for k in range(npal):
            px = tiles[grp == k].reshape(-1, 3)
            if len(px) == 0:
                px = tiles.reshape(-1, 3)[:: 97]
            img = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8))
            q = img.quantize(colors=ncol, method=Image.MEDIANCUT, kmeans=4, dither=Image.NONE)
            pp = np.array(q.getpalette()[: ncol * 3], np.float32).reshape(-1, 3)
            pals[k] = ((pp.astype(np.int32) >> 3) << 3).astype(np.float32)   # cores de 15 bits
        err = np.zeros((len(tiles), npal), np.float32)
        best = []
        for k in range(npal):
            d = ((tiles[:, :, None, :] - pals[k][None, None]) ** 2).sum(axis=3)   # N x 64 x ncol
            best.append(d.argmin(axis=2))
            err[:, k] = d.min(axis=2).sum(axis=1)
        grp = err.argmin(axis=1)
    idx = np.zeros((h, w), np.uint8)
    cpal = np.zeros((th, tw), np.uint8)
    for n in range(len(tiles)):
        ty, tx = divmod(n, tw)
        k = grp[n]
        idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = (best[k][n] + 1).reshape(8, 8)
        cpal[ty, tx] = k
    return idx, cpal, [[tuple(int(v) for v in c) for c in p] for p in pals]


def build_skyline():
    im = Image.open('ref/chase.png').convert('RGB').crop(SKY_BOX)
    im = im.resize((SKY_COLS * 8, SKY_ROWS * 8), Image.LANCZOS)
    idx, cpal, pals = quantize_tiles(np.array(im), SKY_NPAL)
    return idx, cpal + 3, pals            # paletas 3..7 do SNES


# ==================================================================== FONTES
def glyph_px(ch, ink, shadow, bg):
    g = B.glyph_bits(ch)
    t = np.full((8, 8), bg, np.uint8)
    for y in range(8):
        for x in range(8):
            if g[y][x]:
                t[y, x] = ink
            elif x > 0 and y > 0 and g[y - 1][x - 1]:
                t[y, x] = shadow
    return t


def centered(s, width=32):
    assert len(s) <= width, s
    left = (width - len(s)) // 2
    return ' ' * left + s + ' ' * (width - len(s) - left)


# ============================================================ AVISOS NA FASE
MSG_TILES = 40                      # 2 linhas x ate 20 tiles (160 px)
MSG_TEXT = {
    'TXT_POSS': 'Ele está possuído!', 'TXT_SOMB1': 'A sombra saiu dele!', 'TXT_SOMB2': 'A sombra pegou o papai!', 'TXT_VP1': 'Pai?! Sou eu, o Dante!', 'TXT_VP2': 'A sombra saiu do papai!', 'TXT_VX1': 'O vírus da matrix!', 'TXT_VX2': 'O vírus ficou vermelho!', 'TXT_VX3': 'Não consigo...', 'TXT_MAE1': 'Mãe: sai do meu filho!', 'TXT_MAE2': 'Chinelada!!!', 'TXT_MAE3': 'O vírus sumiu!', 'TXT_FIN0': 'Fase final: a matrix', 'TXT_VIT': 'Vitória da família!',
    'TXT_SHOUT': 'Meu macarrããão!!', 'TXT_HELP1': 'B pula - Y soco - A dash',
    'TXT_HELP2': 'Aperte Y 3 vezes: combo', 'TXT_HELP3': 'Parado segurando Y: farma aura',
    'TXT_LIFE': '+1 vida!', 'TXT_END1': 'O macarrão escapou!', 'TXT_BOSS': 'O ET quer briga!',
    'TXT_AURA': 'Passinho da vitória!',
    'TXT_ST2NAME': 'Fase 2: Escola', 'TXT_BOSS2': 'O 67 quer briga!', 'TXT_RAGE67': 'O 67 ficou bravo!',
    'TXT_BOSS3': 'Bluey Exe apareceu!', 'TXT_RAGE3': 'Bluey Exe ficou com raiva!', 'TXT_WIN3B': 'Você venceu o Bluey Exe!',
    'TXT_PAR1': 'Novo poder: Dash!', 'TXT_PAR2': 'A dá o dash, até no ar', 'TXT_PIRATA': 'Nova roupa: Pirata!', 'TXT_BOSS4': 'O Shin apareceu!', 'TXT_RAGE4': 'O Shin ficou bravo!', 'TXT_WIN4B': 'Você venceu o Shin!', 'TXT_PAR4A': 'Novo poder: pulo duplo!', 'TXT_PAR4B': 'No ar, aperte B de novo', 'TXT_MEGA': 'Nova roupa: Mega Man!', 'TXT_BOSS5': 'O T-Rex apareceu!', 'TXT_RAGE5': 'O T-Rex ficou bravo!', 'TXT_WIN5B': 'Você venceu o T-Rex!', 'TXT_PAR5A': 'Novo poder: pulo na cabeça!', 'TXT_PAR5B': 'Pise neles sem tomar dano', 'TXT_DB': 'Nova roupa: Dragon Ball!', 'TXT_TRIKE': 'Fuja dos raptors!', 'TXT_BOSS6': 'O Skibidi Gigante apareceu!', 'TXT_RAGE6': 'O Skibidi ficou bravo!', 'TXT_WIN6B': 'Você venceu o Skibidi!', 'TXT_PAR6A': 'Novo poder: coração maior!', 'TXT_PAR6B': 'Mais vida em todas as fases', 'TXT_CH': 'Nova roupa: Chapolin!', 'TXT_LTR0': 'Achou a letra O!', 'TXT_LTR1': 'Achou a letra D!', 'TXT_LTR2': 'Achou a letra A!', 'TXT_LTR3': 'Achou a letra N!', 'TXT_LTR4': 'Achou a letra T!', 'TXT_LTR5': 'Achou a letra Z!', 'TXT_PIS_A': 'Novo poder: pisão!', 'TXT_PIS_B': 'No ar: baixo + Y', 'TXT_HEART': 'Coração: mais vida!', 'TXT_RAGE7': 'O Bombardiro caiu!', 'TXT_WIN7B': 'Você venceu o Sahur!', 'TXT_MAC': 'Recuperou o macarrão!', 'TXT_FOTO1': 'Um porta-retrato da família...', 'TXT_FOTO2': 'Esse é o meu pai...', 'TXT_FOTO3': 'Por que ele tem um X no rosto?', 'TXT_KID1': 'Pai! Você veio!', 'TXT_KID2': 'Pelo visto cheguei tarde demais...', 'TXT_KID3': 'oValtz: O que é isso?!', 'TXT_KID4': 'PAAAAI!!!', 'TXT_WIN1': 'Você venceu o 67!',
    'TXT_WIN2': 'Novo poder: soco grande!', 'TXT_HOLO1': 'oValtz: Achei um upgrade!',
    'TXT_HOLO2': 'Agora você farma aura!', 'TXT_HOLO3': 'Soco carregado mais forte!',
    'TXT_P67A': 'Novo poder: farmar aura!', 'TXT_P67B': 'Segure Y parado: forma aura',
    'TXT_P67C': 'Aura cheia: toma menos dano', 'TXT_WIN3': 'Nova roupa: Treinador!',
    'TXT_WIN4': 'L e R trocam a roupa', 'TXT_SAHUR': 'Tung Tung Tung Sahur!',
    'TXT_VALTZ': 'oValtz: Sai daqui, Sahur!', 'TXT_END2': 'Continua...', 'TXT_PAUSE': 'Pausa',
}


def render_msg(text):
    """Aviso pequeno: caixa de 16 px de altura do tamanho do texto (fonte proporcional da conversa)."""
    if any(ch not in DL.G and ch != ' ' for ch in text):
        text = ''.join(ch if (ch in DL.G or ch == ' ') else '' for ch in text.capitalize())
    tw = DL.text_w(text)
    w = min(20, (tw + 12 + 7) // 8)
    W = w * 8
    img = np.zeros((16, W), np.uint8)
    img[1:15, 1:W - 1] = 2
    img[1, 2:W - 2] = 3
    img[14, 2:W - 2] = 3
    img[2:14, 1] = 3
    img[2:14, W - 2] = 3
    x0 = (W - tw) // 2
    DL.draw_text(img, x0, 3, text, 1)
    tiles = []
    for ty in range(2):
        for tx in range(w):
            tiles.append(img[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8])
    tiles += [np.zeros((8, 8), np.uint8)] * (MSG_TILES - len(tiles))
    return w, tiles


# ====================================================== TELAS DE IMAGEM (MODE 3)
def logo_image(text, scale, top=(255, 246, 180), bot=(255, 164, 50), edge=(40, 26, 74)):
    gl = [B.glyph_bits(ch) for ch in text]          # 8 linhas: inclui os acentos
    w = len(text) * 5 * scale + (len(text) - 1) * scale
    m = np.zeros((8 * scale, w), np.uint8)
    for i, g in enumerate(gl):
        x0 = i * 6 * scale
        for y in range(8):
            for x in range(5):
                if g[y][1 + x]:
                    m[y * scale:(y + 1) * scale, x0 + x * scale:x0 + (x + 1) * scale] = 1
    rows = np.nonzero(m.any(axis=1))[0]
    m = m[rows.min():rows.max() + 1]
    h, w = m.shape
    pad = scale + 2
    im = np.zeros((h + pad * 2 + 2, w + pad * 2 + 2, 4), np.uint8)
    yy, xx = np.nonzero(m)
    for dy in range(-2, 5):
        for dx in range(-2, 5):
            if (dx <= 2 and dy <= 2) or (dx >= 1 and dy >= 1):
                im[yy + pad + dy, xx + pad + dx] = edge + (255,)
    for y, x in zip(yy, xx):
        im[y + pad, x + pad] = (top if y < h * 0.52 else bot) + (255,)
    return Image.fromarray(im)


def fit43(path, size=(256, 192)):
    """Imagem 16:9 do usuario -> recorte 4:3 do meio."""
    im = Image.open(path).convert('RGB')
    W, H = im.size
    w = H * 4 // 3
    x0 = (W - w) // 2
    return im.crop((x0, 0, x0 + w, H)).resize(size, Image.LANCZOS)


def picture_abraco():
    """Os tres se abracando (abraco_familia, fundo verde) na sala da luta final (arena_vazia)."""
    bg = Image.open('ref/f8/arena_vazia.jpg').convert('RGB')
    h = 630
    w = h * 4 // 3
    x0 = (bg.width - w) // 2
    bg = bg.crop((x0, 0, x0 + w, h)).resize((256, 192), Image.LANCZOS)
    a = np.array(Image.open('ref/f8/abraco_familia.jpg').convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    fg = ~((g > 140) & (g > r + 50) & (g > b + 50))
    from scipy import ndimage as _nd
    fg = _nd.binary_opening(fg, iterations=2)
    lab, n = _nd.label(fg)
    sz = _nd.sum(fg, lab, range(1, n + 1))
    fg = lab == (1 + int(np.argmax(sz)))
    fg = _nd.binary_erosion(_nd.binary_fill_holes(fg), iterations=2)
    ys, xs = np.nonzero(fg)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    grp = Image.fromarray(a[y0:y1, x0:x1].astype(np.uint8))
    m = Image.fromarray((fg[y0:y1, x0:x1] * 255).astype(np.uint8))
    hh = 112
    ww = round(grp.width * hh / grp.height)
    grp = grp.resize((ww, hh), Image.LANCZOS)
    m = m.resize((ww, hh), Image.NEAREST)
    bg.paste(grp, ((256 - ww) // 2, 182 - hh), m)
    return bg


def crop_ref(box, size=(256, 192)):
    im = Image.open('ref/intro.jpg').convert('RGB')
    return im.crop(box).resize(size, Image.LANCZOS)


def picture_title():
    """Capa do jogo (arte do usuario, ref/capa.png): recorte 4:3 em volta do logo e do Dante."""
    im = Image.open('ref/capa.png').convert('RGB')
    W, H = im.size
    cw = round(H * 256 / 192)
    x0 = max(0, min(W - cw, round(W * 0.52) - cw // 2))
    return im.crop((x0, 0, x0 + cw, H)).resize((256, 192), Image.LANCZOS)


def picture_shout(dante_pal, dante_frames):
    W, H = 256, 192
    a = np.zeros((H, W, 3), np.uint8)
    cx, cy = 128, 150
    for y in range(H):
        for x in range(W):
            ang = np.arctan2(y - cy, x - cx)
            k = int((ang + np.pi) / (2 * np.pi) * 36)
            a[y, x] = (226, 56, 60) if k % 2 == 0 else (248, 124, 52)
            d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            if d < 46:
                a[y, x] = (255, 226, 120)
    im = Image.fromarray(a)
    l1 = logo_image('MEU', 5, top=(255, 255, 255), bot=(255, 240, 170))
    l2 = logo_image('MACARRÃÃÃO!!', 3, top=(255, 255, 255), bot=(255, 240, 170))
    im.paste(l1, ((W - l1.width) // 2, 4), l1)
    im.paste(l2, ((W - l2.width) // 2, 46), l2)
    spr = R.to_rgba(dante_frames['RUN0'], np.array(dante_pal)).resize((96, 96), Image.NEAREST)
    im.paste(spr, (80, 96), spr)
    return im


def picture_over(dante_pal, dante_frames):
    """GAME OVER: Dante sentado na chuva (arte gerada) com o titulo em cima."""
    im = Image.open('ref/lote2/org/game_over.jpg').convert('RGB')
    im = im.crop((60, 0, 60 + 1024, 768)).resize((256, 192), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    for y in range(60):                     # escurece o topo para o titulo
        a[y] *= 0.55 + 0.45 * (y / 60.0)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    lg = logo_image('GAME OVER', 3, top=(255, 120, 110), bot=(220, 50, 70))
    im.paste(lg, ((256 - lg.width) // 2, 10), lg)
    return im


# ---- tela de escolha de fases (mapa_fundo_b): seis quadros como no Mega Man
SEL_CROP = (70, 0, 1330, 768)          # recorte da arte; vira 256x171 no meio da area de 256x192
SEL_PANELS = [  # (nome no jogo, retangulo na arte original)
    ('ESCOLA', (153, 122, 419, 295)), ('PRAIA', (584, 94, 865, 271)), ('ESPACO', (1007, 142, 1243, 295)),
    ('PARQUE', (104, 458, 407, 639)), ('SHOPPING', (570, 478, 865, 674)), ('MINECRAFT', (1003, 466, 1288, 655)),
]
SEL_SC = 256.0 / (SEL_CROP[2] - SEL_CROP[0])
SEL_Y0 = (192 - int(round(768 * SEL_SC))) // 2


def picture_select():
    im = Image.open('ref/lote2/org/mapa_fundo_b.jpg').convert('RGB').crop(SEL_CROP)
    h = int(round(768 * SEL_SC))
    im = im.resize((256, h), Image.LANCZOS)
    out = Image.new('RGB', (256, 192), (10, 10, 26))
    out.paste(im, (0, SEL_Y0))
    return out


def sel_rects():
    """Retangulos dos quadros na tela (a imagem comeca na linha 16)."""
    out = []
    for _, (x0, y0, x1, y1) in SEL_PANELS:
        X0 = int((x0 - SEL_CROP[0]) * SEL_SC)
        X1 = int((x1 - SEL_CROP[0]) * SEL_SC)
        Y0 = int(y0 * SEL_SC) + SEL_Y0 + 16
        Y1 = int(y1 * SEL_SC) + SEL_Y0 + 16
        out.append((X0, Y0, X1, Y1))
    return out


LOCK_ART = [
    "................", "......KKKK......", ".....KGGGGK.....", "....KG....GK....",
    "....KG....GK....", "....KG....GK....", "..KKKKKKKKKKKK..", "..KYYYYYYYYYYK..",
    "..KYYYYKKYYYYK..", "..KYYYYKKYYYYK..", "..KYYYYYKYYYYK..", "..KYYYYYKYYYYK..",
    "..KYYYYYYYYYYK..", "..KOOOOOOOOOOK..", "..KKKKKKKKKKKK..", "................",
]
CORNER_ART = [
    "WWWWWWWWWW......", "WCCCCCCCCW......", "WCWWWWWWWW......", "WCW.............",
    "WCW.............", "WCW.............", "WCW.............", "WCW.............",
    "WCW.............", "WWW.............", "................", "................",
    "................", "................", "................", "................",
]


def build_select_obj(icon, dpal):
    """Sprites da tela de escolha (64 tiles em 0x6000): icone do Dante, canto do cursor, cadeado.
    Paleta propria (paleta 7 dos sprites: as cores 240-255 sobram na imagem)."""
    # 18/10: o rosto do Dante saiu do meio do mapa. No lugar (tile 0) o quadro da MATRIX RACHADA (fase final liberada).
    # Paleta: 6 cores fixas (cursor e cadeado) + 7 da arte da matrix; 14 e 15 = vermelho do X.
    fixed = [(10, 10, 20), (255, 255, 255), (120, 140, 170), (170, 170, 180), (240, 200, 60), (190, 120, 60)]
    mimg = Image.open('ref/f8/matrix_fundo.jpg').convert('RGB').crop((560, 120, 1000, 560)).resize((28, 28), Image.BOX)
    q = mimg.quantize(colors=7, method=Image.MEDIANCUT, dither=Image.NONE)
    mp = q.getpalette()[:21]
    mcols = [tuple(mp[i * 3:i * 3 + 3]) for i in range(7)]
    dpal = fixed + mcols
    pal = list(dpal)

    def near(c):                              # so as 13 primeiras cores (14 e 15 viram o vermelho do X)
        return min(range(min(13, len(dpal))), key=lambda i: sum((dpal[i][k] - c[k]) ** 2 for k in range(3))) + 1
    sheet = np.zeros((32, 128), np.uint8)
    card = np.zeros((32, 32), np.uint8)
    card[:, :] = near((10, 10, 20))
    card[1:31, 1:31] = near((120, 255, 140)) if False else 7 + int(np.argmax([c[1] - c[0] for c in mcols]))   # moldura verde
    card[2:30, 2:30] = np.array(q, np.uint8) + 7
    sheet[0:32, 0:32] = card
    sheet[0:16, 32:48] = art_to_idx(CORNER_ART, {'W': near((255, 255, 255)), 'C': near((120, 140, 170))})
    sheet[0:16, 48:64] = art_to_idx(LOCK_ART, {'K': near((10, 10, 20)), 'G': near((170, 170, 180)),
                                                 'Y': near((240, 200, 60)), 'O': near((190, 120, 60))})
    # X vermelho 32x32 (tile 8): fase ja vencida. Vermelho e vermelho escuro entram no lugar das 2 ultimas cores da paleta.
    pal = pal[:13] + [(150, 10, 20), (235, 40, 40)]
    while len(pal) < 15:
        pal.insert(len(pal) - 2, (0, 0, 0))
    yy, xx = np.mgrid[0:32, 0:32]
    d = np.minimum(abs(xx - yy), abs(xx + yy - 31))
    inside = (xx >= 2) & (xx <= 29) & (yy >= 2) & (yy <= 29)
    xs = np.zeros((32, 32), np.uint8)
    xs[(d <= 5) & inside] = near((10, 10, 20))
    xs[(d <= 3) & inside] = 14
    xs[(d <= 1) & inside & (xx >= 4) & (xx <= 27)] = 15
    sheet[0:32, 64:96] = xs
    sil = np.zeros((32, 32), np.uint8)               # silhueta (pai sequestrado): o rosto todo escuro com contorno claro
    from scipy import ndimage as _nd
    fm = np.array([[ch != '.' for ch in row] for row in FACE_ART])   # forma da cabeca do Dante (o rosto da vida extra), 2x
    m = np.kron(fm, np.ones((2, 2), bool))
    sil[m] = near((10, 10, 20))
    sil[_nd.binary_dilation(m) & ~m] = near((150, 150, 170))
    sheet[0:32, 96:128] = sil
    print('  sel X: preto', near((10, 10, 20)), pal[near((10, 10, 20)) - 1])
    return pal, sheet


DLG_PICS = ('pic_cozinha', 'pic_sequestro', 'pic_abraco')     # imagens com caixa de fala: cores 16-31 ficam para o retrato


def encode_picture(im, name):
    res = 32 if name in DLG_PICS else 16
    nc = 240 - res
    q = im.quantize(colors=nc, method=Image.MEDIANCUT, kmeans=2, dither=Image.NONE)
    pal = q.getpalette()[:nc * 3]
    pal += [0] * (nc * 3 - len(pal))
    idx = np.array(q, np.uint16) + res
    full = [(0, 0, 0), (255, 255, 255), (20, 12, 36), (255, 220, 110)] + [(0, 0, 0)] * (res - 4)
    full += [tuple(pal[i * 3:i * 3 + 3]) for i in range(nc)]
    data = [0] * 64 + enc_image(idx, 8)
    put(name + '_til', data)
    put(name + '_pal', pal_bytes(full, 240))
    return q.convert('RGB')


# ============================================================ CENA FINAL
def build_ship(tpal):
    """Nave-mae: so a parte de baixo aparece. Metade esquerda 64x64 (a direita e o espelho)."""
    f = SH.cut_boxes('ref/lote2/org/nave_mae.jpg', [(0, 0, 1376, 768)], min_px=2000)[0]
    rgb, al = f[0], f[1]
    h, w = al.shape
    sc = 128.0 / w
    a = SH.vote(rgb, al, sc, np.array(tpal, np.float32), 128, int(round(h * sc)), 'center')
    a = R.outline(a, np.array(tpal))
    a = a[-64:, :64]                       # parte de baixo, metade esquerda
    return a



def tentacle_art(cols):
    """Tentaculo da sombra (ref/f8/tentaculos.jpg, o 3o, com ventosas) nas 7 cores da sombra (paleta 1 cores 1-7).
    Devolve 3 pedacos 32x32: ponta, meio e base (a base repete quando o tentaculo e comprido)."""
    import ref_sprites as R
    rgb, al = F8._fr('tentaculos', (548, 108, 760, 1275))
    P_ = np.array(cols, np.float32)
    a = SH.vote(rgb, al, 126.0 / al.shape[0], P_, 32, 128, 'foot')
    a = R.outline(a, P_)
    return a[0:32], a[32:64], a[64:96]


def build_portraits():
    rp = SH.split_wide(SH.cut_grid('ref/lote2/org/retratos.jpg'))
    assert len(rp) == 8, len(rp)
    rf = SH.split_wide(SH.cut_grid('ref/f8/retratos_final.jpg'))
    assert len(rf) == 9, len(rf)
    rj = SH.split_wide(SH.cut_grid('ref/f8/mae_retratos2.jpg'))
    srcs = [(f[0], f[1]) for f in rp] + [F1.fr2(F1.CENA, 7)] + [(f[0], f[1]) for f in rf] + [(rj[2][0], rj[2][1])]
    sh_ = SH.cut_columns('ref/f1/sahur.jpg')
    _h = int(sh_[0][0].shape[0] * 0.5)
    srcs += [(sh_[0][0][:_h], sh_[0][1][:_h])]                              # Sahur (rosto do 1o quadro)
    if os.path.exists('ref/lote5/mae_brava.png'):        # mae brava para a luta do Virus (MAE1/MAE2): troca o susto
        mb = SH.cut_grid('ref/lote5/mae_brava.png')[0]
        srcs[DL.PORTRAITS.index('M_SHOCK')] = (mb[0], mb[1])
    pals, frames = [], []
    for rgb, al in srcs:
        r, gg, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
        green = (gg > 150) & (r < 140) & (b < 140)            # sobra do fundo verde
        p, fr = DL.quantize_portrait(DL.portrait_img(rgb, al * ~green))
        pals.append(p)
        frames.append(fr)
    return pals, frames


def build_dialog():
    pages = []
    for _, name, text, _, _ in DL.SCRIPT:
        tiles, img = DL.render_page(name, text)
        pages.append((tiles, img))
    box = DL.box_tiles()
    return pages, [box[k] for k in DL.BOX_ORDER]


# ================================================================== PRINCIPAL
def main():
    dpal, dframes = build_dante()
    dorder = DANTE_ORDER
    put('dante', [b for n in dorder[:N_DMAIN] for b in enc_image(dframes[n], 4)])
    put('dante_x', [b for n in dorder[N_DMAIN:] for b in enc_image(dframes[n], 4)])
    epal, eframes = build_energy()
    mpal, vzpal, mframes = F1.minion_and_plane()
    tpal, tframes = F1.et_and_ufo()
    ray = F1.ray_shot(tpal)
    sheet, which = build_obj_sheet(dpal, dframes, eframes, tframes['UFO'], build_items(), build_icon(dpal))
    put('award_lamen', enc_image(pote32(3), 4))                  # o macarrao (premio do Sahur): o pote dourado 32x32
    totem = build_totem()
    sheet2, which2 = build_obj_sheet2(mframes, tframes, ray, totem[0])
    put('totem_on', enc_image(totem[1], 4))
    put('obj', enc_image(sheet, 4))
    put('obj2', enc_image(sheet2, 4))
    put('et', [b for n in ET_ORDER + ET_INTRO for b in enc_image(tframes[n], 4)])
    put('valtz', [b for n in F1.VZ_ORDER for b in enc_image(mframes[n], 4)])
    put('valtz_k', [b for n in F1.VZK_ORDER for b in enc_image(mframes[n], 4)])
    _sf = [F1.fr2('../f8/sombra', i) for i in range(7)]
    _dad = F8._fr('valtz_caido', (968, 560, 1376, 750))           # o pai caido (fase final), mesma paleta da sombra
    shpal, shfr = F1.sprite_set([('SH%d' % i, f, min(60.0 / 300, 62.0 / max(f[1].shape)), 64, 64, 'foot') for i, f in enumerate(_sf)]
                                + [('DAD', _dad, 62.0 / _dad[1].shape[1], 64, 32, 'foot')], ncol=7)   # 7 cores: entra nas cores 1-7 da paleta 1 (as do aviao)
    put('sombra_fx', [b for i in range(7) for b in enc_image(shfr['SH%d' % i], 4)])     # 64x64 no lugar dos socos de energia
    put('sombra_pal', pal_bytes([(0, 0, 0)] + list(shpal)))
    sombra_cols, dad_lying = list(shpal), shfr['DAD']
    put('valtz_pal', pal_bytes([(0, 0, 0)] + list(vzpal)))
    put('ship', enc_image(build_ship(tpal), 4))
    ppals, pframes = build_portraits()
    put('portraits', [b for f in pframes for b in enc_image(f, 4)])
    put('port_pal', [b for p in ppals for b in pal_bytes([(0, 0, 0)] + p)])
    dpages, dbox = build_dialog()
    put('dlg_box', [b for t in dbox for b in enc_tile(t, 2)])
    put('dlg_pages', [b for tiles, _ in dpages for t in tiles for b in enc_tile(t, 2)])
    put('dlg_box4', [b for t in dbox for b in enc_tile(t, 4)])
    sg = [DL.render_page(n, t)[0] for _, m, _, n, t in DL.SAY if m == 'g']
    sp = [DL.render_page(n, t)[0] for _, m, _, n, t in DL.SAY if m == 'p']
    put('say_pages', [b for tiles in sg[:18] for t in tiles for b in enc_tile(t, 2)])
    put('say_pages2', [b for tiles in sg[18:36] for t in tiles for b in enc_tile(t, 2)])
    put('say_pages3', [b for tiles in sg[36:54] for t in tiles for b in enc_tile(t, 2)])
    assert len(sg) <= 54, len(sg)
    put('say_pages4', [b for tiles in sp for t in tiles for b in enc_tile(t, 4)])
    ghost = [lerp(c, (170, 110, 255), 0.72) for c in dpal]
    obj_pals = [dpal, mpal, tpal, MISC_PAL, [], ghost, epal]
    opal = []
    for p in obj_pals:
        opal += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal', opal)
    gold = []                                   # energia dourada (Dragon Ball loiro): mesma luz, cor de ouro
    for c in epal:
        l = (0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]) / 255.0
        gold.append((min(255, int(80 + 175 * l ** 0.6)), min(255, int(40 + 200 * l)), min(255, int(255 * l ** 2.2))))
    put('gold_epal', pal_bytes([(0, 0, 0)] + gold))

    # ---- fases (VRAM: tiles do HUD em 0x2000, fase logo depois, fundo encostado nos mapas em 0x7000)
    text_pal = [(0, 0, 0), (255, 255, 255), (10, 18, 52), (64, 208, 236)]
    metal = (150, 160, 182)
    bar_pal = [(0, 0, 0), (14, 10, 26), metal, (112, 226, 104)]       # vida do Dante (verde)
    boss_pal = [(0, 0, 0), (14, 10, 26), metal, (236, 92, 84)]        # vida do chefe (vermelho)
    pow_pal = [(0, 0, 0), (14, 10, 26), metal, (255, 214, 48)]        # poder (amarelo)
    stage_info = {}

    def build_stage_bg(mod, sfx):
        lidx, lcpal, lpals, coll = mod.build_level()
        ltiles, lmap = dedupe_tiles(lidx, lcpal)
        sidx, scpal, spals = mod.build_sky()
        stiles, smap = dedupe_tiles(sidx, scpal)
        print('fase%s: tiles fase %d | fundo %d' % (sfx or '1', len(ltiles), len(stiles)))
        BG1_OFS = 32
        bg2_addr = 0x7000 - len(stiles) * 16
        bg2_base = bg2_addr & ~0xFFF
        BG2_OFS = (bg2_addr - bg2_base) // 16
        print('  vram: bg1 ate 0x%04X, bg2 em 0x%04X' % (0x2000 + (BG1_OFS + len(ltiles)) * 16, bg2_addr))
        assert 0x2000 + (BG1_OFS + len(ltiles)) * 16 <= bg2_addr, 'tiles demais para a VRAM'
        assert BG1_OFS + len(ltiles) <= 1024 and BG2_OFS + len(stiles) <= 1024
        put('bg1' + sfx, [b for t in ltiles for b in enc_tile(t, 4)])
        put('bg2' + sfx, [b for t in stiles for b in enc_tile(t, 4)])
        th, tw = lmap.shape
        pm = mod.prio_mask() if hasattr(mod, 'prio_mask') else np.zeros(lmap.shape, bool)
        put('lvl_map' + sfx, words([(int(lmap[r, c]) + BG1_OFS) | (0x2000 if pm[r, c] else 0)
                                    for c in range(tw) for r in range(th)]))
        if hasattr(mod, 'ROOM_COLS'):         # sala secreta: colunas do proprio mapa (nenhum tile novo)
            rmap = mod.room_fill(lmap, ltiles, lpals) if hasattr(mod, 'room_fill') else lmap   # parede no lugar do vazio (a sala nao tem BG2)
            put('room_map' + sfx, words([int(rmap[r, c]) + BG1_OFS for c in mod.ROOM_COLS for r in range(th)]))
            rc = np.zeros((14, 128), np.uint8)
            rc[F1.GROUND // 16:, :] = 1
            rc[:, 16:] = 1                    # parede no fim da tela
            put('room_coll' + sfx, rc.flatten().tolist())
        sm = np.full((32, 32), BG2_OFS, np.uint16)
        sm[:F1.SKY_ROWS, :] = smap + BG2_OFS
        put('sky_map' + sfx, words([int(sm[r, c]) for r in range(32) for c in range(32)]))
        put('coll' + sfx, coll.flatten().tolist())
        bgpal = pal_bytes(text_pal + bar_pal + boss_pal + pow_pal)
        for p in list(lpals) + list(spals):
            bgpal += pal_bytes([(0, 0, 0)] + p)
        put('bg_pal' + sfx, bgpal)
        en = []
        ens = list(mod.ENEMIES) + [F2.DUMMY] * (F2.N_EN - len(mod.ENEMIES))
        for e in ens:
            x, lo, hi = e[:3]
            kind = e[3] if len(e) > 3 else 0
            big = kind and getattr(mod, 'BIG1', False)       # tubarao da Praia: 64 px de altura
            en += [x, F1.GROUND - (64 if big else 32), lo, hi | (kind << 15)]
        put('enemies' + sfx, words(en))
        stage_info[sfx] = dict(bg2_base=bg2_base, tw=tw)
        return lidx, lcpal, lpals, sidx, scpal, spals

    lidx, lcpal, lpals, sidx, scpal, spals = build_stage_bg(F1, '')
    for sfx_, mod_ in F2.AREAS:
        build_stage_bg(mod_, sfx_)
    tw = stage_info['']['tw']

    # ---- sprites da fase 2: 67 no lugar do ET, tartaruga, bau e holograma
    bpal, bframes = F2.boss_and_shot()
    put('et_2', [b for n in ET_ORDER + F2.B67_EXTRA for b in enc_image(bframes[n], 4)])
    tmpal, tmframes = F2.turtle_and_minion()
    chest, hpal, holo = F2.chest_and_holo(MISC_PAL)
    sh2 = np.zeros((128, 128), np.uint8)
    sh2[0:48, 0:64] = bframes['ET_IDLE']
    for n, (top, l1, l2) in MINION_POS.items():
        f = tmframes[n]
        for (tx, ty), part in ((top, f[:32]), (l1, f[32:, :16]), (l2, f[32:, 16:])):
            sh2[ty * 8:ty * 8 + part.shape[0], tx * 8:tx * 8 + part.shape[1]] = part
    for n, (tx, ty) in zip(['T_W0', 'T_W1', 'T_SHELL', 'T_HURT'], [(0, 8), (4, 8), (8, 8), (0, 12)]):
        sh2[ty * 8:ty * 8 + 32, tx * 8:tx * 8 + 32] = tmframes[n]
    sh2[64:80, 96:112] = F2.shot67(bpal)
    sh2[64:80, 112:128] = bframes['BALL']               # bola de basquete do 67 (tile 398)
    sh2[80:128, 96:128] = totem[0]
    sh2[96:128, 32:64] = chest['CHEST0']
    sh2[96:128, 64:96] = chest['CHEST1']
    put('obj2_2', enc_image(sh2, 4))
    put('holo', enc_image(holo, 4))
    opal2 = []
    for p in [dpal, tmpal, bpal, MISC_PAL, hpal, ghost, epal]:
        opal2 += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_2', opal2)

    # ---- roupa de treinador, transformacao e gatos
    trpal, trframes, tricon = OF.build_trainer(dorder)
    put('dante_tr', [b for n in dorder[:N_DMAIN] for b in enc_image(trframes.get(n, trframes['IDLE0']), 4)])
    put('dante_tr_x', [b for n in dorder[N_DMAIN:] for b in enc_image(trframes.get(n, trframes['IDLE0']), 4)])
    put('tr_pal', pal_bytes([(0, 0, 0)] + list(trpal)))
    put('tr_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in trpal]))
    put('tr_icon', enc_image(tricon, 4))
    tfpal, tframes_ = OF.build_transform()
    put('dante_tf', [b for f in tframes_ for b in enc_image(f, 4)])
    put('tf_pal', pal_bytes([(0, 0, 0)] + list(tfpal)))
    put('cats', [b for blk in OF.build_cats(MISC_PAL) for b in enc_image(blk, 4)])
    put('award67', enc_image(build_award67(), 4))
    put('award_air', enc_image(build_award_air(), 4))
    put('award_dj', enc_image(build_award_dj(), 4))
    put('award_heart', enc_image(build_award_heart(), 4))
    put('letters_gfx', [b for ch in NAME for b in enc_image(letter_glyph(ch), 4)])
    put('icon_q', enc_image(icon_locked(), 4))
    put('ltr_dim', pal_bytes([(0, 0, 0)] + [(40, 40, 56)] * 11 + [(16, 14, 24)] + [(40, 40, 56)] * 3))

    # ---- roupa de pirata (bau da Praia)
    pipal, piframes, piicon, piblk = OF.build_pirate(dorder)
    put('dante_pi', [b for n in dorder[:N_DMAIN] for b in enc_image(piframes.get(n, piframes['IDLE0']), 4)])
    put('dante_pi_x', [b for n in dorder[N_DMAIN:] for b in enc_image(piframes.get(n, piframes['IDLE0']), 4)])
    put('pi_pal', pal_bytes([(0, 0, 0)] + list(pipal)))
    put('pi_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in pipal]))
    put('pi_icon', enc_image(piicon, 4))
    put('pi_fx', enc_image(piblk, 4))

    # ---- roupa Mega Man (bau do Shopping): pistola d'agua
    mmpal, mmframes, mmicon, mmblk = OF.build_megaman(dorder, epal)
    put('dante_mm', [b for n in dorder[:N_DMAIN] for b in enc_image(mmframes.get(n, mmframes['IDLE0']), 4)])
    put('dante_mm_x', [b for n in dorder[N_DMAIN:] for b in enc_image(mmframes.get(n, mmframes['IDLE0']), 4)])
    put('mm_pal', pal_bytes([(0, 0, 0)] + list(mmpal)))
    put('mm_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in mmpal]))
    put('mm_icon', enc_image(mmicon, 4))
    put('mm_fx', enc_image(mmblk, 4))

    # ---- roupa Dragon Ball (bau do Parque): ki e Kamehameha
    dbpal, dbframes, dbicon, dbblk = OF.build_dragonball(dorder, epal)
    put('dante_db', [b for n in dorder[:N_DMAIN] for b in enc_image(dbframes.get(n, dbframes['IDLE0']), 4)])
    put('dante_db_x', [b for n in dorder[N_DMAIN:] for b in enc_image(dbframes.get(n, dbframes['IDLE0']), 4)])
    put('db_pal', pal_bytes([(0, 0, 0)] + list(dbpal)))
    put('db_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in dbpal]))
    put('db_icon', enc_image(dbicon, 4))
    put('db_fx', enc_image(dbblk, 4))
    # loiro (Dragon Ball carregado): cabelo (escuros 12/14/15 em cima do rosto) vira dourado nas cores 12 e 14;
    # o contorno do cabelo continua 15; outros pixels 12/14 viram 10/13 para nao ficarem amarelos
    sp, ssj = OF.build_ssj(dorder)              # arte do usuario (ref/f9/ssj_base e ssj_chutes)
    put('dante_ssj', [b for n in dorder[:N_DMAIN] for b in enc_image(ssj[n], 4)])
    put('dante_ssj_x', [b for n in dorder[N_DMAIN:] for b in enc_image(ssj[n], 4)])
    put('ssj_pal', pal_bytes([(0, 0, 0)] + list(sp)))
    put('ssj_icon', enc_image(ssj['_ICON'], 4))

    # ---- roupa Chapolin (bau do Minecraft): marreta
    chpal, chframes, chicon = OF.build_chapolin(dorder)
    put('dante_ch', [b for n in dorder[:N_DMAIN] for b in enc_image(chframes.get(n, chframes['IDLE0']), 4)])
    put('dante_ch_x', [b for n in dorder[N_DMAIN:] for b in enc_image(chframes.get(n, chframes['IDLE0']), 4)])
    put('ch_pal', pal_bytes([(0, 0, 0)] + list(chpal)))
    put('ch_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in chpal]))
    put('ch_hammer', enc_image(hammer16(chpal), 4))
    put('ch_icon', enc_image(chicon, 4))
    q = icon_locked()
    put('icon_q16', enc_image(np.array(Image.fromarray(q).resize((16, 16), Image.NEAREST)), 4))

    # ---- Praia: areas, Bluey Exe (2 formas), caranguejo e tubarao
    for sfx_, mod_ in F3.AREAS:
        build_stage_bg(mod_, sfx_)
    bsets = F3.bluey()
    put('et_3n', [b for n in F3.BLUEY_ORDER for b in enc_image(bsets['n'][1][n], 4)])
    put('et_3r', [b for n in F3.BLUEY_ORDER for b in enc_image(bsets['r'][1][n], 4)])
    put('bl_pal_r', pal_bytes([(0, 0, 0)] + list(bsets['r'][0])))
    cspal, csframes = F3.crab_and_shark()
    sh3 = np.zeros((128, 128), np.uint8)
    sh3[0:64, 0:64] = bsets['n'][1]['BL_IDLE']
    for n, (tx, ty) in zip(['M_W0', 'M_W1', 'M_W2', 'M_HURT'], [(8, 0), (12, 0), (8, 4), (12, 4)]):
        sh3[ty * 8:ty * 8 + 32, tx * 8:tx * 8 + 32] = csframes[n]
    sh3[64:128, 0:64] = csframes['SH_W0']             # tubarao 64x64: dois quadros (tiles 384 e 392)
    sh3[64:128, 64:128] = csframes['SH_W1']
    put('obj2_3', enc_image(sh3, 4))
    sh3l = np.zeros((128, 128), np.uint8)             # loja: so o bau (o holograma usa a area do chefe)
    sh3l[96:128, 32:64] = chest['CHEST0']
    sh3l[96:128, 64:96] = chest['CHEST1']
    put('obj2_3l', enc_image(sh3l, 4))
    opal3 = []
    for p in [dpal, cspal, bsets['n'][0], MISC_PAL, hpal, ghost, epal]:
        opal3 += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_3', opal3)

    # ---- Shopping: areas, Shin (64x64 no lugar do Bluey), Ballerina (32x48) e carrinho possuido (64x64)
    for sfx_, mod_ in F4.AREAS:
        build_stage_bg(mod_, sfx_)
    snpal, snfr = F4.shin()
    put('et_4', [b for n in F4.SHIN_ORDER for b in enc_image(snfr[n], 4)])
    bcpal, bcfr = F4.ballerina_and_cart()
    sh4 = np.zeros((128, 128), np.uint8)
    sh4[0:64, 0:64] = snfr['SN_IDLE']
    for n, (top, l1, l2) in MINION_POS.items():          # Ballerina 32x48 (pernas do machucado = as do quadro 0)
        f = bcfr[n]
        parts = [(top, f[:32])]
        if n != 'M_HURT':
            parts += [(l1, f[32:, :16]), (l2, f[32:, 16:])]
        for (tx, ty), part in parts:
            sh4[ty * 8:ty * 8 + part.shape[0], tx * 8:tx * 8 + part.shape[1]] = part
    sh4[64:128, 0:64] = bcfr['SH_W0']
    sh4[64:128, 64:128] = bcfr['SH_W1']
    sh4[48:64, 32:48] = product16()                   # compras do carrinho (tile 356)
    put('obj2_4', enc_image(sh4, 4))
    opal4 = []
    for p in [dpal, bcpal, snpal, MISC_PAL, hpal, ghost, epal]:
        opal4 += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_4', opal4)

    # ---- Parque: areas, T-Rex (64x64), triciclo (64x64 no lugar do chefe na trilha) e raptors (64x64 no lugar do tubarao)
    for sfx_, mod_ in F5.AREAS:
        build_stage_bg(mod_, sfx_)
    trpal5, trfr5 = F5.trex()
    put('et_5', [b for n in F5.TREX_ORDER for b in enc_image(trfr5[n], 4)])
    tkpal, tkfr = F5.trike()
    put('et_5t', [b for n in F5.TRIKE_ORDER for b in enc_image(tkfr[n], 4)])
    rppal, rpfr = F5.raptor_ptero()
    sh5 = np.zeros((128, 128), np.uint8)
    sh5[0:64, 0:64] = trfr5['TR_IDLE']
    sh5[0:32, 64:128] = rpfr['PT0']                   # pterodatilo 64x32: tiles 264 e 328
    sh5[32:64, 64:128] = rpfr['PT1']
    sh5[64:128, 0:64] = rpfr['SH_W0']
    sh5[64:128, 64:128] = rpfr['SH_W1']
    put('tk_fx', enc_image(F5.trike_fx(epal), 4))
    put('obj2_5', enc_image(sh5, 4))
    for nm, bp in (('obj_pal_5', trpal5), ('obj_pal_5t', tkpal)):
        op = []
        for p in [dpal, rppal, bp, MISC_PAL, hpal, ghost, epal]:
            op += pal_bytes([(0, 0, 0)] + list(p))
        put(nm, op)

    # ---- Minecraft: areas, Skibidi Gigante (64x64), esqueleto (32x48) e bomba de abobora (64x64)
    for sfx_, mod_ in F6.AREAS:
        build_stage_bg(mod_, sfx_)
    skpal, skfr = F6.skibidi()
    put('et_6', [b for n in F6.SKIBIDI_UNIQ for b in enc_image(skfr[n], 4)])     # 96x96, so os quadros diferentes
    sbpal, sbfr = F6.skeleton_and_bomb()
    sh6 = np.zeros((128, 128), np.uint8)
    sh6[0:64, 0:64] = skfr['SK_IDLE'][32:96, 16:80]
    for n, (top, l1, l2) in MINION_POS.items():          # esqueleto 32x48 (pernas do machucado = as do quadro 0)
        f = sbfr[n]
        parts = [(top, f[:32])]
        if n != 'M_HURT':
            parts += [(l1, f[32:, :16]), (l2, f[32:, 16:])]
        for (tx, ty), part in parts:
            sh6[ty * 8:ty * 8 + part.shape[0], tx * 8:tx * 8 + part.shape[1]] = part
    sh6[64:128, 0:64] = sbfr['SH_W0']
    sh6[64:128, 64:128] = sbfr['SH_W1']
    sh6[48:64, 32:48] = arrow16()                     # flecha do esqueleto (tile 356)
    put('obj2_6', enc_image(sh6, 4))
    op = []
    for p in [dpal, sbpal, skpal, MISC_PAL, hpal, ghost, epal]:
        op += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_6', op)
    apal, afr = F6.skeleton_and_bomb('aranha')          # caverna: aranha no lugar da bomba
    sh6b = sh6.copy()
    sh6b[64:128, 0:64] = afr['SH_W0']
    sh6b[64:128, 64:128] = afr['SH_W1']
    put('obj2_6b', enc_image(sh6b, 4))
    op = []
    for p in [dpal, apal, skpal, MISC_PAL, hpal, ghost, epal]:
        op += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_6b', op)

    # ---- Espaco: areas, Sahur no Bombardiro (128x64) e a pe (64x64), ET verde (32x48) e disco voador (64x64)
    for sfx_, mod_ in F7.AREAS:
        build_stage_bg(mod_, sfx_)
    ppal, pfr = F7.plane()
    put('et_7a', [b for n in F7.S7_ORDER for b in enc_image(pfr[n], 4)])
    shpal, shfr = F7.sahur()
    put('et_7b', [b for n in F7.S7_ORDER for b in enc_image(shfr[n], 4)])
    put('s7_pal_b', pal_bytes([(0, 0, 0)] + list(shpal)))
    adpal, adfr = F7.alien_and_disco()
    sh7 = np.zeros((128, 128), np.uint8)
    sh7[0:64, 0:64] = shfr['S7_IDLE']
    for n, (top, l1, l2) in MINION_POS.items():
        f = adfr[n]
        parts = [(top, f[:32])]
        if n != 'M_HURT':
            parts += [(l1, f[32:, :16]), (l2, f[32:, 16:])]
        for (tx, ty), part in parts:
            sh7[ty * 8:ty * 8 + part.shape[0], tx * 8:tx * 8 + part.shape[1]] = part
    sh7[64:128, 0:64] = adfr['SH_W0']
    sh7[64:128, 64:128] = adfr['SH_W1']
    put('obj2_7', enc_image(sh7, 4))
    sh7q = np.zeros((128, 128), np.uint8)              # arena: so o chefe e a bomba (T2_BALL)
    sh7q[64:80, 112:128] = F7.bomb16(ppal)
    put('obj2_7q', enc_image(sh7q, 4))
    sh7l = np.zeros((128, 128), np.uint8)              # sala secreta: porta-retrato no lugar do bau
    ph = F7.photo32(MISC_PAL)
    sh7l[96:128, 32:64] = ph
    sh7l[96:128, 64:96] = ph
    put('obj2_7l', enc_image(sh7l, 4))
    op = []
    for p in [dpal, adpal, ppal, MISC_PAL, hpal, ghost, epal]:
        op += pal_bytes([(0, 0, 0)] + list(p))
    put('obj_pal_7', op)

    # ---- Fase final (matrix): areas, inimigos e chefes possuidos (mesmo formato das fases), oValtz possuido, Virus e a mae
    for sfx_, mod_ in F8.AREAS:
        build_stage_bg(mod_, sfx_)

    def place_minion(sh, fr, hurt_legs=True):
        for n, (top, l1, l2) in MINION_POS.items():
            f = fr[n]
            parts = [(top, f[:32])]
            if hurt_legs or n != 'M_HURT':
                parts += [(l1, f[32:, :16]), (l2, f[32:, 16:])]
            for (tx, ty), part in parts:
                sh[ty * 8:ty * 8 + part.shape[0], tx * 8:tx * 8 + part.shape[1]] = part

    def poss_pal(enpal, bosspal):
        op = []
        for p in [dpal, enpal, bosspal, MISC_PAL, hpal, ghost, epal]:
            op += pal_bytes([(0, 0, 0)] + list(p))
        return op

    # 67 possuido + tartaruga e minion possuidos
    pb, pf = F8.boss67()
    put('et_2p', [b for n in ET_ORDER + F2.B67_EXTRA for b in enc_image(pf[n], 4)])
    ep, ef = F8.enemies2()
    sh = np.zeros((128, 128), np.uint8)
    sh[0:48, 0:64] = pf['ET_IDLE']
    place_minion(sh, {k: ef[k] for k in ('M_W0', 'M_W1', 'M_HURT')})
    for n, (tx, ty) in zip(['T_W0', 'T_W1', 'T_SHELL', 'T_HURT'], [(0, 8), (4, 8), (8, 8), (0, 12)]):
        sh[ty * 8:ty * 8 + 32, tx * 8:tx * 8 + 32] = ef[n]
    sh[64:80, 96:112] = F2.shot67(pb)
    sh[64:80, 112:128] = pf['BALL']
    sh[80:128, 96:128] = totem[0]
    put('obj2_2p', enc_image(sh, 4))
    put('obj_pal_2p', poss_pal(ep, pb))

    # Bluey possuido (uma forma so) + tubarao e caranguejo
    bp, bf = F8.bluey()
    put('et_3p', [b for n in F8.BLUEY_ORDER for b in enc_image(bf[n], 4)])
    put('bl_pal_p', pal_bytes([(0, 0, 0)] + list(bp)))
    ep, ef = F8.enemies3()
    sh = np.zeros((128, 128), np.uint8)
    sh[0:64, 0:64] = bf['BL_IDLE']
    for n, (tx, ty) in zip(['M_W0', 'M_W1', 'M_W2', 'M_HURT'], [(8, 0), (12, 0), (8, 4), (12, 4)]):
        sh[ty * 8:ty * 8 + 32, tx * 8:tx * 8 + 32] = ef[n]
    sh[64:128, 0:64] = ef['SH_W0']
    sh[64:128, 64:128] = ef['SH_W1']
    put('obj2_3p', enc_image(sh, 4))
    put('obj_pal_3p', poss_pal(ep, bp))

    # Shin possuido + Ballerina e carrinho
    sp_, sf = F8.shin()
    put('et_4p', [b for n in F8.SHIN_ORDER for b in enc_image(sf[n], 4)])
    ep, ef = F8.enemies4()
    sh = np.zeros((128, 128), np.uint8)
    sh[0:64, 0:64] = sf['SN_IDLE']
    place_minion(sh, ef, hurt_legs=False)
    sh[64:128, 0:64] = ef['SH_W0']
    sh[64:128, 64:128] = ef['SH_W1']
    sh[48:64, 32:48] = product16()
    put('obj2_4p', enc_image(sh, 4))
    put('obj_pal_4p', poss_pal(ep, sp_))

    # T-Rex possuido + raptor e pterodatilo
    tp, tf_ = F8.trex()
    put('et_5p', [b for n in F8.TREX_ORDER for b in enc_image(tf_[n], 4)])
    ep, ef = F8.enemies5()
    sh = np.zeros((128, 128), np.uint8)
    sh[0:64, 0:64] = tf_['TR_IDLE']
    sh[0:32, 64:128] = ef['PT0']
    sh[32:64, 64:128] = ef['PT1']
    sh[64:128, 0:64] = ef['SH_W0']
    sh[64:128, 64:128] = ef['SH_W1']
    put('obj2_5p', enc_image(sh, 4))
    put('obj_pal_5p', poss_pal(ep, tp))

    # Skibidi possuido (96x96) + esqueleto e bomba
    kp, kf = F8.skibidi()
    put('et_6p', [b for n in F8.SKIBIDI_UNIQ for b in enc_image(kf[n], 4)])
    ep, ef = F8.enemies6()
    sh = np.zeros((128, 128), np.uint8)
    sh[0:64, 0:64] = kf['SK_IDLE'][32:96, 16:80]
    place_minion(sh, ef, hurt_legs=False)
    sh[64:128, 0:64] = ef['SH_W0']
    sh[64:128, 64:128] = ef['SH_W1']
    sh[48:64, 32:48] = arrow16()
    put('obj2_6p', enc_image(sh, 4))
    put('obj_pal_6p', poss_pal(ep, kp))

    # Sahur possuido: Bombardiro (128x64) e a pe (64x64); sala do sequestro so com o chefe e a bomba
    ap, af = F8.plane()
    put('et_7ap', [b for n in F8.S7_ORDER for b in enc_image(af[n], 4)])
    hp_, hf = F8.sahur()
    put('et_7bp', [b for n in F8.S7_ORDER for b in enc_image(hf[n], 4)])
    put('s7_pal_bp', pal_bytes([(0, 0, 0)] + list(hp_)))
    sh = np.zeros((128, 128), np.uint8)
    sh[64:80, 112:128] = F7.bomb16(ap)
    put('obj2_7p', enc_image(sh, 4))
    put('obj_pal_7p', poss_pal(adpal, ap))

    # oValtz possuido (64x64) e o Virus (96x96, duas formas); punho verde, bloco e chinelo (32x32/16x16 nas linhas 12-15)
    vpal, vfr = F8.valtz_pos()
    put('et_8v', [b for n in F8.VP_ORDER for b in enc_image(vfr[n], 4)])
    (xa_pal, xa), (xb_pal, xb) = F8.virus()
    put('et_8xa', [b for n in F8.VX_ORDER for b in enc_image(xa[n], 4)])
    put('et_8xb', [b for n in F8.VX_ORDER for b in enc_image(xb[n], 4)])
    put('vx_pal_b', pal_bytes([(0, 0, 0)] + list(xb_pal)))
    mpal_, mfr = F8.mae_cut(8)                                    # mae: cores 8-15 da paleta 1 (1-7 = sombra e o pai caido)
    put('mae_fx', [b for n in F8.MAE_ORDER for b in enc_image(np.where(mfr[n] > 0, mfr[n] + 7, 0).astype(np.uint8), 4)])
    p1 = sombra_cols + list(mpal_)
    put('mae_pal', pal_bytes([(0, 0, 0)] + p1)[2:])
    sh = np.zeros((128, 128), np.uint8)                           # sala final: oValtz 64x64 / Virus 96x96 nas linhas 0-11
    sh[0:32, 96:128] = vfr['VP_FIST']                             # punho verde (tile 268)
    sh[32:48, 96:112] = F8.cube16(xa_pal)                         # bloco do Virus (tile 332)
    sh[64:96, 96:128] = F8.slipper32(epal)                        # chinelo de energia (tile 396)
    sh[96:128, 0:64] = dad_lying                                # o pai caido 64x32 (tile 448)
    _tt = tentacle_art(sombra_cols)                              # tentaculo da sombra: ponta 392, meio 456, base 460
    sh[64:96, 64:96] = _tt[0]
    sh[96:128, 64:96] = _tt[1]
    sh[96:128, 96:128] = _tt[2]
    put('obj2_8', enc_image(sh, 4))
    put('obj_pal_8', poss_pal(p1, vpal))
    put('vx_pal_a', pal_bytes([(0, 0, 0)] + list(xa_pal)))

    # pos-jogo: a mae e o pai jogaveis (todos os quadros do Dante, sem roupas)
    ci = np.zeros((32, 96), np.uint8)                              # menu do START: as 3 fotos (BG1 8bpp, cores 32-79)
    di = build_icon(dpal)
    ci[:, 0:32] = np.where(di > 0, di + 32, 0)
    cpal = [(0, 0, 0)] + list(dpal) + [(0, 0, 0)] * (15 - len(dpal))
    aura_src = {'normal': dpal, 'treinador': trpal, 'pirata': pipal, 'megaman': mmpal, 'dragonball': dbpal,
                'chapolin': chpal, 'loiro': sp}
    for j, kind in enumerate(('mae', 'pai')):
        kp_, kfr, kic, kface = F8.build_parent(kind, dorder)
        ci[:, 32 + j * 32:64 + j * 32] = np.where(kic > 0, kic + 48 + j * 16, 0)
        cpal += [(0, 0, 0)] + list(kp_) + [(0, 0, 0)] * (15 - len(kp_))
        put('dante_' + kind, [b for n in dorder[:N_DMAIN] for b in enc_image(kfr[n][16:], 4)])     # 48x48 de baixo (corpo)
        put('dante_' + kind + '_x', [b for n in dorder[N_DMAIN:] for b in enc_image(kfr[n][16:], 4)])
        put(kind + '_head', [b for n in dorder for b in enc_image(kfr[n][0:16, 8:40], 4)])   # cabeca 32x16 (tiles 98/100)
        lost = sum(int((kfr[n][0:16, :8] > 0).sum() + (kfr[n][0:16, 40:] > 0).sum()) for n in dorder)
        print('  %s: pixels cortados fora da cabeca: %d' % (kind, lost))
        put(kind + '_ppal', pal_bytes([(0, 0, 0)] + list(kp_)))
        aura_src[kind] = list(kp_)
        put(kind + '_ghost', pal_bytes([(0, 0, 0)] + [lerp(c, (170, 110, 255), 0.72) for c in kp_]))
        put(kind + '_icon', enc_image(kic, 4))
        put(kind + '_face', enc_image(F8.face16(kface, MISC_PAL), 4))
    put('aura_pal', aura_palettes(aura_src))         # 9 roupas x 4 tempos x 32 bytes (paleta OBJ 4, translucida)
    put('chr_icons8', enc_image(ci.astype(np.uint16), 8))
    put('chr_ipal', pal_bytes(cpal, 48))
    blk = sheet[0:64, 48:112].copy()                              # mae: o chinelo de energia no lugar dos socos de energia
    chin = F8.slipper32(epal)
    blk[0:32, 0:32] = chin
    blk[0:32, 32:64] = chin
    blk[32:64, 0:32] = np.rot90(chin, -1)
    put('mae_chin', enc_image(blk, 4))

    # ---- BG3 do HUD (2bpp, so 64 tiles): 0 vazio, 1 X, 2-11 digitos, barras, e 40 tiles para o aviso
    # paleta 0 do BG3: 1 branco, 2 azul-marinho, 3 ciano
    hud = [np.zeros((8, 8), np.uint8)]
    for ch in 'X0123456789':
        hud.append(glyph_px(ch, 1, 2, 0))
    def bar_tile(units, cap=None):
        t = np.zeros((8, 8), np.uint8)
        if cap:
            t[0, 1:] = 2
            t[7, 1:] = 2
            t[1:7, 0] = 2
            t[1:7, 1] = 2
            t[1, 2:] = 1
            t[6, 2:] = 1
            t[2:6, 2:] = 1
            t[2:6, 2] = 2
            return t if cap == 'l' else t[:, ::-1].copy()
        t[0] = 2
        t[7] = 2
        t[1:7] = 1
        if units >= 1:
            t[2:6, 0:4] = 3
        if units >= 2:
            t[2:6, 4:8] = 3
        return t
    bar0 = len(hud) + 0
    hud += [bar_tile(2), bar_tile(1), bar_tile(0), bar_tile(0, 'l'), bar_tile(0, 'r')]
    vbar0 = len(hud)                     # barras verticais: cheio, meio (enche de baixo), vazio, tampa de cima, tampa de baixo
    hud += [bar_tile(2).T.copy(), bar_tile(1).T[::-1].copy(), bar_tile(0).T.copy(),
            bar_tile(0, 'l').T.copy(), bar_tile(0, 'r').T.copy()]
    msg0 = len(hud)
    hud += [np.zeros((8, 8), np.uint8)] * MSG_TILES
    assert len(hud) <= 64, len(hud)
    put('hud', [b for t in hud for b in enc_tile(t, 2)])
    f4 = [np.zeros((8, 8), np.uint8)] + [glyph_px(ch, 1, 2, 0) for ch in B.GLYPH_ORDER]
    put('font4', [b for t in f4 for b in enc_tile(t, 4)])

    texts = [
        ('TXT_SHOUT', 'MEU MACARRÃÃÃO!!'),
        ('TXT_HELP1', 'B PULA - Y SOCO - A DASH'),
        ('TXT_HELP2', 'APERTE Y 3 VEZES: COMBO'),
        ('TXT_HELP3', 'PARADO SEGURANDO Y: FARMA AURA'),
        ('TXT_CHECK', 'CHECKPOINT!'),
        ('TXT_LIFE', '+1 VIDA!'),
        ('TXT_END1', 'O MACARRÃO ESCAPOU!'),
        ('TXT_BOSS', 'O ET QUER BRIGA!'),
        ('TXT_AURA', 'PASSINHO DA VITORIA!'),
        ('TXT_SAHUR', 'TUNG TUNG TUNG SAHUR!'),
        ('TXT_VALTZ', 'OVALTZ: SAI DAQUI SAHUR!'),
        ('TXT_END2', 'CONTINUA...'),
        ('TXT_OVER', 'GAME OVER'),
        ('TXT_START', 'APERTE START'),
        ('TXT_PAUSE', 'PAUSA'),
        ('TXT_CONT', 'CONTINUAR'),
        ('TXT_SAIR', 'SAIR'),
        ('TXT_CONT_S', '- CONTINUAR -'),
        ('TXT_SAIR_S', '- SAIR -'),
        ('CAP_1', 'DANTE SÓ QUERIA O MACARRÃO...'),
        ('CAP_2', 'E ALGUÉM LÁ EM CIMA TAMBÉM.'),
        ('CAP_NONE', ''),
        ('TXT_SEL', 'ESCOLHA A FASE - START: MENU'),
        ('TXT_ST0', 'ESCOLA'), ('TXT_ST1', 'PRAIA'), ('TXT_ST2', 'ESPAÇO'),
        ('TXT_ST3', 'PARQUE'), ('TXT_ST4', 'SHOPPING'), ('TXT_ST5', 'MINECRAFT'),
        ('TXT_BO0', 'CHEFE: 67'), ('TXT_BO1', 'CHEFE: BLUEY EXE'), ('TXT_BO2', 'CHEFE: ???'),
        ('TXT_BO3', 'CHEFE: DINOSSAUROS'), ('TXT_BO4', 'CHEFE: SHIN'), ('TXT_BO5', 'CHEFE: SKIBIDI GIGANTE'),
        ('TXT_SOON', 'EM BREVE!'),
        ('TXT_LOCK', 'VENÇA OS 5 CHEFES PRIMEIRO'),
        ('TXT_ST2NAME', 'FASE 2: ESCOLA'),
        ('TXT_BOSS2', 'O 67 QUER BRIGA!'),
        ('TXT_RAGE67', 'O 67 FICOU BRAVO!'),
        ('TXT_BOSS3', 'BLUEY EXE APARECEU!'), ('TXT_RAGE3', 'BLUEY EXE FICOU COM RAIVA!'), ('TXT_WIN3B', 'VOCE VENCEU O BLUEY EXE!'),
        ('TXT_PAR1', 'PODER: DASH NO AR!'), ('TXT_PAR2', 'PULOU? APERTE A NO AR'), ('TXT_PIRATA', 'NOVA ROUPA: PIRATA!'),
        ('TXT_WIN1', 'VOCE VENCEU O 67!'),
        ('TXT_WIN2', 'NOVO PODER: SOCO GRANDE!'),
        ('TXT_HOLO1', 'OVALTZ: ACHEI UM UPGRADE!'),
        ('TXT_HOLO2', 'AGORA VOCE FARMA AURA!'),
        ('TXT_HOLO3', 'SOCO CARREGADO MAIS FORTE!'),
        ('TXT_P67A', 'NOVO PODER: FARMAR AURA!'),
        ('TXT_P67B', 'SEGURE Y PARADO: FORMA AURA'),
        ('TXT_P67C', 'AURA CHEIA: TOMA MENOS DANO'),
        ('TXT_WIN3', 'NOVA ROUPA: TREINADOR!'),
        ('TXT_WIN4', 'L E R TROCAM A ROUPA'),
        ('TXT_BOSS4', 'O SHIN APARECEU!'), ('TXT_RAGE4', 'O SHIN FICOU BRAVO!'), ('TXT_WIN4B', 'VOCE VENCEU O SHIN!'),
        ('TXT_PAR4A', 'NOVO PODER: PULO DUPLO!'), ('TXT_PAR4B', 'NO AR: APERTE B DE NOVO'), ('TXT_MEGA', 'NOVA ROUPA: MEGA MAN!'),
        ('TXT_BOSS5', 'O T-REX APARECEU!'), ('TXT_RAGE5', 'O T-REX FICOU BRAVO!'), ('TXT_WIN5B', 'VOCE VENCEU O T-REX!'),
        ('TXT_PAR5A', 'NOVO PODER: PULO NA CABEÇA!'), ('TXT_PAR5B', 'PISE NELES SEM TOMAR DANO'), ('TXT_DB', 'NOVA ROUPA: DRAGON BALL!'),
        ('TXT_TRIKE', 'FUJA DOS RAPTORS!'),
        ('TXT_BOSS6', 'O SKIBIDI GIGANTE APARECEU!'), ('TXT_RAGE6', 'O SKIBIDI FICOU BRAVO!'), ('TXT_WIN6B', 'VOCE VENCEU O SKIBIDI!'),
        ('TXT_PAR6A', 'NOVO PODER: CORAÇÃO MAIOR!'), ('TXT_PAR6B', 'MAIS VIDA EM TODAS AS FASES'), ('TXT_CH', 'NOVA ROUPA: CHAPOLIN!'),
        ('TXT_ST6', 'ODANTZ'), ('TXT_BO6', 'ROUPAS - LETRAS - CÓDIGO'),
        ('TXT_LTR0', 'ACHOU A LETRA O!'),
        ('TXT_LTR1', 'ACHOU A LETRA D!'),
        ('TXT_LTR2', 'ACHOU A LETRA A!'),
        ('TXT_LTR3', 'ACHOU A LETRA N!'),
        ('TXT_LTR4', 'ACHOU A LETRA T!'),
        ('TXT_LTR5', 'ACHOU A LETRA Z!'),
        ('TXT_PIS_A', 'NOVO PODER: PISÃO!'),
        ('TXT_PIS_B', 'NO AR: BAIXO + Y'),
        ('TXT_HEART', 'ACHOU UM CORAÇÃO! MAIS VIDA'),
        ('TXT_RAGE7', 'O BOMBARDIRO CAIU!'),
        ('TXT_WIN7B', 'VOCÊ VENCEU O SAHUR!'),
        ('TXT_MAC', 'RECUPEROU O MACARRÃO!'),
        ('TXT_FOTO1', 'UM PORTA-RETRATO DA FAMILIA...'),
        ('TXT_FOTO2', 'ESSE É O MEU PAI...'),
        ('TXT_FOTO3', 'POR QUE ELE TEM UM X NO ROSTO?'),
        ('TXT_KID1', 'PAI! VOCÊ VEIO!'), ('TXT_KID2', 'CHEGUEI TARDE DEMAIS...'), ('TXT_KID3', 'O QUE É ISSO?!'), ('TXT_KID4', 'PAAAAI!!!'),
        ('TXT_POSS', 'ELE ESTÁ POSSUÍDO!'),
        ('TXT_SOMB1', 'A SOMBRA SAIU DELE!'),
        ('TXT_SOMB2', 'A SOMBRA PEGOU O PAPAI!'),
        ('TXT_VP1', 'PAI?! SOU EU, O DANTE!'),
        ('TXT_VP2', 'A SOMBRA SAIU DO PAPAI!'),
        ('TXT_VX1', 'O VÍRUS DA MATRIX!'),
        ('TXT_VX2', 'O VÍRUS FICOU VERMELHO!'),
        ('TXT_VX3', 'NÃO CONSIGO...'),
        ('TXT_MAE1', 'MÃE: SAI DO MEU FILHO!'),
        ('TXT_MAE2', 'CHINELADA!!!'),
        ('TXT_MAE3', 'O VÍRUS SUMIU!'),
        ('TXT_FIN0', 'FASE FINAL: A MATRIX'),
        ('TXT_VIT', 'VITÓRIA DA FAMÍLIA!'),
        ('TXT_BO7', 'O PAI ESTÁ LÁ DENTRO...'),
    ]
    msg_ws, mt = [], []
    for k, txt in texts:
        w, tiles = render_msg(MSG_TEXT.get(k, txt))
        msg_ws.append(w)
        mt += [b for t in tiles for b in enc_tile(t, 2)]
    put('msg_tiles', mt[:640 * 48])             # 48 avisos por bloco (cada bloco ate 32 KB)
    put('msg_tiles2', mt[640 * 48:640 * 96])
    put('msg_tiles3', mt[640 * 96:] or [0] * 640)
    tb = []
    for _, s in texts:
        tb += [B.GLYPH_IDX[ch] for ch in centered(s)]
    put('texts', tb)

    # ---- telas de imagem
    pics = [('pic_title', picture_title()),
            ('pic_p1', crop_ref((330, 300, 842, 684))),
            ('pic_p2', crop_ref((700, 0, 1084, 288))),
            ('pic_p3', picture_shout(dpal, dframes)),
            ('pic_over', picture_over(dpal, dframes)),
            ('pic_sel', picture_select()),
            # a arte tem borda magenta (y < 42 e y > 725): o recorte antigo a pegava e o dim_bg1 a deixava roxa nos creditos
            ('pic_cofre', Image.open('ref/f7/cofre_sala.jpg').convert('RGB').crop((232, 42, 1144, 726)).resize((256, 192), Image.LANCZOS)),
            ('pic_casa', fit43('ref/f8/casa_fora.jpg')),                 # final padrao: o Dante chega em casa
            ('pic_cozinha', fit43('ref/f8/final_padrao_cozinha.jpg')),   # a mae na cozinha
            ('pic_sequestro', fit43('ref/lote2/org/valtz_sequestrado.jpg')),   # creditos com todos os itens: a mensagem
            ('pic_jantar', fit43('ref/lote2/org/final_verdadeiro.jpg')),  # final verdadeiro
            ('pic_resgate', fit43('ref/f8/resgate.jpg')), ('pic_abraco', picture_abraco())]                 # depois do chefe final
    prev_pics = []
    for name, im in pics:
        prev_pics.append(encode_picture(im, name))
    pm = []
    for r in range(32):
        for c in range(32):
            pm.append(1 + (r - 2) * 32 + c if 2 <= r < 26 else 0)
    put('pic_map', words(pm))
    spal, ssheet = build_select_obj(build_icon(dpal), dpal)
    put('sel_obj', enc_image(ssheet, 4))
    put('sel_pal', pal_bytes([(0, 0, 0)] + spal))
    rects = sel_rects()

    menu_h = MA.build(put)                       # graficos do menu de pausa (provisorios ou ref/lote5/menu_*.png)
    FXA.build(put)                               # efeitos novos (tools/fx_assets.py)

    # ---------------------------------------------------------------- data.asm
    asm = '; GERADO por tools/build_snes.py - nao edite a mao\n.include "hdr.asm"\n\n'
    sec = [0]

    def section(items):
        sec[0] += 1
        s = '.section ".rodata_g%d" superfree\n' % sec[0]
        for label, fname, extra in items:
            s += '%s: .incbin "gfx/%s.bin"%s\n' % (label, fname, extra)
        return s + '.ends\n\n'
    AREA_SFX = [a for a, _ in F2.AREAS]
    AREA_SFX = AREA_SFX + [a for a, _ in F3.AREAS] + [a for a, _ in F4.AREAS] + [a for a, _ in F5.AREAS] + [a for a, _ in F6.AREAS] + [a for a, _ in F7.AREAS] + [a for a, _ in F8.AREAS]
    small = ['dante_mae', 'dante_mae_x', 'mae_head', 'pai_head', 'mae_chin', 'chr_icons8', 'chr_ipal', 'mae_ppal', 'mae_ghost', 'mae_icon', 'mae_face', 'dante_pai', 'dante_pai_x', 'pai_ppal', 'pai_ghost', 'pai_icon', 'pai_face', 'et_2p', 'obj2_2p', 'obj_pal_2p', 'et_3p', 'bl_pal_p', 'obj2_3p', 'obj_pal_3p', 'et_4p', 'obj2_4p', 'obj_pal_4p', 'et_5p', 'obj2_5p', 'obj_pal_5p', 'et_6p', 'obj2_6p', 'obj_pal_6p', 'et_7ap', 'et_7bp', 's7_pal_bp', 'obj2_7p', 'obj_pal_7p', 'et_8v', 'et_8xa', 'et_8xb', 'vx_pal_b', 'mae_fx', 'mae_pal', 'obj2_8', 'obj_pal_8', 'vx_pal_a', 'et_7a', 'et_7b', 's7_pal_b', 'obj2_7', 'obj2_7q', 'obj2_7l', 'obj_pal_7', 'award_lamen', 'obj2_6b', 'obj_pal_6b', 'award_heart', 'ch_hammer', 'dante_ch', 'dante_ch_x', 'ch_pal', 'ch_ghost', 'ch_icon', 'icon_q16', 'et_6', 'obj2_6', 'obj_pal_6', 'tk_fx', 'dante_db', 'dante_db_x', 'dante_ssj', 'dante_ssj_x', 'ssj_pal', 'gold_epal', 'ssj_icon', 'valtz_k', 'sombra_fx', 'sombra_pal', 'db_pal', 'db_ghost', 'db_icon', 'db_fx', 'et_5', 'et_5t', 'obj2_5', 'obj_pal_5', 'obj_pal_5t', 'dante_mm', 'dante_mm_x', 'mm_pal', 'mm_ghost', 'mm_icon', 'mm_fx', 'award_dj', 'et_4', 'obj2_4', 'obj_pal_4', 'icon_q', 'ltr_dim', 'letters_gfx', 'award_air', 'dante_pi', 'dante_pi_x', 'pi_pal', 'pi_ghost', 'pi_icon', 'pi_fx', 'et_3n', 'et_3r', 'bl_pal_r', 'obj2_3', 'obj2_3l', 'obj_pal_3', 'bg_pal_3', 'enemies_3', 'coll_3', 'sky_map_3', 'lvl_map_3', 'room_map_2', 'room_coll_2'] + [n + a for a in AREA_SFX[1:] if a != '_3' for n in ('bg_pal', 'enemies', 'coll', 'sky_map', 'lvl_map')] + [ 'dante_x', 'dante_tr_x', 'award67', 'dante_tr', 'tr_pal', 'tr_ghost', 'tr_icon', 'dante_tf', 'tf_pal', 'cats', 'et_2', 'obj2_2', 'holo', 'obj_pal_2', 'bg_pal_2', 'enemies_2', 'coll_2', 'sky_map_2', 'lvl_map_2', 'msg_tiles', 'msg_tiles2', 'msg_tiles3', 'totem_on', 'sel_obj', 'sel_pal', 'obj', 'obj2', 'et', 'valtz', 'valtz_pal', 'obj_pal', 'dante', 'ship', 'portraits', 'port_pal', 'dlg_box', 'dlg_pages', 'dlg_box4', 'say_pages', 'say_pages2', 'say_pages3', 'say_pages4', 'bg_pal', 'enemies', 'hud', 'font4', 'texts', 'pic_map', 'coll', 'sky_map', 'lvl_map']
    small = small + MA.NAMES + ['aura_pal'] + FXA.NAMES
    group, size = [], 0                     # agrupa os arquivos pequenos em blocos de ate 32 KB
    for n in small:
        if size + len(FILES[n]) > 32000 and group:
            asm += section(group)
            group, size = [], 0
        group.append((n, n, ''))
        size += len(FILES[n])
    if group:
        asm += section(group)
    BIGS = ['bg1', 'bg2'] + [n + a for a in AREA_SFX for n in ('bg1', 'bg2')]
    for n in BIGS:
        asm += section([(n, n, '')])
    for name, _ in pics:
        asm += section([(name + '_a', name + '_til', ' skip 0 read 32768')])
        asm += section([(name + '_b', name + '_til', ' skip 32768'), (name + '_pal', name + '_pal', '')])
    open('data.asm', 'w', newline='\n').write(asm)
    for n in small + BIGS:
        assert len(FILES[n]) <= 32768, (n, len(FILES[n]))

    # ------------------------------------------------------------------- gen.h
    h = '/* GERADO por tools/build_snes.py - nao edite a mao */\n#ifndef GEN_H\n#define GEN_H\n\n'
    for n in small + BIGS:
        h += 'extern char %s;\n#define SZ_%s %d\n' % (n, n.upper(), len(FILES[n]))
    for name, _ in pics:
        h += 'extern char %s_a, %s_b, %s_pal;\n' % (name, name, name)
    h += menu_h
    h += '#define PIC_B_SIZE %d\n' % (len(FILES['pic_title_til']) - 32768)
    h += '\n#define LEVEL_COLS %d\n#define LEVEL_PX %d\n#define GROUND_Y %d\n' % (tw, tw * 8, F1.GROUND)
    h += '#define N_ENEMIES %d\n' % F2.N_EN
    h += '#define ARENA_X %d\n#define START_X %d\n' % (F1.ARENA_X, 48)
    h += '#define BG2_BASE 0x%04X\n' % stage_info['']['bg2_base']
    for a in AREA_SFX:
        h += '#define BG2_BASE%s 0x%04X\n' % (a.upper(), stage_info[a]['bg2_base'])
    h += '#define T2_TW0 %d\n#define T2_TW1 %d\n#define T2_SHELL %d\n#define T2_THURT %d\n' % (256 + 128, 256 + 132, 256 + 136, 256 + 192)
    h += '#define F_TF0 100\n#define N_TF %d\n' % len(tframes_)
    h += '#define T2_CHEST0 %d\n#define T2_CHEST1 %d\n#define T2_BALL %d\n' % (256 + 196, 256 + 200, 256 + 142)
    for n in F6.SKIBIDI_ORDER:
        h += '#define F_%s %d\n' % (n, F6.SKIBIDI_UNIQ.index(F6.SKIBIDI_SAME.get(n, n)))
    for i, n in enumerate(F7.S7_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(F5.TREX_ORDER + []):
        h += '#define F_%s %d\n' % (n, i)
    h += 'static const short rock_x[] = {%s};\n#define N_ROCKS %d\n' % (', '.join(str(x) for x in F5.ROCKS), len(F5.ROCKS))
    for i, n in enumerate(F5.TRIKE_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(F4.SHIN_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(F8.VP_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(F8.VX_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(F8.MAE_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    h += '#define T8_FIST %d\n#define T8_CUBE %d\n#define T8_SLIP %d\n#define T8_DAD %d\n#define T8_TIP %d\n#define T8_BODY %d\n#define T8_BASE %d\n' % (256 + 12, 256 + 76, 256 + 140, 256 + 192, 256 + 136, 256 + 200, 256 + 204)
    for i, n in enumerate(F3.BLUEY_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(ET_ORDER + F2.B67_EXTRA):
        h += '#define F_%s %d\n' % (n, i)
    for i, n in enumerate(ET_INTRO):
        h += '#define F_%s %d\n' % (n, len(ET_ORDER) + i)
    for i, n in enumerate(F1.VZ_ORDER + F1.VZK_ORDER):
        h += '#define F_%s %d\n' % (n, i)
    h += '#define N_VZ %d\n' % len(F1.VZ_ORDER)
    for i, n in enumerate(dorder):
        h += '#define F_%s %d\n' % (n, i)
    for k, v in OBJ.items():
        h += '#define T_%s %d\n' % (k, v)
    for i, (k, _) in enumerate(texts):
        h += '#define %s %d\n' % (k, i)
    h += '#define HUD_BAR %d\n#define HUD_VBAR %d\n' % (bar0, vbar0)
    h += '#define DLG_N %d\n' % len(DL.SCRIPT)
    rects = rects + [(110, 96, 146, 132)]          # 7o: o rosto do oDantz (abre o menu)
    h += 'static const short sel_rect[] = {%s};\n' % ', '.join(str(v) for r in rects for v in r)
    gl = [0] * 128                                # texto em tempo de execucao: ASCII -> glifo da fonte
    for c in range(32, 127):
        ch = chr(c).upper()
        ch = {'{': 'Ç', '}': 'Õ', '|': 'Ó', '~': 'Ã', '^': 'Ê', '`': 'É', '@': 'Ú', '#': 'Í', '$': 'Á', '&': 'Â'}.get(ch, ch)
        gl[c] = B.GLYPH_IDX.get(ch, 0)
    h += 'static const unsigned char asc2gl[128] = {%s};\n' % ', '.join(str(v) for v in gl)
    h += 'static const unsigned char dlg_port[] = {%s};\n' % ', '.join(str(DL.PORTRAITS.index(p[0])) for p in DL.SCRIPT)
    ng = np_ = 0
    for k, m, por, _, _ in DL.SAY:
        if m == 'g':
            h += '#define SAY_%s %d\n' % (k, ng); ng += 1
        else:
            h += '#define SAYP_%s %d\n' % (k, np_); np_ += 1
    h += 'static const unsigned char say_port[] = {%s};\n' % ', '.join(str(DL.PORTRAITS.index(x[2])) for x in DL.SAY if x[1] == 'g')
    h += 'static const unsigned char sayp_port[] = {%s};\n' % ', '.join(str(DL.PORTRAITS.index(x[2])) for x in DL.SAY if x[1] == 'p')
    h += 'static const unsigned char dlg_dpose[] = {%s};\n' % ', '.join('F_' + p[3] for p in DL.SCRIPT)
    h += 'static const unsigned char dlg_vpose[] = {%s};\n' % ', '.join('F_' + p[4] for p in DL.SCRIPT)
    h += '#define GL_X 1\n#define GL_0 2\n#define MSG_T0 %d\n' % msg0
    h += 'static const unsigned char msg_w[] = {%s};\n' % ', '.join(str(w) for w in msg_ws)
    h += '\n#endif\n'
    os.makedirs('src', exist_ok=True)
    open('src/gen.h', 'w', newline='\n').write(h)

    # ------------------------------------------------------------------ previas
    def render(idx, cpal, pals):
        hh, ww = idx.shape
        out = np.zeros((hh, ww, 4), np.uint8)
        for ty in range(hh // 8):
            for tx in range(ww // 8):
                p = pals.get(int(cpal[ty, tx]))
                if p is None:
                    continue
                blk = idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8]
                for y in range(8):
                    for x in range(8):
                        v = blk[y, x]
                        if v:
                            out[ty * 8 + y, tx * 8 + x] = tuple(p[v]) + (255,)
        return Image.fromarray(out)
    sky = render(sidx, scpal, {4 + k: [(0, 0, 0)] + spals[k] for k in range(4)})
    sky.convert('RGB').resize((sky.width * 2, sky.height * 2), Image.NEAREST).save(os.path.join(PREV, 'skyline.png'))
    lvl = render(lidx, lcpal, {1 + k: [(0, 0, 0)] + lpals[k] for k in range(3)})
    dimg = R.to_rgba(dframes['IDLE0'], np.array(dpal))
    for i, cam in enumerate((0, 420, 760, 1160, 1536)):
        scr = Image.new('RGB', (256, 224))
        o = (cam * 9) >> 7
        scr.paste(sky, (-o, 0))
        scr.paste(sky, (256 - o, 0))
        part = lvl.crop((cam, 0, cam + 256, 224))
        scr.paste(part, (0, 0), part)
        scr.paste(dimg, (90, F1.GROUND - 48), dimg)
        scr.resize((512, 448), Image.NEAREST).save(os.path.join(PREV, 'stage_%d.png' % i))
    pp = Image.new('RGB', (256 * 4 + 12, 192))
    for i, im in enumerate(prev_pics):
        pp.paste(im, (i * 260, 0))
    pp.resize((pp.width * 2, pp.height * 2), Image.NEAREST).save(os.path.join(PREV, 'pictures.png'))
    sp = Image.new('RGB', (128, 128), (120, 80, 140))
    for ty in range(16):
        for tx in range(16):
            p = obj_pals[which[ty, tx]] if which[ty, tx] >= 0 else None
            if not p:
                continue
            for y in range(8):
                for x in range(8):
                    v = sheet[ty * 8 + y, tx * 8 + x]
                    if v:
                        sp.putpixel((tx * 8 + x, ty * 8 + y), tuple(p[v - 1]))
    sp.resize((128 * 5, 128 * 5), Image.NEAREST).save(os.path.join(PREV, 'objs.png'))
    sp2 = Image.new('RGB', (128, 128), (120, 80, 140))
    for ty in range(16):
        for tx in range(16):
            p = obj_pals[which2[ty, tx]] if which2[ty, tx] >= 0 else None
            if not p:
                continue
            for y in range(8):
                for x in range(8):
                    v = sheet2[ty * 8 + y, tx * 8 + x]
                    if v:
                        sp2.putpixel((tx * 8 + x, ty * 8 + y), tuple(p[v - 1]))
    sp2.resize((128 * 5, 128 * 5), Image.NEAREST).save(os.path.join(PREV, 'objs2.png'))
    fr = Image.new('RGB', (52 * len(dorder) + 4, 56), (120, 80, 140))
    for i, n in enumerate(dorder):
        im = R.to_rgba(dframes[n], np.array(dpal))
        fr.paste(im, (4 + i * 52, 4), im)

    fr.resize((fr.width * 5, fr.height * 5), Image.NEAREST).save(os.path.join(PREV, 'dante.png'))
    print('ok: %d arquivos, %d bytes' % (len(FILES), sum(len(v) for v in FILES.values())))


if __name__ == '__main__':
    main()
