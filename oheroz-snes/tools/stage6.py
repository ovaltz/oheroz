"""Fase 6 (Minecraft) a partir das artes do usuario (ref/f6/).
Areas: superficie de blocos (M1), caverna com lava (M2), arena do Skibidi Gigante na caverna (MA) e a mina (ML, sala secreta)."""
from types import SimpleNamespace

import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import stage5 as K
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f6/'


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


# ------------------------------------------------------------- blocos 16x16 (folha blocos.jpg)
BLOCK_BOX = {                       # folha blocos_r.jpg (blocos de frente, sem perspectiva)
    'grama': (272, 5, 462, 190), 'terra': (490, 5, 674, 190), 'pedra': (702, 5, 886, 190), 'cobble': (914, 5, 1104, 190),
    'tabua': (272, 200, 462, 379), 'tronco': (490, 200, 674, 379), 'folhas': (702, 200, 886, 379), 'areia': (914, 200, 1104, 379),
    'ouro': (272, 395, 462, 574), 'diamante': (490, 395, 674, 574), 'carvao': (702, 395, 886, 574), 'obsidiana': (914, 395, 1104, 574),
    'lava': (272, 584, 462, 768), 'vidro': (490, 590, 674, 768), 'caixote': (702, 584, 886, 768), 'tijolo': (914, 584, 1104, 768),
}
_blk = {}


def block(name, n=16):
    if (name, n) not in _blk:
        a = load('blocos_r')
        x0, y0, x1, y1 = BLOCK_BOX[name]
        c = a[y0 + 6:y1 - 6, x0 + 6:x1 - 6]
        _blk[(name, n)] = np.array(Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((n, n), Image.BOX)).astype(np.float32)
    return _blk[(name, n)]


def ground_strip(kind):
    """Chao de blocos (56 px): superficie = grama, terra, terra, pedra; caverna = pedra, cobble, obsidiana."""
    h = LH - WALK_TOP
    rows = ['grama', 'terra', 'terra', 'pedra'] if kind == 'sup' else ['pedra', 'cobble', 'obsidiana', 'obsidiana']
    st = np.zeros((h, 64, 3), np.float32)
    for r, nm in enumerate(rows):
        y = r * 16
        for x in range(0, 64, 16):
            b = block('carvao' if (kind == 'cav' and r == 1 and x == 32) else ('ouro' if (kind == 'cav' and r == 2 and x == 16) else nm))
            hh = min(16, h - y)
            st[y:y + hh, x:x + 16] = b[:hh]
    return st


# ------------------------------------------------------------- objetos
PROPS = {
    'casa':       ('estruturas_r', (20, 335, 405, 642), 80, True),     # folhas de frente, base reta
    'torre':      ('estruturas_r', (433, 83, 668, 642), 128, False),
    'mina':       ('estruturas_r', (705, 315, 1081, 642), 72, True),   # porta da sala secreta
    'portal':     ('estruturas_r', (1109, 361, 1345, 642), 72, False),
    'carvalho':   ('arvores', (17, 227, 338, 748), 88, False),
    'pinheiro':   ('arvores', (321, 26, 647, 748), 112, False),
    'betula':     ('arvores', (614, 78, 883, 748), 96, False),
    'arbusto':    ('arvores', (826, 571, 1123, 748), 24, False),
    'samambaia':  ('arvores', (1141, 525, 1358, 748), 24, False),
    'caixas':     ('props_r', (37, 318, 221, 597), 40, False),
    'carrinho':   ('props_r', (238, 361, 479, 597), 28, False),
    'fornalha':   ('props_r', (490, 295, 731, 597), 40, False),
    'mesa':       ('props_r', (743, 421, 992, 597), 22, False),
    'lampiao':    ('props_r', (1219, 223, 1339, 597), 72, False),
    'corrente':   ('silh_a', (511, 0, 676, 673), 88, False),
    'estalactite': ('silh_a', (683, 0, 1324, 507), 56, False),
    'escora':     ('silh_a', (912, 364, 1358, 748), 72, False),
}
WALLS = {'casa', 'torre', 'mina', 'portal', 'carvalho', 'pinheiro', 'betula', 'lampiao', 'escora'}
SOLID_TOP = {'caixas', 'fornalha', 'mesa'}
HANG = {'corrente', 'estalactite'}
_cache = {}


TREES = {'carvalho', 'pinheiro', 'betula', 'arbusto', 'samambaia'}     # caixas se sobrepoem: separa pela forma
OWN = TREES | {'estalactite', 'escora'}     # a caixa da estalactite pegava a trave da escora (pedaco solto no teto)


