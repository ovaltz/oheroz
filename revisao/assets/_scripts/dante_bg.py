import json
from snesdec import *
from dante import NAMES, OUTF
SUS = {}
res = {}
for nm, (pn, pk) in OUTF:
    p = pal(pn, pk)
    fr = dec_frames(nm, 48, 48) + dec_frames(nm + '_x', 48, 48)
    sus = [i for i in range(1, 16) if (p[i][0] > 60 and p[i][2] > 60 and p[i][1] < 0.45 * min(p[i][0], p[i][2])) or (p[i][1] > max(p[i][0], p[i][2]) + 25 and p[i][1] > 40 and p[i][0] < 110)]
    cnt = {i: {NAMES[k]: int((f == i).sum()) for k, f in enumerate(fr) if (f == i).sum()} for i in sus}
    tot = {i: sum(c.values()) for i, c in cnt.items()}
    res[nm] = dict(sus=[(i, p[i], tot[i]) for i in sus], per=cnt)
    print(nm, [(i, p[i], tot[i]) for i in sus])
    worst = sorted(range(len(fr)), key=lambda k: -int(np.isin(fr[k], sus).sum()))[:4]
    evid([(NAMES[k] + ' %dpx' % int(np.isin(fr[k], sus).sum()), fr[k], p, sus) for k in worst],
         os.path.join(OUT, 'dante', nm + '_cores_fundo.png'), z=7,
         title='%s: pixels com cores de fundo (magenta/roxo/verde) idx %s' % (nm, sus))
json.dump(res, open(os.path.join(OUT, 'dante', 'cores_fundo.json'), 'w'), indent=1)
