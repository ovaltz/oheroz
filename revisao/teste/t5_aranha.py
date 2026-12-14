from bot import *
os.makedirs('shots/aranha',exist_ok=True)
e=Emu(); e.load_file('st_st5_a19.bin')
b=Bot(e,None,'shots/aranha',every=0,tag='ar')
kb=e.r16('e_kindbits'); print('kindbits',bin(kb))
ps=[]
for f in range(2400):
    e.w16('p_hp',e.r16('p_max'))
    b.tick()
    cam=e.r16('cam_x',True)
    for i in range(8):
        if (kb>>i)&1:
            ex=e.r16('e_x+%d'%(2*i),True); st=e.r16('e_state+%d'%(2*i))
            if -64<ex-cam<256 and st!=0 and f%3==0:
                p=b.snap('ar_%06d_e%d_st%d.png'%(e.frames,i,st)); ps.append(p)
print(len(ps))
import glob
sel=ps[::max(1,len(ps)//40)][:40]
sheet(sel,'shots/_sheet_aranha.png',cols=5,w=256,h=224)
