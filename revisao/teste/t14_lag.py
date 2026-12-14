import sys,glob
from bot import *
sts=sys.argv[1:]
for s in sts:
    e=Emu(); e.load_file(s); e.step(0)
    b=Bot(e,None,None,every=0); worst=99; tot=0; n=0
    for w in range(20):
        f0=e.r16('frame')
        for k in range(60):
            e.w16('p_hp',e.r16('p_max')); b.tick()
        d=(e.r16('frame')-f0)&0xFFFF; worst=min(worst,d); tot+=d; n+=1
    print('%-28s media %.1f  pior %d  (de 30 por segundo)'%(s,tot/n,worst))
