# item 11: pos-jogo com a mae (chr = 1) na Escola: as caixas de narracao (WIN2, VIT) mostram o rosto de quem joga
import sys
sys.argv=['x','0']
from run_stage import BossBot
from bot import *
d='shots/fix/mae'; os.makedirs(d,exist_ok=True)
e=Emu(); boot_to_title(e); e.press(SELECT,2,90); e.run(70)
e.w16('chr',1)                                  # como escolher a mae no menu de personagens
e.press(A,2,120)
b=BossBot(e,None,d,every=0,tag='m')
prev=0; k=0
for f in range(16000):
    e.w16('p_hp',e.r16('p_max'))
    so=e.r16('say_on')
    if so==1 and prev!=1:
        e.run(50); p=d+'/mae_fala%02d_%06d.png'%(k,e.frames); e.shot(p); print('fala',k,'area',e.r16('cur_area'),'dlg_pp',e.r16('dlg_pp'),p); k+=1; so=e.r16('say_on')
    prev=so
    b.tick()
    if e.r16('stage_done')==1: break
print('fim',e.frames,'chr',e.r16('chr'))
