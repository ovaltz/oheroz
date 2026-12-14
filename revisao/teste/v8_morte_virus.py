# item 4: morrer na luta do Virus recomeca no Virus (nao no pai). Parte de st_fx_virus.bin (luta do Virus, gerado pelo v7).
from bot import *
d='shots/fix/virus'; os.makedirs(d,exist_ok=True)
e=Emu(); e.load_file('st_fx_virus.bin')
print('inicio: area',e.r16('cur_area'),'b96',e.r16('b96'),'vir_cp',e.r16('vir_cp'),'et_hp',e.r16('et_hp'),'boss_max',e.r16('boss_max'),'vidas',e.r16('p_lives'))
e.shot(d+'/v_0_luta.png')
# deixa o Dante parado ate morrer
died=False
for f in range(8000):
    e.step(A if (e.r16('say_on')==1 and f%16<2) else 0)
    if e.r16('p_hp')>1 and not died: e.w16('p_hp',1)
    if e.r16('phase')==12 and not died: died=True; print('morreu em',e.frames); e.shot(d+'/v_1_morreu.png')
    if died and e.r16('phase') in (1,2,3): break
print('voltou: area',e.r16('cur_area'),'phase',e.r16('phase'),'b96',e.r16('b96'),'vir_cp',e.r16('vir_cp'),'et_bar',e.r16('et_bar'),'et_hp',e.r16('et_hp'),'boss_max',e.r16('boss_max'),'dad_x',e.r16('dad_x',True),'vidas',e.r16('p_lives'))
for k in range(12):
    e.run(30)
    e.shot(d+'/v_2_volta_%02d.png'%k)
    if e.r16('say_on')==1: e.run(40); e.shot(d+'/v_3_fala.png'); e.press(A,2,10)
print('depois: phase',e.r16('phase'),'b96',e.r16('b96'),'et_state',e.r16('et_state'),'et_hp',e.r16('et_hp'),'boss_bar',e.r16('boss_bar'))
e.save_file('st_fx_virus_volta.bin')
sheet(sorted([d+'/'+x for x in os.listdir(d) if x.startswith('v_2')]),'shots/fix/_sheet_virus_volta.png',cols=4)
