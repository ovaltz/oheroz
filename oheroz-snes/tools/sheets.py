"""Recorte e reducao das folhas geradas (fundo liso verde ou magenta) para sprites de SNES."""
import numpy as np
from PIL import Image
from scipy import ndimage

import ref_sprites as R


def cut_columns(path, thr=110, min_gap=10, min_px=400):
    """Separa os quadros de uma folha pelas colunas vazias. -> lista de (rgb float, alpha 0/1)."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                                   a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), axis=0)
    mask = np.abs(a - bg).sum(axis=2) > thr
    mask = ndimage.binary_opening(mask, iterations=1)     # tira ruido do JPEG
    cols = mask.sum(axis=0) > 0
    runs, start, gap = [], None, 0
    for x, on in enumerate(cols):
        if on:
            if start is None:
                start = x
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                runs.append((start, x - gap + 1))
                start, gap = None, 0
    if start is not None:
        runs.append((start, len(cols)))
    out = []
    for x0, x1 in runs:
        m = mask[:, x0:x1]
        if m.sum() < min_px:
            continue
        ys = np.nonzero(m.any(axis=1))[0]
        y0, y1 = ys.min(), ys.max() + 1
        out.append((a[y0:y1, x0:x1], m[y0:y1].astype(np.float32), (x0, y0)))
    return out


def vote(rgb, al, scale, pal, W, H, anchor='head'):
    """Reducao por voto da cor dominante, encaixando num quadro WxH.
    anchor='head': centraliza pela cabeca e apoia os pes na base; 'center': centraliza tudo."""
    h, w = al.shape
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    d = ((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(axis=3)
    src = d.argmin(axis=2)
    votes = np.zeros((nh, nw, len(pal)), np.float32)
    cover = np.zeros((nh, nw), np.float32)
    area = np.zeros((nh, nw), np.float32)
    ty = np.minimum((np.arange(h) * nh / h).astype(int), nh - 1)
    tx = np.minimum((np.arange(w) * nw / w).astype(int), nw - 1)
    TY, TX = np.meshgrid(ty, tx, indexing='ij')
    np.add.at(votes, (TY, TX, src), al)
    np.add.at(cover, (TY, TX), al)
    np.add.at(area, (TY, TX), 1.0)
    idx = votes.argmax(axis=2) + 1
    idx[cover / np.maximum(area, 1) < 0.45] = 0
    if anchor == 'head':
        top = idx[: max(1, int(nh * 0.35))]
        xs = np.nonzero((top > 0).sum(axis=0) > 0)[0]
        cx = (xs.min() + xs.max() + 1) / 2.0
        ox, oy = int(round(W / 2 - cx)), H - nh
    elif anchor == 'foot':
        ox, oy = (W - nw) // 2, H - nh
    else:
        ox, oy = (W - nw) // 2, (H - nh) // 2
    out = np.zeros((H, W), np.uint8)
    for y in range(nh):
        for x in range(nw):
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < H:
                out[Y, X] = idx[y, x]
    return out


def convert(frames, W, H, height=None, width=None, anchor='head', ncol=15, outline=True, scale=None):
    """frames: saida de cut_columns. Escala comum para todos os quadros. -> (paleta, [indices])."""
    if scale is None:
        if height is not None:
            scale = (height - 1) / max(f[1].shape[0] for f in frames)
        else:
            scale = (width - 1) / max(f[1].shape[1] for f in frames)
    pal = R.source_palette([[(f[0], f[1]) for f in frames]])
    out = {i: vote(f[0], f[1], scale, pal, W, H, anchor) for i, f in enumerate(frames)}
    pal2, out2 = R.reduce_palette(pal, out, ncol)
    res = []
    for i in range(len(frames)):
        f = out2[i]
        if outline:
            f = R.outline(f, pal2)
        res.append(f)
    return [tuple(int(v) for v in c) for c in pal2], res, scale


def cut_grid(path, thr=110, min_band=20, min_strong=0.05):
    """Como cut_columns, mas separa primeiro as linhas da folha e ignora faixas borradas
    (fantasmas que o gerador as vezes desenha acima dos personagens)."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                                   a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), axis=0)
    d = np.abs(a - bg).sum(axis=2)
    m = d > thr
    rows = m.sum(axis=1) > 3
    bands, start = [], None
    for y, on in enumerate(rows):
        if on and start is None:
            start = y
        if not on and start is not None:
            if y - start > min_band:
                bands.append((start, y))
            start = None
    if start is not None:
        bands.append((start, len(rows)))
    out = []
    for y0, y1 in bands:
        if (d[y0:y1] > 300).sum() / max(1, m[y0:y1].sum()) < min_strong:
            continue                      # faixa borrada: descarta
        tmp = '/tmp/_band.png'
        Image.fromarray(a[y0:y1].astype(np.uint8)).save(tmp)
        for rgb, al, (x, y) in cut_columns(tmp, thr=thr):
            out.append((rgb, al, (x, y + y0)))
    return out


