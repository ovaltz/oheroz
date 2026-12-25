"""Recorte em alta da arte original: chroma suave (sem franja), separacao de poses e reducao com LANCZOS."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(HERE, '..', '..', 'oheroz-snes', 'ref')
EXTRA = os.path.join(HERE, '..', '..', '..')          # pasta oHeroz com as imagens soltas
_cache = {}


def matte(path):
    """-> (rgb float sem o fundo, alfa 0..1). Fundo verde, magenta ou roxo, medido na borda."""
    if path in _cache:
        return _cache[path]
    p = os.path.join(REF, path)
    if not os.path.exists(p):
        p = os.path.join(EXTRA, path)
    a = np.array(Image.open(p).convert('RGB')).astype(np.float32)
    edge = np.concatenate([a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)])
    bg = np.median(edge, axis=0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if bg[1] > bg[0]:
        k, kb = g - np.maximum(r, b), bg[1] - max(bg[0], bg[2])
    else:
        k, kb = np.minimum(r, b) - g, min(bg[0], bg[2]) - bg[1]
    al = 1 - np.clip((k - 0.42 * kb) / (0.42 * kb), 0, 1)
    al[al < 0.06] = 0
    A = al[..., None]
    rgb = np.where(A > 0, (a - (1 - A) * bg) / np.maximum(A, 0.06), 0).clip(0, 255)
    # sobra de cor do fundo na borda: puxa para a cor de dentro
    if bg[1] > bg[0]:
        lim = np.maximum(rgb[..., 0], rgb[..., 2]) + 12
        near = ndi.minimum_filter(al, 5) < 0.5
        rgb[..., 1] = np.where(near, np.minimum(rgb[..., 1], lim), rgb[..., 1])
    else:
        near = ndi.minimum_filter(al, 5) < 0.5
        ex = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 14, 0, None) * near
        rgb[..., 0] -= ex
        rgb[..., 2] -= ex
    _cache[path] = (rgb.clip(0, 255), al)
    return _cache[path]


def comps(path, merge=4, min_px=900, small=60, near=36):
    """Separa as poses soltas. Pedacos pequenos (faisca, estrela) vao para a pose mais proxima.
    -> lista de (x0, y0, x1, y1, mascara) em ordem de leitura."""
    rgb, al = matte(path)
    m = al > 0.35
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=merge))
    lab = lab * m
    sz = ndi.sum(m, lab, range(1, n + 1))
    sl = ndi.find_objects(lab, max_label=n)
    big = [i for i in range(n) if sz[i] >= min_px]
    groups = {i: [i + 1] for i in big}
    for i in range(n):
        if i in groups or sz[i] < small or sl[i] is None:
            continue
        best = None
        for j in big:
            dx = max(sl[j][1].start - sl[i][1].stop, sl[i][1].start - sl[j][1].stop, 0)
            dy = max(sl[j][0].start - sl[i][0].stop, sl[i][0].start - sl[j][0].stop, 0)
            d = (dx * dx + dy * dy) ** 0.5
            if best is None or d < best[0]:
                best = (d, j)
        if best and best[0] <= near:
            groups[best[1]].append(i + 1)
    out = []
    for i, ids in groups.items():
        mm = np.isin(lab, ids)
        ys, xs = np.nonzero(mm.any(1))[0], np.nonzero(mm.any(0))[0]
        out.append([xs[0], ys[0], xs[-1] + 1, ys[-1] + 1, mm])
    # ordem de leitura: agrupa em linhas pela sobreposicao vertical
    out.sort(key=lambda c: (c[1] + c[3]) / 2)
    rows = []
    for c in out:
        cy = (c[1] + c[3]) / 2
        for r in rows:
            if r[0][1] < cy < r[0][3]:
                r.append(c)
                break
        else:
            rows.append([c])
    return [c for r in rows for c in sorted(r, key=lambda c: c[0])]


def grab(path, c):
    """Recorta um componente (com a borda suave em volta da mascara)."""
    rgb, al = matte(path)
    x0, y0, x1, y1, mm = c
    x0, y0, x1, y1 = max(0, x0 - 3), max(0, y0 - 3), min(al.shape[1], x1 + 3), min(al.shape[0], y1 + 3)
    mk = ndi.binary_dilation(mm[y0:y1, x0:x1], iterations=3)
    return rgb[y0:y1, x0:x1], al[y0:y1, x0:x1] * mk


def box(path, x0, y0, x1, y1, holes=()):
    """Recorta uma caixa inteira; holes = caixas para apagar (coordenadas da folha)."""
    rgb, al = matte(path)
    al = al[y0:y1, x0:x1].copy()
    for a, b, c, d in holes:
        al[max(0, b - y0):max(0, d - y0), max(0, a - x0):max(0, c - x0)] = 0
    rgb = rgb[y0:y1, x0:x1]
    return trim(rgb, al)


def trim(rgb, al):
    m = al > 0.1
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    if not len(ys):
        return rgb, al
    s = (slice(ys[0], ys[-1] + 1), slice(xs[0], xs[-1] + 1))
    return rgb[s], al[s]


def to_img(rgb, al, scale):
    """Reduz com alfa pre-multiplicado. -> Image RGBA"""
    h, w = al.shape
    nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    pm = np.dstack([rgb * al[..., None], al * 255]).astype(np.float32)
    ch = [np.array(Image.fromarray(pm[..., i], 'F').resize((nw, nh), Image.LANCZOS)) for i in range(4)]
    A = ch[3].clip(0, 255) / 255
    out = np.zeros((nh, nw, 4), np.uint8)
    for i in range(3):
        out[..., i] = np.where(A > 0.004, ch[i] / np.maximum(A, 0.004), 0).clip(0, 255)
    out[..., 3] = (A * 255).round()
    return Image.fromarray(out)
