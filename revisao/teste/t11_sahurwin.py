import sys; sys.argv=['x','2']
from run_stage import BossBot
from bot import *
os.makedirs('shots/sahurwin',exist_ok=True)
e=Emu(); e.load_file('st_st2_boss.bin')
b=BossBot(e,None,'shots/sahurwin',every=0,tag='sw')
for f in range(9000):
    e.w16('p_hp',e.r16('p_max')); b.tick()
    if e.r16('phase')==14: break
print('win at',e.frames)
e.save_file('st_sahur_win.bin')
for f in range(1300):
    b.tick()
    if f%10==0: b.snap('sw_%06d_aw%d.png'%(e.frames,e.r16('award_st')))
