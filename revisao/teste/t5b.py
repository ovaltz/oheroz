from bot import *
e=Emu(); e.load_file('st_st5_a19.bin')
b=Bot(e,None,None,every=0)
for f in range(2040):
    e.w16('p_hp',e.r16('p_max')); b.tick()
    if f>=1985 and f%3==0:
        print(e.frames, 'sx', e.r16('e_x+10',True)-e.r16('cam_x',True), 'ey',e.r16('e_y+10',True),'dir',e.r16('e_dir+10'),'cam',e.r16('cam_x'))