def prop_img(name):
    if name not in _cache:
        sheet, box, h, fill = PROPS[name]
        rgb, al = K_clean(D + sheet + '.jpg', box, own=name in OWN)
        if name == 'estalactite':                # a trave da escora encosta nas pontas: sai pela regiao
            al = al.copy()
            al[360 - box[1]:, 900 - box[0]:] = 0
        if fill:
            al = ndi.binary_fill_holes(al > 0).astype(np.float32)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.rgba_scaled(rgb, al, w, h)
    return _cache[name]


def K_clean(path, box, own=False):
    """own: so a arvore da caixa, inteira (as caixas pegavam a ponta da arvore vizinha e cortavam a propria)."""
    rgb, al, _ = SH.cut_clip(path, [box], own=own)[0]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    bad = (r > 140) & (b > 140) & (g < 0.55 * np.minimum(r, b))
    # o filtro de verde vivo so vale em folha de fundo verde: as folhas de ref/f6 sao magenta, e ele furava as folhas
    # das arvores e a grama (buracos no carvalho, no pinheiro e na betula)
    a = np.array(Image.open(path).convert('RGB'))
    if a[:6, :, 1].mean() > 150 and a[:6, :, 0].mean() < 120:
        bad |= (g > 170) & (r < 120) & (b < 120)
    return rgb, al * ~ndi.binary_dilation(bad, iterations=1)


def stack(blocks):
    """Pilha de blocos (lista de nomes de baixo para cima): plataforma solida."""
    h = 16 * len(blocks)
    c = np.zeros((h, 32, 3), np.float32)
    for i, nm in enumerate(blocks):
        y = h - 16 * (i + 1)
        c[y:y + 16, 0:16] = block(nm)
        c[y:y + 16, 16:32] = block(nm)
    return c, np.ones((h, 32), bool)


STACKS = {'bloco': ['grama'], 'pilha2': ['tabua', 'tabua'], 'pilha3': ['pedra', 'cobble', 'tabua'], 'pilhad': ['pedra', 'diamante'],
          'pilhao': ['cobble', 'ouro', 'cobble']}


