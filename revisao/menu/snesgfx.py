"""Decodifica os .bin de gfx/ do oHeroz (tiles SNES 2/4/8bpp, paletas BGR555) para numpy/PIL.
So leitura: nao mexe em nada do jogo."""
import os
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), '..', '..', 'oheroz-snes')
GFX = os.path.join(ROOT, 'gfx')


def rb(name):
    with open(os.path.join(GFX, name + '.bin'), 'rb') as f:
        return np.frombuffer(f.read(), np.uint8)


def pal(name, off=0, n=None):
    """paleta BGR555 -> array (n,3) RGB 0-255"""
    d = rb(name)[off * 2:]
    w = d[0::2].astype(np.uint16) | (d[1::2].astype(np.uint16) << 8)
    if n is not None:
        w = w[:n]
    r = (w & 31) << 3
    g = ((w >> 5) & 31) << 3
    b = ((w >> 10) & 31) << 3
    return np.stack([r, g, b], 1).astype(np.uint8)


def dec_tile(b, bpp):
    """bytes de 1 tile -> 8x8 indices"""
    t = np.zeros((8, 8), np.uint8)
    for p in range(0, bpp, 2):
        base = p * 8
        for y in range(8):
            lo = b[base + y * 2]
            hi = b[base + y * 2 + 1]
            for x in range(8):
                bit = 7 - x
                t[y, x] |= ((lo >> bit) & 1) << p
                t[y, x] |= ((hi >> bit) & 1) << (p + 1)
    return t


def tiles(data, bpp):
    sz = 8 * bpp
    n = len(data) // sz
    return [dec_tile(data[i * sz:(i + 1) * sz], bpp) for i in range(n)]


def grid(tl, cols, rows, idx):
    """monta imagem de indices a partir de lista de tiles e uma funcao idx(r,c)->n"""
    a = np.zeros((rows * 8, cols * 8), np.uint8)
    for r in range(rows):
        for c in range(cols):
            a[r * 8:r * 8 + 8, c * 8:c * 8 + 8] = tl[idx(r, c)]
    return a


def image(name, w, h, bpp=4, off=0):
    """imagem gravada em ordem de leitura (enc_image)"""
    d = rb(name)
    tl = tiles(d[off:off + (w // 8) * (h // 8) * 8 * bpp], bpp)
    return grid(tl, w // 8, h // 8, lambda r, c: r * (w // 8) + c)


def obj_block(name, tile0, wt, ht, stride=16):
    """bloco de sprite numa tabela de OBJ de 16 tiles por linha"""
    tl = tiles(rb(name), 4)
    return grid(tl, wt, ht, lambda r, c: tile0 + r * stride + c)


def rgba(idx, p, transparent0=True):
    """indices + paleta (16,3) -> RGBA"""
    out = np.zeros(idx.shape + (4,), np.uint8)
    out[..., :3] = p[idx % len(p)]
    out[..., 3] = 255
    if transparent0:
        out[idx == 0, 3] = 0
    return out


def snes_rgb(c):
    """arredonda uma cor para o que o BGR555 consegue (multiplos de 8)"""
    return tuple((int(v) >> 3) << 3 for v in c)
