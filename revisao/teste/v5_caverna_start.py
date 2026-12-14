# item 2: START na caverna (area 19) com a aranha/esqueleto na tela; e o mesmo no Espaco (ETs, area 22)
# uso: python v5_caverna_start.py state.bin tag
import sys, ctypes as C
from bot import *
st, tag = sys.argv[1], sys.argv[2]
d='shots/fix/'+tag; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file(st)
def vram():
    p=e.lib.retro_get_memory_data(3); return bytes((C.c_uint8*65536).from_address(p))
b=Bot(e,None,d,every=0,tag=tag)
kb=e.r16('e_kindbits')
found=False
for f in range(6000):
    e.w16('p_hp',e.r16('p_max')); b.tick()
    cam=e.r16('cam_x',True)
    n=0
    for i in range(8):
        ex=e.r16('e_x+%d'%(2*i),True); s=e.r16('e_state+%d'%(2*i))
        if 40<ex-cam<200 and s!=0: n+=1
    if n>=1 and e.r16('say_on')!=1 and e.r16('phase')==1 and f>60:
        found=True; break
print('inimigo na tela em',e.frames,'area',e.r16('cur_area'),'found',found)
e.run(2); e.shot(d+'/%s_1_antes.png'%tag); v0=vram()
e.press(START,2,120); e.shot(d+'/%s_2_menu.png'%tag)
e.press(B,2,60)
print('px',e.r16('px')>>4,'cam',e.r16('cam_x'),'phase',e.r16('phase'));print('depois do menu: paused',e.r16('paused'),'et_cur',e.r16('et_cur'),'et_want',e.r16('et_want'))
for k in range(3):
    e.run(4); e.shot(d+'/%s_3_depois_%d.png'%(tag,k))
v1=vram()
diff=[i for i in range(0x2000,0x4000) if v0[i]!=v1[i]]
print('bytes da 2a tabela de OBJ diferentes antes x depois do START:',len(diff), (hex(min(diff)),hex(max(diff))) if diff else '')
# simula o comportamento antigo (et_cur = 0xFFFF sem chefe) para comparar
s=e.save()
e.w16('et_cur',0xFFFF); e.w16('et_half',0); e.run(8); e.shot(d+'/%s_4_comportamento_antigo.png'%tag)
v2=vram(); diff=[i for i in range(0x2000,0x4000) if v0[i]!=v2[i]]
print('comportamento antigo: bytes diferentes',len(diff))
