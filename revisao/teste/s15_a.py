from t15 import *
import pwgen
c = pwgen.code(0x3B, 0x1F, 0x3F, 0x1F)
e = to_map(c); shot(e, 'mapa'); print(e.state('beaten','abil','cur_area','phase'))
enter(e, 0); e.run(60); print(e.state('cur_area','phase','px')); shot(e,'escola')
e.save_file('st15_escola.bin')
