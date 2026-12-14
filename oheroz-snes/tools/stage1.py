"""Fase 1 (Cidade) a partir das artes geradas no Nano Banana (ref/f1/)."""
import numpy as np
from PIL import Image

import sheets as SH
import ref_sprites as R

F1 = 'ref/f1/'
LW, LH = 1792, 224          # fase em pixels
GROUND = 176                # onde os pes pisam (linha 11 de celulas de 16)
WALK_TOP = 168              # topo da calcada


# ------------------------------------------------------------ recortes
_cache = {}


def frames(name):
    if name not in _cache:
        out = []
        for rgb, al, pos in SH.split_wide(SH.cut_grid(F1 + name + '.jpg')):
            r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
            pink = (r > 140) & (b > 140) & (g < 0.62 * np.minimum(r, b))    # sobra do fundo magenta
            out.append((rgb, al * ~pink, pos))
        _cache[name] = out
    return _cache[name]


def merge(fr, ids):
    """Junta varios recortes (pedacos de um mesmo quadro) num so."""
    x0 = min(fr[i][2][0] for i in ids)
    y0 = min(fr[i][2][1] for i in ids)
    x1 = max(fr[i][2][0] + fr[i][1].shape[1] for i in ids)
    y1 = max(fr[i][2][1] + fr[i][1].shape[0] for i in ids)
    rgb = np.zeros((y1 - y0, x1 - x0, 3), np.float32)
    al = np.zeros((y1 - y0, x1 - x0), np.float32)
    for i in ids:
        r, a, (x, y) = fr[i]
        h, w = a.shape
        sl = (slice(y - y0, y - y0 + h), slice(x - x0, x - x0 + w))
        rgb[sl] = np.where(a[:, :, None] > 0, r, rgb[sl])
        al[sl] = np.maximum(al[sl], a)
    return rgb, al, (x0, y0)


def rgba_scaled(rgb, al, w, h):
    """Recorte -> imagem RGBA reduzida (media das cores opacas, alfa por limiar)."""
    pre = rgb * al[:, :, None]
    P = Image.fromarray(pre.clip(0, 255).astype(np.uint8)).resize((w, h), Image.BOX)
    A = Image.fromarray((al * 255).astype(np.uint8)).resize((w, h), Image.BOX)
    p = np.array(P).astype(np.float32)
    a = np.array(A).astype(np.float32) / 255.0
    col = (p / np.maximum(a, 1e-3)[:, :, None]).clip(0, 255)
    r, g, b = col[:, :, 0], col[:, :, 1], col[:, :, 2]
    pink = (r > 150) & (b > 150) & (g < 0.6 * np.minimum(r, b))     # vidro que deixava ver o fundo magenta
    return col, (a > 0.5) & ~pink


# ------------------------------------------------------------ sprites
def sprite_set(specs, ncol=15, outline=True, fit=False, despill=False):
    """specs: lista de (nome, (rgb, al), escala, W, H, anchor). Paleta unica para todos.
    fit: o quadro que nao cabe em WxH (aura, chamas, chapeu) diminui so o necessario, em vez de ser cortado em cima.
    despill: tira a franja com cor de fundo (SH.despill) antes da paleta, para ela nao gastar cor."""
    if despill:
        specs = [(n, SH.despill(f[0], f[1]), sc, W, H, anc) for n, f, sc, W, H, anc in specs]
    if fit:
        specs = [(n, f, min(sc, (H - 1) / float(f[1].shape[0]), (W - 1) / float(f[1].shape[1])), W, H, anc)
                 for n, f, sc, W, H, anc in specs]
    pal = R.source_palette([[(s[1][0], s[1][1]) for s in specs]])
    raw = {s[0]: SH.vote(s[1][0], s[1][1], s[2], pal, s[3], s[4], s[5]) for s in specs}
    pal2, out = R.reduce_palette(pal, raw, ncol)
    pal2 = [tuple(int(v) for v in c) for c in pal2]
    res = {}
    for k, f in out.items():
        if outline:
            f = R.outline(f, np.array(pal2))
        res[k] = f
    return pal2, res


def fr2(name, i):
    f = frames(name)[i]
    return f[0], f[1]


