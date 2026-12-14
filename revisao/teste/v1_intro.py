# revalida item 7: o grito "Meu macarrao" so uma vez na abertura; e o HUD logo no comeco
from bot import *
e=Emu(); boot_to_title(e)
print('say_on no boot (main ja rodou):', hex(e.r16('say_on')), 'vir_cp', e.r16('vir_cp'))
title_start_new(e)
falas=[]; prev=0
for f in range(1400):
    so=e.r16('say_on')
    if so==1 and prev!=1:
        falas.append(e.frames); e.run(45); e.shot('shots/fix/v1_fala_%06d.png'%e.frames)
        so=e.r16('say_on')
    if so==1:
        e.press(A,2,4)
    else:
        e.step(0)
    prev=so
    if f%200==0: e.shot('shots/fix/v1_intro_%06d.png'%e.frames)
print('falas abertas em', falas, 'phase', e.r16('phase'), 'intro_on', e.r16('intro_on'))
e.shot('shots/fix/v1_fim.png')
e.save_file('st_f1_after_intro.bin')
