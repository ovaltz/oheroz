"""Converte as folhas de referencia do Dante (ref/run.jpg, ref/idle.jpg) em quadros 32x48 de SNES."""
import numpy as np
from PIL import Image
from scipy import ndimage

W, H = 32, 48


def cut_frames(path, thr=70):
    """Devolve lista de (rgb float, alpha) de cada personagem da folha, da esquerda p/ direita."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float32)
    bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)]), axis=0)
    bgish = np.abs(a - bg).sum(axis=2) < thr
    lab, _ = ndimage.label(bgish)
    border = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    border.discard(0)
    fg = ~np.isin(lab, list(border))
    lab2, n = ndimage.label(fg)
    sizes = ndimage.sum(fg, lab2, range(1, n + 1))
    out = []
    for i in np.argsort(sizes)[::-1]:
        if sizes[i] < 20000:
            break
        m = lab2 == (i + 1)
        m = ndimage.binary_fill_holes(m)
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append((x0, a[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.float32)))
    out.sort(key=lambda t: t[0])
    return [(rgb, al) for _, rgb, al in out]


def fit(rgb, al, scale, anchor_x=None):
    """Reduz para a escala dada e centraliza num quadro WxH (pes na base). -> (rgb, alpha) float."""
    h, w = al.shape
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    pm = np.dstack([rgb * al[..., None], al * 255.0]).clip(0, 255).astype(np.uint8)
    chans = [np.array(Image.fromarray(pm[..., c]).resize((nw, nh), Image.BOX)).astype(np.float32) for c in range(4)]
    sa = chans[3] / 255.0
    srgb = np.dstack(chans[:3]) / np.maximum(sa[..., None], 1e-3)
    # ancora horizontal: centro da cabeca (40% de cima)
    top = sa[: max(1, int(nh * 0.4))]
    xs = np.nonzero(top.sum(axis=0) > 0.5)[0]
    cx = (xs.min() + xs.max() + 1) / 2.0 if anchor_x is None else anchor_x
    ox = int(round(W / 2 - cx))
    oy = H - nh
    out_rgb = np.zeros((H, W, 3), np.float32)
    out_a = np.zeros((H, W), np.float32)
    for y in range(nh):
        for x in range(nw):
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < H:
                out_rgb[Y, X] = srgb[y, x]
                out_a[Y, X] = sa[y, x]
    return out_rgb.clip(0, 255), out_a


def load_frames():
    run = cut_frames('ref/run.jpg')
    idle = cut_frames('ref/idle.jpg')
    assert len(run) == 4 and len(idle) == 2, (len(run), len(idle))
    s_run = (H - 1) / max(f[1].shape[0] for f in run)
    s_idle = (H - 1) / max(f[1].shape[0] for f in idle)
    frames = {}
    for i, (rgb, al) in enumerate(idle):
        frames['IDLE%d' % i] = fit(rgb, al, s_idle)
    for i, (rgb, al) in enumerate(run):
        frames['RUN%d' % i] = fit(rgb, al, s_run)
    return frames


def quantize(frames, ncol=15, alpha_thr=0.5):
    """Paleta comum de ncol cores + indices por quadro (0 = transparente)."""
    px = np.concatenate([rgb[a >= alpha_thr] for rgb, a in frames.values()])
    img = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8))
    q = img.quantize(colors=ncol, method=Image.MEDIANCUT, kmeans=5, dither=Image.NONE)
    pal = np.array(q.getpalette()[: ncol * 3]).reshape(-1, 3).astype(np.float32)
    out = {}
    for name, (rgb, a) in frames.items():
        d = ((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(axis=3)
        idx = d.argmin(axis=2) + 1
        idx[a < alpha_thr] = 0
        out[name] = idx.astype(np.uint8)
    return pal.astype(np.uint8), out


def outline(idx, pal):
    """Garante contorno escuro de 1px: todo pixel opaco na borda vira a cor mais escura."""
    dark = int(np.argmin(pal.sum(axis=1))) + 1
    h, w = idx.shape
    out = idx.copy()
    for y in range(h):
        for x in range(w):
            if idx[y, x] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                xx, yy = x + dx, y + dy
                if not (0 <= xx < w and 0 <= yy < h) or idx[yy, xx] == 0:
                    out[y, x] = dark
                    break
    return out


def to_rgba(idx, pal):
    h, w = idx.shape
    im = np.zeros((h, w, 4), np.uint8)
    for i in range(len(pal)):
        im[idx == i + 1, :3] = pal[i]
        im[idx == i + 1, 3] = 255
    return Image.fromarray(im)


def source_palette(sheets, ncol=28):
    """Paleta de trabalho tirada de todos os pixels opacos das folhas originais."""
    px = np.concatenate([rgb[al > 0.5][::7] for sh in sheets for rgb, al in sh])
    img = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8))
    q = img.quantize(colors=ncol, method=Image.MEDIANCUT, kmeans=8, dither=Image.NONE)
    return np.array(q.getpalette()[: ncol * 3]).reshape(-1, 3).astype(np.float32)


def fit_vote(rgb, al, scale, pal):
    """Reduz escolhendo, para cada pixel final, a cor mais frequente do bloco original."""
    h, w = al.shape
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    d = ((rgb[:, :, None, :] - pal[None, None]) ** 2).sum(axis=3)
    src = d.argmin(axis=2)
    n = len(pal)
    votes = np.zeros((nh, nw, n), np.float32)
    cover = np.zeros((nh, nw), np.float32)
    area = np.zeros((nh, nw), np.float32)
    ty = np.minimum((np.arange(h) * nh / h).astype(int), nh - 1)
    tx = np.minimum((np.arange(w) * nw / w).astype(int), nw - 1)
    TY, TX = np.meshgrid(ty, tx, indexing='ij')
    np.add.at(votes, (TY, TX, src), al)
    np.add.at(cover, (TY, TX), al)
    np.add.at(area, (TY, TX), 1.0)
    idx = votes.argmax(axis=2) + 1
    idx[cover / np.maximum(area, 1) < 0.5] = 0
    top = idx[: max(1, int(nh * 0.4))]
    xs = np.nonzero((top > 0).sum(axis=0) > 0)[0]
    cx = (xs.min() + xs.max() + 1) / 2.0
    ox = int(round(W / 2 - cx)); oy = H - nh
    out = np.zeros((H, W), np.uint8)
    for y in range(nh):
        for x in range(nw):
            X, Y = x + ox, y + oy
            if 0 <= X < W and 0 <= Y < H:
                out[Y, X] = idx[y, x]
    return out


def reduce_palette(pal, frames, ncol=15, extra=None):
    """Junta as cores mais parecidas ate sobrarem ncol; devolve (paleta, quadros reindexados)."""
    pal = [tuple(c) for c in pal]
    count = np.zeros(len(pal))
    for f in frames.values():
        for i in range(len(pal)):
            count[i] += (f == i + 1).sum()
    alive = [i for i in range(len(pal)) if count[i] > 0]
    remap = {i: i for i in range(len(pal))}
    cols = {i: np.array(pal[i], np.float32) for i in alive}
    while len(alive) > ncol:
        best = None
        for a in alive:
            for b in alive:
                if a < b:
                    dist = ((cols[a] - cols[b]) ** 2).sum() * min(count[a], count[b])
                    if best is None or dist < best[0]:
                        best = (dist, a, b)
        _, a, b = best
        if count[a] < count[b]:
            a, b = b, a
        cols[a] = (cols[a] * count[a] + cols[b] * count[b]) / (count[a] + count[b])
        count[a] += count[b]
        alive.remove(b)
        for k, v in remap.items():
            if v == b:
                remap[k] = a
    order = sorted(alive, key=lambda i: -cols[i].sum())
    newidx = {old: n + 1 for n, old in enumerate(order)}
    out = {}
    for name, f in frames.items():
        g = np.zeros_like(f)
        for old in range(len(pal)):
            if old in remap and remap[old] in newidx:
                g[f == old + 1] = newidx[remap[old]]
        out[name] = g
    # extra: quadros reindexados SEM contar na escolha das cores (a paleta fica igual a de antes);
    # cor de origem que nao sobrou vai para a cor viva mais parecida
    for name, f in (extra or {}).items():
        g = np.zeros_like(f)
        for old in range(len(pal)):
            if not (f == old + 1).any():
                continue
            if old in remap and remap[old] in newidx:
                g[f == old + 1] = newidx[remap[old]]
            else:
                c = np.array(pal[old], np.float32)
                near = min(order, key=lambda i: ((cols[i] - c) ** 2).sum())
                g[f == old + 1] = newidx[near]
        out[name] = g
    return np.array([cols[i] for i in order]).round().astype(np.uint8), out


def load_voted():
    run = cut_frames('ref/run.jpg')
    idle = cut_frames('ref/idle.jpg')
    assert len(run) == 4 and len(idle) == 2
    pal = source_palette([run, idle])
    s_run = (H - 1) / max(f[1].shape[0] for f in run)
    s_idle = (H - 1) / max(f[1].shape[0] for f in idle)
    frames = {}
    for i, (rgb, al) in enumerate(idle):
        frames['IDLE%d' % i] = fit_vote(rgb, al, s_idle, pal)
    for i, (rgb, al) in enumerate(run):
        frames['RUN%d' % i] = fit_vote(rgb, al, s_run, pal)
    return reduce_palette(pal, frames)


if __name__ == '__main__':
    fr = load_frames()
    pal, idx = quantize(fr)
    pal2, idx2 = load_voted()
    names = list(idx)
    sheet = Image.new('RGB', ((W + 4) * len(names) + 4, (H + 4) * 3 + 4), (120, 80, 140))
    for i, n in enumerate(names):
        o = to_rgba(outline(idx[n], pal), pal)
        sheet.paste(o, (4 + i * (W + 4), 4), o)
        o = to_rgba(idx2[n], pal2)
        sheet.paste(o, (4 + i * (W + 4), 8 + H), o)
        o = to_rgba(outline(idx2[n], pal2), pal2)
        sheet.paste(o, (4 + i * (W + 4), 12 + 2 * H), o)
    sheet = sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST)
    sheet.save('build/preview/dante_ref.png')
    print(pal2.tolist())
