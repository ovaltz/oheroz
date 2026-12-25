"""Separa os predios do ceu na pintura da cidade (ref/f1/night_city.jpg)."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cut as C


def skyline(x0=1168, x1=2352, y0=250, y1=742):
    """Trecho com a ponte e os predios, sem o poste e sem as placas. -> rgb, alfa"""
    a = np.array(Image.open(os.path.join(C.REF, 'f1/night_city.jpg')).convert('RGB')).astype(np.float32)[y0:y1, x0:x1]
    s = ndi.gaussian_filter(a, (0.8, 0.8, 0))
    r, g, b = s[..., 0], s[..., 1], s[..., 2]
    y = (np.arange(y1 - y0) + y0)[:, None]
    lim = np.interp(y, [250, 330, 420, 560, 742], [72, 92, 112, 128, 128])
    dark = r < lim
    m = ndi.binary_opening(dark, np.ones((3, 3)))
    m = ndi.binary_closing(np.pad(m, 9), np.ones((7, 7)))[9:-9, 9:-9]
    m[-60:] = True
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    m = lab == lab[-1, 0]
    # nuvens escuras grudadas no topo dos predios: tira o que e largo e baixo (sem coluna solida embaixo)
    col = np.cumsum(m[::-1], axis=0)[::-1]
    depth = (np.arange(m.shape[0], 0, -1))[:, None]
    m &= col > depth * 0.72
    m = ndi.binary_fill_holes(ndi.binary_opening(m, np.ones((5, 3))) | (m & ndi.binary_dilation(ndi.binary_opening(m, np.ones((9, 9))), iterations=14) & (r < 70)))
    al = np.clip(ndi.gaussian_filter(m.astype(np.float32), 0.7) * 1.8 - 0.4, 0, 1)
    return a, al


if __name__ == '__main__':
    import sys
    a, al = skyline()
    im = C.to_img(a, al, 1.0)
    bg = Image.new('RGB', im.size, (40, 200, 120)); bg.paste(im, (0, 0), im); bg.save(sys.argv[1])
