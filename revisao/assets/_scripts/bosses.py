import json
from snesdec import *
ET = ['ET_IDLE','ET_W0','ET_W1','ET_SHOOT','ET_HURT','ET_DEAD']
BL = ['BL_IDLE','BL_W0','BL_W1','BL_ATK','BL_HURT','BL_DEAD','BL_LAUGH','BL_POUNCE','BL_DIG','BL_MOUND','BL_BURST','BL_TF']
SN = ['SN_IDLE','SN_W0','SN_W1','SN_RUN','SN_LUNGE','SN_SPIN','SN_LAUGH','SN_HURT','SN_DEAD']
TR = ['TR_IDLE','TR_W0','TR_W1','TR_ROAR','TR_RUN','TR_TAIL','TR_JUMP','TR_BITE','TR_HURT','TR_DEAD']
S7 = ['S7_IDLE','S7_W0','S7_W1','S7_ATK','S7_JUMP','S7_HURT','S7_DEAD','S7_X']
SK = ['SK_IDLE','SK_W0','SK_TONGUE','SK_LID','SK_JUMP','SK_DEAD']
VP = ['VP_IDLE','VP_RUN','VP_JUMP','VP_CROUCH','VP_CHARGE','VP_BLAST','VP_TALK','VP_THUMB','VP_HURT','VP_FALL','VP_DEAD']
VX = ['VX_IDLE','VX_FLY','VX_LUNGE','VX_SUMMON','VX_HURT','VX_DEAD']
VZ = ['VZ_IDLE','VZ_JUMP','VZ_LAND','VZ_CHARGE','VZ_PUNCH','VZ_TALK','VZ_THUMB','VZ_SWEAT','VZ_WAVE','VZ_RUN0','VZ_RUN1','VZ_RUNWAVE']
VZK = ['VZ_KW0','VZ_KW1','VZ_KSUR','VZ_KSCARE','VZ_KGRAB','VZ_KWRAP','VZ_KPULL']
B67 = ET + ['B_DANCE0','B_DANCE1','B_DRIB0','B_DRIB1','B_THROW']
SET = [
 ('et', 64, 48, ('obj_pal', 2), ET + ['ET_JUMP','ET_LAND','ET_PUNCH','ET_GRAB','ET_RUN0','ET_RUN1'], 'ET (fase 1)'),
 ('et_2', 64, 48, ('obj_pal_2', 2), B67, 'Menino 67'),
 ('et_2p', 64, 48, ('obj_pal_2p', 2), B67, '67 possuido'),
 ('et_3n', 64, 64, ('obj_pal_3', 2), BL, 'Bluey normal'),
 ('et_3r', 64, 64, ('bl_pal_r', 0), BL, 'Bluey raiva'),
 ('et_3p', 64, 64, ('bl_pal_p', 0), BL, 'Bluey possuido'),
 ('et_4', 64, 64, ('obj_pal_4', 2), SN, 'Shin Sonic'),
 ('et_4p', 64, 64, ('obj_pal_4p', 2), SN, 'Shin possuido'),
 ('et_5', 64, 64, ('obj_pal_5', 2), TR, 'T-Rex'),
 ('et_5p', 64, 64, ('obj_pal_5p', 2), TR, 'T-Rex possuido'),
 ('et_5t', 64, 64, ('obj_pal_5t', 2), ['TK_R0','TK_R1','TK_R2','TK_JUMP','TK_SHOOT','TK_HURT'], 'Triciclo'),
 ('et_6', 96, 96, ('obj_pal_6', 2), SK, 'Skibidi'),
 ('et_6p', 96, 96, ('obj_pal_6p', 2), SK, 'Skibidi possuido'),
 ('et_7a', 128, 64, ('obj_pal_7', 2), S7, 'Sahur no aviao'),
 ('et_7b', 64, 64, ('s7_pal_b', 0), S7, 'Sahur a pe'),
 ('et_7ap', 128, 64, ('obj_pal_7p', 2), S7, 'Sahur aviao possuido'),
 ('et_7bp', 64, 64, ('s7_pal_bp', 0), S7, 'Sahur a pe possuido'),
 ('et_8v', 64, 64, ('obj_pal_8', 2), VP, 'oValtz possuido'),
 ('et_8xa', 96, 96, ('vx_pal_a', 0), VX, 'Virus A'),
 ('et_8xb', 96, 96, ('vx_pal_b', 0), VX, 'Virus B'),
 ('valtz', 64, 64, ('valtz_pal', 0), VZ, 'oValtz'),
 ('valtz_k', 64, 64, ('valtz_pal', 0), VZK, 'oValtz sequestro'),
]
os.makedirs(os.path.join(OUT, 'chefes'), exist_ok=True)
res = {}
for nm, W, H, (pn, pk), names, title in SET:
    p = pal(pn, pk)
    fr = dec_frames(nm, W, H)
    names = (names + ['?%d' % i for i in range(len(fr))])[:len(fr)]
    used = set(np.unique(np.concatenate([f.ravel() for f in fr])).tolist())
    met = [metrics(f, p) for f in fr]
    dup = [(names[i], names[j]) for i in range(len(fr)) for j in range(i + 1, len(fr)) if np.array_equal(fr[i], fr[j])]
    res[nm] = dict(title=title, pal=p, unused=[i for i in range(1, 16) if i not in used], bg=bgish(p), near=near_dupes(p, used), dup=dup,
                   frames={names[i]: met[i] for i in range(len(fr))})
    marks = [[] if m.get('empty') else [('y', m['foot_y'] + 1, (0, 255, 0)), ('x', int(round(m['foot_cx'])), (0, 200, 255)), ('x', W // 2, (255, 80, 80))] for m in met]
    cols = 6 if W <= 64 else 4
    contact(fr, p, names, cols=cols, z=4, marks=marks, title='%s - %s (%dx%d, paleta %s/%d)' % (nm, title, W, H, pn, pk)).save(os.path.join(OUT, 'chefes', nm + '_contato.png'))
    contact(fr, p, names, cols=cols, z=3, bg='magenta', title=nm + ' fundo magenta').save(os.path.join(OUT, 'chefes', nm + '_magenta.png'))
json.dump(res, open(os.path.join(OUT, 'chefes', 'metricas.json'), 'w'), indent=1)
for nm, v in res.items():
    print('==', nm, v['title'], 'unused', v['unused'], 'bg', v['bg'], 'near', v['near'], 'dup', v['dup'])
    for f, m in v['frames'].items():
        if m.get('empty'): print('   ', f, 'VAZIO'); continue
        e = m['edge']; fl = ['%s%d' % (k, e[k]) for k in 'LRTB' if e[k]]
        if m['loose']: fl.append('soltos%d' % m['loose'])
        if m['smallcomp']: fl.append('ilhas%s' % m['smallcomp'])
        if m['outline_miss']: fl.append('semcont%d' % m['outline_miss'])
        print('    %-10s h%2d w%3d pe_y%2d cx%5.1f %s' % (f, m['h'], m['w'], m['foot_y'], m['foot_cx'], ' '.join(fl)))