VZ_ORDER = ['VZ_IDLE', 'VZ_JUMP', 'VZ_LAND', 'VZ_CHARGE', 'VZ_PUNCH', 'VZ_TALK', 'VZ_THUMB', 'VZ_SWEAT', 'VZ_WAVE',
            'VZ_RUN0', 'VZ_RUN1', 'VZ_RUNWAVE']
VZK_ORDER = ['VZ_KW0', 'VZ_KW1', 'VZ_KSUR', 'VZ_KSCARE', 'VZ_KGRAB', 'VZ_KWRAP', 'VZ_KPULL']   # sequestro (ref/f8/valtz_sequestro_a)
CENA = '../lote2/org/cena_poses_a'


def minion_and_plane():
    """Paleta 1 dos sprites: aviao nas cores 1-7, minions nas cores 8-15.
    Na cena final as cores 8-15 trocam para as do oValtz (os minions ja sumiram)."""
    mn = frames('minion_b')
    s = 31.0 / max(f[1].shape[0] for f in mn[:5])
    pl = frames('croc_b')[0]
    sp = 94.0 / pl[1].shape[1]
    ppal, pfr = sprite_set([('PLANE', (pl[0], pl[1]), sp, 96, 64, 'center')], ncol=7)
    s = 45.0 / max(f[1].shape[0] for f in mn[:5])      # da altura do Dante (quadro 32x48)
    mpal, mfr = sprite_set([('M_W0', fr2('minion_b', 1), s, 32, 48, 'head'),
                            ('M_W1', fr2('minion_b', 2), s, 32, 48, 'head'),
                            ('M_HURT', fr2('minion_b', 4), s, 32, 48, 'head')], ncol=8)
    vz = frames('valtz')
    sv = 62.0 / vz[0][1].shape[0]
    ids = [0, 2, 3, 4, 5, 7, 8]
    sc = 62.0 / frames(CENA)[5][1].shape[0]           # poses da cena final (outra folha)
    specs = [(n, fr2('valtz', i), sv, 64, 64, 'head') for n, i in zip(VZ_ORDER[:7], ids)]
    specs += [('VZ_SWEAT', fr2(CENA, 4), sc, 64, 64, 'head'), ('VZ_WAVE', fr2(CENA, 6), sc, 64, 64, 'head')]
    VC = '../lote2/org/valtz_corre_b'                   # correndo para sair da tela (lote3)
    sr = 62.0 / frames(VC)[0][1].shape[0]
    specs += [('VZ_RUN0', fr2(VC, 1), sr, 64, 64, 'head'), ('VZ_RUN1', fr2(VC, 2), sr, 64, 64, 'head'),
              ('VZ_RUNWAVE', fr2(VC, 3), sr, 64, 64, 'head')]
    VK = '../f8/valtz_sequestro_a'                      # o pai chega, ve o Sahur caido e a sombra o pega
    sk = 62.0 / frames(VK)[0][1].shape[0]
    for n, i in zip(VZK_ORDER, (0, 1, 3, 4, 5, 6, 7)):
        specs.append((n, fr2(VK, i), sk, 64, 64, 'foot'))
    vpal, vfr = sprite_set(specs, ncol=8)
    out = dict(pfr)
    for k, f in list(mfr.items()) + list(vfr.items()):
        g = f.copy()
        g[g > 0] += 7
        out[k] = g
    return list(ppal) + list(mpal), list(ppal) + list(vpal), out


