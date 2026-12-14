from bot import *
os.makedirs('shots/roupa',exist_ok=True)
log=Log('log_roupa.txt')
e=Emu(); e.load_file('st_map_c1.bin')
e.press(A,2,200); e.run(100)
log('na fase',e.state(*ST),'outfit',e.r16('outfit'))
e.shot('shots/roupa/r00_inicio.png')
for k in range(7):
    e.press(R,2,4)
    for j in range(5): e.run(4); e.shot('shots/roupa/r%02d_R_t%d.png'%(k+1,j))
    e.run(30); e.shot('shots/roupa/r%02d_R.png'%(k+1)); log('R',k,'outfit',e.r16('outfit'),'tf_t',e.r16('tf_t'))
e.press(L,2,40); log('L outfit',e.r16('outfit'))
# troca no ar
e.run(4,B); e.press(R,2,2); e.run(6); e.shot('shots/roupa/r_ar.png'); e.run(60); log('no ar -> outfit',e.r16('outfit'))
# especial X em cada roupa
for k in range(6):
    e.w16('outfit',e.r16('outfit'))
    e.press(X,2,20); e.shot('shots/roupa/x_%d.png'%e.r16('outfit')); e.run(40); e.press(R,2,60)
# START menu
e.press(START,2,120); e.shot('shots/roupa/menu_start.png'); log('menu',e.state(*ST))
e.press(RIGHT,2,10); e.press(A,2,150); e.shot('shots/roupa/menu_volta_roupa.png'); e.run(60); e.shot('shots/roupa/menu_volta_roupa2.png'); log('apos menu outfit',e.r16('outfit'))
e.press(START,2,120); e.press(DOWN,2,10); e.shot('shots/roupa/menu_voltar_mapa.png'); e.press(A,2,200); e.shot('shots/roupa/apos_voltar_mapa.png'); log('apos voltar',e.state(*ST))
