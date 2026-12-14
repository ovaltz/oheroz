# fase 1 inteira com o bot do t2 (continua depois de morrer; para no PH_END ou na troca de fase)
from bot import *
os.makedirs('shots/fix/f1',exist_ok=True)
log=Log('log_fix_f1.txt')
e=Emu(); e.load_file('st_f1_after_intro.bin')
b=Bot(e,log,'shots/fix/f1',every=150,tag='f1')
seen=[]
def u(e):
    ph=e.r16('phase')
    if not seen or seen[-1]!=ph:
        seen.append(ph); log('== fase',ph,'em',e.frames,e.state(*ST)); b.snap('f1_ph%02d_%06d.png'%(ph,e.frames))
    return ph==11 or e.r16('cur_stage')!=1
ok=b.run(30000,until=u,logevery=1500)
log('fim',ok,e.frames,e.state(*ST),'freezes',b.freezes,'fases',seen)
e.save_file('st_f1_end.bin')
