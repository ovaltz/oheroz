"""Fase final (matrix quebrada) a partir das artes do usuario (ref/f8/).
Cinco trechos de caminhada (chao e predio de cada fase, rachados pela matrix) com os inimigos possuidos da fase
e o chefe possuido no fim de cada um; depois a sala do sequestro (Sahur possuido, o pai amarrado no fundo),
a sala vazia (oValtz possuido) e a mesma sala com o pai caido (o Virus).
Tambem monta os sprites possuidos (mesmo formato dos originais) e o oValtz possuido, o Virus e a mae."""
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import stage3 as P
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f8/'
ARENA_X = LW - 256


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


def _strip(a, h, width):
    return np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((width, h), Image.BOX)).astype(np.float32)


# ------------------------------------------------------------- chao (56 px): um pedaco de matrix_chao por fase
CHAO = {'road': (10, 280, 272, 518), 'sand': (330, 280, 560, 518), 'grass': (624, 280, 792, 518),
        'tile': (872, 280, 1034, 420), 'moon': (1124, 282, 1376, 518)}


def chao(kind):
    def g():
        x0, y0, x1, y1 = CHAO[kind]
        a = load('matrix_chao')[y0:y1, x0:x1]
        h = LH - WALK_TOP
        w = round(a.shape[1] * h / a.shape[0] / 8) * 8 + 8
        return P.seamless(_strip(a, h, w), blend=8)
    return g


def chao_sala():
    """Piso da sala do sequestro (parte de baixo de arena_sequestro_chao), 256 px."""
    a = load('arena_sequestro_chao')[598:768, 240:1140]
    return _strip(a, LH - WALK_TOP, 256)


# ------------------------------------------------------------- predios rachados (matrix_props)
PROPS = {
    'escola':  ((15, 36, 486, 356), 112),
    'quiosque': ((522, 50, 886, 356), 96),
    'loja':    ((934, 50, 1336, 356), 100),
    'trex':    ((48, 392, 456, 726), 104),
    'casa':    ((494, 408, 886, 726), 100),
    'capsula': ((924, 388, 1336, 730), 96),
}
_cache = {}


def _clean(rgb, al):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    bad = (r > 100) & (b > 100) & (g < 0.62 * np.minimum(r, b))
    return al * ~ndi.binary_dilation(bad, iterations=1)


def prop_img(name):
    if name not in _cache:
        box, h = PROPS[name]
        rgb, al, _ = SH.cut_clip(D + 'matrix_props.jpg', [box])[0]
        al = _clean(rgb, al)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.rgba_scaled(rgb, al, w, h)
    return _cache[name]