def et_and_ufo():
    et = frames('et_a')
    s = 44.0 / et[0][1].shape[0]
    dead = merge(et, [5, 6])
    uf = frames('ufo_b')[0]
    su = 62.0 / uf[1].shape[1]
    specs = [('ET_IDLE', fr2('et_a', 0), s, 64, 48, 'head'),
             ('ET_W0', fr2('et_a', 1), s, 64, 48, 'head'),
             ('ET_W1', fr2('et_a', 2), s, 64, 48, 'head'),
             ('ET_SHOOT', fr2('et_a', 3), s, 64, 48, 'head'),
             ('ET_HURT', fr2('et_a', 4), s, 64, 48, 'head'),
             ('ET_DEAD', (dead[0], dead[1]), s, 64, 48, 'center'),
             ('UFO', (uf[0], uf[1]), su, 64, 32, 'center')]
    # abertura (ref/f8/et_abertura): pulo, aterrissa, soco, pega, foge com o pote (2). O pote acima da cabeca e cortado
    # (vira o sprite do pote, desenhado por cima).
    ab = frames('../f8/et_abertura')
    sa = 44.0 / ab[2][1].shape[0]
    for n, i in (('ET_JUMP', 0), ('ET_LAND', 1), ('ET_PUNCH', 2), ('ET_GRAB', 3), ('ET_RUN0', 4), ('ET_RUN1', 5)):
        rgb, al = ab[i][0], ab[i][1]
        if n.startswith('ET_RUN'):
            cut = int(rgb.shape[0] * 0.17)
            rgb, al = rgb[cut:], al[cut:]
        specs.append((n, (rgb, al), sa, 64, 48, 'foot' if n in ('ET_LAND', 'ET_RUN0', 'ET_RUN1', 'ET_PUNCH', 'ET_GRAB') else 'head'))
    pal, fr = sprite_set(specs)
    # morto: apoiado no chao
    d = fr['ET_DEAD']
    ys = np.nonzero(d.any(axis=1))[0]
    fr['ET_DEAD'] = np.roll(d, 47 - ys.max(), axis=0)
    return pal, fr


def ray_shot(pal):
    """Tiro da pistola do ET: bolinha verde brilhante 16x16 nas cores da paleta do ET."""
    P = np.array(pal, np.float32)

    def near(c):
        return int(((P - np.array(c)) ** 2).sum(axis=1).argmin()) + 1
    a = np.zeros((16, 16), np.uint8)
    out, mid, core = near((40, 120, 40)), near((110, 230, 90)), near((235, 255, 220))
    for y in range(16):
        for x in range(16):
            d = (((x - 7.5) / 7.0) ** 2 + ((y - 7.5) / 4.5) ** 2) ** 0.5
            if d <= 1.0:
                a[y, x] = core if d < 0.45 else mid if d < 0.8 else out
    return a


# ------------------------------------------------------------ cenario
def obj_img(sheet, ids, h=None, w=None):
    fr = frames(sheet)
    rgb, al, _ = merge(fr, ids) if len(ids) > 1 else (fr[ids[0]][0], fr[ids[0]][1], None)
    H0, W0 = al.shape
    if h is None:
        h = round(H0 * w / W0)
    if w is None:
        w = round(W0 * h / H0)
    return rgba_scaled(rgb, al, w, h)


def trim_bottom(c, a):
    """Tira as linhas vazias embaixo do prop: a base dele (ultimo pixel opaco) fica na linha do chao."""
    rows = np.nonzero(np.asarray(a).any(axis=1))[0]
    n = len(a) if not len(rows) else rows.max() + 1
    return c[:n], a[:n]


def wrap_sky(a, blend=32):
    """O BG2 repete a cada 256 px e a tela tambem tem 256: sem isto a coluna 255 encosta na 0 e a emenda
    aparece assim que a camera anda. As ultimas colunas se misturam com o espelho do comeco."""
    out = a.copy()
    w = a.shape[1]
    for k in range(blend):
        j = w - blend + k
        t = (k + 1) / float(blend)
        out[:, j] = a[:, j] * (1 - t) + a[:, w - 1 - j] * t
    return out


def ground_strip(h=LH - WALK_TOP, period=64, blend=16):
    im = Image.open(F1 + 'ground_a.jpg').convert('RGB')
    W0, H0 = im.size
    w_full = round(W0 * h / H0)
    g = np.array(im.resize((w_full, h), Image.BOX)).astype(np.float32)
    st = g[:, 8:8 + period + blend]           # repete a cada 64 px: o fim se mistura com o comeco (sem emenda)
    out = st[:, :period].copy()
    for k in range(blend):
        t = (k + 1) / float(blend + 1)
        out[:, k] = st[:, period + k] * (1 - t) + st[:, k] * t
    return out


# itens do cenario: nome -> (folha, quadros, altura em px)
PROPS = {
    'lanches': ('facades', [0], 104),
    'farmacia': ('facades', [1], 88),
    'sobrado': ('facades', [2], 128),
    'banca': ('facades', [3], 80),
    'ponto': ('objects_b', [0], 64),
    'cacamba': ('objects_b', [1], 32),
    'caixotes': ('objects_b', [2], 48),
    'carrinho': ('objects_b', [3], 48),
    'muro': ('objects_b', [5], 32),
    'casa': ('../f8/casa_dante', [0], 96),      # casa do Dante (abertura: ele come sentado no degrau)
}
SOLID_TOP = {'ponto', 'cacamba', 'caixotes', 'muro'}     # da para subir em cima

