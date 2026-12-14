import json, sys
import numpy as np
from snesdec import *

NAMES = ['IDLE0','IDLE1','RUN0','RUN1','RUN2','RUN3','JUMP','JAB','HURT','AURA0','AURA1','AURA2','AURA3','AURA4','AURA5',
 'DANCE','MED','BIG','DASH','SLIDE','FLIP','KNOCK','KO','DIZZY','PHONE','ANGRYPH','KICK0','KICK1','SWEEP0','SWEEP1','AIRK',
 'SIT0','SIT1','SITUP','SITFEAR']
OUTF = [('dante', ('obj_pal', 0)), ('dante_tr', ('tr_pal', 0)), ('dante_pi', ('pi_pal', 0)), ('dante_mm', ('mm_pal', 0)),
        ('dante_db', ('db_pal', 0)), ('dante_ssj', ('ssj_pal', 0)), ('dante_ch', ('ch_pal', 0)),
        ('dante_mae', ('mae_ppal', 0)), ('dante_pai', ('pai_ppal', 0))]
res = {}
allfr = {}
for nm, (pn, pk) in OUTF:
    p = pal(pn, pk)
    fr = dec_frames(nm, 48, 48) + dec_frames(nm + '_x', 48, 48)
    if nm in ('dante_mae', 'dante_pai'):
        kind = nm.split('_')[1]
        hd = dec_frames(kind + '_head', 32, 16)
        fr = [np.vstack([np.pad(h, ((0, 0), (8, 8))), b]) for h, b in zip(hd, fr)]
    allfr[nm] = (fr, p)
    met = [metrics(f, p) for f in fr]
    used = set(np.unique(np.concatenate([f.ravel() for f in fr])).tolist())
    dup = []
    for i in range(len(fr)):
        for j in range(i + 1, len(fr)):
            if np.array_equal(fr[i], fr[j]):
                dup.append((NAMES[i], NAMES[j]))
    res[nm] = dict(pal=p, used=sorted(used), unused=[i for i in range(1, 16) if i not in used],
                   bg=bgish(p), near=near_dupes(p, used), dup=dup,
                   frames={NAMES[i]: met[i] for i in range(len(fr))})
    marks = []
    for m in met:
        if m.get('empty'):
            marks.append([]); continue
        mk = [('y', m['foot_y'] + 1, (0, 255, 0)), ('x', int(round(m['foot_cx'])), (0, 200, 255)), ('x', 24, (255, 80, 80))]
        marks.append(mk)
    H = fr[0].shape[0]
    contact(fr, p, NAMES, cols=9, z=4, marks=marks, title='%s  (verde=pe, azul=centro do pe, vermelho=centro do quadro x=24)' % nm).save(os.path.join(OUT, 'dante', nm + '_contato.png'))
    contact(fr, p, NAMES, cols=9, z=4, bg='magenta', title=nm + ' (fundo magenta)').save(os.path.join(OUT, 'dante', nm + '_magenta.png'))
# mesma pose em todas as roupas
for pose in ['IDLE0', 'RUN1', 'JUMP', 'JAB', 'MED', 'BIG', 'DASH', 'KICK1', 'SWEEP0', 'AIRK', 'HURT', 'KO', 'DANCE', 'AURA0', 'FLIP', 'SLIDE']:
    i = NAMES.index(pose)
    fs, ps = [], []
    for nm in allfr:
        f = allfr[nm][0][i]
        if f.shape[0] == 48:
            f = np.vstack([np.zeros((16, 48), np.uint8), f])
        fs.append(f); ps.append(allfr[nm][1])
    # contato com paletas diferentes: monta manualmente
    z = 4
    sheet = Image.new('RGB', (len(fs) * (48 * z + 6) + 6, 64 * z + 30), (40, 40, 48))
    d = ImageDraw.Draw(sheet)
    d.text((6, 2), 'pose %s em todas as roupas (linha verde = y 63, base do quadro)' % pose, fill=(255, 255, 255))
    for k, (f, p) in enumerate(zip(fs, ps)):
        back = checker(48 * z, 64 * z, 2 * z)
        im = to_img(f, p).resize((48 * z, 64 * z), Image.NEAREST)
        back.paste(im, (0, 0), im)
        x0 = 6 + k * (48 * z + 6)
        sheet.paste(back, (x0, 24))
        d.rectangle([x0 - 1, 23, x0 + 48 * z, 24 + 64 * z], outline=(255, 255, 0))
        d.line([x0, 24 + 16 * z, x0 + 48 * z, 24 + 16 * z], fill=(90, 90, 90))
        d.text((x0, 12), list(allfr)[k], fill=(255, 255, 255))
    sheet.save(os.path.join(OUT, 'dante', 'pose_%s_todas.png' % pose))
json.dump(res, open(os.path.join(OUT, 'dante', 'metricas.json'), 'w'), indent=1)