def compose(layout, ground, extra=()):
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
        y0 = WALK_TOP + 4 - h                        # a base cinza do predio encosta na calcada
        sl = (slice(y0, y0 + h), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
    for (c, a), x, y0 in extra:                      # sprites gravados no cenario (o pai caido)
        h, w = a.shape
        sl = (slice(y0, y0 + h), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
    return rgb, al, coll


def level(layout, ground, extra=()):
    rgb, al, coll = compose(layout, ground, extra)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundos (BG2)
def rain_block(seed):
    """Bloco 64x64 de chuva de codigo verde no preto (repete: poucos tiles)."""
    rs = np.random.RandomState(seed)
    a = np.zeros((64, 64, 3), np.float32)
    a[:] = (6, 10, 8)
    for col in range(0, 64, 8):
        if rs.rand() < 0.35:
            continue
        y0 = rs.randint(0, 8) * 8
        n = rs.randint(3, 8)
        for k in range(n):
            y = (y0 + k * 8) % 64
            t = (k + 1) / float(n)
            g = (30 + 200 * t, 90 + 165 * t, 40 + 90 * t) if k < n - 1 else (200, 255, 210)
            gl = rs.randint(0, 4)
            if gl == 0:
                a[y + 1:y + 6, col + 2:col + 6] = g
            elif gl == 1:
                a[y + 1:y + 7, col + 3:col + 5] = g
                a[y + 3, col + 2:col + 6] = g
            elif gl == 2:
                a[y + 1, col + 2:col + 6] = g
                a[y + 5, col + 2:col + 6] = g
                a[y + 1:y + 6, col + 2] = g
            else:
                a[y + 1:y + 6, col + 5] = g
                a[y + 2, col + 2:col + 5] = g
    return a


def _pic(name, x0, y0, crop_w, th):
    im = Image.open(D + name + '.jpg').convert('RGB')
    crop_h = round(crop_w * th / 256.0)
    im = im.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((256, th), Image.BOX)
    return np.array(im).astype(np.float32)


def matrix_sky(x0, seed):
    """Pedaco da colagem matrix_fundo embaixo; em cima, chuva de codigo."""
    H = SKY_ROWS * 8
    th = 18 * 8
    cw = 660
    x0 = min(x0, 1376 - cw)
    pic = _pic('matrix_fundo', x0, 626 - round(cw * th / 256.0), cw, th)
    blk = rain_block(seed)
    out = np.tile(blk, (H // 64 + 1, 4, 1))[:H, :256].copy()
    out[H - th:] = F.wrap_sky(pic)           # a chuva de codigo ja repete; so a colagem embaixo tem emenda
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def room_sky(name):
    """Sala do sequestro: a arte inteira, parada (a cadeira no meio)."""
    def s():
        H = SKY_ROWS * 8
        im = Image.open(D + name + '.jpg').convert('RGB')
        a = np.array(im.crop((240, 0, 1140, 626)).resize((256, H), Image.BOX)).astype(np.float32)
        al = np.ones(a.shape[:2], bool)
        idx, cpal, pals = F.quantize_tiles_a(a, al, 4)
        return idx, cpal + 4, pals
    return s


# ------------------------------------------------------------- areas
def area(build_level, sky, enemies, onescreen=0, big1=True):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=big1)


def walk(main, other, ground, x0sky, seed, enemies, big1=True):
    lay = [(main, 120), (other, 560), (main, 980), (main, 1400), (other, ARENA_X + 120)]
    return area(lambda: level(lay, chao(ground)), lambda: matrix_sky(x0sky, seed), enemies, big1=big1)


EN_A = [(330, 260, 440, 0), (560, 500, 640, 1), (760, 700, 820, 0), (900, 860, 1000, 1),
        (1150, 1100, 1220, 0), (1300, 1250, 1400, 1), (1460, 1420, 1520, 0)]
EN_B = [(300, 240, 380, 0), (520, 470, 600, 0), (700, 650, 780, 1), (940, 880, 1010, 0),
        (1120, 1060, 1200, 1), (1340, 1290, 1420, 0), (1480, 1440, 1520, 1)]

AREA_W2 = walk('escola', 'capsula', 'road', 0, 1, EN_A, big1=False)   # tartaruga: 32 px (como na Escola)
AREA_W3 = walk('quiosque', 'escola', 'sand', 780, 2, EN_B)
AREA_W4 = walk('loja', 'quiosque', 'tile', 120, 3, EN_A)
AREA_W5 = walk('trex', 'casa', 'grass', 400, 4, [e[:3] + (1,) for e in EN_B])   # Parque so tem raptor (sem minion)
AREA_W6 = walk('casa', 'capsula', 'moon', 816, 5, EN_A)


def sala(sky_name, extra=()):
    def lv():
        rgb, al, coll = compose([], chao_sala, extra)
        idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
        return idx, cpal + 1, pals, coll
    return area(lv, room_sky(sky_name), [])


def _caido():
    """O pai caido no chao da sala (ultimo quadro de valtz_caido), gravado no cenario da luta com o Virus."""
    rgb, al = _fr('valtz_caido', (968, 560, 1376, 750))
    sc = 64.0 / al.shape[1]
    w, h = round(al.shape[1] * sc), round(al.shape[0] * sc)
    c, a = F.rgba_scaled(rgb, al, w, h)
    return (c, a), ARENA_X + 6, GROUND - h + 2


AREA_SEQ = sala('arena_sequestro')
AREA_VAZ = sala('arena_vazia')
AREA_VIR = SimpleNamespace(ENEMIES=E.pad_en([]), build_level=lambda: _vir_level(), build_sky=room_sky('arena_vazia'),
                           ONESCREEN=0, BIG1=True)


def _vir_level():
    rgb, al, coll = compose([], chao_sala, [_caido()])
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREAS = [('_8a', AREA_W2), ('_8b', AREA_W3), ('_8c', AREA_W4), ('_8d', AREA_W5), ('_8e', AREA_W6),
         ('_8s', AREA_SEQ), ('_8v', AREA_VAZ)]


# ------------------------------------------------------------- sprites possuidos
def _fr(sheet, box, own=False, sep=6):
    """Recorte de uma pose (sem o fundo magenta; o verde dos olhos/rachaduras fica).
    own: poses grudadas, separa pelo contato (SH.cut_clip own) e tira o pedaco da vizinha."""
    rgb, al, _ = SH.cut_clip(D + sheet + '.jpg', [box], own=own, sep=sep)[0]
    al = _clean(rgb, al)
    lab, n = ndi.label(al > 0)
    if n > 1:
        sz = ndi.sum(al > 0, lab, range(1, n + 1))
        for i in range(n):
            xs = np.nonzero((lab == i + 1).any(axis=0))[0]
            ys = np.nonzero((lab == i + 1).any(axis=1))[0]
            edge = xs.min() <= 1 or xs.max() >= al.shape[1] - 2 or ys.min() <= 1 or ys.max() >= al.shape[0] - 2
            if (edge and sz[i] < 0.3 * sz.max()) or sz[i] < 30:
                al[lab == i + 1] = 0
    return rgb, al


_lab_cache = {}


def _frc(sheet, y0, y1, cuts):
    """Poses grudadas: cada pedaco da folha (dentro da faixa y0-y1) vai para a pose de centro x mais perto."""
    key = (sheet, y0, y1)
    if key not in _lab_cache:
        a = np.array(Image.open(D + sheet + '.jpg').convert('RGB')).astype(np.float32)
        bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
        m = ndi.binary_opening(np.abs(a - bg).sum(axis=2) > 110, iterations=1)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        m &= ~((r > 100) & (b > 100) & (g < 0.62 * np.minimum(r, b)))
        band = np.zeros_like(m)
        band[y0:y1] = True
        lab, n = ndi.label(m & band, structure=np.ones((3, 3)))
        _lab_cache[key] = (a, lab, n, ndi.center_of_mass(m, lab, range(1, n + 1)), ndi.sum(m, lab, range(1, n + 1)))
    a, lab, n, cms, szs = _lab_cache[key]
    cuts = np.array(cuts, np.float32)            # limites x entre as poses
    owner = np.zeros(n + 1, np.int32) - 1
    for i in range(n):
        if szs[i] >= 20:
            owner[i + 1] = int(np.searchsorted(cuts, cms[i][1]))
    mids = list(cuts)
    sl = ndi.find_objects(lab)
    pix = np.zeros(lab.shape, bool)
    for i in range(n):
        if owner[i + 1] < 0 or sl[i] is None:
            continue
        x0c, x1c = sl[i][1].start, sl[i][1].stop
        if any(x0c < m < x1c for m in mids):          # pedaco grudado em duas poses: divide pixel a pixel
            pix |= lab == i + 1
            owner[i + 1] = -2
    xx = np.arange(lab.shape[1])
    near = np.searchsorted(cuts, xx)
    out = []
    for k in range(len(cuts) + 1):
        mk = owner[lab] == k
        mk |= pix & (near[None, :] == k)
        mk &= lab > 0
        ys = np.nonzero(mk.any(axis=1))[0]
        xs = np.nonzero(mk.any(axis=0))[0]
        Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        al = mk[Y0:Y1, X0:X1]
        l2, n2 = ndi.label(al, structure=np.ones((3, 3)))
        if n2 > 1:                                   # tira lascas da pose vizinha
            sz = ndi.sum(al, l2, range(1, n2 + 1))
            for i in range(n2):
                if sz[i] < 0.12 * sz.max():
                    al[l2 == i + 1] = False
        out.append((a[Y0:Y1, X0:X1], al.astype(np.float32)))
    return out


def _two(big, small):
    """Paleta 1 dos inimigos: grande nas cores 1-7, pequeno nas 8-15 (mesmo esquema das fases)."""
    bpal, bfr = F.sprite_set(big, ncol=7)
    spal, sfr = F.sprite_set(small, ncol=8)
    out = dict(bfr)
    for k, f in sfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(bpal) + list(spal), out


def _seq(sheet, y0, y1, xs, own=False, sep=6):
    return [_fr(sheet, (xs[i], y0, xs[i + 1], y1), own, sep) for i in range(len(xs) - 1)]


def minion():
    m = _seq('pos_minion', 180, 545, [8, 240, 452, 668, 882, 1092, 1376])
    s = 45.0 / m[0][1].shape[0]
    return [('M_W0', m[1], s, 32, 48, 'head'), ('M_W1', m[3], s, 32, 48, 'head'), ('M_HURT', m[4], s, 32, 48, 'head')]


def enemies2():
    t = _seq('pos_tartaruga', 200, 545, [0, 228, 452, 700, 884, 1110, 1376])
    s = 31.0 / t[0][1].shape[0]
    pal, out = _two([('T_W0', t[0], s, 32, 32, 'head'), ('T_W1', t[1], s, 32, 32, 'head'),
                     ('T_SHELL', t[3], 26.0 / t[3][1].shape[0], 32, 32, 'center'),
                     ('T_HURT', t[5], 24.0 / t[5][1].shape[0], 32, 32, 'center')], minion())
    d = out['T_SHELL']
    ys = np.nonzero(d.any(axis=1))[0]
    out['T_SHELL'] = np.roll(d, 31 - ys.max(), axis=0)
    return pal, out


def enemies3():
    sh = _seq('pos_tubarao_caranguejo_a', 0, 330, [0, 228, 452, 690, 902, 1108, 1376])
    s = 62.0 / sh[0][1].shape[0]
    cr = [_fr('pos_tubarao_caranguejo_a', b) for b in
          ((14, 515, 250, 735), (250, 515, 462, 735), (738, 505, 942, 735), (940, 530, 1200, 735))]
    c = 24.0 / cr[0][1].shape[0]
    return _two([('SH_W0', sh[0], s, 64, 64, 'foot'), ('SH_W1', sh[1], s, 64, 64, 'foot')],
                [('M_W0', cr[0], c, 32, 32, 'foot'), ('M_W1', cr[1], c, 32, 32, 'foot'),
                 ('M_W2', cr[2], c, 32, 32, 'foot'), ('M_HURT', cr[3], c, 32, 32, 'foot')])


def enemies4():
    b = _seq('pos_ballerina_carrinho', 20, 360, [36, 240, 432, 680, 900, 1100, 1376])
    s = 45.0 / b[0][1].shape[0]
    c = _seq('pos_ballerina_carrinho', 420, 722, [0, 268, 560, 890, 1180])
    sc = 44.0 / c[0][1].shape[0]
    return _two([('SH_W0', c[0], sc, 64, 64, 'foot'), ('SH_W1', c[1], sc, 64, 64, 'foot')],
                [('M_W0', b[0], s, 32, 48, 'head'), ('M_W1', b[1], s, 32, 48, 'head'), ('M_HURT', b[4], s, 32, 48, 'head')])


def enemies5():
    r = _seq('pos_raptor', 250, 610, [0, 280, 498, 700, 890, 1130], own=True)       # sem o rabo do vizinho
    sc = 50.0 / r[0][1].shape[0]
    p = _seq('pos_ptero', 180, 545, [0, 262, 520, 752, 930, 1150, 1376], own=True)
    sp = 30.0 / p[0][1].shape[0]
    return _two([('SH_W0', r[1], sc, 64, 64, 'foot'), ('SH_W1', r[3], sc, 64, 64, 'foot')],
                [('PT0', p[0], sp, 64, 32, 'center'), ('PT1', p[1], sp, 64, 32, 'center')])


def enemies6():
    b = _seq('pos_bomba', 210, 495, [0, 240, 440, 680, 880, 1130, 1376])
    sb = 40.0 / b[0][1].shape[0]
    s = _seq('pos_esqueleto', 210, 570, [18, 262, 470, 690, 900, 1110, 1376])
    ss = 46.0 / s[0][1].shape[0]
    return _two([('SH_W0', b[1], sb, 64, 64, 'foot'), ('SH_W1', b[2], sb, 64, 64, 'foot')],
                [('M_W0', s[1], ss, 32, 48, 'head'), ('M_W1', s[2], ss, 32, 48, 'head'), ('M_HURT', s[0], ss, 32, 48, 'head')])


def enemies7():
    d = _seq('pos_disco', 240, 470, [28, 290, 566, 806, 1110, 1350])
    sb = 56.0 / d[0][1].shape[1]
    e = _seq('pos_et', 220, 565, [16, 240, 452, 670, 900, 1130])
    ss = 46.0 / e[1][1].shape[0]
    return _two([('SH_W0', d[0], sb, 64, 64, 'foot'), ('SH_W1', d[1], sb, 64, 64, 'foot')],
                [('M_W0', e[1], ss, 32, 48, 'head'), ('M_W1', e[2], ss, 32, 48, 'head'), ('M_HURT', e[4], ss, 32, 48, 'head')])


# ---- chefes possuidos (mesmos nomes e tamanhos de quadro dos originais)
def boss67():
    a = _seq('pos_67', 130, 565, [6, 230, 466, 690, 908, 1132, 1376], own=True, sep=9)     # poses grudadas: separa pelo contato
    b = _seq('pos_67_extra', 150, 560, [6, 232, 456, 702, 900, 1196], own=True, sep=9)
    ball = _fr('pos_67_extra', (1206, 290, 1346, 404))
    s = 46.0 / a[0][1].shape[0]
    names = ['ET_IDLE', 'ET_W0', 'ET_W1', 'ET_SHOOT', 'ET_HURT', 'ET_DEAD']
    specs = [(n, a[i], s, 64, 48, 'center' if n in ('ET_HURT', 'ET_DEAD') else 'head') for i, n in enumerate(names)]
    s2 = 46.0 / b[2][1].shape[0]
    specs += [('B_DANCE0', b[0], s2, 64, 48, 'foot'), ('B_DANCE1', b[1], s2, 64, 48, 'foot'),
              ('B_DRIB0', b[2], s2, 64, 48, 'foot'), ('B_DRIB1', b[3], s2, 64, 48, 'foot'),
              ('B_THROW', b[4], s2, 64, 48, 'foot'), ('BALL', ball, 13.0 / max(ball[1].shape), 16, 16, 'center')]
    pal, fr = F.sprite_set(specs)
    for n in ('ET_HURT', 'ET_DEAD'):
        d = fr[n]
        ys = np.nonzero(d.any(axis=1))[0]
        fr[n] = np.roll(d, 47 - ys.max(), axis=0)
    return pal, fr


BLUEY_ORDER = ['BL_IDLE', 'BL_W0', 'BL_W1', 'BL_ATK', 'BL_HURT', 'BL_DEAD', 'BL_LAUGH', 'BL_POUNCE', 'BL_DIG', 'BL_MOUND',
               'BL_BURST', 'BL_TF']


def bluey():
    a = [_fr('pos_bluey_a', b, own=True) for b in ((0, 60, 240, 560), (240, 60, 460, 560), (460, 60, 676, 560),
                                         (670, 80, 1050, 560), (920, 100, 1316, 545, (1090, 412, 1316, 545)),
                                         (900, 570, 1320, 760))]
    b = [_fr('pos_bluey_b', x, own=True) for x in ((0, 60, 228, 560), (230, 60, 600, 500), (440, 230, 780, 545),
                                         (782, 370, 1002, 552), (990, 110, 1316, 545))]
    s1 = 60.0 / a[0][1].shape[0]
    s2 = 60.0 / b[0][1].shape[0]
    specs = [('BL_IDLE', a[0], s1), ('BL_W0', a[1], s1), ('BL_W1', a[2], s1), ('BL_ATK', a[3], s1),
             ('BL_HURT', a[4], s1), ('BL_DEAD', a[5], s1), ('BL_LAUGH', b[0], s2), ('BL_POUNCE', b[1], s2),
             ('BL_DIG', b[2], s2), ('BL_MOUND', b[3], s2), ('BL_BURST', b[4], s2), ('BL_TF', b[0], s2)]
    specs = [(n, f, min(sc, 63.0 / f[1].shape[1], 63.0 / f[1].shape[0])) for n, f, sc in specs]
    pal, fr = F.sprite_set([(n, f, sc, 64, 64, 'foot') for n, f, sc in specs])
    return pal, {n: fr[n] for n in BLUEY_ORDER}


SHIN_ORDER = ['SN_IDLE', 'SN_W0', 'SN_W1', 'SN_RUN', 'SN_LUNGE', 'SN_SPIN', 'SN_LAUGH', 'SN_HURT', 'SN_DEAD']


def shin():
    f = [_fr('pos_shin', b) for b in ((48, 0, 290, 362), (290, 18, 602, 362), (602, 16, 966, 362), (966, 40, 1370, 362),
                                       (8, 418, 312, 732), (300, 362, 630, 760), (620, 386, 962, 760), (930, 560, 1370, 760))]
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


TREX_ORDER = ['TR_IDLE', 'TR_W0', 'TR_W1', 'TR_ROAR', 'TR_RUN', 'TR_TAIL', 'TR_JUMP', 'TR_BITE', 'TR_HURT', 'TR_DEAD']
TREX_SRC = {'TR_IDLE': ('b', 1), 'TR_W0': ('a', 2), 'TR_W1': ('b', 2), 'TR_ROAR': ('a', 0), 'TR_RUN': ('b', 3),
            'TR_TAIL': ('b', 0), 'TR_JUMP': ('a', 1), 'TR_BITE': ('b', 3), 'TR_HURT': ('a', 3), 'TR_DEAD': ('a', 4)}


def trex():
    sets = {'a': _frc('pos_trex', 120, 600, [265, 505, 830, 1120]),
            'b': _frc('pos_trex_b', 120, 600, [265, 505, 830, 1110])}
    specs = []
    base = None
    for n in TREX_ORDER:
        k, i = TREX_SRC[n]
        rgb, al = sets[k][i]
        if base is None:
            base = 60.0 / al.shape[0]
        sc = min(base, 63.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))
    pal, fr = F.sprite_set(specs)
    for n, d in fr.items():                   # pes no chao (o TR_HURT flutuava 5 px)
        ys = np.nonzero(d.any(axis=1))[0]
        fr[n] = np.roll(d, 63 - ys.max(), axis=0)
    return pal, fr


SKIBIDI_ORDER = ['SK_IDLE', 'SK_W0', 'SK_W1', 'SK_TONGUE', 'SK_LID', 'SK_JUMP', 'SK_HURT', 'SK_DEAD']
SKIBIDI_UNIQ = ['SK_IDLE', 'SK_W0', 'SK_TONGUE', 'SK_LID', 'SK_JUMP', 'SK_DEAD']
SKIBIDI_SRC = {'SK_IDLE': (0, 90, 252, 545), 'SK_W0': (252, 90, 470, 545), 'SK_TONGUE': (470, 90, 702, 545),
               'SK_LID': (702, 90, 920, 545), 'SK_JUMP': (920, 90, 1150, 545), 'SK_DEAD': (1100, 250, 1376, 585)}


def skibidi():
    specs = []
    base = None
    for n in SKIBIDI_UNIQ:
        rgb, al = _fr('pos_skibidi', SKIBIDI_SRC[n], own=True)
        if base is None:
            base = 81.0 / al.shape[0]
        sc = min(base, 95.0 / al.shape[1], 95.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 96, 96, 'foot'))
    return F.sprite_set(specs)


S7_ORDER = ['S7_IDLE', 'S7_W0', 'S7_W1', 'S7_ATK', 'S7_JUMP', 'S7_HURT', 'S7_DEAD', 'S7_X']
PLANE_BOX = [(14, 22, 484, 284), (484, 12, 932, 292), (940, 20, 1362, 345), (8, 438, 492, 690), (496, 376, 944, 700),
             (918, 380, 1372, 770)]
PLANE_PICK = {'S7_IDLE': 0, 'S7_W0': 1, 'S7_W1': 3, 'S7_ATK': 2, 'S7_JUMP': 0, 'S7_HURT': 4, 'S7_DEAD': 5, 'S7_X': 1}
SAHUR_BOX = [(24, 150, 268, 475), (266, 150, 552, 475), (546, 96, 784, 430), (772, 150, 1070, 475), (1072, 240, 1334, 485)]
SAHUR_PICK = {'S7_IDLE': 0, 'S7_W0': 0, 'S7_W1': 1, 'S7_ATK': 3, 'S7_JUMP': 2, 'S7_HURT': 1, 'S7_DEAD': 4, 'S7_X': 1}


def plane():
    f = [_fr('pos_bombardiro', b) for b in PLANE_BOX]
    specs = []
    for n in S7_ORDER:
        rgb, al = f[PLANE_PICK[n]]
        sc = min(126.0 / al.shape[1], 62.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 128, 64, 'center'))
    return F.sprite_set(specs)