# (item, x) -- x multiplo de 8; tudo apoiado na calcada
LAYOUT = [
    ('casa', 0), ('ponto', 288),
    ('farmacia', 376), ('cacamba', 488), ('banca', 552), ('caixotes', 656),
    ('lanches', 720), ('cacamba', 832), ('lanches', 896), ('caixotes', 1016),
    ('farmacia', 1072), ('ponto', 1184), ('banca', 1272), ('cacamba', 1376),
    ('lanches', 1432), ('caixotes', 1560), ('banca', 1664),
]
# inimigos (x, limite esq, limite dir)
ENEMIES = [(330, 300, 470), (560, 520, 640), (760, 700, 820), (980, 930, 1060),
           (1150, 1100, 1260), (1320, 1280, 1420), (1460, 1420, 1500)]
ARENA_X = LW - 256           # camera trava aqui para a luta com o ET


def compose_level():
    rgb = np.zeros((LH, LW, 3), np.float32)
    al = np.zeros((LH, LW), bool)
    g = ground_strip()
    gh, gw = g.shape[:2]
    for x in range(0, LW, gw):
        rgb[WALK_TOP:, x:x + gw] = g[:, :min(gw, LW - x)]
    al[WALK_TOP:] = True
    coll = np.zeros((14, 128), np.uint8)
    coll[GROUND // 16:, :] = 1
    imgs = {}
    for name, x in LAYOUT:
        if name not in imgs:
            sh, ids, h = PROPS[name]
            imgs[name] = obj_img(sh, ids, h=h)
        c, a = imgs[name]
        h, w = a.shape
        base = WALK_TOP if name in ('lanches', 'farmacia', 'sobrado', 'banca') else (GROUND + 2 if name == 'casa' else GROUND)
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


# ------------------------------------------------------- paletas por tile
def quantize_tiles_a(rgb, al, npal, ncol=15, iters=4, seed=3):
    """Como quantize_tiles, mas com transparencia: pixel sem alfa = indice 0."""
    h, w, _ = rgb.shape
    th, tw = h // 8, w // 8
    T = rgb.reshape(th, 8, tw, 8, 3).transpose(0, 2, 1, 3, 4).reshape(th * tw, 64, 3)
    A = al.reshape(th, 8, tw, 8).transpose(0, 2, 1, 3).reshape(th * tw, 64)
    used = A.any(axis=1)
    mean = np.array([T[n][A[n]].mean(axis=0) if used[n] else np.zeros(3) for n in range(len(T))])
    rng = np.random.RandomState(seed)
    ui = np.nonzero(used)[0]
    cent = mean[rng.choice(ui, npal, replace=False)]
    grp = np.zeros(len(T), int)
    for _ in range(12):
        d = ((mean[:, None] - cent[None]) ** 2).sum(axis=2)
        grp = d.argmin(axis=1)
        for k in range(npal):
            m = (grp == k) & used
            if m.any():
                cent[k] = mean[m].mean(axis=0)
    pals = [None] * npal
    best = [None] * npal
    for it in range(iters):
        for k in range(npal):
            m = (grp == k) & used
            px = np.concatenate([T[n][A[n]] for n in np.nonzero(m)[0]]) if m.any() else T[used][0]
            img = Image.fromarray(px.reshape(1, -1, 3).clip(0, 255).astype(np.uint8))
            q = img.quantize(colors=ncol, method=Image.MEDIANCUT, kmeans=4, dither=Image.NONE)
            pp = np.array(q.getpalette()[: ncol * 3], np.float32).reshape(-1, 3)
            if len(pp) < ncol:
                pp = np.concatenate([pp, np.repeat(pp[-1:], ncol - len(pp), 0)])
            pals[k] = ((pp.astype(np.int32) >> 3) << 3).astype(np.float32)
        err = np.zeros((len(T), npal), np.float32)
        for k in range(npal):
            d = ((T[:, :, None, :] - pals[k][None, None]) ** 2).sum(axis=3)
            best[k] = d.argmin(axis=2)
            err[:, k] = (d.min(axis=2) * A).sum(axis=1)
        grp = err.argmin(axis=1)
    idx = np.zeros((h, w), np.uint8)
    cpal = np.zeros((th, tw), np.uint8)
    for n in range(len(T)):
        ty, tx = divmod(n, tw)
        if not used[n]:
            continue
        k = grp[n]
        t = (best[k][n] + 1) * A[n]
        idx[ty * 8:ty * 8 + 8, tx * 8:tx * 8 + 8] = t.reshape(8, 8)
        cpal[ty, tx] = k
    return idx, cpal, [[tuple(int(v) for v in c) for c in p] for p in pals]


def build_level():
    rgb, al, coll = compose_level()
    idx, cpal, pals = quantize_tiles_a(rgb, al, 3)
    return idx, cpal + 1, pals, coll          # paletas 1..3


# ------------------------------------------------------- fundo (BG2)
SKY_COLS, SKY_ROWS = 32, 22
SKY_FLAT = 10
SKY_CROP = 0.52
SKY_IMG_ROWS = 17
SKY_DROP = 4         # linhas de tile que a imagem desce: a base dela encosta na calcada (WALK_TOP)
SKY_DARK = 40        # abaixo desse brilho e predio/silhueta
SKY_EDGE = 20        # variacao de brilho acima disso e borda de predio
SKY_EDGE_GROW = 2


def build_sky():
    """Cidade noturna (ponte estaiada) reduzida; o ceu vira faixas lisas para economizar tiles."""
    im = Image.open(F1 + 'night_city.jpg').convert('RGB')
    W0, H0 = im.size
    # recorte: ceu + predios + ponte (acima do viaduto); embaixo, uma neblina escura lisa
    box = (0, 0, W0, int(H0 * SKY_CROP))
    im = im.crop(box)
    tw = SKY_COLS * 8
    th = SKY_IMG_ROWS * 8
    sc = th / im.height
    im = im.resize((round(im.width * sc), th), Image.BOX)
    x0 = (im.width - tw) // 2
    top = np.array(im).astype(np.float32)[:, x0:x0 + tw]
    fog = np.zeros(((SKY_ROWS - SKY_IMG_ROWS - SKY_DROP) * 8, tw, 3), np.float32)
    base = top[-8:].reshape(-1, 3).mean(axis=0) * 0.55
    for y in range(fog.shape[0]):
        fog[y] = base * (1 - 0.25 * y / fog.shape[0])
    # em cima da imagem: ceu liso que continua a cor do topo (a imagem desce SKY_DROP linhas)
    sky0 = top[:8].reshape(-1, 3).mean(axis=0)
    pad = np.zeros((SKY_DROP * 8, tw, 3), np.float32)
    for y in range(pad.shape[0]):
        pad[y] = sky0 * (0.8 + 0.2 * y / pad.shape[0])
    a = np.concatenate([pad, top, fog], axis=0)
    from scipy import ndimage as ndi
    # ceu = regiao lisa (pouca textura) ligada ao topo; contornos e janelas dos predios barram o preenchimento
    lum = a.mean(axis=2)
    gy = np.abs(np.diff(lum, axis=0, prepend=lum[:1]))
    gx = np.abs(np.diff(lum, axis=1, prepend=lum[:, :1]))
    edge = ndi.maximum_filter(np.maximum(gx, gy), size=SKY_EDGE_GROW)
    open_ = edge < SKY_EDGE
    lab, _ = ndi.label(open_)
    top = set(np.unique(lab[0][open_[0]]))
    sky = np.isin(lab, list(top)) & open_
    sky = ndi.binary_opening(sky, iterations=1) | (sky & (np.arange(a.shape[0])[:, None] < 8))
    for ty in range(SKY_ROWS):
        rows = slice(ty * 8, ty * 8 + 8)
        m = sky[rows]
        if m.sum() > 0:
            col = a[rows][m].mean(axis=0)
            band = a[rows]
            band[m] = col
            a[rows] = band
    a = wrap_sky(a)
    al = np.ones(a.shape[:2], bool)
    idx, cpal, pals = quantize_tiles_a(a, al, 4)
    return idx, cpal + 4, pals                # paletas 4..7
