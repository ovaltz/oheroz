"""Fase 3 (Praia) a partir das artes do usuario (ref/f3/).
Areas: calcadao (P1), areia com buracos de agua (P2), arena na areia (PA, Bluey Exe) e a loja de pranchas (PL, sala secreta).
Usa as mesmas funcoes da fase 1/2 (stage1.py / stage2.py)."""
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f3/'


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


# ------------------------------------------------------------- objetos (recorte por caixa na imagem original)
PROPS = {
    'quiosque':   ('predios_b', (12, 69, 466, 438), 104),
    'loja':       ('predios_b', (482, 173, 812, 440), 96),     # "Aluga-se prancha": porta da sala secreta
    'lanchonete': ('predios_b', (830, 168, 1100, 440), 96),
    'torre':      ('predios_b', (1119, 66, 1370, 440), 136),
    'plantas':    ('predios_b', (43, 543, 468, 740), 40),
    'cerca':      ('predios_b', (505, 568, 938, 740), 48),
    'mureta':     ('predios_b', (963, 543, 1363, 740), 48),
    'jangada':    ('props_a', (38, 70, 330, 670), 96),
    'caixotes':   ('props_a', (352, 470, 532, 670), 48),
    'isopor':     ('props_a', (546, 536, 728, 670), 32),
    'carrinho':   ('props_a', (668, 168, 1030, 670, (660, 528, 724, 672), (984, 466, 1032, 672)), 96),
    'cadeiras':   ('props_a', (979, 474, 1146, 670), 32),
    'prancha':    ('props_a', (1147, 176, 1348, 670), 64),
    'guardasol':  ('props_c', (140, 26, 280, 384), 56),
    'coco':       ('props_c', (440, 100, 630, 330), 20),
    'castelo':    ('props_c', (50, 440, 365, 694), 36),
    'balde':      ('props_c', (418, 462, 676, 698), 26),
    'placa':      ('props_c', (1066, 432, 1318, 698), 44),
    'coqueiro':   ('silh_a', (28, 34, 515, 700), 140),
    'placas':     ('silh_a', (490, 248, 738, 700), 80),
    'mastro':     ('silh_a', (824, 110, 1072, 700), 120),
}
WALLS = {'quiosque', 'loja', 'lanchonete', 'torre', 'plantas', 'cerca', 'mureta'}   # apoiados no topo do chao
SOLID_TOP = {'caixotes', 'isopor', 'cadeiras'}
_cache = {}


def prop_img(name):
    if name not in _cache:
        sheet, box, h = PROPS[name]
        # silh_a: as caixas se sobrepoem (coqueiro x placas); own tira a folha da vizinha.
        # despill: sem a borda magenta do fundo nas folhas do coqueiro (aparecia na arena do Bluey)
        rgb, al, _ = SH.cut_clip(D + sheet + '.jpg', [box], own=sheet == 'silh_a')[0]
        rgb, al = SH.despill(rgb, al)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.rgba_scaled(rgb, al, w, h)
    return _cache[name]


# ------------------------------------------------------------- chao
def _strip(a, h, width):
    return np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((width, h), Image.BOX)).astype(np.float32)


def calcadao_strip():
    """Pedra portuguesa (ondas) + meio-fio + areia: periodo das ondas medido e esticado para 128 px."""
    a = load('chao_tiles_a')[84:322, 34:1346]
    lum = a[20:120].mean(axis=(0, 2))
    lum = lum - lum.mean()
    ac = np.correlate(lum, lum, 'full')[len(lum) - 1:]
    p = int(np.argmax(ac[100:400]) + 100)                 # periodo das ondas em pixels da imagem
    n = max(1, round(128 * a.shape[0] / (LH - WALK_TOP) / p))
    return _strip(a[:, :p * n], LH - WALK_TOP, 128)


def seamless(st, blend=24):
    """Faixa de chao que repete sem emenda: as ultimas colunas se misturam com as primeiras."""
    w = st.shape[1] - blend
    out = st[:, :w].copy()
    for k in range(blend):
        t = (k + 1) / float(blend + 1)
        out[:, k] = st[:, w + k] * (1 - t) + st[:, k] * t
    return out


def areia_strip():
    a = load('chao_calcadao_b')[440:768, 200:1200]
    h = LH - WALK_TOP
    w = round(152 * a.shape[0] / h)
    return seamless(_strip(a[:, :w], h, 152))