def split_wide(frames):
    """Separa quadros que vieram grudados (dois personagens encostados) pelo vale de pixels."""
    widths = sorted(f[1].shape[1] for f in frames)
    med = widths[len(widths) // 2]
    out = []
    for rgb, al, (x, y) in frames:
        w = al.shape[1]
        if w > med * 1.6:
            n = int(round(w / float(med)))
            occ = al.sum(axis=0)
            cuts = [0]
            for k in range(1, n):
                c = int(w * k / n)
                lo, hi = max(1, c - med // 3), min(w - 1, c + med // 3)
                cuts.append(lo + int(np.argmin(occ[lo:hi])))
            cuts.append(w)
            for a0, a1 in zip(cuts, cuts[1:]):
                sub = al[:, a0:a1]
                ys = np.nonzero(sub.any(axis=1))[0]
                y0, y1 = ys.min(), ys.max() + 1
                out.append((rgb[y0:y1, a0:a1], sub[y0:y1], (x + a0, y + y0)))
        else:
            out.append((rgb, al, (x, y)))
    return out


def cut_body(path, thr=110, min_gap=3, min_px=400, drop=None):
    """Como cut_columns, mas antes apaga os pixels de efeito (drop(rgb) -> mascara booleana),
    para separar poses ligadas por rastros de energia ou poeira."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3),
                                   a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)]), axis=0)
    mask = np.abs(a - bg).sum(axis=2) > thr
    if drop is not None:
        mask &= ~drop(a)
    mask = ndimage.binary_opening(mask, iterations=2)
    lab, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= min_px])
    cols = keep.sum(axis=0) > 0
    runs, start, gap = [], None, 0
    for x, on in enumerate(cols):
        if on:
            if start is None:
                start = x
            gap = 0
        elif start is not None:
            gap += 1
            if gap >= min_gap:
                runs.append((start, x - gap + 1))
                start, gap = None, 0
    if start is not None:
        runs.append((start, len(cols)))
    out = []
    for x0, x1 in runs:
        m = keep[:, x0:x1]
        ys = np.nonzero(m.any(axis=1))[0]
        y0, y1 = ys.min(), ys.max() + 1
        out.append((a[y0:y1, x0:x1], m[y0:y1].astype(np.float32), (x0, y0)))
    return out


def energy_px(a):
    """Pixels de efeito: azul/ciano brilhante e branco quase puro (rastros, faiscas)."""
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    cyan = (b > 170) & (g > 140) & (r < 150)
    white = (r > 215) & (g > 215) & (b > 215)
    spark = (r > 220) & (g > 150) & (b < 120)
    return cyan | white | spark


def cyan_px(a):
    """So o azul/ciano do efeito de energia (a pele clara nao entra)."""
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    return ((b > 170) & (g > 140) & (r < 170)) | ((b > 200) & (g > 200) & (b > r + 25))


_pose_cache = {}


def pose_labels(path, thr=110, sep=6, min_core=400):
    """Separa as poses grudadas da folha: erode a mascara (sep px) ate o contato fino sumir, rotula os nucleos
    e cresce cada um de volta so por dentro da mascara. Pedaco sem nucleo (faisca, gota) ganha rotulo proprio.
    -> (rgb, mascara, rotulos)."""
    key = (path, thr, sep, min_core)
    if key not in _pose_cache:
        a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
        bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
        mask = ndimage.binary_opening(np.abs(a - bg).sum(axis=2) > thr, iterations=1)
        core = ndimage.binary_erosion(mask, iterations=sep)
        lab, n = ndimage.label(core)
        if n:
            sz = ndimage.sum(core, lab, range(1, n + 1))
            lab[np.isin(lab, [i + 1 for i in range(n) if sz[i] < min_core])] = 0
        for _ in range(400):                      # cresce os nucleos por dentro da mascara
            g = ndimage.maximum_filter(lab, size=3)
            new = (lab == 0) & mask & (g > 0)
            if not new.any():
                break
            lab[new] = g[new]
        rest, _ = ndimage.label(mask & (lab == 0))
        lab[rest > 0] = rest[rest > 0] + lab.max()
        _pose_cache[key] = (a, mask, lab)
    return _pose_cache[key]


def bg_like(rgb):
    """Fundo quase puro (franja clara do JPEG): magenta/roxo (r e b altos e parecidos, g baixo) ou verde vivo."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mag = (np.minimum(r, b) > 100) & (g < 0.5 * np.minimum(r, b)) & (np.abs(r - b) < 0.4 * np.maximum(r, b))
    grn = (g > 100) & (g > 1.6 * np.maximum(r, b))
    return mag | grn


def despill(rgb, al, band=5, edge=4):
    """Franja do fundo na borda do recorte -> (rgb, alfa). O alfa nao muda (a silhueta fica igual):
    na faixa de band px do vazio (borda ou buraco entre as pernas), o contorno escuro manchado de verde
    ou magenta perde a mancha (cinza escuro); nos edge px de fora, ate o fundo quase puro vira contorno.
    O verde/magenta claro de dentro da arte (luva, pistola) nao muda."""
    m = np.pad(al > 0, 1)                      # a borda do recorte tambem conta como vazio
    near = ndimage.binary_dilation(~m, iterations=band)[1:-1, 1:-1] & (al > 0)
    rim = ndimage.binary_dilation(~m, iterations=edge)[1:-1, 1:-1] & (al > 0)
    out = rgb.copy()
    r, g, b = out[..., 0], out[..., 1], out[..., 2]
    hit = (near & (np.maximum(np.maximum(r, g), b) < 130)) | (rim & bg_like(rgb))
    gr = hit & (g > np.maximum(r, b))
    mn = np.minimum(r, b)
    mg = hit & (mn > g)
    out[..., 0] = np.where(mg, r - (mn - g), r)
    out[..., 1] = np.where(gr, np.maximum(r, b), g)
    out[..., 2] = np.where(mg, b - (mn - g), b)
    return out, al


def cut_clip(path, boxes, thr=110, min_px=150, whole=(), own=False, sep=6, drop=None):
    """Como cut_boxes, mas pega tudo o que esta dentro de cada caixa (para poses grudadas).
    whole: indices das caixas cuja pose esta solta das vizinhas mas invade a caixa ao lado;
    nelas vale o pedaco inteiro com o centro dentro da caixa, sem cortar na borda.
    own: separa as poses grudadas (pose_labels) e fica so com os pedacos que tem a maior parte dentro da caixa,
    inteiros (sem corte reto na borda); o pedaco da pose vizinha que entra na caixa sai.
    drop(rgb) -> mascara: pixels de efeito que nao entram (como em cut_body)."""
    if own:
        a, mask, plab = pose_labels(path, thr, sep)
        tot = np.bincount(plab.ravel())
    else:
        a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
        bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
        mask = ndimage.binary_opening(np.abs(a - bg).sum(axis=2) > thr, iterations=1)
    if whole:
        lab_all, n_all = ndimage.label(mask)
        cents = ndimage.center_of_mass(mask, lab_all, range(1, n_all + 1))
        sizes = ndimage.sum(mask, lab_all, range(1, n_all + 1))
    out = []
    for k, b in enumerate(boxes):
        x0, y0, x1, y1 = b[:4]
        if own:
            ins = np.bincount(plab[y0:y1, x0:x1].ravel(), minlength=len(tot))
            keep = [i for i in range(1, len(tot)) if ins[i] * 2 >= tot[i] and tot[i] > 0]
            m = np.isin(plab, keep)
            ins[0] = 0
            big = int(np.argmax(ins))
            if ins[big] >= 150 and big not in keep:   # pose que nao separou (a maior parte fora): fica o pedaco da caixa
                if not keep or ins[big] > 0.5 * ins[keep].sum():
                    print('  cut_clip own: %s %s: pose sem separar, cortada na caixa' % (path, tuple(b[:4])))
                    c = np.zeros_like(m)
                    c[y0:y1, x0:x1] = plab[y0:y1, x0:x1] == big
                    m |= c
        elif k in whole:
            m = np.isin(lab_all, [i + 1 for i, (cy, cx) in enumerate(cents)
                                  if x0 <= cx < x1 and y0 <= cy < y1 and sizes[i] >= min_px])
        else:
            m = np.zeros_like(mask)
            m[y0:y1, x0:x1] = mask[y0:y1, x0:x1]
        for ex0, ey0, ex1, ey1 in b[4:]:          # areas a ignorar (pedaco da pose vizinha)
            m[ey0:ey1, ex0:ex1] = False
        if drop is not None:
            m &= ~drop(a)
        lab, n = ndimage.label(m)
        sz = ndimage.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i in range(n) if sz[i] >= min_px])
        ys = np.nonzero(m.any(axis=1))[0]
        xs = np.nonzero(m.any(axis=0))[0]
        Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append((a[Y0:Y1, X0:X1], m[Y0:Y1, X0:X1].astype(np.float32), (X0, Y0)))
    return out


