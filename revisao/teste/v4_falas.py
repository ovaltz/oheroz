# roda o bot a partir de um state e tira print de cada caixa de fala aberta (50 quadros depois de abrir)
# uso: python v4_falas.py state.bin tag frames [god]
import sys
from bot import *
st, tag, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
god = len(sys.argv) > 4
d='shots/fix/'+tag; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file(st)
b=Bot(e,None,d,every=0,tag=tag)
prev=0; k=0
for f in range(n):
    if god: e.w16('p_hp',e.r16('p_max'))
    so=e.r16('say_on')
    if so==1 and prev!=1:
        e.run(50); p=d+'/%s_fala%02d_%06d.png'%(tag,k,e.frames); e.shot(p); print('fala',k,e.frames,'phase',e.r16('phase'),'area',e.r16('cur_area'),'dlg_pp',e.r16('dlg_pp'),p); k+=1
    prev=so
    b.tick()
    if e.r16('phase')==10 and e.r16('cur_stage')==1 and tag=='f1': pass
print('fim',e.frames,e.state(*ST))
e.save_file(d+'/end.bin')
