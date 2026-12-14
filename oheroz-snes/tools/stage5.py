"""Fase 5 (Parque dos Dinossauros) a partir das artes do usuario (ref/f5/).
Areas: entrada do parque (K1), trilha do triciclo com rolagem automatica (K2), arena do T-Rex na beira do lago (KA)
e a tenda da exposicao de dinossauros (KL, sala secreta). Mesmo esquema da Praia (stage3.py)."""
from types import SimpleNamespace

import os

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import stage3 as P
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f5/'


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


# ------------------------------------------------------------- objetos: (folha, caixa, altura no jogo, fecha buracos)
PROPS = {
    'coreto':     ('predios_c', (18, 10, 381, 439), 92, False),
    'lanchonete': ('predios_c', (388, 183, 670, 432), 64, True),
    'arco':       ('predios_c', (690, 95, 1021, 432), 88, False),
    'tenda':      ('predios_c', (1030, 118, 1370, 431), 84, False),      # porta da sala secreta
    'mureta':     ('predios_c', (10, 527, 470, 744), 40, False),
    'grade':      ('predios_c', (472, 546, 934, 744), 40, False),
    'muro':       ('predios_c', (945, 487, 1363, 744), 56, False),
    'banco':      ('props_a', (35, 115, 418, 345), 28, False),
    'pipoca':     ('props_a', (439, 253, 705, 667), 48, False),
    'arvore':     ('props_a', (702, 192, 947, 670), 48, False),
    'cisne':      ('props_a', (18, 396, 432, 675), 40, False),
    'piquenique': ('props_a', (921, 425, 1144, 673), 28, False),
    'tricera':    ('props_a', (1150, 381, 1374, 673), 40, False),
    'lixo':       ('props_d', (89, 58, 306, 366), 30, False),
    'bebedouro':  ('props_d', (402, 52, 656, 358), 32, False),
    'fossil':     ('props_d', (717, 130, 1008, 349), 24, False),
    'flores':     ('props_d', (55, 459, 326, 691), 20, False),
    'placa':      ('props_d', (392, 419, 667, 706), 32, False),
    'pegada':     ('props_d', (1072, 430, 1332, 713), 24, False),
    'ipe':        ('silh_a', (12, 11, 650, 754), 104, False),
    'poste':      ('silh_a', (677, 142, 854, 754), 80, False),
    'mato':       ('silh_a', (821, 336, 1364, 754), 40, False),
    'pedra':      ('pedras', (86, 600, 413, 941), 28, False),      # obstaculo da trilha (pular com o triciclo)
    'pedra2':     ('pedras', (917, 600, 1244, 941), 28, False),
}
WALLS = {'coreto', 'lanchonete', 'arco', 'tenda', 'mureta', 'grade', 'muro', 'ipe', 'poste'}
SOLID_TOP = {'banco', 'piquenique', 'lixo', 'bebedouro', 'tricera', 'placa'}
FREE = {'coreto', 'lanchonete', 'arco', 'tenda', 'ipe', 'poste'}    # pisam no meio-fio (linha dos pes), nao atras dele
_cache = {}


def prop_img(name):
    if name not in _cache:
        sheet, box, h, fill = PROPS[name]
        # silh_a: as caixas se sobrepoem (mato x poste); own tira o pedaco do vizinho e o corte reto do mato
        rgb, al, _ = SH.cut_clip(D + sheet + '.jpg', [box], own=sheet == 'silh_a')[0]
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mag = (r > 140) & (b > 140) & (g < 0.55 * np.minimum(r, b))      # borda magenta do fundo
        al = al * ~ndi.binary_dilation(mag, iterations=1)
        if fill:
            al = ndi.binary_fill_holes(al > 0).astype(np.float32)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.trim_bottom(*F.rgba_scaled(rgb, al, w, h))
    return _cache[name]


# ------------------------------------------------------------- chao
def _strip(a, h, width):
    return np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((width, h), Image.BOX)).astype(np.float32)


def chao_strip():
    """Meio-fio de pedra + caminho de terra batida + grama com flores (chao_a)."""
    a = load('chao_a')[60:560, 10:1366]
    h = LH - WALK_TOP
    w = round(144 * a.shape[0] / h)
    return P.seamless(_strip(a[:, :w], h, 144), blend=16)


