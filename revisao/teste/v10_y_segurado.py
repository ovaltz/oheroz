# item 6: segurando Y quando a caixa abre (chegada do Skibidi), soltar o Y e fechar com A nao dispara o soco carregado
from bot import *
d='shots/fix/ychg'; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file('st_fx5_a20.bin')
for f in range(3000):
    e.w16('p_hp',e.r16('p_max'))
    if e.r16('say_on')==1: break
    ph=e.r16('phase')
    e.step((RIGHT if ph<2 else 0)|Y)          # anda ate a arena e fica segurando Y
print('caixa abriu em',e.frames,'p_charge',e.r16('p_charge'),'p_mode',e.r16('p_mode'))
e.w16('p_charge',200); e.w16('p_mode',1)          # simula: estava farmando aura com o Y segurado quando a caixa abriu
e.run(60,Y)                                     # ainda segurando
print('com a caixa aberta: p_charge',e.r16('p_charge'))
e.run(4,0); e.press(A,2,0)                     # solta o Y e fecha com A
for f in range(40):
    e.step(0)
    if e.r16('say_on')==0 and f>2: break
mx=0
for f in range(30):
    e.step(0); mx=max(mx,e.r16('p_lvl'),e.r16('p_atk'))
    if f==6: e.shot(d+'/depois_de_fechar.png')
print('depois de fechar: p_charge',e.r16('p_charge'),'p_mode',e.r16('p_mode'),'max(p_lvl,p_atk) nos 30 quadros seguintes =',mx)
# controle: o mesmo estado sem o p_charge = 0 do say() (como era antes) dispara o soco
e.w16('p_charge',200); mx=0
for f in range(30):
    e.step(0); mx=max(mx,e.r16('p_lvl'),e.r16('p_atk'))
print('controle (p_charge=200 sem Y, fora da caixa): max(p_lvl,p_atk) =',mx)
