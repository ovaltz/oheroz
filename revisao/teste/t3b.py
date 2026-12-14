from bot import *
e=Emu(); e.load_file('st_f1_after_intro.bin')
b=Bot(e,None,'shots/f1e',every=0,tag='f1e')
b.run(560,logevery=0)
ps=[]
for k in range(12):
    b.run(8,logevery=0); ps.append(b.snap())
sheet(ps,'shots/_sheet_minion.png',cols=4)