def sahur():
    f = [_fr('pos_sahur', b) for b in SAHUR_BOX]
    specs = []
    base = 60.0 / f[0][1].shape[0]
    for n in S7_ORDER:
        rgb, al = f[SAHUR_PICK[n]]
        sc = min(base, 63.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))   # olha para a esquerda, como a arte original
    return F.sprite_set(specs)


# ---- oValtz possuido (64x64) e o Virus (96x96, duas formas)
VP_ORDER = ['VP_IDLE', 'VP_RUN', 'VP_JUMP', 'VP_CROUCH', 'VP_CHARGE', 'VP_BLAST', 'VP_TALK', 'VP_THUMB',
            'VP_HURT', 'VP_FALL', 'VP_DEAD']


def valtz_pos():
    f = [_fr('pos_valtz', b) for b in ((14, 0, 312, 392), (312, 26, 690, 392), (700, 0, 1012, 392), (1012, 70, 1350, 398),
                                       (20, 398, 314, 756), (300, 398, 580, 756), (750, 386, 1060, 756), (1060, 386, 1356, 756))]
    c = [_fr('valtz_caido', b) for b in ((14, 14, 330, 385), (690, 80, 1014, 385), (968, 560, 1376, 750))]
    base = 60.0 / f[0][1].shape[0]
    specs = []
    for n, (rgb, al) in zip(VP_ORDER, f + c):
        sc = min(base, 63.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))
    fist = _fr('pos_valtz', (566, 456, 760, 612))
    specs.append(('VP_FIST', fist, 30.0 / fist[1].shape[1], 32, 32, 'center'))
    return F.sprite_set(specs)


