# item 10: o pote de macarrao (premio do Sahur) vira bloco de pixels. Vigia a VRAM do premio (tile 6, 32x32) quadro a quadro.
import sys, ctypes as C
STATE=sys.argv[1] if len(sys.argv)>1 else 'st_fx2_boss.bin'; OUT=sys.argv[2] if len(sys.argv)>2 else 'pote'
sys.argv=['x','2']
from run_stage import BossBot
from bot import *
d='shots/fix/'+OUT; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file(STATE)
def vram():
    p=e.lib.retro_get_memory_data(3); return bytes((C.c_uint8*65536).from_address(p))
def award_reg(v):
    return b''.join(v[r*512+6*32:r*512+6*32+128] for r in range(4))
b=BossBot(e,None,d,every=0,tag='pt')
for f in range(12000):
    e.w16('p_hp',e.r16('p_max')); b.tick()
    if e.r16('phase')==14: break
print('venceu em',e.frames); 
ref=None; prev=None; log=[]
flags=('award_st','award_pend','fx_pend','objr_pend','icon_pend','ship_pend','cat3_pend','say_on','outfit','tf_t','ssj_t','p_mode','sh_on','boom_t')
for f in range(1300):
    b.tick()
    v=award_reg(vram())
    if e.r16('award_st')==1 and ref is None and e.r16('award_pend')==0:
        ref=v; print('pote copiado em',e.frames); e.shot(d+'/pote_ok_%06d.png'%e.frames)
    if ref is not None and v!=prev and prev is not None:
        n=sum(1 for a,b_ in zip(v,ref) if a!=b_)
        print('premio mudou em',e.frames,'bytes!=ref',n,{k:e.r16(k) for k in flags})
        e.shot(d+'/pote_mudou_%06d.png'%e.frames)
    prev=v
    if f%20==0 and e.r16('award_st')>=1: e.shot(d+'/pt_%06d_aw%d.png'%(e.frames,e.r16('award_st')))
    if e.r16('award_st')==2 and e.r16('award_t')>30: break
print('fim',e.frames,e.r16('award_st'))
for f in range(200):
    b.tick()
    if f%10==0: e.shot(d+'/pos_%06d.png'%e.frames)
v=award_reg(vram()); print('depois da fala: premio == pote original?', v==ref, 'bytes diferentes', sum(1 for a,b_ in zip(v,ref) if a!=b_))
vv=vram(); fist=b''.join(vv[r*512+6*32:r*512+6*32+256] for r in range(8))
print('fx_pend',e.r16('fx_pend'))
