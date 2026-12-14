"""Fase 4 (Shopping) a partir das artes do usuario (ref/f4/).
Areas: corredor das lojas (S1), praca de alimentacao (S2), arena do Shin no atrio (SA) e o deposito secreto (SL).
Mesmo esquema da Praia (stage3.py)."""
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f4/'


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


# ------------------------------------------------------------- objetos: (folha, caixa, altura no jogo, fecha buracos)
PROPS = {
    'celulares':   ('fachadas_b', (14, 168, 352, 646), 104, True),
    'sorveteria':  ('fachadas_b', (352, 128, 686, 646), 112, True),
    'loterica':    ('fachadas_b', (684, 224, 866, 646), 96, True),
    'livraria':    ('fachadas_b', (864, 224, 1060, 646), 96, True),
    'pastelaria':  ('fachadas_b', (1060, 202, 1366, 646), 100, True),
    'cinema':      ('fachadas_c', (15, 166, 352, 615), 104, True),
    'otica':       ('fachadas_c', (352, 166, 689, 615), 104, True),
    'liquidacao':  ('fachadas_c', (689, 166, 1026, 615), 104, True),
    'fliperama':   ('fachadas_c', (1026, 166, 1364, 615), 104, True),
    'blackfriday': ('fachadas_d', (5, 28, 394, 743), 112, True),        # porta do deposito secreto
    'vidro':       ('fachadas_d', (398, 28, 1003, 743), 112, True),
    'saida':       ('fachadas_d', (1003, 28, 1370, 743), 112, True),
    'mesa':        ('props_c', (22, 75, 369, 283), 36, False),
    'carrinhos':   ('props_c', (393, 67, 712, 283), 36, False),
    'palmeira':    ('props_c', (740, 15, 937, 306), 64, False),
    'promo':       ('props_c', (952, 29, 1138, 298), 64, False),
    'trofeu':      ('props_c', (1156, 209, 1358, 513), 64, True),
    'balcao':      ('props_c', (26, 301, 429, 519), 48, False),
    'bancos':      ('props_c', (448, 336, 1143, 501), 32, False),
    'piso':        ('props_c', (23, 557, 166, 753), 30, False),
    'lixo':        ('props_c', (181, 548, 321, 753), 32, False),
    'sacola':      ('props_c', (339, 559, 487, 753), 24, False),
    'baloes':      ('props_c', (488, 488, 659, 753), 64, False),
    'vaso':        ('props_c', (671, 545, 810, 753), 30, False),
    'bebedouro':   ('props_c', (826, 533, 986, 753), 40, False),
    'acai':        ('props_c', (1227, 548, 1348, 751), 28, False),
    'coluna':      ('silh_a', (49, 0, 315, 713), 168, False),
    'banner':      ('silh_a', (375, 0, 625, 685), 120, False),
}
WALLS = {'celulares', 'sorveteria', 'loterica', 'livraria', 'pastelaria', 'cinema', 'otica', 'liquidacao', 'fliperama',
         'blackfriday', 'vidro', 'saida', 'coluna', 'banner'}
SOLID_TOP = {'balcao', 'bancos', 'lixo', 'bebedouro', 'trofeu'}
HANG = {'banner'}                       # pendurado no teto (nao encosta no chao)
_cache = {}


def prop_img(name):
    if name not in _cache:
        sheet, box, h, fill = PROPS[name]
        rgb, al, _ = SH.cut_clip(D + sheet + '.jpg', [box])[0]
        if fill:
            al = ndi.binary_fill_holes(al > 0).astype(np.float32)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.rgba_scaled(rgb, al, w, h)
    return _cache[name]


# ------------------------------------------------------------- chao
def _strip(a, h, width):
    return np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((width, h), Image.BOX)).astype(np.float32)


def seamless(st, blend=16):
    w = st.shape[1] - blend
    out = st[:, :w].copy()
    for k in range(blend):
        t = (k + 1) / float(blend + 1)
        out[:, k] = st[:, w + k] * (1 - t) + st[:, k] * t
    return out


def chao_strip():
    """Faixa amarela e preta + piso + estrutura escura (chao_a): 128 px sem emenda."""
    a = load('chao_a')[362:620, 20:1356]
    h = LH - WALK_TOP
    w = round(144 * a.shape[0] / h)
    return seamless(_strip(a[:, :w], h, 144))