def compose(layout, kind, lava=()):
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground_strip(kind)
    gw = g.shape[1]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    for px in lava:                                           # poca de lava: queima e joga para cima
        for x in range(px, px + 80, 16):
            for y in range(WALK_TOP, WALK_TOP + 32, 16):
                rgb[y:y + 16, x:x + 16] = block('lava')
        for cx in range((px + 8) // 16, (px + 72) // 16):
            coll[GROUND // 16, cx] = 9                        # solido + lava (bit 8)
    for name, x in layout:
        x -= x % 8
        if name in STACKS:
            c, a = stack(STACKS[name])
        else:
            c, a = prop_img(name)
        h, w = a.shape
        w = min(w, LW - x)
        c, a = c[:, :w], a[:, :w]
        if name in HANG:
            y0 = 0
        else:
            base = WALK_TOP if name in WALLS else GROUND
            if name in STACKS:
                base = GROUND
            y0 = base - h
        sl = (slice(y0, y0 + h), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
        if name in SOLID_TOP or name in STACKS:
            cols = np.nonzero(a.any(axis=0))[0]
            for cx in range((x + cols.min() + 2) // 16, (x + cols.max() - 2) // 16 + 1):
                coll[max(0, (y0 + 4) // 16), cx] = 2
    return rgb, al, coll


def level(layout, kind, lava=()):
    rgb, al, coll = compose(layout, kind, lava)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundos (BG2)
def _pic(name, img_rows, crop_w=1376, x0=0, y0=None):
    im = Image.open(D + name + '.jpg').convert('RGB')
    th = img_rows * 8
    crop_h = round(crop_w * th / 256.0)
    if y0 is None:
        y0 = im.height - crop_h
    im = im.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((256, th), Image.BOX)
    return np.array(im).astype(np.float32)


def _sky(pic, sky_name=None, flat=None, wrap=False):
    H = SKY_ROWS * 8
    th = pic.shape[0]
    if sky_name:
        sky = np.array(Image.open(D + sky_name + '.jpg').convert('RGB').resize((256, H), Image.BOX)).astype(np.float32)
    else:                                        # caverna: o teto repete as 4 linhas de tiles de cima da arte
        sky = np.zeros((H, 256, 3), np.float32)
        sky[:] = flat
        y = H - th
        k = 0
        while y > 0:                             # espelhado a cada repeticao: sem a emenda reta entre as faixas
            n = min(32, y)
            blk = pic[:32] if k % 2 else pic[:32][::-1]
            sky[y - n:y] = blk[32 - n:32]
            y -= n
            k += 1
    r, g, b = pic[..., 0], pic[..., 1], pic[..., 2]
    green = ndi.binary_dilation((g > 170) & (r < 120) & (b < 120), iterations=1)
    out = sky.copy()
    top = H - th
    out[top:] = np.where(green[..., None], sky[top:], pic)
    mask = np.zeros((H, 256), bool)
    mask[:top] = sky_name is not None
    mask[top:] = green
    for ty in range(SKY_ROWS):
        rows = slice(ty * 8, ty * 8 + 8)
        m = mask[rows]
        if m.any():
            band = out[rows]
            band[m] = band[m].mean(axis=0)
            out[rows] = band
    if wrap:                                     # area que rola (arena e sala ficam paradas)
        out = F.wrap_sky(out)
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def build_sky():
    """Paisagem de blocos (fundo_a) com o ceu azul de nuvens."""
    return _sky(_pic('fundo_a', 12, y0=230), 'ceu', wrap=True)


def cave_sky():
    return _sky(_pic('caverna_a', 14, crop_w=1200, x0=80), flat=(18, 14, 24), wrap=True)


def arena_sky():
    return _sky(_pic('caverna_b', 16, crop_w=1100, x0=140), flat=(20, 12, 16))


def room_sky():
    """Dentro da mina: caverna escura."""
    return _sky(_pic('caverna_a', 12, crop_w=900, x0=240), flat=(10, 8, 14))


# ------------------------------------------------------------- areas
ARENA_X = LW - 256
MINA_X = 1180                     # entrada da mina (sala secreta) na area M1

LAYOUT_M1 = [
    ('carvalho', 0), ('arbusto', 96), ('casa', 140), ('pilha2', 256), ('samambaia', 300), ('pinheiro', 340),
    ('caixas', 470), ('torre', 560), ('pilha3', 680), ('betula', 740), ('arbusto', 840), ('bloco', 900), ('pilhad', 960),
    ('carvalho', 1010), ('mina', MINA_X), ('samambaia', 1290), ('pinheiro', 1340), ('pilha2', 1470), ('arbusto', 1520),
    ('betula', 1600), ('pilhao', 1720),
]
ENEMIES_M1 = [(330, 260, 440, 0), (520, 470, 560, 1), (780, 720, 880, 0), (1060, 1000, 1150, 1),
              (1360, 1320, 1420, 0), (1440, 1380, 1500, 1), (1560, 1500, 1620, 0), (1690, 1640, 1740, 1)]

LAVA_M2 = (360, 820, 1300)
LAYOUT_M2 = [
    ('estalactite', 0), ('lampiao', 120), ('carrinho', 200), ('escora', 260), ('corrente', 470), ('pilha3', 520),
    ('fornalha', 600), ('estalactite', 680), ('mesa', 760), ('lampiao', 940), ('pilhao', 1000), ('escora', 1080),
    ('corrente', 1200), ('carrinho', 1420), ('estalactite', 1500), ('pilhad', 1600), ('lampiao', 1680),
]
ENEMIES_M2 = [(250, 200, 330, 0), (560, 520, 620, 1), (680, 620, 760, 0), (1030, 990, 1090, 1),
              (1150, 1100, 1250, 0), (1450, 1400, 1520, 1), (1600, 1540, 1660, 0), (1720, 1680, 1750, 1)]

LAYOUT_MA = [('portal', ARENA_X - 70), ('lampiao', LW - 30)]


def area(build_level, sky, enemies, onescreen=0):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=True)


AREA_M1 = area(lambda: level(LAYOUT_M1, 'sup'), build_sky, ENEMIES_M1)
AREA_M2 = area(lambda: level(LAYOUT_M2, 'cav', LAVA_M2), cave_sky, ENEMIES_M2)
AREA_MA = area(lambda: level(LAYOUT_MA, 'cav'), arena_sky, [])


def room_level():
    rgb, al, coll = compose([('carrinho', ARENA_X + 20), ('escora', ARENA_X + 200), ('lampiao', ARENA_X + 100)], 'cav')
    coll[:, :ARENA_X // 16 - 1] = 1
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREA_ML = area(room_level, room_sky, [], onescreen=1)
AREAS = [('_6', AREA_M1), ('_6b', AREA_M2), ('_6q', AREA_MA), ('_6l', AREA_ML)]


# ------------------------------------------------------------- sprites
SKIBIDI_ORDER = ['SK_IDLE', 'SK_W0', 'SK_W1', 'SK_TONGUE', 'SK_LID', 'SK_JUMP', 'SK_HURT', 'SK_DEAD']
SKIBIDI_SRC = {'SK_IDLE': (40, 300, 500, 1070), 'SK_W0': (535, 400, 965, 1070), 'SK_W1': (40, 300, 500, 1070),
               'SK_TONGUE': (965, 380, 1400, 1070), 'SK_LID': (1400, 380, 1840, 1070), 'SK_JUMP': (1850, 330, 2240, 1070),
               'SK_HURT': (1400, 380, 1840, 1070), 'SK_DEAD': (2240, 550, 2752, 1075)}


SKIBIDI_SAME = {'SK_W1': 'SK_IDLE', 'SK_HURT': 'SK_LID'}          # quadros repetidos (nao gravados duas vezes)
SKIBIDI_UNIQ = [n for n in SKIBIDI_ORDER if n not in SKIBIDI_SAME]


def skibidi():
    """Skibidi Toilet Gigante: 30% maior que antes, quadros 96x96 (pes embaixo, centrado)."""
    specs = []
    base = None
    novo = 'ref/lote5/skibidi_lingua_tampa.png'          # lingua e tampa redesenhadas separadas (antes grudavam)
    for n in SKIBIDI_UNIQ:
        if n in ('SK_TONGUE', 'SK_LID') and os.path.exists(novo):
            box = (100, 110, 660, 760) if n == 'SK_TONGUE' else (840, 110, 1290, 760)
            rgb, al = _frames(novo, [box], own=True)[0]
            sc = base * 605.0 / 624.0                    # a tampa nova (624 px) com a altura da antiga (605 px)
        else:
            rgb, al = _frames(D + 'skibidi.jpg', [SKIBIDI_SRC[n]], own=True)[0]     # sem pedaco da pose vizinha
            if base is None:
                base = 81.0 / al.shape[0]
            sc = base
        sc = min(sc, 95.0 / al.shape[1], 95.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 96, 96, 'foot'))
    return F.sprite_set(specs)


def _frames(path, boxes, own=False):
    out = []
    for rgb, al, _ in SH.cut_clip(path, boxes, own=own):
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        bad = ((r > 100) & (b > 100) & (g < 0.62 * np.minimum(r, b))) | ((g > 150) & (g > r + 50) & (g > b + 50))
        al = al * ~ndi.binary_dilation(bad, iterations=1)
        lab, n = ndi.label(al > 0)
        if n > 1:
            sz = ndi.sum(al > 0, lab, range(1, n + 1))
            for i in range(n):
                xs = np.nonzero((lab == i + 1).any(axis=0))[0]
                if (xs.min() <= 1 or xs.max() >= al.shape[1] - 2) and sz[i] < 0.25 * sz.max():
                    al[lab == i + 1] = 0
        out.append((rgb, al))
    return out


SKEL_BOX = [(150, 450, 520, 1075), (545, 450, 960, 1070), (975, 450, 1390, 1070)]
BOMB_BOX = None


SPIDER_BOX = [(19, 336, 273, 494), (292, 325, 537, 494), (569, 325, 799, 491), (824, 241, 1114, 491), (1121, 325, 1355, 483)]


def skeleton_and_bomb(big='bomba'):
    """Paleta 1: inimigo grande (64x64, lugar do tubarao) nas cores 1-7, esqueleto (32x48, lugar do minion) nas 8-15.
    big = 'bomba' (superficie) ou 'aranha' (caverna, folha aranha_b.jpg)."""
    if big == 'aranha':
        b = _frames(D + 'aranha_b.jpg', SPIDER_BOX)
        sb = 30.0 / b[0][1].shape[1]                 # aranha: 30 px de largura (metade, pedido 17/10)
        bpal, bfr = F.sprite_set([('SH_W0', b[1], sb, 64, 64, 'foot'), ('SH_W1', b[2], sb, 64, 64, 'foot')], ncol=7)
    else:
        a = np.array(Image.open(D + 'bomba.jpg').convert('RGB'))
        comps = _bomb_boxes(a)
        b = _frames(D + 'bomba.jpg', comps)
        sb = 40.0 / b[0][1].shape[0]
        bpal, bfr = F.sprite_set([('SH_W0', b[1], sb, 64, 64, 'foot'), ('SH_W1', b[2], sb, 64, 64, 'foot')], ncol=7)
    s = _frames(D + 'esqueleto.jpg', SKEL_BOX)
    ss = 46.0 / s[0][1].shape[0]
    spal, sfr = F.sprite_set([('M_W0', s[1], ss, 32, 48, 'head'), ('M_W1', s[2], ss, 32, 48, 'head'),
                              ('M_HURT', s[0], ss, 32, 48, 'head')], ncol=8)
    out = dict(bfr)
    for k, f in sfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(bpal) + list(spal), out


def _bomb_boxes(a):
    r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
    fg = ~((g > 170) & (r < 120) & (b < 120))
    fg = ndi.binary_opening(fg, iterations=2)
    lab, n = ndi.label(ndi.binary_dilation(fg, iterations=4))
    boxes = []
    for sl in ndi.find_objects(lab):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if h * w > 20000:
            boxes.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    boxes.sort()
    return boxes[:6]
