"""Procura sprites na paleta 4 (a da aura) fora da aura, jogando com o bot a partir de states.
uso: python a5_pal4.py st1.bin st2.bin ..."""
import sys
from bot import *
from a1_aura import oam, god
for st in sys.argv[1:]:
    e = Emu()
    e.load_file(st)
    b = Bot(e, None, 'shots/aura', every=0, tag='p4')
    found = {}
    for i in range(1500):
        god(e)
        b.tick()
        if e.r16('say_on') == 1:
            e.press(A, 2, 4)
        for n in range(128):
            v, x, y, t, p = oam(e, n)
            if v and p == 4 and not (91 <= n <= 102) and not (116 <= n <= 119 and e.r16('p_mode') == 1):
                found[n] = found.get(n, 0) + 1
    print(st, 'area', e.r16('cur_area'), 'sprites na paleta 4 fora da aura:', found)
