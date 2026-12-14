from bot import *
os.makedirs('shots/morte',exist_ok=True)
log=Log('log_morte.txt')
e=Emu(); e.load_file('st_f1_after_intro.bin')   # fase 1 (caminho normal)
b=Bot(e,log,'shots/morte',every=0,tag='m')
b.run(1200,logevery=0)
log('antes', e.state(*ST))
# morte 1: vida 1 e anda ate um inimigo
lives=e.r16('p_lives')
for i in range(3000):
    if e.r16('p_hp')>1 and e.r16('p_lives')==lives: e.w16('p_hp',1)
    b.tick()
    if e.r16('p_lives')!=lives: break
log('perdeu vida em',e.frames,e.state(*ST)); b.snap('m_apos_morte1_%06d.png'%e.frames)
e.run(120); b.snap('m_respawn_%06d.png'%e.frames); log('respawn',e.state(*ST))
# game over: vidas=1
e.w16('p_lives',1)
for i in range(4000):
    if e.r16('p_hp')>1: e.w16('p_hp',1)
    b.tick()
    if e.r16('phase')==13 or e.r16('phase')==12: pass
    h=e.frame_buf
    if i>50 and e.r16('p_hp')==0: break
for k in range(8):
    e.run(40); b.snap('m_go_%d_%06d.png'%(k,e.frames))
log('tela game over?',e.state(*ST))
e.press(A,2,200); b.snap('m_continuar_%06d.png'%e.frames)
log('apos CONTINUAR',e.state(*ST))
e.run(200); b.snap('m_continuar2_%06d.png'%e.frames); log(e.state(*ST))
e.save_file('st_apos_continuar.bin')
