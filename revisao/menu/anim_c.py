"""Tira com a animacao de abrir do mockup C (quadros a 60 Hz): glitch -> escurece -> janela abre do meio."""
from mock_lib import *
import mock_c as MC
from PIL import Image, ImageDraw

S = stage(320)
D = dim_stage(stage(320, dante=False))
M = MC.build()
D2 = dim_stage(stage(320, sky=False, dante=False))

def fr_glitch():
    g = glitch(S.copy(), [(40, 3, 9), (96, 2, -12), (130, 5, 6), (171, 2, -7)])
    return g
def fr_band(h):
    out = D2.copy()
    y0 = 112 - h // 2; y1 = 112 + h // 2
    out[y0:y1] = M[y0:y1]
    if h < 200:
        hline(out, 14, y0, 228, MAG); hline(out, 14, y1 - 1, 228, CYAN)
    return out
frames = [(S, 'Q0 JOGO'), (fr_glitch(), 'Q1-4 GLITCH'), (glitch(D.copy(), [(60, 2, 5), (150, 3, -6)]), 'Q5-8 ESCURECE'),
          (fr_band(16), 'Q9-10 FAIXA'), (fr_band(96), 'Q11-12 ABRE'), (M, 'Q13 PRONTO')]
W = 256 * 2 + 8
strip = Image.new('RGB', (3 * W, 2 * (448 + 24)), (16, 16, 24))
d = ImageDraw.Draw(strip)
for i, (f, lab) in enumerate(frames):
    x = (i % 3) * W; y = (i // 3) * (448 + 24)
    strip.paste(Image.fromarray(f).resize((512, 448), Image.NEAREST), (x, y))
    d.text((x + 4, y + 452), lab, fill=(240, 240, 240))
strip.save('animacao_C_abrir.png')