VX_ORDER = ['VX_IDLE', 'VX_FLY', 'VX_LUNGE', 'VX_SUMMON', 'VX_HURT', 'VX_DEAD']
VX_A = [(26, 44, 252, 512), (232, 56, 604, 400, (290, 330, 520, 400)), (196, 328, 752, 704, (300, 320, 600, 400)),
        (676, 6, 934, 654), (900, 226, 1172, 624), (1040, 336, 1366, 712)]
VX_B = [(4, 80, 240, 602), (236, 140, 452, 602), (448, 140, 790, 602), (770, 56, 972, 602), (958, 176, 1176, 602),
        (1116, 340, 1376, 640)]


def virus():
    """Duas formas (preta e vermelha), cada uma com a sua paleta. Quadros 96x96, pes embaixo."""
    out = []
    for sheet, boxes in (('virus_a', VX_A), ('virus_b', VX_B)):
        f = [_fr(sheet, b, own=True) for b in boxes]
        base = 88.0 / f[0][1].shape[0]
        specs = []
        for n, (rgb, al) in zip(VX_ORDER, f):
            sc = min(base, 95.0 / al.shape[1], 95.0 / al.shape[0])
            specs.append((n, (rgb, al), sc, 96, 96, 'foot'))
        pal, fr = F.sprite_set(specs)
        lift = 48 if sheet == 'virus_a' else 24       # clareia: o Virus e escuro e a sala tambem
        pal = [tuple(int(min(255, lift + v * (255 - lift) / 255.0 + (12 if k == 2 and sheet == 'virus_a' else 0))) for k, v in enumerate(c)) for c in pal]
        out.append((pal, fr))
    return out


