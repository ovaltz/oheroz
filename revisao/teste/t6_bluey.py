from bot import *
os.makedirs('shots/bluey',exist_ok=True)
e=Emu(); e.load_file('st_st1_end.bin')
hist=[]
for f in range(6000):
    e.w16('p_hp',e.r16('p_max'))
    bx=e.r16('et_x',True); px=(e.r16('px',True)>>4)+16
    d=bx+24-px  # centro aprox do Bluey (64px?)
    btn=0
    if px<1600: btn=RIGHT
    elif px>1720: btn=LEFT
    else:
        btn = RIGHT if d>0 else LEFT
        if abs(d)>60: btn=btn  # aproxima
        elif abs(d)<20: btn = LEFT if d>0 else RIGHT
    if f%6<2: btn|=Y
    if f%90<4: btn|=B
    e.step(btn)
    if f%200==0:
        hist.append((e.frames,e.r16('et_hp'),e.r16('et_state'),bx,px)); e.shot('shots/bluey/b_%06d.png'%e.frames)
    if e.r16('phase')!=3: print('saiu da luta',e.frames,e.r16('phase')); break
print(hist)
