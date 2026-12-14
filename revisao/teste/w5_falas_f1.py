# todas as falas say() da fase 1 (a partir da abertura) com print 45 quadros depois de abrir cada caixa
import sys, ctypes as C
from bot import *
tag=sys.argv[1]
d='shots/w1/%s/falas'%tag; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file('st_w1_intro_%s.bin'%tag)
b=Bot(e,None,None,every=0)
shots=[]; bad=[]
st={'on':0,'t':0}
def u(e):
    s=e.r16('say_on')
    if s==1:
        st['t']+=1
        if st['t']==30:
            p=e.shot('%s/fala_%06d.png'%(d,e.frames)); shots.append(p)
            L=e.lib; v=bytes((C.c_uint8*L.retro_get_memory_size(3)).from_address(L.retro_get_memory_data(3)))
            m=lambda r,c:(v[(0x7C00+r*32+c)*2]|(v[(0x7C00+r*32+c)*2+1]<<8))&0x3ff
            buracos=[(r,c) for r in range(1,8) for c in (2,3,29) if m(r,c)==0]
            print('fala em',e.frames,'fase',e.r16('phase'),'buracos na caixa:',buracos)
    else: st['t']=0
    return e.r16('phase')==9
b.run(40000,until=u,logevery=0)
sheet(shots,'shots/w1/_sheet_falas_f1_%s.png'%tag,cols=3)
