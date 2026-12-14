"""Carrega os assets do jogo usados nos mockups do menu (RGBA)."""
import numpy as np
from PIL import Image
import snesgfx as G

def icon(name):
    return G.image(name, 32, 32)

def load():
    A = {}
    op = G.pal('obj_pal')            # 7 paletas
    P = lambda i: op[i * 16:(i + 1) * 16]
    A['pal_misc'] = P(3)
    A['pal_dim'] = G.pal('ltr_dim')
    ic = {}
    ic[0] = G.rgba(G.obj_block('obj', (8) * 16 + 12, 4, 4), P(0))
    for k, (n, p) in enumerate([('tr_icon', 'tr_pal'), ('pi_icon', 'pi_pal'), ('mm_icon', 'mm_pal'), ('db_icon', 'db_pal'), ('ch_icon', 'ch_pal')]):
        ic[k + 1] = G.rgba(icon(n), G.pal(p))
    A['icons'] = ic
    A['icons_idx'] = {0: G.obj_block('obj', 8 * 16 + 12, 4, 4)}
    for k, n in enumerate(['tr_icon', 'pi_icon', 'mm_icon', 'db_icon', 'ch_icon']):
        A['icons_idx'][k + 1] = icon(n)
    qt = G.tiles(G.rb('icon_q16'), 4)
    A['q16'] = G.rgba(np.vstack([np.hstack([qt[0], qt[1]]), np.hstack([qt[2], qt[3]])]), P(3))
    lt = G.tiles(G.rb('letters_gfx'), 4)
    A['letters_idx'] = [np.vstack([np.hstack([lt[k*4], lt[k*4+1]]), np.hstack([lt[k*4+2], lt[k*4+3]])]) for k in range(6)]
    A['letters'] = [G.rgba(l, P(3)) for l in A['letters_idx']]
    A['letters_off'] = [G.rgba(l, A['pal_dim']) for l in A['letters_idx']]
    A['heart_idx'] = G.obj_block('obj', 10 * 16, 2, 2)
    A['heart'] = G.rgba(A['heart_idx'], P(3))
    A['heart_off'] = G.rgba(A['heart_idx'], A['pal_dim'])
    pt = G.rb('portraits'); pp = G.pal('port_pal')
    A['portraits'] = [G.rgba(G.grid(G.tiles(pt[i*1152:(i+1)*1152], 4), 6, 6, lambda r, c: r*6+c), pp[i*16:(i+1)*16]) for i in range(20)]
    # quadro parado do Dante (0 = IDLE0) em cada roupa
    fr = {}
    for k, (n, p) in enumerate([('dante', None), ('dante_tr', 'tr_pal'), ('dante_pi', 'pi_pal'), ('dante_mm', 'mm_pal'), ('dante_db', 'db_pal'), ('dante_ch', 'ch_pal')]):
        pal = P(0) if p is None else G.pal(p)
        fr[k] = G.rgba(G.image(n, 48, 48), pal)
    A['dante'] = fr
    A['mae_icon'] = G.rgba(icon('mae_icon'), G.pal('mae_ppal'))
    A['pai_icon'] = G.rgba(icon('pai_icon'), G.pal('pai_ppal'))
    # fonte (4bpp, so usa cores 1 tinta e 2 sombra)
    import sys, os
    sys.path.insert(0, os.path.join(G.ROOT, 'tools'))
    import gb_assets as B
    ft = G.tiles(G.rb('font4'), 4)
    A['font'] = {ch: ft[i + 1] for i, ch in enumerate(B.GLYPH_ORDER)}
    return A

if __name__ == '__main__':
    A = load()
    sheet = Image.new('RGBA', (400, 260), (40, 40, 60, 255))
    for k in range(6):
        sheet.alpha_composite(Image.fromarray(A['icons'][k]), (4 + k * 36, 4))
        sheet.alpha_composite(Image.fromarray(A['dante'][k]), (4 + k * 52, 40))
    for k in range(6):
        sheet.alpha_composite(Image.fromarray(A['letters'][k]), (4 + k * 18, 92))
        sheet.alpha_composite(Image.fromarray(A['letters_off'][k]), (120 + k * 18, 92))
    sheet.alpha_composite(Image.fromarray(A['heart']), (240, 92)); sheet.alpha_composite(Image.fromarray(A['heart_off']), (258, 92))
    sheet.alpha_composite(Image.fromarray(A['q16']), (280, 92))
    sheet.alpha_composite(Image.fromarray(A['mae_icon']), (300, 4)); sheet.alpha_composite(Image.fromarray(A['pai_icon']), (340, 4))
    for i in range(20):
        sheet.alpha_composite(Image.fromarray(A['portraits'][i]), (4 + (i % 8) * 50, 112 + (i // 8) * 50))
    sheet.resize((1200, 780), Image.NEAREST).save('_assets_teste.png')
