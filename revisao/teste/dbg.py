from bot import *
e=Emu(); e.load_file('st_st0_a02.bin')
for k in range(6):
    h0=e.fhash(); e.run(30); print(e.frames,e.state('phase','px','frame','timer' if 'timer' in e.syms else 'frame','vbl_on','hitstop' if 'hitstop' in e.syms else 'frame','tf_t','in_room','msg_t'), e.fhash()==h0)
e.run(60,RIGHT); print(e.state('px','frame'))
e.run(60,RIGHT|Y); print(e.state('px','frame'))
e.run(60,START); print(e.state('px','frame'))
