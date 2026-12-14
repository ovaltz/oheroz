from bot import *
import ctypes as C, pwgen
e=Emu(); boot_to_title(e); title_code(e,pwgen.code(0x0B,0x07,0x0B,0x07)); e.run(60)
e.press(A,2,120)
for i in range(300):
    if e.r16('say_on')==1: e.press(A,2,6)
    else: e.step(0)
e.step(START); e.step(START); e.run(60)
p=e.lib.retro_get_memory_data(3); V=np.frombuffer(bytes((C.c_uint8*65536).from_address(p)),np.uint8)
G='../../oheroz-snes/gfx/'
kit=np.fromfile(G+'menu_kit.bin',np.uint8)
print('kit diff', int((V[0x2000:0x2000+88*32]!=kit[:88*32]).sum()))
font=np.fromfile(G+'menu_font.bin',np.uint8); print('font diff', int((V[0x1000:0x1000+1024]!=font).sum()))
obj=np.fromfile(G+'menu_obj.bin',np.uint8)
print('obj diff', int((V[0x0C00:0x1400]!=obj[:2048]).sum()) if False else [int((V[a*2:a*2+1024]!=obj[i*1024:(i+1)*1024]).sum()) for i,a in enumerate((0x600,0xA00,0xC00))])
m2=V[0xF000:0xF000+1792].view('<u2'); pm=np.frombuffer(bytes(e.ram[e.syms['pmap']:e.syms['pmap']+1792]),'<u2')
mp=np.fromfile(G+'menu_map.bin','<u2')
d=np.nonzero(m2!=pm)[0]; print('BG2 vram vs pmap', len(d), [(i//32,i%32,hex(m2[i]),hex(pm[i])) for i in d[:8]])
d=np.nonzero(pm!=mp)[0]; print('pmap vs rom', len(d), [(i//32,i%32,hex(pm[i]),hex(mp[i])) for i in d[:60] if not (4<=i//32<=15 and 13<=i%32<=28)][:20])
m3=V[0xF800:0xF800+1792].view('<u2'); tm=np.frombuffer(bytes(e.ram[e.syms['tmap']:e.syms['tmap']+1792]),'<u2')
d=np.nonzero(m3!=tm)[0]; print('BG3 vram vs tmap',len(d))
odd=[(i//32,i%32,hex(tm[i])) for i in range(896) if tm[i]!=0x101 and not (0x2000<=tm[i]<0x4000 and (tm[i]&1023)>=257) ]
print('tmap estranhos', odd[:30])
