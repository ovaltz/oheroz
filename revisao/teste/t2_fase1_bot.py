from bot import *
os.makedirs('shots/f1b',exist_ok=True)
log=Log('log_f1b.txt')
e=Emu(); e.load_file('st_f1_after_intro.bin')
b=Bot(e,log,'shots/f1b',every=90,tag='f1')
saved=set()
def u(e):
    ph=e.r16('phase')
    if ph not in saved:
        saved.add(ph); e.save_file('st_f1_ph%d.bin'%ph); log('== fase mudou para',ph,'em',e.frames, e.state(*ST)); b.snap('f1_ph%02d_%06d.png'%(ph,e.frames))
    return ph>=11 or e.r16('cur_stage')!=1
b.run(9000,until=u,logevery=600)
log('fim',e.frames,e.state(*ST),'freezes',b.freezes)
e.save_file('st_f1_end.bin')
