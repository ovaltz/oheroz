"""Decodificador de gfx/*.bin (4bpp/2bpp SNES) so para revisao. Nao escreve nada em gfx/."""
import os
import numpy as np
from PIL import Image, ImageDraw

GFX = r"C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\oheroz-snes\gfx"
OUT = r"C:\Users\Valter Kobayashi\Downloads\oHeroz\oheroz-claude-code\revisao\assets"


def rd(name):
    return open(os.path.join(GFX, name + '.bin'), 'rb').read()


def dec_tile(b, planes=4):
    t = np.zeros((8, 8), np.uint8)
    for p in range(0, planes, 2):
        base = (p // 2) * 16
        for y in range(8):
            lo, hi = b[base + y * 2], b[base + y * 2 + 1]
            for x in range(8):
                t[y, x] |= ((lo >> (7 - x)) & 1) << p
                t[y, x] |= ((hi >> (7 - x)) & 1) << (p + 1)
    return t


def dec_image(b, W, H, planes=4):
    tb = 8 * planes
    a = np.zeros((H, W), np.uint8)
    n = 0
    for ty in range(0, H, 8):
        for tx in range(0, W, 8):
            a[ty:ty + 8, tx:tx + 8] = dec_tile(b[n * tb:(n + 1) * tb], planes)
            n += 1
    return a


def dec_frames(name, W, H, planes=4):
    b = rd(name)
    fs = W * H * planes // 8
    return [dec_image(b[i * fs:(i + 1) * fs], W, H, planes) for i in range(len(b) // fs)]


def pal555(b, off=0, n=16):
    out = []
    for i in range(n):
        v = b[off + 2 * i] | (b[off + 2 * i + 1] << 8)
        out.append((((v) & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3))
    return out


def pal(name, k=0, n=16):
    b = rd(name)
    if len(b) < (k * 32 + 2 * n):
        b = b + bytes(k * 32 + 2 * n - len(b))
    return pal555(b, k * 32, n)


def checker(W, H, s, c1=(200, 200, 200), c2=(150, 150, 150)):
    im = Image.new('RGB', (W, H), c1)
    d = ImageDraw.Draw(im)
    for y in range(0, H, s):
        for x in range(0, W, s):
            if (x // s + y // s) % 2:
                d.rectangle([x, y, x + s - 1, y + s - 1], fill=c2)
    return im


def to_img(a, p, bg=None):
    h, w = a.shape
    rgb = np.zeros((h, w, 3), np.uint8)
    al = np.zeros((h, w), np.uint8)
    for i in range(1, 16):
        m = a == i
        if m.any():
            rgb[m] = p[i]
            al[m] = 255
    im = Image.fromarray(np.dstack([rgb, al]), 'RGBA')
    return im


def contact(frames, p, labels=None, cols=8, z=4, bg='checker', marks=None, title=None):
    """Folha de contato. bg: 'checker' ou 'magenta'. Desenha a moldura do quadro e linha da base."""
    H, W = frames[0].shape
    pad, lab = 6, 14
    cw, ch = W * z + pad, H * z + pad + lab
    rows = (len(frames) + cols - 1) // cols
    top = 18 if title else 0
    sheet = Image.new('RGB', (cols * cw + pad, rows * ch + pad + top), (40, 40, 48))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((pad, 3), title, fill=(255, 255, 255))
    for i, f in enumerate(frames):
        x0 = pad + (i % cols) * cw
        y0 = top + pad + (i // cols) * ch + lab
        if bg == 'checker':
            back = checker(W * z, H * z, 2 * z)
        else:
            back = Image.new('RGB', (W * z, H * z), (255, 0, 255))
        im = to_img(f, p).resize((W * z, H * z), Image.NEAREST)
        back.paste(im, (0, 0), im)
        sheet.paste(back, (x0, y0))
        d.rectangle([x0 - 1, y0 - 1, x0 + W * z, y0 + H * z], outline=(255, 255, 0))
        if labels:
            d.text((x0, y0 - lab + 1), str(labels[i])[:W * z // 6], fill=(255, 255, 255))
        if marks and marks[i]:
            for (kind, v, col) in marks[i]:
                if kind == 'y':
                    d.line([x0, y0 + v * z, x0 + W * z - 1, y0 + v * z], fill=col)
                elif kind == 'x':
                    d.line([x0 + v * z, y0, x0 + v * z, y0 + H * z - 1], fill=col)
    return sheet


# ---------------- metricas
def comps(m):
    """componentes 8-conexos de uma mascara booleana (sem scipy)."""
    h, w = m.shape
    lab = np.zeros((h, w), np.int32)
    n = 0
    sizes = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not lab[y, x]:
                n += 1
                st = [(y, x)]
                lab[y, x] = n
                c = 0
                while st:
                    yy, xx = st.pop()
                    c += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            Y, X = yy + dy, xx + dx
                            if 0 <= Y < h and 0 <= X < w and m[Y, X] and not lab[Y, X]:
                                lab[Y, X] = n
                                st.append((Y, X))
                sizes.append(c)
    return lab, sizes


def holes(m):
    """pixels transparentes fechados por pixels opacos (nao alcancaveis pela borda, 4-conexo)."""
    h, w = m.shape
    seen = np.zeros((h + 2, w + 2), bool)
    mm = np.zeros((h + 2, w + 2), bool)
    mm[1:-1, 1:-1] = m
    st = [(0, 0)]
    seen[0, 0] = True
    while st:
        y, x = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            Y, X = y + dy, x + dx
            if 0 <= Y < h + 2 and 0 <= X < w + 2 and not seen[Y, X] and not mm[Y, X]:
                seen[Y, X] = True
                st.append((Y, X))
    return (~mm[1:-1, 1:-1]) & (~seen[1:-1, 1:-1])


def metrics(f, p):
    m = f > 0
    r = {}
    if not m.any():
        return dict(empty=True)
    ys, xs = np.nonzero(m)
    r['bbox'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    H, W = f.shape
    r['edge'] = dict(L=int(m[:, 0].sum()), R=int(m[:, -1].sum()), T=int(m[0].sum()), B=int(m[-1].sum()))
    lab, sizes = comps(m)
    big = max(sizes)
    r['ncomp'] = len(sizes)
    r['loose'] = int(sum(s for s in sizes if s <= 3))
    r['smallcomp'] = [s for s in sizes if s < big and s <= 12]
    dark = int(np.argmin([sum(c) for c in p[1:]])) + 1
    # pixels opacos na borda da silhueta que nao sao a cor mais escura
    er = m.copy()
    er[1:-1, 1:-1] = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    edge = m & ~er
    r['outline_miss'] = int((edge & (f != dark)).sum())
    r['holes'] = int(holes(m).sum())
    # pe: linha mais baixa; centro x dos pixels das 3 linhas mais baixas
    yb = int(ys.max())
    low = m[max(0, yb - 2):yb + 1]
    lx = np.nonzero(low.any(axis=0))[0]
    r['foot_y'] = yb
    r['foot_cx'] = float((lx.min() + lx.max()) / 2.0)
    r['h'] = int(ys.max() - ys.min() + 1)
    r['w'] = int(xs.max() - xs.min() + 1)
    return r


def bgish(p):
    """indices de paleta com cara de fundo verde/magenta da folha"""
    bad = []
    for i, (r, g, b) in enumerate(p):
        if i == 0:
            continue
        if g > 140 and r < 130 and b < 130:
            bad.append((i, 'verde'))
        if r > 180 and b > 160 and g < 110:
            bad.append((i, 'magenta'))
    return bad


def near_dupes(p, used, thr=24):
    out = []
    idx = [i for i in range(1, 16) if i in used]
    for a in idx:
        for b in idx:
            if a < b:
                d = sum(abs(p[a][k] - p[b][k]) for k in range(3))
                if d <= thr:
                    out.append((a, b, d))
    return out


def evid(items, path, z=8, title=None):
    """items: lista de (rotulo, quadro, paleta, indices_a_destacar). Mostra cada quadro 2x: normal e com destaque."""
    H = max(f.shape[0] for _, f, _, _ in items)
    W = sum(f.shape[1] * z * 2 + 24 for _, f, _, _ in items) + 8
    sheet = Image.new('RGB', (W, H * z + 40), (40, 40, 48))
    d = ImageDraw.Draw(sheet)
    if title:
        d.text((6, 2), title, fill=(255, 255, 255))
    x = 6
    for lab, f, p, hl in items:
        h, w = f.shape
        for k in range(2):
            back = checker(w * z, h * z, 2 * z)
            im = to_img(f, p).resize((w * z, h * z), Image.NEAREST)
            back.paste(im, (0, 0), im)
            if k == 1 and hl:
                dd = ImageDraw.Draw(back)
                ys, xs = np.nonzero(np.isin(f, list(hl)))
                for yy, xx in zip(ys, xs):
                    dd.rectangle([xx * z, yy * z, xx * z + z - 1, yy * z + z - 1], outline=(0, 255, 0), width=2)
            sheet.paste(back, (x, 30))
            d.rectangle([x - 1, 29, x + w * z, 30 + h * z], outline=(255, 255, 0))
            d.text((x, 16), lab + (' [destaque]' if k else ''), fill=(255, 255, 255))
            x += w * z + 12
        x += 12
    sheet.save(path)
