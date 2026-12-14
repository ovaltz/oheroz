"""Roupas do Dante. Por enquanto: Treinador (premio do 67) com a bola que solta gatos,
e a transformacao (troca de roupa). Tudo a partir das folhas do lote 2."""
import numpy as np

import sheets as SH
import ref_sprites as R
import stage1 as F

L2 = '../lote2/org/'
DW = 48


def fr(name, i):
    return F.fr2(L2 + name, i)


# pose do Dante normal -> (folha, quadro) da roupa de treinador
TR_SRC = {
    'IDLE0': ('roupa_escola', 0), 'RUN0': ('roupa_escola', 1), 'RUN1': ('roupa_escola', 2),
    'RUN2': ('roupa_escola', 3), 'RUN3': ('roupa_escola', 4), 'JUMP': ('roupa_escola', 5),
    'HURT': ('roupa_escola', 6), 'JAB': ('treinador_soco', 2), 'MED': ('escola_ataque_a', 3),
    'BIG': ('escola_ataque_a', 2), 'DANCE': ('escola_ataque_a', 5), 'AURA0': ('escola_ataque_a', 0),
    'AURA1': ('escola_ataque_a', 1),
    'KICK0': ('treinador_chutes_b', 0), 'KICK1': ('treinador_chutes_b', 1), 'SWEEP0': ('treinador_chutes_b', 2),
    'SWEEP1': ('treinador_chutes_b', 3), 'AIRK': ('treinador_chutes_b', 4),
}
TR_FOOT = {'KICK0', 'KICK1', 'SWEEP0', 'SWEEP1'}
TR_FALLBACK = {'IDLE1': 'IDLE0', 'AURA2': 'AURA0', 'AURA3': 'AURA1', 'AURA4': 'AURA0', 'AURA5': 'AURA1',
               'DASH': 'RUN1', 'SLIDE': 'RUN2', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT',
               'DIZZY': 'HURT', 'PHONE': 'IDLE0', 'ANGRYPH': 'IDLE0',
               }
SHEET_SCALE = {'treinador_soco': 44.0 / 315, 'treinador_chutes_b': 44.0 / 315}      # folha nova, desenhada maior
WIDE = {'BIG', 'DANCE', 'JUMP'}