LAKE_W = 168


def lago_img(w=LAKE_W):
    """Buraco de agua do lago: o Dante anda devagar. Arte nova (ref/lote5/lago_parque.png): bacia com barrancos;
    o magenta acima da agua fica transparente (aparece o fundo, como um buraco no chao)."""
    if os.path.exists('ref/lote5/lago_parque.png'):
        # so a bacia (meia elipse sob a agua) entra; em volta fica o chao do parque e acima da agua abre um buraco
        a = np.array(Image.open('ref/lote5/lago_parque.png').convert('RGB')).astype(np.float32)[236:536, 370:1030]
        h0, w0 = a.shape[:2]
        yy, xx = np.mgrid[0:h0, 0:w0]
        bowl = ((xx - w0 / 2.0) / (w0 / 2.0)) ** 2 + (yy / float(h0)) ** 2 <= 1.0
        hole = (a[..., 0] > 180) & (a[..., 2] > 180) & (a[..., 1] < 90)
        H = LH - WALK_TOP
        bw = round(w0 * H / float(h0))
        c, al = F.rgba_scaled(a, (bowl & ~hole).astype(np.float32), bw, H)
        _, hl = F.rgba_scaled(a, hole.astype(np.float32), bw, H)
        ox = (w - bw) // 2                       # bacia no meio do buraco de w px
        C = np.zeros((H, w, 3), np.float32)
        A = np.zeros((H, w), bool)
        HL = np.zeros((H, w), bool)
        C[:, ox:ox + bw], A[:, ox:ox + bw], HL[:, ox:ox + bw] = c, al > 0, hl > 0
        return C, A, HL
    a = load('lago_a')[250:700, 0:1376]
    al = np.ones(a.shape[:2], np.float32)
    al[a.sum(axis=2) < 20] = 0
    return F.rgba_scaled(a, al, w, LH - WALK_TOP)


