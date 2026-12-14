# Matrix ate o fim (mesmo bot do t10_matrix.py), com print de cada caixa de fala e dos projeteis da fase 8.
# Salva st_fx_pai.bin (luta do pai) e st_fx_virus.bin (luta do Virus).
import sys
from bot import *
tag='fx8'; d='shots/fix/'+tag; os.makedirs(d,exist_ok=True)
log=Log('log_%s.txt'%tag)
e=Emu(); e.load_file(sys.argv[1])
N=int(sys.argv[2]) if len(sys.argv)>2 else 60000
seen=[None,None]; prev_say=0; k=0; prshots=0; saved_pai=saved_vir=False
for f in range(N):
    e.w16('p_hp',e.r16('p_max'))
    ph=e.r16('phase'); ar=e.r16('cur_area')
    if (ar,ph)!=tuple(seen):
        log('== area',ar,'phase',ph,'f',e.frames,'b96',e.r16('b96'),'vir_cp',e.r16('vir_cp'))
        e.shot('%s/%s_a%02d_p%02d_%06d.png'%(d,tag,ar,ph,e.frames)); seen=[ar,ph]
        if ar==32 and ph==3 and not e.r16('b96') and not saved_pai: e.save_file('st_fx_pai.bin'); saved_pai=True
        if ar==32 and ph==3 and e.r16('b96') and not saved_vir: e.save_file('st_fx_virus.bin'); saved_vir=True
    so=e.r16('say_on')
    if so==1 and prev_say!=1:
        e.run(50); p='%s/%s_fala%02d_a%02d_%06d.png'%(d,tag,k,ar,e.frames); e.shot(p); log('fala',k,'area',ar,'phase',ph,'dlg_pp',e.r16('dlg_pp'),p); k+=1
        so=e.r16('say_on')
    prev_say=so
    if ar==32 and ph==3 and (e.r16('pr_on')|e.r16('pr_on+2')) and prshots<12 and f%5==0:
        p='%s/%s_proj_b96_%d_k%d_%06d.png'%(d,tag,e.r16('b96'),e.r16('pr_k'),e.frames); e.shot(p); prshots+=1
    btn=0
    if so==1:
        btn = A if f%16<2 else 0
    elif ph==3:
        bx=e.r16('et_x',True)+24; px=(e.r16('px',True)>>4)+16; dd=bx-px
        if px<1580: btn=RIGHT
        elif px>1720: btn=LEFT
        elif abs(dd)<20: btn = LEFT if dd>0 else RIGHT
        else: btn = RIGHT if dd>0 else LEFT
        if f%6<2: btn|=Y
        if f%90<4: btn|=B
    else:
        btn=RIGHT
        if f%12<2: btn|=Y
        if f%40<3: btn|=B
    e.step(btn)
    if e.r16('fin_end')==1 or e.r16('fin_done')==1:
        log('fin_end/fin_done!',e.frames); break
log('fim',e.frames,e.state(*ST))
