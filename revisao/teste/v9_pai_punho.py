# item 3: punho verde do pai possuido (pr_k 3) aparece na tela
from bot import *
d='shots/fix/pai'; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file('st_fx_pai.bin'); n=0
for f in range(6000):
    e.w16('p_hp',e.r16('p_max'))
    so=e.r16('say_on')
    e.step(A if (so==1 and f%16<2) else (LEFT if f%60<20 else 0))
    for k in range(2):
        if e.r16('pr_on+%d'%(2*k)) and e.r16('pr_k+%d'%(2*k))==3 and n<6 and f%4==0:
            e.shot(d+'/punho_%06d.png'%e.frames); n+=1; print('punho',k,'x',e.r16('pr_x+%d'%(2*k),True),'y',e.r16('pr_y+%d'%(2*k),True),'cam',e.r16('cam_x'))
    if n>=6: break
print('fim',e.frames,n)
