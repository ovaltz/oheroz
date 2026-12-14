from bot import *
os.makedirs('shots/cred',exist_ok=True)
e=Emu(); e.load_file('st_st2_end.bin')
last=None; same=0
for f in range(9000):
    btn = A if (f%40)<2 else 0
    e.step(btn)
    if f%60==0: e.shot('shots/cred/c_%06d.png'%e.frames)
e.save_file('st_pos_creditos.bin')
print(e.state(*ST),'fin_done',e.r16('fin_done'),'kid_st',e.r16('kid_st'))
