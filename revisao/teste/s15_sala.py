from t15 import *
import pwgen
e = to_map(pwgen.code(0x3B, 0x1E, 0, 0)); enter(e, 0); closebox(e, 100)
e.w16('px', (924 - 16) << 4); e.run(30); e.press(UP, 3, 90); closebox(e, 60)
print('in_room', e.r16('in_room')); shot(e, 'sala_bau_escola_bg2')