def agua_img(w=224):
    rgb, al, _ = SH.cut_clip(D + 'agua_a.jpg', [(0, 180, 1376, 545)])[0]
    # so a agua (e a espuma) entra: os barrancos de areia da arte tinham outra textura e terminavam em corte
    # reto dos dois lados (emenda seca com a areia do chao); sem eles a poca fica direto na areia
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    wat = (b > r + 40) & (g > r + 10)
    wat = ndi.binary_opening(wat, iterations=2)
    lab, n = ndi.label(wat)
    if n:
        big = np.bincount(lab.ravel())[1:].argmax() + 1
        wat = lab == big
        for y in np.nonzero(wat.any(axis=1))[0]:                  # cada linha cheia de ponta a ponta (sem dente)
            xs = np.nonzero(wat[y])[0]
            wat[y, xs.min():xs.max() + 1] = True
    wat = ndi.binary_dilation(wat, iterations=3) & (al > 0)        # contorno escuro e espuma da borda
    return F.rgba_scaled(rgb, wat.astype(np.float32), w, LH - WALK_TOP)


def compose(layout, ground, pits=()):
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground()
    gw = g.shape[1]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    for px in pits:                                         # buraco de agua rasa: o Dante anda devagar
        c, a = agua_img()
        w = min(a.shape[1], LW - px)
        sl = (slice(WALK_TOP, LH), slice(px, px + w))
        rgb[sl] = np.where(a[:, :w, None], c[:, :w], rgb[sl])
        for cx in range((px + 56) // 16, (px + w - 56) // 16 + 1):
            coll[GROUND // 16, cx] = 5                      # solido + agua (bit 4)
    for name, x in layout:
        x -= x % 8
        c, a = prop_img(name)
        h, w = a.shape
        w = min(w, LW - x)
        c, a = c[:, :w], a[:, :w]
        base = WALK_TOP if name in WALLS else GROUND
        y0 = base - h
        sl = (slice(y0, base), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
        if name in SOLID_TOP:
            cols = np.nonzero(a.any(axis=0))[0]
            for cx in range((x + cols.min() + 4) // 16, (x + cols.max() - 4) // 16 + 1):
                coll[y0 // 16, cx] = 2
    return rgb, al, coll


def level(layout, ground, pits=()):
    rgb, al, coll = compose(layout, ground, pits)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundo
def build_sky(img_rows=13):
    """Praia (arte do usuario): cidade, mar e morro; o ceu verde vira degrade liso de fim de tarde."""
    im = Image.open(D + 'fundo_a.jpg').convert('RGB')
    th = img_rows * 8
    tw = 256
    crop_h = 470
    crop_w = round(crop_h * tw / th)
    im = im.crop((0, 60, crop_w, 60 + crop_h)).resize((tw, th), Image.BOX)
    pic = np.array(im).astype(np.float32)
    r, g, b = pic[..., 0], pic[..., 1], pic[..., 2]
    green = ndi.binary_dilation((g > 150) & (r < 140) & (b < 140), iterations=1)
    H = SKY_ROWS * 8
    top_c, bot_c = (66, 120, 196), (250, 196, 140)
    a = np.zeros((H, tw, 3), np.float32)
    for y in range(H):
        t = min(1.0, y / float(H - 1) * 1.5)
        a[y] = [top_c[k] + (bot_c[k] - top_c[k]) * t for k in range(3)]
    top = H - th
    pic = np.where(green[..., None], a[top:], pic)
    a[top:] = pic
    mask = np.zeros(a.shape[:2], bool)
    mask[:top] = True
    mask[top:] = green
    for ty in range(SKY_ROWS):
        rows = slice(ty * 8, ty * 8 + 8)
        m = mask[rows]
        if m.any():
            band = a[rows]
            band[m] = band[m].mean(axis=0)
            a[rows] = band
    a = F.wrap_sky(a)
    al = np.ones(a.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(a, al, 4)
    return idx, cpal + 4, pals


def room_sky():
    """Interior da loja de pranchas (arte do usuario, sem chao) no BG2, igual a quadra da Escola."""
    im = Image.open(D + 'loja_fundo.jpg').convert('RGB')
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = (r > 180) & (b > 180) & (g < 90)
    rows = np.nonzero(~mag.all(axis=1))[0]
    im = im.crop((0, 0, im.width, rows.max() + 1))
    img_h = 150
    w = round(im.width * img_h / im.height)
    im = im.resize((w, img_h), Image.BOX)
    x0 = (w - 256) // 2
    pic = np.array(im).astype(np.float32)[:, x0:x0 + 256]
    H = SKY_ROWS * 8
    out = np.zeros((H, 256, 3), np.float32)
    top = H - img_h - 8
    roof = pic[:6].reshape(-1, 3).mean(axis=0) * 0.6
    for y in range(max(0, top)):
        out[y] = roof
    out[top:top + img_h] = pic
    out[top + img_h:] = pic[-1:]
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def loja_chao_strip():
    a = load('loja_chao')
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = (r > 180) & (b > 180) & (g < 90)
    rows = np.nonzero(~mag.all(axis=1))[0]
    a = a[rows.min():rows.max() + 1]
    w = round(128 * a.shape[0] / (LH - WALK_TOP))
    return _strip(a[:, :w], LH - WALK_TOP, 128)


# ------------------------------------------------------------- areas
ARENA_X = LW - 256
LOJA_X = 360                       # porta da sala secreta (loja "Aluga-se prancha") na area P1

LAYOUT_P1 = [
    ('plantas', 0), ('coqueiro', 120), ('quiosque', 200), ('loja', LOJA_X), ('guardasol', 568), ('caixotes', 600),
    ('isopor', 680), ('mureta', 720), ('coqueiro', 860), ('lanchonete', 960), ('placa', 1100), ('coqueiro', 1180),
    ('plantas', 1320), ('caixotes', 1440), ('mureta', 1520), ('guardasol', 1680),
]
ENEMIES_P1 = [(330, 260, 420, 0), (640, 560, 720, 1), (820, 740, 900, 0), (1060, 980, 1120, 1),
              (1240, 1160, 1300, 0), (1400, 1320, 1460, 1), (1580, 1500, 1640, 0), (1700, 1640, 1740, 1)]

PITS_P2 = (320, 840, 1360)
LAYOUT_P2 = [
    ('coqueiro', 0), ('guardasol', 160), ('castelo', 220), ('cadeiras', 576), ('balde', 640), ('jangada', 700),
    ('torre', 1080), ('isopor', 1240), ('carrinho', 1560), ('prancha', 1680), ('coco', 1760),
]
ENEMIES_P2 = [(250, 180, 300, 0), (600, 560, 700, 1), (760, 700, 820, 0), (1080, 1000, 1150, 1),
              (1250, 1180, 1330, 0), (1600, 1560, 1700, 1), (1700, 1640, 1740, 0)]

LAYOUT_PA = [('coqueiro', ARENA_X - 40), ('guardasol', LW - 40)]


def area(build_level, sky, enemies, onescreen=0):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=True)


AREA_P1 = area(lambda: level(LAYOUT_P1, calcadao_strip), build_sky, ENEMIES_P1)
AREA_P2 = area(lambda: level(LAYOUT_P2, areia_strip, PITS_P2), build_sky, ENEMIES_P2)


def water_mask(pits, w=224):
    """Tiles da agua com prioridade alta: as pernas do Dante (prioridade 2) ficam por tras da agua."""
    m = np.zeros((LH // 8, LW // 8), bool)
    for px in pits:
        m[184 // 8:, (px + 48) // 8:(px + w - 48) // 8] = True
    return m


AREA_P2.prio_mask = lambda: water_mask(PITS_P2)
AREA_PA = area(lambda: level(LAYOUT_PA, areia_strip), build_sky, [])


def loja_level():
    rgb, al, coll = compose([], loja_chao_strip)
    coll[:, :ARENA_X // 16 - 1] = 1                   # so a ultima tela existe
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREA_PL = area(loja_level, room_sky, [], onescreen=1)
AREAS = [('_3', AREA_P1), ('_3b', AREA_P2), ('_3q', AREA_PA), ('_3l', AREA_PL)]


# ------------------------------------------------------------- sprites
def frames_box(sheet, boxes):
    return [(f[0], f[1]) for f in SH.cut_clip(D + sheet + '.jpg', boxes)]


BLUEY_ORDER = ['BL_IDLE', 'BL_W0', 'BL_W1', 'BL_ATK', 'BL_HURT', 'BL_DEAD', 'BL_LAUGH', 'BL_POUNCE', 'BL_DIG', 'BL_MOUND',
               'BL_BURST', 'BL_TF']
SHEET_BOX = [(40, 160, 480, 1095), (470, 160, 945, 1095), (935, 160, 1345, 1095), (1340, 230, 2110, 1095),
             None, (1825, 1165, 2650, 1490)]


def bluey():
    """Bluey Exe: dois conjuntos de 12 quadros 64x64 (forma normal e com raiva), cada um com paleta propria."""
    n = frames_box('bluey_normal', [b for b in SHEET_BOX if b])
    r = frames_box('bluey_raiva', [b for b in SHEET_BOX if b])
    ex = frames_box('bluey_extra_b', [(40, 80, 292, 548), (298, 80, 548, 548), (598, 130, 1012, 548),
                                      (975, 125, 1312, 548)])
    at = frames_box('bluey_ataques_b', [(25, 80, 242, 548), (232, 66, 602, 505, (452, 318, 612, 512)),
                                        (448, 228, 772, 545, (445, 225, 597, 316)),     # sem a pata da pose de cima
                                        (788, 400, 1008, 552), (996, 115, 1362, 545)])
    s1 = 60.0 / n[0][1].shape[0]
    s2 = 60.0 / at[0][1].shape[0]
    specs = []
    for key, base, hurt in (('n', n, ex[0]), ('r', r, ex[1])):
        specs += [(key + nm, f, sc) for nm, f, sc in
                  [('BL_IDLE', base[0], s1), ('BL_W0', base[1], s1), ('BL_W1', base[2], s1), ('BL_ATK', base[3], s1),
                   ('BL_HURT', hurt, s2), ('BL_DEAD', base[4], s1)]]
    specs += [('rBL_LAUGH', at[0], s2), ('rBL_POUNCE', at[1], s2), ('rBL_DIG', at[2], s2), ('rBL_MOUND', at[3], s2),
              ('rBL_BURST', at[4], s2), ('rBL_TF', ex[3], s2), ('nBL_TF', ex[2], s2)]
    # uma paleta so para as duas formas (sem troca de paleta no meio da luta) e sem o verde do fundo
    clean = []
    for nm, (rgb, al), sc in specs:
        g = (rgb[..., 1] > 170) & (rgb[..., 0] < 120) & (rgb[..., 2] < 120)
        clean.append((nm, (rgb, al * ~g), sc))
    pal, fr = F.sprite_set([(nm, f, sc, 64, 64, 'foot') for nm, f, sc in clean])
    sets = {}
    for key in ('n', 'r'):
        d = {}
        for nm in BLUEY_ORDER:
            d[nm] = fr.get(key + nm, fr[key + 'BL_IDLE'])
        sets[key] = (pal, d)
    return sets


def crab_and_shark():
    """Paleta 1 da Praia: tubarao (Tralalero) nas cores 1-7 no lugar da tartaruga, caranguejo nas 8-15 no lugar do minion."""
    t = F.frames('../f3/inimigos')
    s = 62.0 / t[0][1].shape[0]                     # tubarao do tamanho do oValtz (64x64)
    spal, sfr = F.sprite_set([('SH_W0', (t[0][0], t[0][1]), s, 64, 64, 'foot'),
                              ('SH_W1', (t[1][0], t[1][1]), s, 64, 64, 'foot')], ncol=7)
    c = 24.0 / t[7][1].shape[0]

    def crab(i):                                    # so o maior pedaco (tirava a pinca da pose vizinha)
        rgb, al = t[i][0], t[i][1]
        lab, n = ndi.label(al > 0)
        if n > 1:
            sz = np.bincount(lab.ravel())[1:]
            keep = np.isin(lab, 1 + np.nonzero(sz >= 0.15 * sz.max())[0])
            al = al * keep
        return rgb, al
    # fit: a pose mais larga que 32 px diminui em vez de ter a pinca cortada na borda do quadro
    cpal, cfr = F.sprite_set([('M_W0', crab(7), c, 32, 32, 'foot'),
                              ('M_W1', crab(6), c, 32, 32, 'foot'),
                              ('M_W2', crab(8), c, 32, 32, 'foot'),
                              ('M_HURT', crab(9), c, 32, 32, 'foot')], ncol=8, fit=True)
    out = dict(sfr)
    for k, f in cfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(spal) + list(cpal), out
