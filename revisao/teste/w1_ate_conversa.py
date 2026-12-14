# gera st_w1_intro.bin (abertura) e st_w1_talk.bin (inicio da conversa PH_TALK da fase 1)
import sys
from bot import *
tag=sys.argv[1] if len(sys.argv)>1 else 'antes'
os.makedirs('shots/w1',exist_ok=True)
log=Log('log_w1_%s.txt'%tag)
e=Emu(); boot_to_title(e)
title_start_new(e)
e.run(700)
log('apos abertura',e.frames,e.state(*ST))
e.save_file('st_w1_intro_%s.bin'%tag)
b=Bot(e,log,None,every=0,tag='w1')
seen=[]
def u(e):
    ph=e.r16('phase')
    if not seen or seen[-1]!=ph: seen.append(ph); log('== fase',ph,'em',e.frames)
    return ph==9
ok=b.run(40000,until=u,logevery=3000)
log('fim',ok,e.frames,e.state(*ST))
e.save_file('st_w1_talk_%s.bin'%tag)
