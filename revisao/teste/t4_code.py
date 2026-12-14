from bot import *
os.makedirs('shots/code',exist_ok=True)
c1=pw_code(beaten=0x3B,abil=0x1F); c2=pw_code(beaten=0x3F,abil=0x1F,letters=0x3F,hearts=0x1F,fin_unl=1)
print('codigo 5 chefes:',c1,' codigo tudo+final:',c2)
for nm,c in (('c1',c1),('c2',c2)):
    e=Emu(); boot_to_title(e)
    e.press(START,2,40); e.press(DOWN,2,8); e.press(DOWN,2,8); e.press(A,2,30)
    for i,ch in enumerate(c):
        for _ in range(int(ch)): e.press(UP,2,4)
        if i<9: e.press(RIGHT,2,4)
    e.shot('shots/code/%s_digitado.png'%nm)
    e.press(A,2,20); e.shot('shots/code/%s_confirmado.png'%nm)
    e.run(200); e.shot('shots/code/%s_mapa.png'%nm)
    print(nm, e.state('beaten','abil','letters','hearts','fin_unl','outfit_unlocked','djump_unlocked'))
    e.save_file('st_map_%s.bin'%nm)
    e.press(START,2,120); e.shot('shots/code/%s_menu_odantz.png'%nm)
    e.press(B,2,120); e.shot('shots/code/%s_mapa_volta.png'%nm)
# codigo errado
e=Emu(); boot_to_title(e); e.press(START,2,40); e.press(DOWN,2,8); e.press(DOWN,2,8); e.press(A,2,30); e.press(UP,2,4); e.press(A,2,30); e.shot('shots/code/errado.png')