def cube16(pal):
    """Bloco de matrix (16x16) que o Virus faz chover, na paleta do chefe."""
    P_ = np.array(pal, np.float32)

    def near(c):
        return 1 + int(np.argmin(((P_ - np.array(c, np.float32)) ** 2).sum(1)))
    k, d, m, l = near((10, 10, 12)), near((70, 60, 80)), near((120, 110, 130)), near((200, 200, 210))
    a = np.zeros((16, 16), np.uint8)
    a[2:15, 2:15] = k
    a[3:14, 3:14] = m
    a[3:6, 3:14] = l
    a[6:14, 10:14] = d
    return a


MAE_ORDER = ['MAE_RUN0', 'MAE_RUN1', 'MAE_THROW', 'MAE_STAND']


def mae_cut(ncol=15):
    """Mae na cena final (64x64 no lugar dos socos de energia, paleta 1) e o chinelo de energia (32x32)."""
    # own: sem o cabelo e a mao das poses vizinhas; o arremesso fica sem o chinelo de energia (ele e o slipper32)
    f = [_fr('mae_luta_a', b, own=True) for b in ((378, 30, 652, 384), (56, 14, 284, 384), (336, 416, 586, 756, (588, 420, 800, 640)),
                                                  (1124, 396, 1346, 756))]
    base = 52.0 / f[1][1].shape[0]
    specs = []
    for n, (rgb, al) in zip(MAE_ORDER, f):
        sc = min(base, 63.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))
    return F.sprite_set(specs, ncol=ncol)