def cut_boxes(path, boxes, thr=110, drop=None, min_px=150):
    """Recorta poses por caixas aproximadas (x0, y0, x1, y1) na imagem original.
    Em cada caixa fica o maior pedaco e os pedacos cujo centro cai dentro da caixa."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3)]), axis=0)
    mask = np.abs(a - bg).sum(axis=2) > thr
    if drop is not None:
        mask &= ~drop(a)
    mask = ndimage.binary_opening(mask, iterations=1)
    lab, n = ndimage.label(mask)
    cents = ndimage.center_of_mass(mask, lab, range(1, n + 1))
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    out = []
    for x0, y0, x1, y1 in boxes:
        inside = [i + 1 for i, (cy, cx) in enumerate(cents)
                  if x0 <= cx < x1 and y0 <= cy < y1 and sizes[i] >= min_px]
        m = np.isin(lab, inside)
        m[:, :x0] = False
        m[:, x1:] = False
        m[:y0] = False
        m[y1:] = False
        ys = np.nonzero(m.any(axis=1))[0]
        xs = np.nonzero(m.any(axis=0))[0]
        Y0, Y1, X0, X1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append((a[Y0:Y1, X0:X1], m[Y0:Y1, X0:X1].astype(np.float32), (X0, Y0)))
    return out


def torso_x(f):
    """Centro x do tronco (linhas de 20% a 55% da altura da pose): ancora estavel para ciclos de corrida."""
    ys = np.nonzero(f.any(axis=1))[0]
    y0, y1 = ys.min(), ys.max()
    band = f[y0 + int(0.20 * (y1 - y0)):y0 + int(0.55 * (y1 - y0)) + 1] > 0
    return float(np.nonzero(band)[1].mean())


def align_x(frames, names, maxd=8):
    """Desliza na horizontal os quadros names para o tronco ficar na mesma coluna (a media deles):
    a corrida para de balancar de um lado para o outro. Nao desliza o que sairia do quadro."""
    names = [n for n in names if n in frames]
    ref = np.mean([torso_x(frames[n]) for n in names])
    for n in names:
        f = frames[n]
        dx = int(round(ref - torso_x(f)))
        dx = max(-maxd, min(maxd, dx))
        cols = np.nonzero(f.any(axis=0))[0]
        dx = max(-int(cols.min()), min(f.shape[1] - 1 - int(cols.max()), dx))
        if dx:
            frames[n] = np.roll(f, dx, axis=1)
    return frames
