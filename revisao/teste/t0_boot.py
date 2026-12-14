import sys; from harness import *
e=Emu(); print('fmt',e.fmt,'ram',e.ram_size)
for i in range(12):
    e.run(50); e.shot('shots/boot_%03d.png'%(i*50)); print(e.frames, e.w,e.h, e.state('phase','title_sel','cur_stage','vbl_on'))
e.save_file('st_title.bin')