def slipper32(epal):
    """Chinelo de energia (da folha mae_luta_a) nas cores da energia azul (paleta 6, translucida)."""
    rgb, al = _fr('mae_luta_a', (574, 446, 786, 620, (574, 451, 618, 479), (649, 454, 671, 473), (744, 472, 768, 503)))   # sem cabelo/mao da vizinha
    pal, fr = F.sprite_set([('S', (rgb, al), 30.0 / al.shape[1], 32, 32, 'center')], ncol=15)
    P_ = np.array(epal, np.float32)
    src = np.array(pal, np.float32)
    lut = [0] + [1 + int(np.argmin(((P_ - c) ** 2).sum(1))) for c in src]
    return np.array(lut, np.uint8)[fr['S']]


# ------------------------------------------------------------- pos-jogo: a mae e o pai jogaveis (quadros 48x48 do Dante)
MA, MC, MD, MB, MP = 'mae_luta_a', 'mae_combo', 'mae_luta_d', 'mae_luta_c', 'mae_poses'
PARENT_SRC = {
    'mae': {
        'IDLE0': (MD, (0, 396, 300, 760)), 'RUN0': ('mae_corre', (40, 210, 305, 575)), 'RUN1': ('mae_corre2', (880, 190, 1075, 575)),
        'RUN2': ('mae_corre', (590, 220, 805, 575)), 'RUN3': ('mae_corre', (855, 185, 1088, 575)),
        'JUMP': ('mae_pulo', (620, 42, 802, 375)),
        'JAB': (MC, (0, 20, 330, 384)), 'HURT': (MD, (640, 400, 1010, 760)), 'AURA0': (MA, (20, 400, 320, 760)),
        'DANCE': (MP, (1100, 20, 1376, 768)), 'MED': (MC, (330, 20, 700, 384)), 'BIG': ('mae_corre', (1090, 185, 1345, 575)),
        'DASH': (MC, (740, 430, 1080, 760)), 'SLIDE': (MC, (0, 470, 380, 760)), 'FLIP': ('mae_pulo', (866, 38, 1097, 362)),
        'KNOCK': ('mae_pulo', (345, 404, 576, 735)), 'KO': (MB, (930, 600, 1376, 760)), 'DIZZY': (MP, (825, 20, 1100, 768)),
        'PHONE': (MP, (275, 20, 550, 768)), 'ANGRYPH': (MA, (1124, 396, 1346, 756)),
        'KICK0': (MC, (700, 10, 1060, 384)), 'KICK1': (MC, (380, 400, 720, 700)), 'SWEEP0': (MC, (0, 470, 380, 760)),
        'SWEEP1': (MC, (0, 470, 380, 760)), 'AIRK': (MC, (380, 400, 720, 700)),
    },
    'pai': {
        'IDLE0': ('../f1/valtz', (14, 0, 312, 392)), 'RUN0': ('../lote2/org/valtz_corre_b', (380, 30, 650, 390)),
        'RUN1': ('../f1/valtz', (312, 26, 690, 392)), 'RUN2': ('../lote2/org/valtz_corre_b', (700, 20, 1010, 390)),
        'RUN3': ('../lote2/org/valtz_corre_b', (760, 380, 1010, 760)), 'JUMP': ('../f1/valtz', (700, 0, 1012, 392)),
        'JAB': ('valtz_combo', (0, 20, 370, 390)), 'HURT': ('valtz_caido', (14, 14, 330, 385)),
        'AURA0': ('../f1/valtz', (20, 398, 314, 756)), 'DANCE': ('../f1/valtz', (1060, 386, 1356, 756)),
        'MED': ('valtz_combo', (380, 20, 700, 390)), 'BIG': ('../f1/valtz', (300, 398, 580, 756)),
        'DASH': ('valtz_combo', (720, 420, 1060, 760)), 'SLIDE': ('valtz_combo', (0, 450, 380, 760)),
        'FLIP': ('valtz_combo', (1100, 420, 1376, 760)), 'KNOCK': ('valtz_caido', (370, 20, 680, 380)),
        'KO': ('valtz_caido', (968, 560, 1376, 750)), 'DIZZY': ('valtz_caido', (370, 400, 660, 760)),
        'PHONE': ('../f1/valtz', (750, 386, 1060, 756)), 'ANGRYPH': ('../lote2/org/valtz_corre_b', (330, 390, 640, 760)),
        'KICK0': ('valtz_combo', (730, 0, 1060, 390)), 'KICK1': ('valtz_combo', (370, 390, 700, 760)),
        'SWEEP0': ('valtz_combo', (0, 450, 380, 760)), 'SWEEP1': ('valtz_combo', (0, 450, 380, 760)),
        'AIRK': ('valtz_combo', (370, 390, 700, 760)),
    },
}
PARENT_FOOT = {'KNOCK', 'KO', 'DIZZY', 'SLIDE', 'FLIP', 'SWEEP0', 'SWEEP1', 'KICK0', 'KICK1', 'AIRK', 'DASH', 'HURT'}
PARENT_FACE = {'mae': (MP, (60, 40, 210, 210)), 'pai': ('../f1/valtz', (80, 10, 210, 120))}


