"""Fase 2 (Escola) a partir das artes do usuario (ref/f2/).
Usa as mesmas funcoes da fase 1 (stage1.py) para recorte, quantizacao e paletas."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import stage1 as F
from stage1 import LH, LW, GROUND, WALK_TOP

P = '../f2/'          # relativo a ref/f1/ (stage1.frames usa ref/f1/ como base)


def fr(name, i):
    return F.fr2(P + name, i)


# ------------------------------------------------------------- cenario
PROPS = {
    'mural':    (P + 'walls_b', [0], 112),
    'mural2':   (P + 'walls', [0], 0),          # nao usado (folha sem fundo)
    'avisos':   (P + 'walls_b', [1], 88),     # topo em y=80 (linha de 16 da colisao)
    'portao':   (P + 'walls_b', [2], 104),
    'portao_escola': ('fx',),                 # portao unico da sala secreta (ref/lote5/portao_escola.png, tools/fx_assets.py)
    'arvore':   (P + 'silh', [0], 112),     # 112 (era 120): na linha dos pes cabe no limite de tiles
    'quadra':   (P + 'silh', [1], 72),
    'bola':     (P + 'props', [0], 14),
    'livros':   (P + 'props', [1], 18),
    'mochila':  (P + 'props', [2], 22),
    'mangas':   (P + 'props', [3], 16),
    'bebedouro': (P + 'props', [4], 32),    # topo em y=144
    'lixeira':  (P + 'props', [5], 32),
    'planta':   (P + 'props', [6], 26),
    'bandeira': (P + 'props', [7], 40),
    # fachadas extras (folhas com predios grudados: recorte por caixa na imagem original)
    'escola':   ('box', 'fachadas_a', (0, 262, 442, 672), 112),
    'casa':     ('box', 'fachadas_a', (452, 316, 752, 672), 96),
    'cantina':  ('box', 'fachadas_a', (758, 316, 1054, 674), 104),
    'casa2':    ('box', 'fachadas_b', (40, 398, 614, 664), 80),
    'cantina2': ('box', 'fachadas_b', (638, 405, 1004, 664), 88),
    'portao2':  ('box', 'fachadas_b', (0, 112, 492, 374), 88),
    'quadra_f': ('box', 'fachadas_b', (1022, 56, 1376, 664), 136),
}
WALLS = {'mural', 'avisos', 'portao', 'portao_escola', 'escola', 'casa', 'cantina', 'casa2', 'cantina2', 'portao2', 'quadra_f'}            # apoiados no topo da calcada
SOLID_TOP = {'bebedouro', 'lixeira', 'avisos'}     # o mural de avisos vira plataforma (bau escondido)
FREE = {'arvore', 'quadra', 'portao', 'portao_escola'}    # soltos (nao sao parede): base na linha dos pes, como o Dante

LAYOUT = [
    ('mural', 0), ('mochila', 120), ('mural', 160), ('lixeira', 300), ('avisos', 352),
    ('bebedouro', 480), ('arvore', 520), ('planta', 664), ('mural', 704),
    ('livros', 840), ('portao_escola', 880), ('bebedouro', 1000), ('avisos', 1048),
    ('bola', 1176), ('arvore', 1208), ('bebedouro', 1360), ('mural', 1408),
    ('quadra', 1560), ('mangas', 1700), ('bandeira', 1736),
]
# inimigos (x, limite esq, limite dir, tipo 0 minion / 1 tartaruga)
ENEMIES = [(330, 290, 460, 1), (560, 520, 660, 0), (760, 700, 840, 1), (1010, 990, 1080, 0),
           (1120, 1080, 1240, 1), (1300, 1260, 1400, 0), (1450, 1420, 1510, 1)]
ARENA_X = LW - 256
# sala secreta (entra pelo portao de x=880 com seta para cima): 32 colunas de 8 px copiadas do mapa
# chao vazio | portao | mural colorido | chao vazio
ROOM_COLS = [56, 57] + list(range(109, 123)) + list(range(20, 34)) + [56, 57]
CP_MID = 760


def room_fill(lmap, tiles, pals, wall=(150, 136, 112), roof=(60, 52, 56)):
    """A sala secreta nao tem BG2 (o main.c desliga o ceu): o vazio das colunas da sala vira parede com tiles
    lisos que a area ja tem (nenhum tile novo). Teto escuro nas 3 primeiras linhas, parede clara no resto."""
    cand = {}
    for word in np.unique(lmap):
        t = tiles[int(word) & 0x3FF]
        v = int(t[0, 0])
        if v and (t == v).all():
            pal = (int(word) >> 10) & 7
            cand[int(word) & ~0xC000] = np.array(pals[pal - 1][v - 1], float)

    def near(c):
        return min(cand, key=lambda w: ((cand[w] - np.array(c)) ** 2).sum())
    out = lmap.copy()
    w_wall, w_roof = near(wall), near(roof)
    for c in ROOM_COLS:
        for r in range(GROUND // 8):
            if (int(out[r, c]) & 0x3FF) == 0:
                out[r, c] = w_roof if r < 3 else w_wall
    return out


def prop_img(name):
    e = PROPS[name]
    if e[0] == 'fx':
        import fx_assets
        return fx_assets.portao_escola()
    if e[0] == 'box':
        import sheets as SH
        _, sheet, box, h = e
        rgb, al, _ = SH.cut_clip('ref/f2/%s.jpg' % sheet, [box])[0]
        w = round(al.shape[1] * h / al.shape[0])
        return F.rgba_scaled(rgb, al, w, h)
    sh, ids, h = e
    return F.obj_img(sh, ids, h=h)


def compose_level(layout=None):
    layout = layout or LAYOUT
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = F.ground_strip()
    gh, gw = g.shape[:2]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    imgs = {}
    for name, x in layout:
        if name not in imgs:
            imgs[name] = prop_img(name)
        c, a = imgs[name]
        h, w = a.shape
        w = min(w, LW - x)
        c, a = c[:, :w], a[:, :w]
        base = GROUND if name in FREE else WALK_TOP if name in WALLS or name in ('arvore', 'quadra') else GROUND
        y0 = base - h
        sl = (slice(y0, base), slice(x, x + w))
        rgb[sl] = np.where(a[:, :, None], c, rgb[sl])
        al[sl] |= a
        if name in SOLID_TOP:
            row = y0 // 16
            cols = np.nonzero(a.any(axis=0))[0]
            for cx in range((x + cols.min() + 4) // 16, (x + cols.max() - 4) // 16 + 1):
                coll[row, cx] = 2
    return rgb, al, coll


def build_level(layout=None):
    rgb, al, coll = compose_level(layout)
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


# ------------------------------------------------------------- fundo
SKY_ROWS = F.SKY_ROWS                 # 22 linhas de tiles
SKY_TOP = (72, 116, 184)              # fim de tarde: azul em cima, laranja perto do horizonte
SKY_BOT = (250, 176, 120)


def build_sky(img_rows=11):
    """Bairro com a escola (arte do usuario). O ceu verde vira faixas lisas de degrade."""
    im = Image.open('ref/f2/bairro.jpg').convert('RGB')
    W0, H0 = im.size
    th = img_rows * 8
    sc = th / H0
    im = im.resize((max(256, round(W0 * sc)), th), Image.BOX)
    tw = 32 * 8
    x0 = (im.width - tw) // 2
    pic = np.array(im).astype(np.float32)[:, x0:x0 + tw]
    r, g, b = pic[..., 0], pic[..., 1], pic[..., 2]
    green = (g > 150) & (r < 140) & (b < 140)
    green = ndi.binary_dilation(green, iterations=1)
    H = SKY_ROWS * 8
    a = np.zeros((H, tw, 3), np.float32)
    top_rows = H - th
    for y in range(H):
        t = y / float(H - 1)
        a[y] = [SKY_TOP[k] + (SKY_BOT[k] - SKY_TOP[k]) * min(1.0, t * 1.4) for k in range(3)]
    sky_band = a[top_rows:].copy()
    pic = np.where(green[..., None], sky_band, pic)
    a[top_rows:] = pic
    # faixas lisas por linha de tile onde e ceu (economiza tiles)
    mask = np.zeros(a.shape[:2], bool)
    mask[:top_rows] = True
    mask[top_rows:] = green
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


# ------------------------------------------------------------- sprites
B67_EXTRA = ['B_DANCE0', 'B_DANCE1', 'B_DRIB0', 'B_DRIB1', 'B_THROW']


def boss_and_shot():
    """67: quadros 64x48 (mesmo lugar do ET) + extras (danca six seven, corrida quicando a bola, arremesso)
    + bola de basquete 16x16. Tudo numa paleta so."""
    import sheets as SH
    s = 46.0 / F.frames(P + 'boss67')[0][1].shape[0]
    names = ['ET_IDLE', 'ET_W0', 'ET_W1', 'ET_SHOOT', 'ET_HURT', 'ET_DEAD']
    specs = [(n, fr('boss67', i), s, 64, 48, 'center' if n in ('ET_HURT', 'ET_DEAD') else 'head')
             for i, n in enumerate(names)]
    dance = SH.cut_clip('ref/f2/boss67_extra_b.jpg', [(15, 190, 232, 550), (240, 190, 478, 550)])
    ea = F.frames(P + 'boss67_extra_a')
    s2 = 46.0 / ea[2][1].shape[0]
    specs += [('B_DANCE0', dance[0][:2], s2, 64, 48, 'foot'), ('B_DANCE1', dance[1][:2], s2, 64, 48, 'foot'),
              ('B_DRIB0', ea[2][:2], s2, 64, 48, 'foot'), ('B_DRIB1', ea[3][:2], s2, 64, 48, 'foot'),
              ('B_THROW', ea[4][:2], s2, 64, 48, 'foot'), ('BALL', ea[5][:2], 13.0 / max(ea[5][1].shape), 16, 16, 'center')]
    pal, frames = F.sprite_set(specs)
    for n in ('ET_HURT', 'ET_DEAD'):                       # apoiados no chao
        d = frames[n]
        ys = np.nonzero(d.any(axis=1))[0]
        frames[n] = np.roll(d, 47 - ys.max(), axis=0)
    return pal, frames


def shot67(pal):
    P_ = np.array(pal, np.float32)

    def near(c):
        return int(((P_ - np.array(c)) ** 2).sum(axis=1).argmin()) + 1
    art = [
        "................",
        "..KKKK...KKKKKK.",
        ".KYYYYK..KYYYYYK",
        "KYYKKK...KKKKYYK",
        "KYYK.......KYYK.",
        "KYYYYYK...KYYK..",
        "KYYKKYYK..KYYK..",
        "KYYK.KYK.KYYK...",
        "KYYK.KYK.KYYK...",
        ".KYYYYK..KYYK...",
        "..KKKK...KKKK...",
        "................",
    ]
    a = np.zeros((16, 16), np.uint8)
    K, Y = near((20, 20, 30)), near((250, 220, 90))
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            a[y + 2, x] = K if ch == 'K' else Y if ch == 'Y' else 0
    return a


def turtle_and_minion():
    """Paleta 1 da fase 2: tartaruga nas cores 1-7, minion nas 8-15 (mesmo lugar da fase 1)."""
    t = F.frames(P + 'tartaruga')
    s = 31.0 / t[0][1].shape[0]
    tpal, tfr = F.sprite_set([('T_W0', fr('tartaruga', 0), s, 32, 32, 'head'),
                              ('T_W1', fr('tartaruga', 1), s, 32, 32, 'head'),
                              ('T_SHELL', fr('tartaruga', 2), s, 32, 32, 'center'),
                              ('T_HURT', fr('tartaruga', 4), s, 32, 32, 'head')], ncol=7)
    for n in ('T_SHELL',):
        d = tfr[n]
        ys = np.nonzero(d.any(axis=1))[0]
        tfr[n] = np.roll(d, 31 - ys.max(), axis=0)
    mpal, _, mfr = F.minion_and_plane()
    out = dict(tfr)
    for k in ('M_W0', 'M_W1', 'M_HURT'):
        out[k] = mfr[k]
    return list(tpal) + list(mpal[7:]), out


def chest_and_holo(misc_pal):
    """Bau (fechado, aberto com o raio) na paleta 3 e o holograma do oValtz (paleta propria, translucida)."""
    P_ = np.array(misc_pal, np.float32)
    import sheets as SH
    import ref_sprites as R
    out = {}
    # bau novo (ref/f8/itens_bau.jpg): fechado e aberto na mesma escala (o aberto e mais alto pela tampa)
    from PIL import Image as _I
    src = np.array(_I.open('ref/f8/itens_bau.jpg').convert('RGB')).astype(np.float32)
    for n, box in (('CHEST0', (40, 420, 330, 730)), ('CHEST1', (360, 390, 680, 730))):
        x0, y0, x1, y1 = box
        c = src[y0:y1, x0:x1]
        r, g, b = c[..., 0], c[..., 1], c[..., 2]
        al = ~((r > 170) & (b > 170) & (g < 110))
        al &= ~((b > 150) & (g > 150) & (r < 140))          # sem o brilho azul de dentro do bau aberto
        a = SH.vote(c, al.astype(np.float32), 31.0 / 320, P_, 32, 32, 'foot')
        out[n] = R.outline(a, P_)
    hpal, hfr = F.sprite_set([('HOLO', fr('bau_holograma', 4), 62.0 / F.frames(P + 'bau_holograma')[4][1].shape[0],
                               64, 64, 'head')], ncol=15, outline=False)
    return out, hpal, hfr['HOLO']


# ============================================================ AREAS DA ESCOLA (fase 3x maior)
# A Escola tem 4 areas de 1792 px ligadas por transicao (tela escurece): rua (A), patio (B),
# corredor ate a quadra (C) e a quadra (Q, arena do 67). Cada area tem tiles proprios.
from types import SimpleNamespace

DUMMY = (4000, 4000, 4000, 0)         # inimigo que nunca aparece (todas as areas tem o mesmo numero)
N_EN = 8


def pad_en(lst):
    return list(lst) + [DUMMY] * (N_EN - len(lst))


LAYOUT_A = [l for l in LAYOUT if l[0] not in ('quadra', 'mangas', 'bandeira')] + [('mangas', 1560), ('escola', 1640)]
ENEMIES_A = ENEMIES + [(1600, 1540, 1640, 0)]

LAYOUT_B = [
    ('bandeira', 16), ('lixeira', 200), ('cantina', 256), ('mochila', 368), ('bebedouro', 416), ('avisos', 472),
    ('bebedouro', 592), ('arvore', 640), ('casa', 840), ('livros', 944), ('lixeira', 992), ('avisos', 1040),
    ('bebedouro', 1160), ('avisos', 1208), ('arvore', 1330), ('planta', 1520), ('cantina2', 1560), ('bola', 1720),
]
ENEMIES_B = [(300, 250, 400, 0), (560, 440, 620, 1), (720, 640, 820, 0), (900, 830, 980, 1),
             (1120, 1020, 1180, 0), (1290, 1180, 1340, 1), (1450, 1380, 1540, 0), (1650, 1560, 1720, 1)]

LAYOUT_C = [
    ('mural', 0), ('lixeira', 140), ('avisos', 200), ('bebedouro', 320), ('avisos', 370), ('mural', 520),
    ('mochila', 660), ('arvore', 700), ('bebedouro', 900), ('avisos', 960), ('mural', 1100), ('livros', 1240),
    ('casa', 1290), ('bandeira', 1400), ('quadra', 1470), ('quadra_f', LW - 80),
]
ENEMIES_C = [(250, 180, 330, 1), (450, 380, 520, 0), (620, 540, 700, 1), (800, 700, 880, 0),
             (1000, 930, 1080, 1), (1200, 1120, 1280, 0), (1380, 1300, 1450, 1), (1560, 1480, 1640, 0)]


def area(layout, enemies, **kw):
    layout = [(n, x - x % 8) for n, x in layout]        # tudo alinhado em 8 px: objetos repetidos reaproveitam os tiles
    ns = SimpleNamespace(ENEMIES=pad_en(enemies), build_sky=build_sky,
                         build_level=lambda: build_level(layout), **kw)
    return ns


AREA_A = area(LAYOUT_A, ENEMIES_A, ROOM_COLS=ROOM_COLS)
AREA_B = area(LAYOUT_B, ENEMIES_B)
AREA_C = area(LAYOUT_C, ENEMIES_C)


# ------------------------------------------------------------ quadra (arena do 67)
def quadra_level():
    im = Image.open('ref/f2/quadra_chao.jpg').convert('RGB')
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = (r > 180) & (b > 180) & (g < 90)
    rows = np.nonzero(~mag.all(axis=1))[0]
    a = a[rows.min():rows.max() + 1]
    h = LH - WALK_TOP
    w = round(a.shape[1] * h / a.shape[0])
    strip = np.array(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((w, h), Image.BOX)).astype(np.float32)
    period = 64
    tile = strip[:, 8:8 + period]
    rgb = np.zeros((LH, LW, 3), np.float32)
    for x in range(0, LW, period):
        rgb[WALK_TOP:, x:x + period] = tile[:, :min(period, LW - x)]
    al = np.zeros((LH, LW), bool)
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    idx, cpal, pals = F.quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll


def quadra_sky(img_h=168):          # 168: a arte vai ate o alto da tela (antes 150 + faixa escura de teto)
    """Fundo da quadra (arquibancada) no BG2; o topo que sobra vira o telhado escuro liso."""
    im = Image.open('ref/f2/quadra_fundo.jpg').convert('RGB')
    a = np.array(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mag = (r > 180) & (b > 180) & (g < 90)
    rows = np.nonzero(~mag.all(axis=1))[0]
    im = im.crop((0, 0, im.width, rows.max() + 1))
    w = round(im.width * img_h / im.height)
    im = im.resize((w, img_h), Image.BOX)
    tw = 256
    x0 = (w - tw) // 2
    pic = np.array(im).astype(np.float32)[:, x0:x0 + tw]
    H = SKY_ROWS * 8
    out = np.zeros((H, tw, 3), np.float32)
    top = H - img_h - 8                     # o chao da arena cobre as ultimas 8 linhas
    roof = pic[:6].reshape(-1, 3).mean(axis=0) * 0.6
    for y in range(max(0, top)):
        out[y] = roof * (0.7 + 0.3 * y / max(1, top))
    out[top:top + img_h] = pic
    out[top + img_h:] = pic[-1:]
    al = np.ones(out.shape[:2], bool)
    idx, cpal, pals = F.quantize_tiles_a(out, al, 4)
    return idx, cpal + 4, pals


AREA_Q = SimpleNamespace(ENEMIES=pad_en([]), build_level=quadra_level, build_sky=quadra_sky)
AREAS = [('_2', AREA_A), ('_2b', AREA_B), ('_2c', AREA_C), ('_2q', AREA_Q)]
