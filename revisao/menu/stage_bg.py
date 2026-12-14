"""Renderiza um quadro da fase 1 (BG2 parallax + BG1) a partir dos .bin, como a VRAM do jogo."""
import numpy as np
from PIL import Image
import snesgfx as G

def render(cam_x=320, sfx='', with_sky=True, backdrop=None):
    vram = np.zeros(0x10000 * 2, np.uint8)
    def put(addr_w, data):
        vram[addr_w * 2: addr_w * 2 + len(data)] = data
    bg1 = G.rb('bg1' + sfx); bg2 = G.rb('bg2' + sfx)
    put(0x2200, bg1)
    put(0x7000 - len(bg2) // 2, bg2)
    pal = G.pal('bg_pal' + sfx)
    lvl = G.rb('lvl_map' + sfx).view('<u2')
    sky = G.rb('sky_map' + sfx).view('<u2')
    cache = {}
    def tile(base, n):
        k = (base, n)
        if k not in cache:
            a = base + n * 16
            cache[k] = G.dec_tile(vram[a * 2:a * 2 + 32], 4)
        return cache[k]
    def draw(img, entry, base, x, y):
        n = entry & 1023; p = (entry >> 10) & 7
        t = tile(base, n)
        if entry & 0x4000: t = t[:, ::-1]
        if entry & 0x8000: t = t[::-1]
        for yy in range(8):
            for xx in range(8):
                v = t[yy, xx]
                if v:
                    X = x + xx; Y = y + yy
                    if 0 <= X < 256 and 0 <= Y < 224:
                        img[Y, X] = pal[p * 16 + v]
    img = np.zeros((224, 256, 3), np.uint8); img[:] = pal[0] if backdrop is None else backdrop
    bg2_x = (cam_x * 9) >> 7
    for r in range(28 if with_sky else 0):
        for c in range(33):
            mc = ((bg2_x >> 3) + c) & 31
            draw(img, int(sky[r * 32 + mc]), 0x5000, c * 8 - (bg2_x & 7), r * 8)
    ncol = len(lvl) // 28
    for c in range(33):
        mc = (cam_x >> 3) + c
        if mc >= ncol: break
        for r in range(28):
            draw(img, int(lvl[mc * 28 + r]), 0x2000, c * 8 - (cam_x & 7), r * 8)
    return img

if __name__ == '__main__':
    Image.fromarray(render()).save('_stage_teste.png')
