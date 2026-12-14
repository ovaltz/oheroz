# item 10 (causa): port_save (o que a fala guardou da VRAM) x a VRAM de verdade, em cada fala do fim do Sahur
import sys, ctypes as C
STATE=sys.argv[1]
sys.argv=['x','2']
from run_stage import BossBot
from bot import *
e=Emu(); e.load_file(STATE)
def R():
    p=e.lib.retro_get_memory_data(3); v=bytes((C.c_uint8*65536).from_address(p))
    return b''.join(v[r*512+6*32+h*96:r*512+6*32+h*96+96] for r in range(6) for h in range(2))
def PS():
    a=e.syms['port_save']; return bytes(e.ram[a:a+1152])
b=BossBot(e,None,None,every=0)
for f in range(12000):
    e.w16('p_hp',e.r16('p_max')); b.tick()
    if e.r16('phase')==14: break
prev=0; n=0
for f in range(1400):
    so=e.r16('say_on')
    if so==1 and prev!=1:
        r=R(); ps=PS()
        print('fala',n,'quadro',e.frames,'award_st',e.r16('award_st'),'dlg_pend',e.r16('dlg_pend'),'| port_save x VRAM: bytes diferentes =',sum(1 for a,b_ in zip(r,ps) if a!=b_)); n+=1
    prev=so
    b.tick()
r=R(); ps=PS()
print(r[:48].hex()); print(ps[:48].hex())
import itertools
# procura deslocamento
for off in range(-64,65,2):
    c=sum(1 for i in range(200,900) if r[i]==ps[i+off]) if off>=0 else sum(1 for i in range(200,900) if r[i]==ps[i+off])
    if c>650: print('off',off,c)
