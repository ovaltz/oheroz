import sys
from bot import *
tag='st6b'; os.makedirs('shots/'+tag,exist_ok=True)
log=Log('log_%s.txt'%tag)
e=Emu(); e.load_file(sys.argv[1] if len(sys.argv)>1 else 'st_st6_end.bin')
N=int(sys.argv[2]) if len(sys.argv)>2 else 60000
seen=[None,None]; hp_hist=[]
last_hash=None; same=0
for f in range(N):
    e.w16('p_hp',e.r16('p_max'))
    ph=e.r16('phase'); ar=e.r16('cur_area')
    if (ar,ph)!=tuple(seen):
        log('== area',ar,'phase',ph,'f',e.frames,e.state(*ST),'fin_end',e.r16('fin_end'))
        e.save_file('st_%s_a%02d_p%02d.bin'%(tag,ar,ph)); e.shot('shots/%s/%s_a%02d_p%02d_%06d.png'%(tag,tag,ar,ph,e.frames)); seen=[ar,ph]
    btn=0
    if e.r16('say_on')==1:
        btn = A if f%16<2 else 0
    elif ph==3:
        bx=e.r16('et_x',True)+24; px=(e.r16('px',True)>>4)+16; d=bx-px
        if px<1580: btn=RIGHT
        elif px>1720: btn=LEFT
        elif abs(d)<20: btn = LEFT if d>0 else RIGHT
        else: btn = RIGHT if d>0 else LEFT
        if f%6<2: btn|=Y
        if f%90<4: btn|=B
    else:
        btn=RIGHT
        if f%12<2: btn|=Y
        if f%40<3: btn|=B
    e.step(btn)
    if f%200==0: e.shot('shots/%s/%s_%06d.png'%(tag,tag,e.frames))
    if f%1000==0: log('  f',e.frames,e.state(*ST))
    h=e.fhash()
    same = same+1 if h==last_hash else 0
    last_hash=h
    if same==300: log('  !! quadro parado 300 frames',e.frames,e.state(*ST)); e.shot('shots/%s/%s_parado_%06d.png'%(tag,tag,e.frames))
    if e.r16('fin_end')==1 or e.r16('fin_done')==1:
        log('fin_end/fin_done!',e.frames); break
e.save_file('st_%s_end.bin'%tag)
log('fim',e.frames,e.state(*ST))