def build_trainer(order):
    base = F.frames(L2 + 'roupa_escola')[0][1].shape[0]
    sc = 46.0 / base
    specs = [(n, fr(sh, i), SHEET_SCALE.get(sh, sc), DW, DW, 'foot' if n in TR_FOOT else 'head')
             for n, (sh, i) in TR_SRC.items()]
    specs += ko_specs('ko_treinador')
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    for k, v in TR_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n.startswith('SIT'):            # abertura da fase 1: so a roupa normal
            frames[n] = frames['IDLE0']
        assert n in frames, n
    ic = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(1142, 295, 1320, 485)])[0]
    icon = SH.vote(ic[0], ic[1], 31.0 / max(ic[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    return pal, frames, icon


def build_transform():
    """Transformacao (puxa o capuz, espiral, casulo de luz): 5 quadros 48x48 com paleta propria."""
    ids = [0, 1, 2, 3, 5]
    base = F.frames(L2 + 'transformacao_b')[0][1].shape[0]
    sc = 46.0 / base
    specs = [('TF%d' % k, fr('transformacao_b', i), sc, DW, DW, 'head') for k, i in enumerate(ids)]
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    return pal, [frames['TF%d' % k] for k in range(len(ids))]


# gatos: (folha, [corre 1, corre 2, ataque]); o ataque do laranja vem grudado no gato sentado
CATS = [('gato_laranja_a', [1, 3, 4]), ('gato_preto', [1, 3, 7]),
        ('gato_cinza', [1, 2, 6]), ('gato_preto_branco', [1, 3, 6])]


def build_cats(misc_pal):
    """Bloco 64x64 por gato (no lugar dos socos de energia): corre1 (0,0), corre2 (32,0), ataque (0,32),
    bola (32,32) e bola abrindo (48,32), tudo na paleta 3."""
    P = np.array(misc_pal, np.float32)
    ref = F.frames(L2 + 'gato_preto')[1][1].shape[0]
    sc = 20.0 / ref
    balls = F.frames(L2 + 'escola_ataque_a')
    blocks = []
    for sheet, ids in CATS:
        fs = F.frames(L2 + sheet)
        blk = np.zeros((64, 64), np.uint8)
        for k, i in enumerate(ids):
            rgb, al, _ = fs[i]
            if sheet == 'gato_laranja_a' and i == 4:            # so a metade do arranhao
                w = int(al.shape[1] * 0.55)
                rgb, al = rgb[:, :w], al[:, :w]
            a = SH.vote(rgb, al, sc, P, 32, 32, 'foot')
            a = R.outline(a, P)
            y, x = [(0, 0), (0, 32), (32, 0)][k]
            blk[y:y + 32, x:x + 32] = a
        for k, i in enumerate((6, 9)):                        # bola voando, bola abrindo
            rgb, al, _ = balls[i]
            a = SH.vote(rgb, al, 13.0 / max(al.shape), P, 16, 16, 'center')
            blk[32:48, 32 + k * 16:48 + k * 16] = R.outline(a, P)
        blocks.append(blk)
    return blocks


# ============================================================ ROUPA DE PIRATA (bau da Praia)
OP = 'ref/lote2/org/roupa_onepiece.jpg'
PX = 'ref/lote2/org/pirata_extra_b.jpg'
PI_BOX = {   # (folha, caixa na imagem original)
    'IDLE0': (OP, (40, 10, 215, 300)), 'RUN0': (OP, (230, 10, 400, 300)), 'RUN1': (OP, (410, 10, 590, 300)),
    'RUN2': (OP, (595, 10, 780, 300)), 'RUN3': (OP, (780, 10, 958, 300)), 'JUMP': (OP, (955, 0, 1132, 285)),
    'HURT': (OP, (1132, 12, 1345, 300)), 'JAB': (OP, (40, 430, 300, 768)), 'MED': (OP, (300, 430, 645, 768)),
    'DANCE': (OP, (1130, 430, 1345, 768)), 'KICK1': (OP, (820, 430, 1132, 768)),
    'KICK0': (PX, (50, 205, 242, 540)), 'SWEEP0': (PX, (262, 255, 495, 545)),
    'SWEEP1': (PX, (488, 215, 706, 545, (680, 110, 720, 400))), 'AIRK': (PX, (642, 105, 905, 408, (636, 212, 692, 345))),
    'BIG': (PX, (858, 210, 1138, 545, (1112, 120, 1140, 548))), 'AURA0': (PX, (1118, 130, 1350, 545)),
}
PI_FALLBACK = {'IDLE1': 'IDLE0', 'AURA1': 'AURA0', 'AURA2': 'AURA0', 'AURA3': 'AURA0', 'AURA4': 'AURA0',
               'AURA5': 'AURA0', 'DASH': 'RUN1', 'SLIDE': 'SWEEP0', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT',
               'DIZZY': 'HURT', 'PHONE': 'IDLE0', 'ANGRYPH': 'IDLE0'}
PI_FOOT = {'KICK0', 'KICK1', 'SWEEP0', 'SWEEP1', 'MED', 'BIG', 'JAB', 'DANCE', 'AURA0'}


def build_pirate(order):
    """Quadros da roupa de pirata (mesmos nomes do Dante), icone do HUD e o bloco do soco que estica
    (punho e pedaco do braco, na paleta da roupa) para o lugar dos socos de energia."""
    cuts = {}
    for n, (sheet, box) in PI_BOX.items():
        cuts[n] = SH.cut_clip(sheet, [box], own=True)[0][:2]      # poses grudadas (AIRK, BIG, AURA0): separa pelo contato
    sc = 46.0 / cuts['IDLE0'][1].shape[0]
    specs = [(n, cuts[n], sc * (0.89 if PI_BOX[n][0] == PX else 1.0), DW, DW, 'foot' if n in PI_FOOT else 'head')
             for n in PI_BOX]       # a folha extra foi desenhada um pouco maior
    # punho e braco do soco esticado (recortes da pose esticada)
    import numpy as _np
    from PIL import Image as _I
    a = _np.array(_I.open(OP).convert('RGB')).astype(_np.float32)
    fist = a[552:625, 575:650]
    arm = a[562:594, 470:560]
    keyf = _np.ones(fist.shape[:2], _np.float32)
    keya = _np.ones(arm.shape[:2], _np.float32)
    mag = lambda x: (x[..., 0] > 150) & (x[..., 2] > 150) & (x[..., 1] < 90)
    keyf[mag(fist)] = 0
    keya[mag(arm)] = 0
    specs += [('FIST', (fist, keyf), 15.0 / fist.shape[0], 16, 16, 'center')]
    specs += ko_specs('ko_pirata')
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    for k, v in PI_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n.startswith('SIT'):            # abertura da fase 1: so a roupa normal
            frames[n] = frames['IDLE0']
        assert n in frames, n
    ic = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(484, 297, 675, 485)])[0]
    icon = SH.vote(ic[0], ic[1], 31.0 / max(ic[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    blk = np.zeros((64, 64), np.uint8)                 # punho em (0,0) 16x16, braco em (16,0) 16x16
    blk[0:16, 0:16] = frames['FIST']
    Pp = np.array(pal, np.float32)
    near = lambda c: int(((Pp - np.array(c)) ** 2).sum(axis=1).argmin()) + 1
    k, s1, s2 = near((24, 16, 20)), near((236, 176, 128)), near((196, 128, 88))
    arm = np.zeros((16, 16), np.uint8)               # braco esticado: faixa de pele com contorno
    arm[5] = k
    arm[6:8] = s1
    arm[8:10] = s2
    arm[10] = k
    blk[0:16, 16:32] = arm
    return pal, frames, icon, blk


# ------------------------------------------------------------------ chutes novos (lote4): folha propria, escala pela pose de guarda da folha
def extra_specs(sheet, stance, boxes):
    """boxes: {nome: caixa}. A escala vem da pose de guarda da mesma folha (46 px de altura)."""
    st = SH.cut_clip(sheet, [stance])[0][1]
    sc = 46.0 / st.shape[0]
    out = []
    for n, box in boxes.items():
        out.append((n, SH.cut_clip(sheet, [box])[0][:2], sc, DW, DW, 'foot'))
    return out


def ko_specs(name, ymax=None):
    """Nocaute (ref/lote5/ko_*.png, 3 poses lado a lado): KNOCK caindo, KO deitado, DIZZY sentado tonto.
    As estrelinhas soltas entram junto da pose em que estao. A escala vem do corpo deitado (~ altura em pe)."""
    from PIL import Image as _I
    from scipy import ndimage as _nd
    a = np.array(_I.open('ref/lote5/' + name + '.png').convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    m = _nd.binary_opening(np.abs(a - bg).sum(axis=2) > 110, iterations=1)
    if ymax:
        m[ymax:] = False
    lab, n = _nd.label(m)
    sl = _nd.find_objects(lab)
    sz = _nd.sum(m, lab, range(1, n + 1))
    big = sorted(np.argsort(sz)[-3:], key=lambda i: sl[i][1].start)
    out = []
    for i in big:
        ys, xs = sl[i]
        keep = [i + 1]
        for j in range(n):                       # pedacos pequenos perto (estrelas, chapeu no chao)
            if j in big or sz[j] < 20:
                continue
            cy = (sl[j][0].start + sl[j][0].stop) / 2.0
            cx = (sl[j][1].start + sl[j][1].stop) / 2.0
            if xs.start - 30 <= cx <= xs.stop + 30 and ys.start - 80 <= cy <= ys.stop + 10:
                keep.append(j + 1)
        mm = np.isin(lab, keep)
        yy = np.nonzero(mm.any(axis=1))[0]
        xx = np.nonzero(mm.any(axis=0))[0]
        out.append((a[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1], mm[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1].astype(np.float32)))
    sc = 46.0 / out[1][1].shape[1]
    return [(nm, f, sc, DW, DW, 'foot') for nm, f in zip(('KNOCK', 'KO', 'DIZZY'), out)]


def single_pose(name):
    """Pose unica sobre fundo magenta (ref/lote5/<name>.png): (rgb, alfa) do recorte e a altura do personagem
    em pixels da imagem. Junta os pedacos soltos perto do corpo (pontas do cabelo, brilho do sapato)."""
    from PIL import Image as _I
    from scipy import ndimage as _nd
    a = np.array(_I.open('ref/lote5/' + name + '.png').convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    m = _nd.binary_opening(np.abs(a - bg).sum(axis=2) > 110, iterations=1)
    lab, n = _nd.label(m)
    sl = _nd.find_objects(lab)
    sz = _nd.sum(m, lab, range(1, n + 1))
    big = int(np.argmax(sz))
    ys, xs = sl[big]
    keep = [big + 1]
    for j in range(n):
        if j == big or sz[j] < 20:
            continue
        cy = (sl[j][0].start + sl[j][0].stop) / 2.0
        cx = (sl[j][1].start + sl[j][1].stop) / 2.0
        if xs.start - 20 <= cx <= xs.stop + 20 and ys.start - 20 <= cy <= ys.stop + 20:
            keep.append(j + 1)
    mm = np.isin(lab, keep)
    yy = np.nonzero(mm.any(axis=1))[0]
    xx = np.nonzero(mm.any(axis=0))[0]
    cut = (a[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1], mm[yy[0]:yy[-1] + 1, xx[0]:xx[-1] + 1].astype(np.float32))
    return cut, float(yy[-1] - yy[0] + 1)


def poder_spec(name):
    """Pose de poder (punho para cima, sem a aura desenhada): de pe, do cabelo ao sapato.
    Escala = 46 px de altura, a mesma do parado (IDLE0) da roupa, para nao ficar menor que as outras poses."""
    cut, h = single_pose(name)
    return ('DANCE', cut, 46.0 / h, DW, DW, 'foot')


MM_X = ('ref/lote4/mm_chutes.jpg', (65, 465, 222, 768),
        {'KICK0': (70, 32, 239, 354), 'KICK1': (286, 33, 535, 354), 'SWEEP0': (560, 96, 800, 354),
         'SWEEP1': (825, 110, 1106, 359), 'AIRK': (1114, 27, 1340, 313)})
DB_X = ('ref/lote4/db_chutes.jpg', (49, 446, 221, 750),
        {'KICK0': (51, 53, 228, 357), 'KICK1': (280, 53, 517, 357), 'SWEEP0': (564, 113, 760, 357),
         'SWEEP1': (816, 136, 1068, 357), 'AIRK': (1080, 56, 1324, 316)})
CH_X = ('ref/lote4/ch_extra_a.jpg', (76, 400, 245, 764),
        {'KICK0': (22, 10, 199, 380), 'KICK1': (231, 10, 492, 380), 'SWEEP0': (528, 82, 781, 380),
         'SWEEP1': (836, 88, 1088, 385), 'AIRK': (1122, 4, 1357, 331),
         'PHONE': (787, 408, 1045, 758)})      # Chapolin: o quadro do celular (so usado na fase 1) vira o arremesso da marreta


# ------------------------------------------------------------------ roupa Mega Man (bau do Shopping)
MM = 'ref/f4/roupa_megaman.jpg'
MM_BOX = {
    'IDLE0': (65, 30, 262, 356), 'RUN0': (266, 30, 452, 352), 'RUN1': (485, 30, 672, 352), 'RUN2': (709, 30, 892, 352),
    'JUMP': (929, 5, 1127, 346), 'HURT': (1125, 48, 1368, 362),
    'JAB': (58, 463, 262, 768), 'MED': (266, 463, 470, 768, (452, 560, 500, 650)),
    'KICK1': (470, 463, 722, 768, (700, 430, 740, 560)), 'AIRK': (698, 428, 908, 728, (885, 495, 910, 560)),
    'BIG': (884, 493, 1168, 768, (884, 430, 908, 545)), 'DANCE': (1143, 462, 1350, 768),
}
MM_FALLBACK = {'IDLE1': 'IDLE0', 'RUN3': 'RUN1',
               'AURA0': 'DANCE', 'AURA1': 'DANCE', 'AURA2': 'DANCE', 'AURA3': 'DANCE', 'AURA4': 'DANCE', 'AURA5': 'DANCE',
               'DASH': 'RUN1', 'SLIDE': 'RUN2', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT', 'DIZZY': 'HURT',
               'PHONE': 'IDLE0', 'ANGRYPH': 'IDLE0'}
MM_HEAD = {'IDLE0', 'RUN0', 'RUN1', 'RUN2', 'JUMP', 'HURT'}


def _water(epal, kind):
    """Tiro de agua 32x32 nas cores da paleta de energia (translucida)."""
    P = np.array(epal, np.float32)
    near = lambda c: int(((P - np.array(c, np.float32)) ** 2).sum(axis=1).argmin()) + 1
    c0, c1, c2, c3 = near((255, 255, 255)), near((170, 220, 255)), near((90, 160, 245)), near((40, 80, 190))
    a = np.zeros((32, 32), np.uint8)
    yy, xx = np.mgrid[0:32, 0:32]
    if kind == 'shot':                    # gota esticada indo para a direita com respingos atras
        d = ((xx - 20) / 9.0) ** 2 + ((yy - 16) / 5.0) ** 2
        a[d <= 1] = c2
        a[d <= 0.6] = c1
        a[(((xx - 23) / 4.0) ** 2 + ((yy - 14) / 2.0) ** 2) <= 1] = c0
        for (x, y, r) in ((8, 13, 2.2), (4, 18, 1.6), (11, 19, 1.4), (2, 12, 1.1)):
            a[((xx - x) ** 2 + (yy - y) ** 2) <= r * r] = c1
        a[(d > 1) & (d <= 1.25)] = c3
    elif kind == 'big':                   # jato grande em leque
        r = np.hypot(xx - 2, yy - 16)
        ang = np.abs(np.arctan2(yy - 16, xx - 2))
        m = (r <= 29) & (ang < 0.55 + 0.012 * r)
        a[m] = c2
        a[m & (r < 24) & (ang < 0.35)] = c1
        a[m & (np.abs(yy - 16) < 3) & (r < 26)] = c0
        edge = m & ~ndi_erode(m)
        a[edge] = c3
        for (x, y) in ((28, 4), (30, 27), (25, 2), (29, 30), (31, 15)):
            a[max(0, y - 1):y + 1, max(0, x - 1):x + 1] = c1
    else:                                 # respingo (estouro)
        r = np.hypot(xx - 16, yy - 16)
        ring = (r > 7) & (r < 12)
        a[ring & (((xx + yy) % 3) != 0)] = c1
        a[(r <= 4)] = c0
        for k in range(8):
            t = k * np.pi / 4
            x, y = int(16 + 13 * np.cos(t)), int(16 + 13 * np.sin(t))
            a[max(0, y - 1):y + 1, max(0, x - 1):x + 1] = c2
    return a


def ndi_erode(m):
    from scipy import ndimage as _ndi
    return _ndi.binary_erosion(m)


def mm_run_specs():
    """Corrida nova do Mega Man (ref/lote5/megaman_corrida.png: 5 poses em cima, 6 embaixo): 4 quadros com a
    pistola, passo, recolhido, passada larga e recolhido de novo. Antes eram 3 quadros da folha original."""
    from PIL import Image as _I
    from scipy import ndimage as _nd
    a = np.array(_I.open('ref/lote5/megaman_corrida.png').convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    m = _nd.binary_opening(np.abs(a - bg).sum(axis=2) > 110, iterations=1)
    lab, n = _nd.label(m)
    sl = _nd.find_objects(lab)
    sz = _nd.sum(m, lab, range(1, n + 1))
    big = [i for i in range(n) if sz[i] > 3000]
    rows = [sorted([i for i in big if sl[i][0].start < 384], key=lambda i: sl[i][1].start),
            sorted([i for i in big if sl[i][0].start >= 384], key=lambda i: sl[i][1].start)]
    assert len(rows[0]) == 5 and len(rows[1]) == 6, [len(r) for r in rows]

    def cut(i):
        ys, xs = sl[i]
        mm = lab[ys, xs] == i + 1
        return a[ys, xs], mm.astype(np.float32)
    sc = 46.0 / cut(rows[0][0])[1].shape[0]                     # a escala vem da pose parada
    pick = {'RUN0': rows[0][2], 'RUN1': rows[0][3], 'RUN2': rows[0][4], 'RUN3': rows[1][3]}
    return [(nm, cut(i), sc, DW, DW, 'head') for nm, i in pick.items()]


def build_megaman(order, epal):
    """Quadros da roupa Mega Man (pistola d'agua), icone e o bloco dos tiros de agua (no lugar dos socos de energia)."""
    cuts = {}
    for n, box in MM_BOX.items():
        cuts[n] = SH.cut_clip(MM, [box], own=True)[0][:2]       # sem o pedaco do jato da pose vizinha
    sc = 46.0 / cuts['IDLE0'][1].shape[0]
    specs = [(n, cuts[n], sc, DW, DW, 'head' if n in MM_HEAD else 'foot') for n in MM_BOX
             if n not in ('KICK1', 'AIRK', 'RUN0', 'RUN1', 'RUN2')]
    specs += mm_run_specs()
    specs += extra_specs(*MM_X)
    specs += ko_specs('ko_megaman_e_tiro', ymax=384)
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    for k, v in MM_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n.startswith('SIT'):            # abertura da fase 1: so a roupa normal
            frames[n] = frames['IDLE0']
        assert n in frames, n
    ic = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(700, 292, 892, 491)])[0]
    icon = SH.vote(ic[0], ic[1], 31.0 / max(ic[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    blk = np.zeros((64, 64), np.uint8)          # mesmo lugar dos socos de energia: FIST0, FIST1 / FIST2, FIST3
    blk[0:32, 0:32] = _water(epal, 'shot')
    blk[0:32, 32:64] = _water(epal, 'shot')
    blk[32:64, 0:32] = _water(epal, 'big')
    blk[32:64, 32:64] = _water(epal, 'splash')
    return pal, frames, icon, blk


# ------------------------------------------------------------------ roupa Dragon Ball (bau do Parque)
DB = 'ref/f5/roupa_dragonball.jpg'
DB_BOX = {
    'IDLE0': (50, 50, 198, 333), 'RUN0': (220, 50, 388, 333), 'RUN1': (400, 50, 566, 333), 'RUN2': (577, 48, 747, 332),
    'RUN3': (764, 44, 922, 331), 'JUMP': (940, 16, 1117, 314), 'HURT': (1128, 44, 1331, 337),
    'JAB': (56, 446, 220, 753), 'MED': (241, 446, 412, 753), 'BIG': (477, 446, 650, 753, (477, 540, 506, 665)),     # sem a ponta do raio do MED
    'KICK1': (850, 446, 1095, 753, (800, 430, 900, 600)),
    # DANCE (tambem a AURA): ref/lote5/db_poder.png, pose de poder sem a aura (a caixa antiga (1105, 369, 1349, 754)
    # trazia a chama azul e o personagem encolhia ~20% para caber no 48x48). O brilho agora e feito pelo jogo.
}
DB_FALLBACK = {'IDLE1': 'IDLE0',
               'AURA0': 'DANCE', 'AURA1': 'DANCE', 'AURA2': 'DANCE', 'AURA3': 'DANCE', 'AURA4': 'DANCE', 'AURA5': 'DANCE',
               'DASH': 'RUN1', 'SLIDE': 'RUN2', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT', 'DIZZY': 'HURT',
               'PHONE': 'IDLE0', 'ANGRYPH': 'IDLE0'}


def _ki(epal, kind):
    """Bola de energia (ki) e Kamehameha: recortes da arte do usuario passados para a paleta de energia."""
    from PIL import Image as _I
    P = np.array(epal, np.float32)
    a = np.array(_I.open(DB).convert('RGB')).astype(np.float32)
    box = {'ball': (405, 525, 520, 680), 'beam': (650, 520, 900, 700)}[kind]
    c = a[box[1]:box[3], box[0]:box[2]]
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    m = (b > 150) & (g > 120) & ~((r > 180) & (g < 120))          # azul e branco do brilho, sem o magenta
    rgb = c * m[..., None]
    out = np.zeros((32, 32), np.uint8)
    h, w = c.shape[:2]
    s = min(32.0 / w, 32.0 / h)
    nw, nh = max(1, int(w * s)), max(1, int(h * s))
    im = np.array(_I.fromarray(rgb.astype(np.uint8)).resize((nw, nh), _I.BOX)).astype(np.float32)
    mm = np.array(_I.fromarray((m * 255).astype(np.uint8)).resize((nw, nh), _I.BOX)) > 100
    y0, x0 = (32 - nh) // 2, 32 - nw
    for y in range(nh):
        for x in range(nw):
            if mm[y, x]:
                lum = im[y, x] / max(1e-3, mm[y, x])
                out[y0 + y, x0 + x] = int(((P - im[y, x]) ** 2).sum(axis=1).argmin()) + 1
    return out


def build_dragonball(order, epal):
    """Quadros da roupa Dragon Ball, icone e o bloco do ki (bola e Kamehameha) no lugar dos socos de energia."""
    cuts = {}
    for n, box in DB_BOX.items():
        cuts[n] = SH.cut_clip(DB, [box])[0][:2]
    sc = 46.0 / cuts['IDLE0'][1].shape[0]
    specs = [(n, cuts[n], sc, DW, DW, 'head' if n in ('IDLE0', 'RUN0', 'RUN1', 'RUN2', 'RUN3', 'JUMP', 'HURT') else 'foot')
             for n in DB_BOX if n != 'KICK1']
    specs.append(poder_spec('db_poder'))
    # so para a paleta: a pose antiga com a chama azul. Sem ela os azuis do ki (bola na mao do JAB/MED/BIG)
    # saiam da paleta de 15 cores e a bola ficava cinza. O quadro e descartado logo abaixo.
    specs.append(('_PAL', SH.cut_clip(DB, [(1105, 369, 1349, 754)])[0][:2], sc, DW, DW, 'foot'))
    specs += extra_specs(*DB_X)
    specs += ko_specs('ko_dragonball')
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    del frames['_PAL']
    SH.align_x(frames, ['RUN0', 'RUN1', 'RUN2', 'RUN3'])      # RUN3 vinha 2 px para tras (tranco na corrida)
    for k, v in DB_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n.startswith('SIT'):            # abertura da fase 1: so a roupa normal
            frames[n] = frames['IDLE0']
        assert n in frames, n
    ic = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(917, 292, 1108, 491)])[0]
    icon = SH.vote(ic[0], ic[1], 31.0 / max(ic[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    blk = np.zeros((64, 64), np.uint8)
    blk[0:32, 0:32] = _ki(epal, 'ball')
    blk[0:32, 32:64] = _ki(epal, 'ball')
    blk[32:64, 0:32] = _ki(epal, 'beam')
    blk[32:64, 32:64] = _water(epal, 'splash')
    return pal, frames, icon, blk


# ------------------------------------------------------------------ Dragon Ball loiro (carregado): arte do usuario em ref/f9
SSJ = 'ref/f9/ssj_base.jpg'
SSJ_BOX = {
    'IDLE0': (53, 42, 194, 328), 'RUN0': (225, 44, 382, 327), 'RUN1': (406, 45, 562, 328), 'RUN2': (583, 42, 741, 326),
    'RUN3': (770, 37, 916, 325), 'JUMP': (946, 14, 1111, 308), 'HURT': (1135, 37, 1325, 331),
    'MED': (62, 443, 213, 747), 'BIG': (245, 445, 420, 750),
    # o raio do BIG e projetil a parte. JAB (tambem o DASH) e DANCE (tambem a AURA) vem do ref/lote5 (ssj_dash e
    # ssj_poder, sem o rastro de fogo e sem a aura): as caixas antigas (800, 470, 1085, 748) e (1090, 380, 1356, 752)
    # traziam o fogo e o personagem encolhia para caber no 48x48.
}
# ssj_dash: mesma pose do JAB antigo do ssj_base. La o corpo (cabelo ao sapato, sem o rastro) media 273 px
# (y 449-722) na escala do parado (46 / 286); aqui mede a altura do recorte. Assim o soco sai do mesmo tamanho.
SSJ_DASH_BODY = 273.0
SSJ_X = ('ref/f9/ssj_chutes.jpg',
         {'KICK0': (53, 43, 226, 354), 'KICK1': (284, 43, 515, 354), 'SWEEP0': (566, 99, 755, 354),
          'SWEEP1': (819, 126, 1065, 354), 'AIRK': (1082, 49, 1321, 314)})
SSJ_FALLBACK = {'AURA0': 'DANCE', 'AURA1': 'DANCE', 'AURA2': 'DANCE', 'AURA3': 'DANCE', 'AURA4': 'DANCE', 'AURA5': 'DANCE',
                'DASH': 'JAB', 'SLIDE': 'SWEEP1', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT', 'DIZZY': 'HURT',
                'PHONE': 'IDLE0', 'ANGRYPH': 'IDLE0'}


def build_ssj(order):
    """Quadros do Dragon Ball loiro (mesmos nomes do Dante) e paleta propria."""
    sc = 46.0 / (328 - 42)
    specs = []
    for n, box in SSJ_BOX.items():
        specs.append((n, SH.cut_clip(SSJ, [box])[0][:2], sc, DW, DW, 'head' if n in ('IDLE0', 'RUN0', 'RUN1', 'RUN2', 'RUN3', 'JUMP', 'HURT') else 'foot'))
    for n, box in SSJ_X[1].items():
        specs.append((n, SH.cut_clip(SSJ_X[0], [box])[0][:2], sc, DW, DW, 'foot'))
    specs.append(poder_spec('ssj_poder'))
    cut, h = single_pose('ssj_dash')
    specs.append(('JAB', cut, sc * SSJ_DASH_BODY / h, DW, DW, 'foot'))
    specs += ko_specs('ko_ssj')
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    SH.align_x(frames, ['RUN0', 'RUN1', 'RUN2', 'RUN3'])
    for k, v in SSJ_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n not in frames:
            frames[n] = frames['IDLE0']
    hd = SH.cut_clip(SSJ, [(53, 42, 194, 180)])[0]          # icone do HUD: o rosto loiro
    icon = SH.vote(hd[0], hd[1], 31.0 / max(hd[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    frames['_ICON'] = icon
    return pal, frames


# ------------------------------------------------------------------ roupa Chapolin (bau do Minecraft): marreta bionica
CH = 'ref/f6/roupa_chapolin.jpg'
CH_BOX = {
    'IDLE0': (20, 11, 174, 364), 'RUN0': (201, 9, 372, 363), 'RUN1': (390, 20, 579, 363), 'RUN2': (591, 15, 779, 361),
    'RUN3': (780, 18, 975, 361), 'JUMP': (981, 0, 1178, 332), 'HURT': (1187, 23, 1350, 364),
    'JAB': (18, 399, 235, 765), 'MED': (258, 399, 538, 759), 'BIG': (537, 406, 807, 759),
    'KICK1': (835, 399, 1112, 765), 'DANCE': (1120, 400, 1356, 765),
    'ANGRYPH': (835, 399, 1112, 765),     # giro com a marreta (o quadro da mae brava so a fase 1 usa)
}
CH_FALLBACK = {'IDLE1': 'IDLE0',
               'AURA0': 'DANCE', 'AURA1': 'DANCE', 'AURA2': 'DANCE', 'AURA3': 'DANCE', 'AURA4': 'DANCE', 'AURA5': 'DANCE',
               'DASH': 'RUN1', 'SLIDE': 'RUN2', 'FLIP': 'JUMP', 'KNOCK': 'HURT', 'KO': 'HURT', 'DIZZY': 'HURT',
               }


def build_chapolin(order):
    cuts = {}
    for n, box in CH_BOX.items():
        rgb, al = SH.cut_clip(CH, [box])[0][:2]
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        gr = (g > 150) & (g > r + 50) & (g > b + 50)
        cuts[n] = (rgb, al * ~gr)
    sc = 46.0 / cuts['IDLE0'][1].shape[0]
    specs = [(n, cuts[n], sc, DW, DW, 'head' if n in ('IDLE0', 'RUN0', 'RUN1', 'RUN2', 'RUN3', 'JUMP', 'HURT') else 'foot')
             for n in CH_BOX if n != 'KICK1']
    specs += extra_specs(*CH_X)
    specs += ko_specs('ko_chapolin')
    pal, frames = F.sprite_set(specs, fit=True, despill=True)
    for k, v in CH_FALLBACK.items():
        if k not in frames:                  # o que tem arte propria nao e substituido
            frames[k] = frames[v]
    i1 = frames['IDLE0']
    f = np.vstack([np.zeros((1, DW), np.uint8), i1[:-1]])
    f[DW - 4:] = i1[DW - 4:]
    frames['IDLE1'] = f
    for n in order:
        if n.startswith('SIT'):            # abertura da fase 1: so a roupa normal
            frames[n] = frames['IDLE0']
        assert n in frames, n
    ic = SH.cut_boxes('ref/lote2/org/icones_roupas.jpg', [(268, 254, 459, 491)])[0]
    icon = SH.vote(ic[0], ic[1], 31.0 / max(ic[1].shape), np.array(pal, np.float32), 32, 32, 'center')
    return pal, frames, icon
