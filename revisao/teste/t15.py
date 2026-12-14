"""15: utilitarios da rodada 2 (ROM em rom_15/)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('OHEROZ_ROM', os.path.join(HERE, 'rom_15', 'oheroz.sfc'))
os.environ.setdefault('OHEROZ_SYM', os.path.join(HERE, 'rom_15', 'oheroz.sym'))
import harness
harness.ROM = os.environ['OHEROZ_ROM']; harness.SYM = os.environ['OHEROZ_SYM']
from bot import *
from a1_aura import god, oam
OUT = os.path.join(HERE, '..', 'rodada2', 'codigo')
os.makedirs(OUT, exist_ok=True)
def E():
    return Emu(rom=harness.ROM) if 'rom' in Emu.__init__.__code__.co_varnames else Emu()
def shot(e, n): e.shot(os.path.join(OUT, n + '.png'))
GRID = {0: (0, 0), 1: (1, 0), 2: (2, 0), 3: (0, 1), 4: (1, 1), 5: (2, 1)}
def to_map(code):
    e = Emu(); boot_to_title(e); title_code(e, code); e.run(120); return e
def enter(e, idx, fin=False):
    cx, cy = (0, 0)
    if fin: e.press(DOWN, 2, 10); cx, cy = 1, 1
    tx, ty = GRID[idx]
    while cy < ty: e.press(DOWN, 2, 10); cy += 1
    while cy > ty: e.press(UP, 2, 10); cy -= 1
    while cx < tx: e.press(RIGHT, 2, 10); cx += 1
    while cx > tx: e.press(LEFT, 2, 10); cx -= 1
    e.press(A, 2, 150)
def closebox(e, n=400):
    for i in range(n):
        if e.r16('say_on') == 1: e.run(20); e.press(A, 3, 10)
        else: e.step(0)
STAGE_IDX = {2: 0, 3: 1, 7: 2, 5: 3, 4: 4, 6: 5}
ARENA = {2: 5, 3: 8, 4: 12, 5: 16, 6: 20, 7: 24}
def to_arena(st, code=None):
    """entra na fase st e pula para a area anterior a arena; anda ate o chefe aparecer"""
    import pwgen
    BIT = {2: 1, 3: 2, 4: 0x10, 5: 8, 6: 0x20, 7: 4}
    e = to_map(code or pwgen.code(0x3F & ~BIT[st] & (0x3B if st != 7 else 0x3F), 0x1F, 0, 0))
    enter(e, STAGE_IDX[st])
    closebox(e, 120)
    e.w16('outfit_unlocked', 0x3F)
    e.w16('cur_area', ARENA[st] - 1); e.w16('px', (1792 - 60) << 4)
    for i in range(400):
        e.step(RIGHT)
        if e.r16('cur_area') == ARENA[st] and e.r16('phase') == 1: break
    for i in range(1500):
        god(e)
        if e.r16('say_on') == 1: e.run(10); e.press(A, 3, 10); continue
        if e.r16('phase') == 3: break
        e.step(RIGHT)
    closebox(e, 60)
    return e
def wear(e, k):
    for i in range(8):
        closebox(e, 20)
        if e.r16('outfit') == k: return
        e.press(R, 2, 30)
