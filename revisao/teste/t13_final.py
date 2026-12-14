from bot import *
os.makedirs('shots/final',exist_ok=True)
e=Emu(); e.load_file('st_st6b_end.bin')
for f in range(9000):
    e.step(A if (f%60)<2 else 0)
    if f%60==0: e.shot('shots/final/fim_%06d.png'%e.frames)
e.save_file('st_pos_final.bin')
print(e.state('fin_done','chr','cur_stage','phase'))
