"""Fase 7 (Espaco / Lua) a partir das artes do usuario (ref/f7/).
Areas: superficie da lua com a base alien (E1), dentro da base (E2: esteiras e campos de energia),
arena do Sahur no Bombardiro Crocodilo (EA) e a sala secreta "NAO ENTRE" (EL, porta-retrato)."""
from types import SimpleNamespace

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
import stage2 as E
import stage3 as P
import sheets as SH
from stage1 import LH, LW, GROUND, WALK_TOP, SKY_ROWS

D = 'ref/f7/'


def load(name):
    return np.array(Image.open(D + name + '.jpg').convert('RGB')).astype(np.float32)


def _strip(a, h, width):
    return np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((width, h), Image.BOX)).astype(np.float32)


# ------------------------------------------------------------- chaos (56 px)
def chao_lua():
    """Rocha da lua com a estrutura de metal embaixo (chao_lua)."""
    a = load('chao_lua')[215:570, 0:688]
    h = LH - WALK_TOP
    w = round(688 * h / a.shape[0] / 8) * 8 + 12      # a faixa repete em multiplos de 8 px (tiles iguais)
    return P.seamless(_strip(a, h, w), blend=12)


def _base_piece(box, h):
    a = load('chao_base')[box[1]:box[3], box[0]:box[2]]
    w = round(a.shape[1] * h / a.shape[0])
    return _strip(a, h, w)


def chao_metal():
    a = load('chao_base')[104:292, 34:663]
    h = LH - WALK_TOP
    w = round(a.shape[1] * h / a.shape[0] / 8) * 8 + 8
    return P.seamless(_strip(a, h, w), blend=8)