PARENT_H = {'mae': 56.0, 'pai': 60.0}


def build_parent(kind, order):
    """Todos os quadros do Dante (mesma ordem) com as poses da mae ou do pai; o que falta repete o parado."""
    src = PARENT_SRC[kind]
    base = None
    cut = {}
    for n, (sh, box) in src.items():
        cut[n] = _fr(sh, box, own=True)          # poses grudadas nas folhas: sem o pedaco da vizinha
    h0 = cut['IDLE0'][1].shape[0]
    sc = PARENT_H[kind] / h0                     # adultos: mais altos que o Dante (quadro 48x64, a cabeca vai em 2 sprites a mais)
    specs = []
    for n, (rgb, al) in cut.items():
        s = min(sc, 47.0 / al.shape[1], 63.0 / al.shape[0])
        specs.append((n, (rgb, al), s, 48, 64, 'foot'))
    # a cabeca vai num sprite 32x16 (linhas 0-15, colunas 8-39): o que passa disso some no jogo (rosto no RUN2,
    # maos no FLIP/BIG/KICK0). Primeiro tenta deslizar o quadro ate 4 px; se nao der, diminui so esse quadro.
    for _ in range(8):
        pal, fr = F.sprite_set(specs, despill=True)
        SH.align_x(fr, ['RUN0', 'RUN1', 'RUN2', 'RUN3'])      # corrida: tronco na mesma coluna (a mae balancava ~7 px)
        bad = {}
        for n, f in fr.items():
            if not ((f[:16, :8] > 0).any() or (f[:16, 40:] > 0).any()):
                continue
            cols = np.nonzero(f.any(axis=0))[0]
            for dx in sorted(range(-4, 5), key=abs):
                if cols.min() + dx < 0 or cols.max() + dx > 47:
                    continue
                g = np.roll(f, dx, axis=1)
                if not ((g[:16, :8] > 0).any() or (g[:16, 40:] > 0).any()):
                    fr[n] = g
                    break
            else:
                bad[n] = True
        if not bad:
            break
        specs = [(n, f, s * (0.95 if n in bad else 1.0), W, H, a) for n, f, s, W, H, a in specs]
    i1 = fr['IDLE0']
    f = np.vstack([np.zeros((1, 48), np.uint8), i1[:-1]])
    f[60:] = i1[60:]
    fr['IDLE1'] = f
    out = {}
    for n in order:
        out[n] = fr.get(n, fr['AURA0'] if n.startswith('AURA') else fr['IDLE0'])
    sh, box = PARENT_FACE[kind]
    rgb, al, _ = SH.cut_clip(D + sh + '.jpg', [box])[0]
    al = _clean(rgb, al)
    P_ = np.array(pal, np.float32)
    ib = (60, 70, 662, 694) if kind == 'mae' else (718, 70, 1320, 694)      # quadradinho com moldura (arte do usuario, icones_pais)
    ir, ia, _ = SH.cut_clip(D + 'icones_pais.jpg', [ib])[0]
    ia = np.ones_like(ia)
    icon = SH.vote(ir, ia, 32.0 / max(ia.shape), P_, 32, 32, 'center')
    return pal, out, icon, (rgb, al)


def face16(rgb_al, misc_pal):
    import ref_sprites as R
    rgb, al = rgb_al
    P_ = np.array(misc_pal, np.float32)
    a = SH.vote(rgb, al, 15.0 / max(al.shape), P_, 16, 16, 'center')
    return R.outline(a, P_)
