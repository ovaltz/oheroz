from bot import *
os.makedirs('shots/f1e',exist_ok=True)
e=Emu(); e.load_file('st_f1_after_intro.bin')
b=Bot(e,None,'shots/f1e',every=0,tag='f1e')
def en(e): return [(e.r16('e_x+%d'%(2*i),True),e.r16('e_state+%d'%(2*i)),e.r16('e_hp+%d'%(2*i))) for i in range(8)]
print(en(e))
for k in range(40):
    b.run(30,logevery=0)
    print(e.frames, e.r16('px')//16, e.r16('cam_x'), en(e))
    if k%3==0: b.snap()
