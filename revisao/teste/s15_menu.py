from t15 import *
import pwgen
e = to_map(pwgen.code(0x3B, 0x1F, 0x3F, 0x1F)); enter(e, 0); closebox(e, 100)
e.press(START, 2, 150); shot(e, 'menu_roupas_cards')
e.press(DOWN, 2, 30); e.press(DOWN, 2, 30); shot(e, 'menu_roupas_cards_2')
from PIL import Image
im = e.image(); im.crop((96, 20, 240, 130)).resize((576, 440), Image.NEAREST).save(OUT + '/menu_roupas_zoom.png')