def compose(layout, ground):
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground()
    gw = g.shape[1]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    for name, x in layout:
        x -= x % 8
        c, a = prop_img(name)
        h, w = a.shape
        w = min(w, LW - x)
        c, a = c[:, :w], a[:, :w]
        if name in HANG:
            y0 = 0
        else:
            base = WALK_TOP if name in WALLS else GROUND
            y0 = base - h
        sl = (slice(y0, y0 + h), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
        if name in SOLID_TOP:
            cols = np.nonzero(a.any(axis=0))[0]
            for cx in range((x + cols.min() + 4) // 16, (x + cols.max() - 4) // 16 + 1):
                coll[(y0 + 4) // 16, cx] = 2
    return rgb, al, coll


def level(layout, ground=chao_strip):
    rgb, al, coll = compose(layout, ground)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundo (BG2)
def _picture(name, img_rows, y0=0, x0=None, crop_w=None):
    """Recorte da arte de fundo (sem a faixa verde de cima) em 256 x img_rows*8, encostado embaixo do ceu."""
    im = Image.open(D + name + '.jpg').convert('RGB')
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    green = (g > 170) & (r < 120) & (b < 120)
    rows = np.nonzero(green.mean(axis=1) < 0.5)[0]
    top = max(rows.min() + 4, y0)
    th = img_rows * 8
    if crop_w is None:
        crop_w = im.width
    if x0 is None:
        x0 = (im.width - crop_w) // 2
    crop_h = round(crop_w * th / 256.0)
    crop_h = min(crop_h, im.height - top)
    im = im.crop((x0, top, x0 + crop_w, top + crop_h)).resize((256, th), Image.BOX)
    return np.array(im).astype(np.float32)


def _sky_from(pic, wrap=False):
    H = SKY_ROWS * 8
    th = pic.shape[0]
    out = np.zeros((H, 256, 3), np.float32)
    top = H - th
    out[top:] = pic[:H - top]
    # teto: antes repetia as 4 linhas de cima da arte (ficava a mesma imagem empilhada 3 vezes).
    # Agora e um teto escuro liso, com a cor de cada coluna do alto da arte escurecendo para cima.
    edge = pic[:8].mean(axis=0)                  # cor media de cada coluna no alto da arte
    dark = edge.mean(axis=0) * 0.18
    for y in range(top):
        t = (y + 1) / float(top)                 # 0 no alto da tela, 1 encostando na arte
        k = t * t * 0.7
        out[y] = dark * (1 - k) + edge * k
    for ty in range(top // 8):                   # faixa lisa por linha de tile: quase nenhum tile novo
        rows = slice(ty * 8, ty * 8 + 8)
        out[rows] = out[rows].mean(axis=(0, 1)) if ty < top // 8 - 1 else out[rows]
    if wrap:                                     # area que rola (arena e sala ficam paradas)
        out = F.wrap_sky(out)
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def build_sky():
    """Atrio do shopping (fundo_a) com o teto de vidro em cima, do teto ao chao, com parallax."""
    return _stacked('fundo_a', 16, 1100, wrap=True)


def _stacked(name, rows, crop_w, ceil='fundo_b', blend=40, wrap=False):
    """Fundo que vai do teto ao chao: a arte embaixo e, em cima dela, o teto de vidro (fundo_b),
    juntos por um degrade de cima para baixo (sem faixa escura e sem imagem repetida)."""
    H = SKY_ROWS * 8
    pic = _picture(name, rows, crop_w=crop_w)
    top = H - pic.shape[0]
    roof = _picture(ceil, SKY_ROWS, crop_w=1100)[:top + blend]     # o alto da arte do teto
    out = np.zeros((H, 256, 3), np.float32)
    out[top:] = pic
    out[:top] = roof[:top]
    for k in range(blend):                       # degrade: o teto some aos poucos dentro do alto da arte
        t = (k + 1) / float(blend + 1)
        out[top + k] = roof[top + k] * (1 - t) + pic[k] * t
    if wrap:                                     # area que rola
        out = F.wrap_sky(out)
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def arena_sky():
    """Atrio grande de varios andares (fundo_d) com o teto de vidro em cima: fundo parado da luta com o Shin."""
    return _stacked('fundo_d', 17, 900)


def room_sky():
    """Deposito secreto atras da loja Black Friday: o teto de estrutura (fundo_b) inteiro, do teto ao chao."""
    pic = _picture('fundo_b', SKY_ROWS, crop_w=1000)
    al = np.ones(pic.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(pic, al, 4)
    return idx, cpal + 4, pals


# ------------------------------------------------------------- areas
ARENA_X = LW - 256
DOOR_X = 600                       # porta "Black Friday" (deposito secreto) na area S1

LAYOUT_S1 = [                      # poucas lojas: o fundo do atrio aparece entre elas
    ('celulares', 16), ('vaso', 104), ('bancos', 232), ('pastelaria', 376),
    ('liquidacao', DOOR_X), ('vaso', 824), ('bancos', 952),
    ('celulares', 1232), ('bancos', 1456), ('pastelaria', 1600), ('vaso', 1696),
]   # a loja em DOOR_X esconde a sala secreta (antes era a porta Black Friday)
ENEMIES_S1 = [(330, 260, 420, 0), (500, 440, 560, 1), (820, 780, 880, 0), (1000, 900, 1060, 1),
              (1150, 1080, 1220, 0), (1330, 1260, 1400, 1), (1480, 1420, 1540, 0), (1660, 1600, 1720, 1)]

LAYOUT_S2 = [
    ('palmeira', 0), ('cinema', 64), ('mesa', 168), ('balcao', 240), ('mesa', 456),
    ('palmeira', 528), ('otica', 600), ('mesa', 704), ('balcao', 944),
    ('palmeira', 1056), ('otica', 1120), ('mesa', 1224), ('mesa', 1464),
    ('palmeira', 1536), ('cinema', 1600), ('piso', 1712),
]
ENEMIES_S2 = [(220, 150, 240, 0), (380, 340, 460, 1), (650, 560, 700, 0), (840, 760, 900, 1),
              (980, 900, 1050, 0), (1220, 1150, 1300, 1), (1400, 1330, 1460, 0), (1560, 1480, 1620, 1)]

LAYOUT_SA = [('palmeira', ARENA_X - 48), ('saida', LW - 64)]


def area(build_level, sky, enemies, onescreen=0):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=True)


AREA_S1 = area(lambda: level(LAYOUT_S1), build_sky, ENEMIES_S1)
AREA_S2 = area(lambda: level(LAYOUT_S2), build_sky, ENEMIES_S2)
AREA_SA = area(lambda: level(LAYOUT_SA), arena_sky, [])


def room_level():
    rgb, al, coll = compose([('bancos', ARENA_X + 30), ('vaso', ARENA_X + 220)], chao_strip)
    coll[:, :ARENA_X // 16 - 1] = 1                   # so a ultima tela existe
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREA_SL = area(room_level, room_sky, [], onescreen=1)
AREAS = [('_4', AREA_S1), ('_4b', AREA_S2), ('_4q', AREA_SA), ('_4l', AREA_SL)]


# ------------------------------------------------------------- sprites
def frames_box(sheet, boxes):
    return [(f[0], f[1]) for f in SH.cut_clip(D + sheet + '.jpg', boxes)]


SHIN_ORDER = ['SN_IDLE', 'SN_W0', 'SN_W1', 'SN_RUN', 'SN_LUNGE', 'SN_SPIN', 'SN_LAUGH', 'SN_HURT', 'SN_DEAD']
SHIN_BOX = [(69, 13, 268, 352), (303, 78, 595, 352), (611, 29, 961, 352), (983, 57, 1358, 349),
            (21, 432, 304, 717), (354, 382, 624, 748), (631, 406, 961, 742), (944, 628, 1358, 748)]


def shin():
    """Shin: quadros 64x64 (mesmo lugar e DMA do Bluey Exe)."""
    f = frames_box('shin', SHIN_BOX)
    base = 58.0 / f[0][1].shape[0]
    pick = {'SN_IDLE': 0, 'SN_W0': 1, 'SN_W1': 0, 'SN_RUN': 2, 'SN_LUNGE': 3, 'SN_SPIN': 4, 'SN_LAUGH': 5,
            'SN_HURT': 6, 'SN_DEAD': 7}
    specs = []
    for nm in SHIN_ORDER:
        rgb, al = f[pick[nm]]
        sc = min(base, 63.0 / al.shape[1], 62.0 / al.shape[0])
        if nm == 'SN_SPIN':
            sc = 46.0 / al.shape[0]
        specs.append((nm, (rgb, al), sc, 64, 64, 'foot'))
    return F.sprite_set(specs)


def ballerina_and_cart():
    """Paleta 1 do Shopping: carrinho possuido (64x64, lugar do tubarao) nas cores 1-7, Ballerina (32x48, lugar do minion) nas 8-15."""
    b = frames_box('shopping_inimigos_b', [(50, 63, 215, 358), (250, 63, 443, 358), (953, 38, 1109, 349),
                                           (47, 466, 279, 683), (305, 450, 541, 679), (592, 462, 860, 686)])
    clean = []
    for rgb, al in b:                                   # tira o verde do fundo (e a borda esverdeada)
        r, g, bb = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        gr = (g > r + 40) & (g > bb + 40)
        gr = ndi.binary_dilation(gr, iterations=2) & (g > np.maximum(r, bb) + 12)
        clean.append((rgb, al * ~gr))
    b = clean
    sc = 44.0 / b[3][1].shape[0]
    cpal, cfr = F.sprite_set([('SH_W0', b[3], sc, 64, 64, 'foot'), ('SH_W1', b[4], sc, 64, 64, 'foot')], ncol=7)
    s = 45.0 / b[0][1].shape[0]
    mpal, mfr = F.sprite_set([('M_W0', b[0], s, 32, 48, 'head'), ('M_W1', b[1], s, 32, 48, 'head'),
                              ('M_HURT', b[2], s, 32, 48, 'head')], ncol=8)
    out = dict(cfr)
    for k, f in mfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(cpal) + list(mpal), out
