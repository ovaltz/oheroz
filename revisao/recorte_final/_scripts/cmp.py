"""python cmp.py antes.pkl depois.pkl item out.png [nomes,...] [escala]
Antes (linha de cima) x depois (linha de baixo), fundo xadrez; borda vermelha nos quadros que mudaram.
Imprime as cores da paleta com cara de fundo (magenta/verde) e quantos pixels usam cada uma."""
import pickle
import sys

import numpy as np
from PIL import Image, ImageDraw


def bgish(c):
    r, g, b = [int(v) for v in c]
    mag = r > 120 and b > 120 and g < 0.62 * min(r, b)
    grn = g > r + 30 and g > b + 30
    dmag = min(r, b) > 1.6 * g + 12 and abs(r - b) < 0.5 * max(r, b) and max(r, b) > 40
    dgrn = g > 1.6 * max(r, b) + 8 and g < 80
    return mag or grn or dmag or dgrn


def frames_of(d):
    p, f = d[0], d[1]
    if isinstance(f, dict):
        return p, {k: v for k, v in f.items() if not k.startswith('_')}
    return p, {('F%02d' % i): x for i, x in enumerate(f)}


def is_multi(p):
    try:
        return np.asarray(p[0]).ndim == 2
    except Exception:  # noqa
        return False


def render(idx, pal, s):
    h, w = idx.shape
    im = np.zeros((h, w, 3), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    ch = ((yy // 4 + xx // 4) % 2).astype(bool)
    im[ch] = (96, 96, 110)
    im[~ch] = (70, 70, 84)
    P = np.array(pal, np.uint8).reshape(-1, 3)
    for i in range(len(P)):
        im[idx == i + 1] = P[i]
    return Image.fromarray(im).resize((w * s, h * s), Image.NEAREST)


def main():
    A = pickle.load(open(sys.argv[1], 'rb'))[sys.argv[3]]
    Bd = pickle.load(open(sys.argv[2], 'rb'))[sys.argv[3]]
    pa, fa = frames_of(A)
    pb, fb = frames_of(Bd)
    names = sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else [n for n in fa if n in fb]
    s = int(sys.argv[6]) if len(sys.argv) > 6 else 3
    tiles = []
    for n in names:
        k = list(fa).index(n)
        a, b = fa[n], fb[n]
        ia = render(a, pa[k] if is_multi(pa) else pa, s)
        ib = render(b, pb[k] if is_multi(pb) else pb, s)
        tiles.append((n, ia, ib, a.shape != b.shape or (a != b).any()))
    W = max(t[1].width for t in tiles) + 6
    H = max(t[1].height for t in tiles)
    per = max(1, min(len(tiles), 1800 // W))
    rows = (len(tiles) + per - 1) // per
    sheet = Image.new('RGB', (per * W + 6, rows * (2 * H + 30) + 6), (30, 30, 36))
    dr = ImageDraw.Draw(sheet)
    for k, (n, ia, ib, ch) in enumerate(tiles):
        x = 6 + (k % per) * W
        y = 6 + (k // per) * (2 * H + 30)
        dr.text((x, y), n + (' *' if ch else ''), fill=(255, 120, 120) if ch else (220, 220, 220))
        sheet.paste(ia, (x, y + 12))
        sheet.paste(ib, (x, y + 16 + H))
        if ch:
            dr.rectangle([x - 2, y + 14 + H, x + ib.width + 1, y + 17 + H + ib.height], outline=(255, 60, 60))
    sheet.save(sys.argv[4])
    for tag, p, f in (('antes', pa, fa), ('depois', pb, fb)):
        pals = list(enumerate(p)) if is_multi(p) else [(None, p)]
        for k, pp in pals:
            bad = [(i + 1, tuple(int(v) for v in c)) for i, c in enumerate(pp) if bgish(c)]
            fr = [list(f.values())[k]] if k is not None else list(f.values())
            cnt = {i: sum(int((x == i).sum()) for x in fr) for i, _ in bad}
            if bad or k is None:
                print('%s%s: %d cores, fundo: %s' % (tag, '' if k is None else ' #%d' % k, len(pp), [(i, c, cnt[i]) for i, c in bad]))
    print('mudaram:', [t[0] for t in tiles if t[3]])


main()