def _tiled(box, period, width=96):
    """Pedaco que repete: recorta um periodo (multiplo de 8 px depois da escala) e repete ate width."""
    p = _base_piece(box, LH - WALK_TOP)
    blk = p[:, 8:8 + period]
    return np.tile(blk, (1, width // period + 1, 1))[:, :width]


def esteira():
    return _tiled((712, 108, 1350, 312), 24)


def energia():
    return _tiled((712, 448, 1350, 676), 32)


# ------------------------------------------------------------- objetos
PROPS = {
    'cupula':    ('base_a', (9, 61, 358, 719), 96, True),
    'garagem':   ('base_a', (365, 233, 751, 719), 72, True),
    'torre':     ('base_a', (757, 23, 999, 719), 128, False),
    'cozinha':   ('base_a', (1005, 215, 1373, 719), 88, True),
    'antena':    ('props_d', (1181, 32, 1335, 547), 96, False),
    'caixas':    ('props_d', (29, 49, 338, 547), 48, False),
    'tanque':    ('props_d', (648, 38, 1020, 272), 32, False),
    'pedra':     ('props_d', (35, 599, 206, 736), 20, False),
    'cone':      ('props_d', (574, 634, 682, 736), 16, False),
    'bandeira':  ('props_d', (711, 577, 842, 736), 24, False),
    'cristal':   ('props_d', (866, 623, 991, 736), 18, False),
    'capacete':  ('props_d', (1199, 599, 1347, 742), 16, False),
    'computador': ('props_a', (820, 58, 1126, 375), 40, False),
    'capsula':   ('props_a', (800, 390, 1154, 745), 48, False),
    'gerador':   ('props_a', (468, 419, 765, 745), 40, False),
    'torre2':    ('props_a', (1137, 39, 1358, 745), 104, False),
    'painel':    ('base_b', (28, 473, 468, 713), 80, True),
    'tubo':      ('base_b', (479, 479, 977, 713), 72, True),
    'naoentre':  ('base_b', (1000, 473, 1345, 713), 80, True),     # porta da sala secreta
    'parabolica': ('silh_a', (1107, 161, 1327, 633), 72, False),
}
WALLS = {'cupula', 'garagem', 'torre', 'cozinha', 'antena', 'torre2', 'painel', 'tubo', 'naoentre', 'parabolica'}
SOLID_TOP = {'caixas', 'tanque', 'computador', 'gerador'}
GLOW = {'antena', 'parabolica'}
FREE = {'cupula', 'garagem', 'torre', 'cozinha', 'antena', 'torre2', 'parabolica'}   # na lua: pisam na rocha (linha dos pes)
_cache = {}


def K_clean(path, box, own=False):
    rgb, al, _ = SH.cut_clip(path, [box], own=own)[0]
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    bad = (r > 140) & (b > 140) & (g < 0.55 * np.minimum(r, b))
    # verde vivo so e fundo em folha de fundo verde: nas folhas magenta ele furava luzes e telas (torre, computador)
    a = np.array(Image.open(path).convert('RGB'))
    if a[:6, :, 1].mean() > 150 and a[:6, :, 0].mean() < 120:
        bad |= (g > 170) & (r < 120) & (b < 120)
    return rgb, al * ~ndi.binary_dilation(bad, iterations=1)


def prop_img(name):
    if name not in _cache:
        sheet, box, h, fill = PROPS[name]
        # own: a caixa pegava pedaco do vizinho (o "espeto" solto ao lado da antena, a lava ao lado da lojinha)
        rgb, al = K_clean(D + sheet + '.jpg', box, own=True)
        if name in GLOW:                         # brilho ciano fora do contorno (parabolica): sai so o de fora
            r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
            cy = (g > 150) & (b > 170) & (r < 140) & (al > 0)
            lab, _ = ndi.label(cy | (al <= 0))
            out = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
            al = al * ~(np.isin(lab, out[out > 0]) & cy)
        if fill:
            al = ndi.binary_fill_holes(al > 0).astype(np.float32)
        w = round(al.shape[1] * h / al.shape[0])
        _cache[name] = F.trim_bottom(*F.rgba_scaled(rgb, al, w, h))
    return _cache[name]


def compose(layout, ground, pits=(), belts=()):
    """pits: campos de energia (queimam como a lava, colisao 9); belts: esteiras (empurram para a direita, colisao 17)."""
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground()
    gw = g.shape[1]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    for (xs, piece, code) in [(pits, energia, 9), (belts, esteira, 17)]:
        for px in xs:
            c = piece()
            w = min(c.shape[1], LW - px)
            w -= w % 8
            rgb[WALK_TOP:, px:px + w] = c[:, :w]
            for cx in range((px + (16 if code == 9 else 8)) // 16, (px + w - (16 if code == 9 else 8)) // 16):   # campo de energia: 64 px de colisao (05)
                coll[GROUND // 16, cx] = code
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
                coll[max(0, (y0 + 4) // 16), cx] = 2
    return rgb, al, coll


def level(layout, ground, pits=(), belts=()):
    rgb, al, coll = compose(layout, ground, pits, belts)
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


def star_sky(sky_name):
    """Ceu estrelado que repete um bloco de 64x64 (poucos tiles)."""
    H = SKY_ROWS * 8
    a = np.array(Image.open(D + sky_name + '.jpg').convert('RGB').resize((688, 384), Image.BOX)).astype(np.float32)
    blk = a[40:104, 300:364]
    return np.tile(blk, (H // 64 + 1, 4, 1))[:H, :256]


def _sky(pic, sky_name, roof=False, wrap=False):
    """Ceu estrelado em cima; os pixels verdes da arte viram ceu. roof: dentro da base, o teto repete o alto da arte."""
    H = SKY_ROWS * 8
    th = pic.shape[0]
    sky = star_sky(sky_name)
    if roof:
        y = H - th
        while y > 0:
            n = min(32, y)
            sky[y - n:y] = pic[32 - n:32]
            y -= n
    r, g, b = pic[..., 0], pic[..., 1], pic[..., 2]
    green = ndi.binary_dilation((g > 170) & (r < 120) & (b < 120), iterations=1)
    out = sky.copy()
    top = H - th
    out[top:] = np.where(green[..., None], sky[top:], pic)
    if wrap:                                     # area que rola: as estrelas ja repetem; a arte e o teto nao
        if roof:
            out = F.wrap_sky(out)
        else:
            out[top:] = F.wrap_sky(out[top:])
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


def build_sky():
    return _sky(_pic('fundo_lua', 12, y0=190), 'ceu', wrap=True)     # y0 190 (era 250): a base escura da arte ficava como faixa preta sobre o chao


def base_sky():
    """Dentro da base: janelas para o espaco (ceu_b com a silhueta da base embaixo)."""
    return _sky(_pic('ceu_b', 9), 'ceu_b', roof=True, wrap=True)


def arena_sky():
    return _sky(_pic('fundo_lua_b', 14, y0=70), 'ceu')                # sem as ultimas ~90 linhas escuras da arte (faixa preta perto do chao)


def room_sky():
    return _sky(_pic('ceu_b', 10), 'ceu_b', roof=True)


# ------------------------------------------------------------- areas
ARENA_X = LW - 256
NAOENTRE_X = 1180                 # porta "NAO ENTRE" (sala secreta) dentro da base

LAYOUT_E1 = [
    ('pedra', 40), ('cupula', 110), ('cone', 260), ('antena', 300), ('caixas', 400), ('garagem', 470),
    ('cristal', 600), ('bandeira', 680), ('torre', 760), ('pedra', 880), ('tanque', 940), ('cozinha', 1040),
    ('capacete', 1180), ('parabolica', 1240), ('cristal', 1360), ('cupula', 1420), ('caixas', 1560), ('pedra', 1660),
    ('antena', 1700),
]
ENEMIES_E1 = [(330, 260, 440, 0), (560, 500, 640, 1), (720, 660, 780, 0), (900, 860, 1000, 1),
              (1150, 1100, 1220, 0), (1300, 1250, 1400, 1), (1500, 1460, 1560, 0), (1640, 1600, 1720, 1)]

PITS_E2 = (420, 1000, 1500)
BELTS_E2 = (180, 760, 1300)
LAYOUT_E2 = [
    ('painel', 0), ('computador', 120), ('tubo', 330), ('gerador', 560), ('painel', 640), ('capsula', 880),
    ('naoentre', NAOENTRE_X), ('computador', 1440), ('painel', 1640),
]
ENEMIES_E2 = [(300, 260, 360, 0), (620, 580, 700, 1), (720, 700, 750, 0), (950, 900, 990, 1),
              (1120, 1080, 1170, 0), (1400, 1340, 1460, 1), (1450, 1420, 1490, 0), (1700, 1650, 1750, 1)]

LAYOUT_EA = [('antena', ARENA_X - 60)]


def area(build_level, sky, enemies, onescreen=0):
    return SimpleNamespace(ENEMIES=E.pad_en(enemies), build_level=build_level, build_sky=sky, ONESCREEN=onescreen,
                           BIG1=True)


AREA_E1 = area(lambda: level(LAYOUT_E1, chao_lua), build_sky, ENEMIES_E1)
AREA_E2 = area(lambda: level(LAYOUT_E2, chao_metal, PITS_E2, BELTS_E2), base_sky, ENEMIES_E2)
AREA_EA = area(lambda: level(LAYOUT_EA, chao_lua), arena_sky, [])


def room_level():
    rgb, al, coll = compose([('painel', ARENA_X), ('computador', ARENA_X + 120), ('capsula', ARENA_X + 190)], chao_metal)
    coll[:, :ARENA_X // 16 - 1] = 1
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


AREA_EL = area(room_level, room_sky, [], onescreen=1)
AREAS = [('_7', AREA_E1), ('_7b', AREA_E2), ('_7q', AREA_EA), ('_7l', AREA_EL)]


# ------------------------------------------------------------- sprites
def _frames(path, boxes, green=True):
    """green=False: nao apaga verde vivo (rosto dos ETs)."""
    out = []
    for rgb, al, _ in SH.cut_clip(path, boxes):
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        bad = ((r > 100) & (b > 100) & (g < 0.62 * np.minimum(r, b)))
        if green:
            bad |= (g > 150) & (g > r + 50) & (g > b + 50)
        al = al * ~ndi.binary_dilation(bad, iterations=1)
        lab, n = ndi.label(al > 0)
        if n > 1:
            sz = ndi.sum(al > 0, lab, range(1, n + 1))
            for i in range(n):
                if sz[i] < 0.08 * sz.max():
                    al[lab == i + 1] = 0
        out.append((rgb, al))
    return out


# Bombardiro (aviao 128x64) e Sahur a pe (64x64): mesmos nomes de quadro nas duas folhas
S7_ORDER = ['S7_IDLE', 'S7_W0', 'S7_W1', 'S7_ATK', 'S7_JUMP', 'S7_HURT', 'S7_DEAD', 'S7_X']
PLANE_SRC = {'S7_IDLE': (22, 49, 474, 270), 'S7_W0': (493, 48, 921, 273), 'S7_W1': (22, 469, 480, 755),
             'S7_ATK': (978, 49, 1347, 322), 'S7_JUMP': (22, 49, 474, 270), 'S7_HURT': (519, 430, 929, 743),
             'S7_DEAD': (931, 387, 1356, 755), 'S7_X': (493, 48, 921, 273)}
SAHUR_SRC = {'S7_IDLE': (28, 88, 233, 371), 'S7_W0': (275, 112, 588, 370), 'S7_W1': (266, 450, 571, 720),
             'S7_ATK': (943, 100, 1274, 370), 'S7_JUMP': (667, 22, 895, 350), 'S7_HURT': (29, 438, 235, 720),
             'S7_DEAD': (980, 597, 1357, 749), 'S7_X': (596, 432, 866, 720)}


def plane():
    """Sahur no Bombardiro Crocodilo: quadros 128x64 (o aviao vira para a esquerda: a arte olha para a direita)."""
    specs = []
    for n in S7_ORDER:
        rgb, al = _frames(D + 'croc_b.jpg', [PLANE_SRC[n]])[0]
        sc = min(126.0 / al.shape[1], 62.0 / al.shape[0])
        specs.append((n, (rgb, al), sc, 128, 64, 'center'))
    return F.sprite_set(specs)


def sahur():
    specs = []
    base = None
    for n in S7_ORDER:
        rgb, al = _frames(D + 'sahur_b.jpg', [SAHUR_SRC[n]])[0]
        if base is None:
            base = 60.0 / al.shape[0]
        sc = min(base, 59.0 / al.shape[1], 63.0 / al.shape[0])     # 59: o taco nao encosta mais na borda do 64x64
        specs.append((n, (rgb, al), sc, 64, 64, 'foot'))
    return F.sprite_set(specs)


ALIEN_BOX = [(1850, 450, 2274, 1069), (560, 449, 891, 1069), (995, 449, 1327, 1069)]
DISCO_BOX = [(25, 232, 267, 456), (292, 266, 531, 456)]


def alien_and_disco():
    """Paleta 1: disco voador (64x64, lugar do tubarao) nas cores 1-7, ET verde (32x48, lugar do minion) nas 8-15."""
    b = _frames(D + 'disco.jpg', DISCO_BOX, green=False)
    sb = 56.0 / b[0][1].shape[1]
    bpal, bfr = F.sprite_set([('SH_W0', b[0], sb, 64, 64, 'foot'), ('SH_W1', b[1], sb, 64, 64, 'foot')], ncol=7)
    s = _frames(D + 'et_verde_a.jpg', ALIEN_BOX, green=False)
    ss = 46.0 / s[1][1].shape[0]
    spal, sfr = F.sprite_set([('M_W0', s[1], ss, 32, 48, 'head'), ('M_W1', s[2], ss, 32, 48, 'head'),
                              ('M_HURT', s[0], ss, 32, 48, 'head')], ncol=8)
    out = dict(bfr)
    for k, f in sfr.items():
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(bpal) + list(spal), out


def bomb16(pal):
    """Bomba que o Bombardiro solta (16x16) na paleta do chefe."""
    P_ = np.array(pal, np.float32)

    def near(c):
        return 1 + int(np.argmin(((P_ - np.array(c, np.float32)) ** 2).sum(1)))
    k, d, l, f = near((20, 20, 24)), near((60, 64, 70)), near((150, 150, 160)), near((255, 170, 40))
    a = np.zeros((16, 16), np.uint8)
    yy, xx = np.mgrid[0:16, 0:16]
    r = np.hypot(xx - 7.5, yy - 9)
    a[r <= 6.2] = k
    a[r <= 5.2] = d
    a[(np.hypot(xx - 5.5, yy - 7) <= 1.6)] = l
    a[1:4, 7:9] = k
    a[0:2, 9:11] = f
    return a


def photo32(pal):
    """Porta-retrato da familia (ref/f8/porta_retrato.jpg) em 32x32: mae, Dante e o pai com o X vermelho."""
    import build_snes as B
    return B.art_item('ref/f8/porta_retrato.jpg', 0, 32, 32, pal, 31)

