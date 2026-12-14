# bsnes nao expoe a WRAM pelo libretro: teste so visual (entradas fixas)
from bot import *
os.makedirs('shots/bsnes',exist_ok=True)
e=Emu(r'C:\RetroArch-Win64\cores\bsnes_libretro.dll')
boot_to_title(e); e.shot('shots/bsnes/titulo.png')
title_start_new(e)
for i in range(16): e.run(50); e.shot('shots/bsnes/intro_%02d.png'%i)
for f in range(3000):
    b=RIGHT|(Y if f%12<2 else 0)|(A if f%40<2 else 0)|(B if f%50<4 else 0)
    e.step(b)
    if f%250==0: e.shot('shots/bsnes/bs_%05d.png'%f)
print('ok',e.frames)
