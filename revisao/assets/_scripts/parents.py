from snesdec import *
NAMES = ['IDLE0','IDLE1','RUN0','RUN1','RUN2','RUN3','JUMP','JAB','HURT','AURA0','AURA1','AURA2','AURA3','AURA4','AURA5',
 'DANCE','MED','BIG','DASH','SLIDE','FLIP','KNOCK','KO','DIZZY','PHONE','ANGRYPH','KICK0','KICK1','SWEEP0','SWEEP1','AIRK',
 'SIT0','SIT1','SITUP','SITFEAR']
for kind in ('mae', 'pai'):
    p = pal(kind + '_ppal')
    body = dec_frames('dante_' + kind, 48, 48) + dec_frames('dante_' + kind + '_x', 48, 48)
    hd = dec_frames(kind + '_head', 32, 16)
    sus = []
    for n, b, h in zip(NAMES, body, hd):
        top = b[0]
        out = int((top[:8] > 0).sum() + (top[40:] > 0).sum())
        # cabeca encostando nas laterais/topo da caixa 32x16
        hl = int((h[:, 0] > 0).sum()); hr = int((h[:, -1] > 0).sum()); ht = int((h[0] > 0).sum())
        if out or hl or hr or ht:
            sus.append((n, out, hl, hr, ht))
    print(kind, sus)
    pick = [s[0] for s in sorted(sus, key=lambda s: -(s[1] + s[2] + s[3]))[:5]]
    items = []
    for n in pick:
        i = NAMES.index(n)
        f = np.vstack([np.pad(hd[i], ((0, 0), (8, 8))), body[i]])
        g = f.copy()
        items.append((n, f, p, None))
    # desenha a caixa da cabeca
    evid(items, os.path.join(OUT, 'dante', kind + '_cabeca_cortada.png'), z=6,
         title='%s: quadro 48x64 = cabeca 32x16 (x 8..39, linhas 0-15) + corpo 48x48. O que passa da caixa da cabeca some.' % kind)
    im = Image.open(os.path.join(OUT, 'dante', kind + '_cabeca_cortada.png'))
    d = ImageDraw.Draw(im)
    x = 6
    for _ in items:
        for k in range(2):
            d.rectangle([x + 8 * 6, 30, x + 40 * 6 - 1, 30 + 16 * 6 - 1], outline=(255, 0, 0), width=2)
            x += 48 * 6 + 12
        x += 12
    im.save(os.path.join(OUT, 'dante', kind + '_cabeca_cortada.png'))
