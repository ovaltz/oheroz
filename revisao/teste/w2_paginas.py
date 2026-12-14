# a partir de st_w1_talk_<tag>.bin: print de cada pagina da conversa + mapa do BG3 (linhas 1-7)
import sys, ctypes as C
from bot import *
tag=sys.argv[1] if len(sys.argv)>1 else 'antes'
src=sys.argv[2] if len(sys.argv)>2 else 'st_w1_talk_%s.bin'%tag
d='shots/w1/'+tag; os.makedirs(d,exist_ok=True)
log=Log('log_w2_%s.txt'%tag)
e=Emu(); e.load_file(src)
def vram():
    L=e.lib; p=L.retro_get_memory_data(3); n=L.retro_get_memory_size(3)
    return bytes((C.c_uint8*n).from_address(p))
def hudmap(rows=range(0,9)):
    v=vram(); out=[]
    for r in rows:
        w=[v[(0x7C00+r*32+c)*2]|(v[(0x7C00+r*32+c)*2+1]<<8) for c in range(32)]
        out.append('r%d '%r+' '.join('%03x'%(x&0x3ff) for x in w))
    return out
shots=[]
for pg in range(8):
    e.run(70)
    p=e.shot('%s/pg%d_%06d.png'%(d,pg,e.frames)); shots.append(p)
    log('pagina',pg,'dlg_i',e.r16('dlg_i'),e.state(*ST),'bar_pending',e.r16('bar_pending'),'msg_t',e.r16('msg_t'))
    for l in hudmap(): log('  ',l)
    e.press(A,2,4)
e.run(60); p=e.shot('%s/depois_%06d.png'%(d,e.frames)); shots.append(p)
sheet(shots,'shots/w1/_sheet_%s.png'%tag,cols=3)