def compose(layout, ground=chao_strip, pits=()):
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground()
    gw = g.shape[1]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    for px in pits:
        lk = lago_img()
        c, a = lk[0], lk[1]
        w = min(a.shape[1], LW - px)
        sl = (slice(WALK_TOP, LH), slice(px, px + w))
        rgb[sl] = np.where(a[:, :w, None], c[:, :w], rgb[sl])
        if len(lk) > 2:                                     # acima da agua nao ha chao: aparece o fundo
            al[sl] &= ~lk[2][:, :w]
        for cx in range((px + 40) // 16, (px + w - 40) // 16 + 1):
            coll[GROUND // 16, cx] = 5                      # solido + agua (bit 4)
    for name, x in layout:
        x -= x % 8
        c, a = prop_img(name)
        h, w = a.shape
        w = min(w, LW - x)
        c, a = c[:, :w], a[:, :w]
        base = WALK_TOP if name in WALLS and name not in FREE else GROUND
        y0 = base - h
        sl = (slice(y0, base), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
        if name in SOLID_TOP:
            cols = np.nonzero(a.any(axis=0))[0]
            for cx in range((x + cols.min() + 4) // 16, (x + cols.max() - 4) // 16 + 1):
                coll[(y0 + 4) // 16, cx] = 2
    return rgb, al, coll


def level(layout, pits=()):
    rgb, al, coll = compose(layout, chao_strip, pits)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundo (BG2)
def _park_pic(name, img_rows, crop_w=1376, x0=0, y0=None):
    """Fundo do parque sem a faixa verde do ceu, em 256 x img_rows*8 (o ceu verde vira o ceu de fim de tarde)."""
    im = Image.open(D + name + '.jpg').convert('RGB')
    a = np.array(im).astype(np.float32)
    th = img_rows * 8
    crop_h = round(crop_w * th / 256.0)
    if y0 is None:
        y0 = im.height - crop_h
    im = im.crop((x0, y0, x0 + crop_w, im.height)).resize((256, th), Image.BOX)
    return np.array(im).astype(np.float32)


def _sky_with(pic, wrap=False):
    H = SKY_ROWS * 8
    th = pic.shape[0]
    sky = np.array(Image.open(D + 'ceu_a.jpg').convert('RGB').resize((256, H), Image.BOX)).astype(np.float32)
    r, g, b = pic[..., 0], pic[..., 1], pic[..., 2]
    green = ndi.binary_dilation((g > 170) & (r < 120) & (b < 120), iterations=1)
    out = sky.copy()
    top = H - th
    out[top:] = np.where(green[..., None], sky[top:], pic)
    # ceu liso por faixa (poucos tiles): cada linha de tiles so de ceu vira a media
    mask = np.zeros((H, 256), bool)
    mask[:top] = True
    mask[top:] = green
    for ty in range(SKY_ROWS):
        rows = slice(ty * 8, ty * 8 + 8)
        m = mask[rows]
        if m.any():
            band = out[rows]
            band[m] = band[m].mean(axis=0)
            out[rows] = band
    if wrap:                                     # area que rola (a arena fica parada)
        out = F.wrap_sky(out)
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def build_sky():
    return _sky_with(_park_pic('fundo_a', 12, y0=170), wrap=True)


def arena_sky():
    """Lago com o morro e os predios (fundo_b), parado na luta com o T-Rex."""
    return _sky_with(_park_pic('fundo_b', SKY_ROWS, crop_w=1100, x0=140))   # a arte enche a tela toda (antes 15 linhas + ceu liso)


def room_sky():
    """Dentro da tenda da exposicao: lona escura listrada."""
    H = SKY_ROWS * 8
    out = np.zeros((H, 256, 3), np.float32)
    for x in range(256):
        stripe = (x // 32) % 2
        base = np.array((96, 58, 40)) if stripe else np.array((140, 92, 52))
        out[:, x] = base
    for y in range(H):
        out[y] *= 0.35 + 0.65 * (y / float(H))
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


# ------------------------------------------------------------- areas
ARENA_X = LW - 256
TENDA_X = 1240                     # tenda "Exposicao de Dinossauros" (sala secreta) na area K1

PITS_K1 = (560,)
LAYOUT_K1 = [
    ('arco', 0), ('flores', 104), ('banco', 136), ('ipe', 196), ('lixo', 330), ('poste', 380), ('pipoca', 420),
    ('coreto', 800), ('flores', 920), ('banco', 960), ('lanchonete', 1090), ('poste', 1200),
    ('tenda', TENDA_X), ('fossil', 1360), ('pegada', 1420), ('ipe', 1460), ('bebedouro', 1680),
]
ENEMIES_K1 = [(330, 260, 440, 1), (500, 440, 560, 1), (760, 700, 880, 1), (1000, 940, 1060, 1),
              (1150, 1080, 1220, 1), (1400, 1340, 1460, 1), (1560, 1500, 1620, 1), (1700, 1640, 1740, 1)]

ROCKS = [432, 672, 912, 1104, 1296, 1488]  # pedras no caminho do triciclo (x alinhado em 8)
LAYOUT_K2 = [                       # trilha do triciclo: cenario + pedras (os raptors e pterodatilos vem por codigo)
    ('mato', 0), ('ipe', 160), ('poste', 380), ('mureta', 520), ('tricera', 760), ('ipe', 820), ('grade', 960),
    ('poste', 1180), ('mato', 1220), ('ipe', 1340), ('mureta', 1560), ('poste', 1700),
] + [('pedra' if i % 2 == 0 else 'pedra2', x) for i, x in enumerate(ROCKS)]
LAYOUT_KA = [('ipe', ARENA_X - 120), ('cisne', ARENA_X + 30), ('poste', LW - 40)]


def area(build_level, sky, enemies, onescreen=0):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=True)


AREA_K1 = area(lambda: level(LAYOUT_K1, PITS_K1), build_sky, ENEMIES_K1)


def lago_mask(pits=PITS_K1):
    """Prioridade alta nos tiles da bacia nova do lago (agua e barranco), da linha 176 para baixo: a agua comeca
    em y=172 e o Dante afunda 18 px. O water_mask da Praia (margem de 48 px de um buraco de 224) cobria so 72 px
    no meio do lago de 168 e as pernas apareciam nas pontas da agua."""
    m = np.zeros((LH // 8, LW // 8), bool)
    a = lago_img()[1]
    for px in pits:
        for ty in range(GROUND // 8, LH // 8):
            for tx in range(LAKE_W // 8):
                if a[ty * 8 - WALK_TOP:ty * 8 - WALK_TOP + 8, tx * 8:tx * 8 + 8].any():
                    m[ty, (px - px % 8) // 8 + tx] = True
    return m


AREA_K1.prio_mask = lago_mask
AREA_K2 = area(lambda: level(LAYOUT_K2), build_sky, [])
AREA_KA = area(lambda: level(LAYOUT_KA), arena_sky, [])


def room_level():
    rgb, al, coll = compose([('tricera', ARENA_X + 20), ('fossil', ARENA_X + 90), ('pegada', ARENA_X + 220)])
    coll[:, :ARENA_X // 16 - 1] = 1
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREA_KL = area(room_level, room_sky, [], onescreen=1)
AREAS = [('_5', AREA_K1), ('_5b', AREA_K2), ('_5q', AREA_KA), ('_5l', AREA_KL)]


# ------------------------------------------------------------- sprites
def frames_box(sheet, boxes, own=False):
    """Recortes por caixa sem a borda magenta do fundo.
    own: poses grudadas (rabo e asa da vizinha), separa pelo contato (SH.cut_clip own)."""
    out = []
    for rgb, al, _ in SH.cut_clip(D + sheet + '.jpg', boxes, own=own):
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        mag = (r > 100) & (b > 100) & (g < 0.62 * np.minimum(r, b))
        al = al * ~ndi.binary_dilation(mag, iterations=1)
        lab, n = ndi.label(al > 0)                        # pedacos da pose vizinha encostados na borda da caixa
        if n > 1:
            sz = ndi.sum(al > 0, lab, range(1, n + 1))
            big = sz.max()
            for i in range(n):
                ys, xs = np.nonzero(lab == i + 1)
                edge = xs.min() <= 1 or xs.max() >= al.shape[1] - 2
                if edge and sz[i] < 0.25 * big:
                    al[lab == i + 1] = 0
        out.append((rgb, al))
    return out


TRIKE_ORDER = ['TK_R0', 'TK_R1', 'TK_R2', 'TK_JUMP', 'TK_SHOOT', 'TK_HURT']
TRIKE_BOX = [(9, 229, 257, 535), (241, 223, 472, 535), (466, 223, 696, 535), (660, 130, 911, 452),
             (912, 210, 1140, 538), (1136, 210, 1371, 538)]


def trike():
    """Dante no triciclo de guerra: 6 quadros 64x64 (vao para o lugar do chefe por DMA, paleta 2)."""
    f = frames_box('triciclo_b', TRIKE_BOX)
    sc = 60.0 / f[0][1].shape[0]
    specs = [(n, f[i], sc, 64, 64, 'foot') for i, n in enumerate(TRIKE_ORDER)]
    return F.sprite_set(specs)


def raptor_placeholder():
    """Ate chegar a arte dos raptors: o tubarao da Praia no lugar (2 quadros 64x64)."""
    return P.crab_and_shark()


TREX_ORDER = ['TR_IDLE', 'TR_W0', 'TR_W1', 'TR_ROAR', 'TR_RUN', 'TR_TAIL', 'TR_JUMP', 'TR_BITE', 'TR_HURT', 'TR_DEAD']
TREX_SRC = {   # (folha, caixa [, areas a ignorar])
    'TR_IDLE': ('trex_a', (19, 380, 545, 1060)), 'TR_W0': ('trex_a', (545, 490, 1100, 1060)),
    'TR_W1': ('trex_a', (1100, 490, 1640, 1060)), 'TR_ROAR': ('trex_a', (1640, 440, 2150, 1330, (2140, 540, 2160, 760))),
    'TR_HURT': ('trex_a', (2150, 540, 2710, 1340)),
    'TR_BITE': ('trex_b', (19, 380, 548, 1060)), 'TR_TAIL': ('trex_b', (513, 400, 1024, 1060)),
    'TR_JUMP': ('trex_b', (1024, 400, 1660, 1060)),
    'TR_RUN': ('trex_b', (1660, 500, 2290, 1060, (1660, 540, 1910, 730))),
    'TR_DEAD': ('trex_b', (2100, 740, 2745, 1060)),
}


def trex():
    """T-Rex (64x64) das folhas trex_a/trex_b do usuario (o chapeu voa no rugido e no machucado)."""
    specs = []
    base = None
    for n in TREX_ORDER:
        sheet, box = TREX_SRC[n]
        rgb, al = frames_box(sheet, [box], own=True)[0]
        if base is None:
            base = 60.0 / al.shape[0]
        sc = min(base, 63.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))
    return F.sprite_set(specs)


RAPTOR_BOX = [(20, 580, 508, 1040), (508, 580, 966, 1040), (966, 570, 1376, 1040), (1376, 580, 1804, 1040)]
PTERO_BOX = [(505, 560, 1075, 950), (1823, 540, 2310, 940)]


def raptor_ptero():
    """Paleta 1 do Parque: raptor (64x64, lugar do tubarao) nas cores 1-7, pterodatilo (64x32, lugar do minion) nas 8-15."""
    r = frames_box('raptor', RAPTOR_BOX, own=True)      # sem o rabo do raptor vizinho
    sc = 50.0 / r[0][1].shape[0]
    rpal, rfr = F.sprite_set([('SH_W0', r[1], sc, 64, 64, 'foot'), ('SH_W1', r[3], sc, 64, 64, 'foot')], ncol=7)
    p = frames_box('ptero', PTERO_BOX, own=True)
    sp = 30.0 / p[0][1].shape[0]
    ppal, pfr = F.sprite_set([('PT0', p[0], sp, 64, 32, 'center'), ('PT1', p[1], sp, 64, 32, 'center')], ncol=8)
    out = dict(rfr)
    for k, f in pfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(rpal) + list(ppal), out


def rock16(misc_pal):
    """Pedra 16x16 que o pterodatilo solta (paleta 3: cinzas e contorno)."""
    a = np.zeros((16, 16), np.uint8)
    yy, xx = np.mgrid[0:16, 0:16]
    d = np.hypot(xx - 7.5, (yy - 8.5) * 1.1)
    a[d <= 7.2] = 12
    a[d <= 6.2] = 15
    a[(d <= 6.2) & (np.hypot(xx - 5, yy - 6) < 2.5)] = 1
    a[(d <= 6.2) & (xx + yy > 18)] = 12
    return a


def trike_fx(epal):
    """Tiro do canhao do triciclo (bola de energia azul da folha triciclo_b) no lugar dos socos de energia."""
    import outfits as OF
    P = np.array(epal, np.float32)
    a = np.array(Image.open(D + 'triciclo_b.jpg').convert('RGB')).astype(np.float32)
    blk = np.zeros((64, 64), np.uint8)
    for (x0, y0, x1, y1), (bx, by) in (((548, 619, 617, 684), (32, 0)), ((391, 628, 482, 677), (0, 0))):
        c = a[y0:y1, x0:x1]
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        m = (b > 150) & ~((r > 180) & (g < 120))
        h, w = m.shape
        sc = min(24.0 / w, 24.0 / h)
        nw, nh = max(1, int(w * sc)), max(1, int(h * sc))
        im = np.array(Image.fromarray((c * m[..., None]).astype(np.uint8)).resize((nw, nh), Image.BOX)).astype(np.float32)
        mm = np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((nw, nh), Image.BOX)) > 90
        oy, ox = by + (32 - nh) // 2, bx + (32 - nw) // 2
        for y in range(nh):
            for x in range(nw):
                if mm[y, x]:
                    blk[oy + y, ox + x] = int(((P - im[y, x] / max(0.4, mm[y, x])) ** 2).sum(axis=1).argmin()) + 1
    blk[32:64, 0:32] = OF._water(epal, 'splash')
    blk[32:64, 32:64] = OF._water(epal, 'splash')
    return blk
