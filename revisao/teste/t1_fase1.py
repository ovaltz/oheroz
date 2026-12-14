from bot import *
os.makedirs('shots/f1',exist_ok=True)
log=Log('log_f1.txt')
e=Emu(); boot_to_title(e)
e.shot('shots/f1/00_titulo.png')
e.press(START,2,40); e.shot('shots/f1/01_menu_titulo.png')
e.press(DOWN,2,10); e.press(A,2,40); e.shot('shots/f1/02_config.png')
e.press(DOWN,2,8); e.press(DOWN,2,8); e.press(RIGHT,2,10); e.shot('shots/f1/03_config_ctrl2.png')
e.press(LEFT,2,10); e.press(B,2,40)
e.press(DOWN,2,10); e.press(A,2,40); e.shot('shots/f1/04_codigo.png'); e.press(B,2,40)
e.press(UP,2,8); e.press(UP,2,8); e.shot('shots/f1/05_menu_comecar.png')
e.press(A,2,10)
# abertura: so observa
for i in range(40):
    e.run(15); e.shot('shots/f1/intro_%03d.png'%i)
    log('intro',e.frames,e.state(*ST),'intro_on',e.r16('intro_on'),'intro_f',e.r16('intro_f'))
e.save_file('st_f1_after_intro.bin')
