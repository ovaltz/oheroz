"""quais sprites (OAM) aparecem jogando a partir de states. uso: python oam_scan.py st1.bin ..."""
import sys
from bot import *
from a1_aura import oam, god
used = {}
for st in sys.argv[1:]:
    e = Emu()
    e.load_file(st)
    b = Bot(e, None, None, every=0, tag='oam')
    for i in range(1200):
        god(e)
        b.tick()
        if e.r16('say_on') == 1:
            e.press(A, 2, 4)
        for n in range(128):
            if oam(e, n)[0]:
                used.setdefault(n, set()).add(st[-12:])
free = [n for n in range(128) if n not in used]
print('livres:', free)
