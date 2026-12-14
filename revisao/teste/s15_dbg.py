from t15 import *
e = to_arena(2)
for i in range(4):
    print(e.state('say_on','p_hurt','p_dash','phase','tf_t','p_mode','paused','hitstop'))
    e.press(R,3,40); print(e.state('outfit','tf_t'))
shot(e,'dbg_roupa')
