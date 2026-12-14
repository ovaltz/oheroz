"""Trilhas do usuario convertidas para o SNES: transcricao (basic-pitch) -> semicolcheias -> modulo .it.
Uso: python3 transc/build.py [praia|minecraft|parque]  (gera res/<nome>.it e music/previa/oheroz-trilha-<nome>.mp3)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
import conv as C
import tracks as TR
import itwriter as IT

KICK, SNR, HAT, BASS, PADC, ARPC, LEAD = range(7)

CFG = {
    'praia': dict(bpm=172, bars=None, lead='pluck', mid='pluck', bass='bass', drum=('kick', 'clap', 'shaker'),
                  lead_oct=0, mid_vol=0.8, pad_vol=34, echo=(3, 40, 34)),
    'minecraft': dict(bpm=172, bars=None, lead='piano', mid='piano', bass='bassl', drum=None,
                      lead_oct=12, mid_oct=12, mel_lo=50, bass_hi=43, mid_vol=0.8, pad_vol=30, echo=(3, 50, 40)),
    'parque': dict(bpm=161.5, bars=40, lead='brass', mid='brass', bass='bassl', drum=None,
                   lead_oct=0, mid_vol=0.8, pad_vol=46, mid_ins='brass', echo=(3, 50, 40)),
    'creditos': dict(bpm=129.2, bars=32, lead='lead', mid='pluck', bass='sub', drum=('kick', 'clap', 'hat'),
                     lead_oct=0, mid_vol=0.75, pad_vol=30, echo=(3, 40, 34)),
}
LOOPED = {'lead', 'dark', 'brass', 'square'}


def build(name):
    c = CFG[name]
    y, sr, steps, nb = C.grid(name, c['bpm'], max_bars=c['bars'])
    n = nb * 16
    ev = C.notes_on_grid(name, steps)
    mel, mid, bas = C.voices(ev, n, c.get('mel_lo', 60), c.get('bass_hi', 52))
    ch = C.chords(y, sr, steps)
    dr = C.drums(y, sr, steps)
    amax = max(e[3] for e in ev)
    L = TR.inst_lib()
    used = [c['lead'], c['mid'], c['bass'], 'padM', 'padm'] + [d for d in (c['drum'] or ()) if d]
    used = list(dict.fromkeys(used))
    samples, insts, idx = [], [], {}
    for nm in used:
        d, r, lpn = L[nm]
        samples.append(IT.Sample(nm, TR.pad16(np.asarray(d, np.float64)), r, lpn, 64))
        insts.append(IT.Instrument(nm, len(samples) - 1))
        idx[nm] = len(insts) - 1
    rows = [dict() for _ in range(n)]

    def vol(a, scale=1.0):
        return int(max(12, min(64, (26 + 38 * a / amax) * scale)))

    def voice(ch_, v, ins, scale=1.0, oct_=0):
        last_end = -1
        for i in range(n):
            if not v[i]:
                if i == last_end and ins in LOOPED:
                    rows[i][ch_] = (254, None, None, None, None)        # corta a nota longa
                continue
            p, d, a = v[i]
            rows[i][ch_] = (p + oct_, idx[ins], vol(a, scale), None, None)
            last_end = i + d
    # todas as notas transcritas, divididas entre os canais livres (a mais aguda vai para a melodia)
    pitched = [LEAD, ARPC, PADC] + ([KICK, SNR, HAT] if not c['drum'] else [])
    busy = {k: -1 for k in pitched + [BASS]}
    by = [[] for _ in range(n)]
    for i, d, p, a in ev:
        if i < n and a > c.get('amin', 0.18) * amax:
            by[i].append((p, d, a))
    for i in range(n):
        for k in pitched + [BASS]:
            if busy[k] == i and c['lead'] in LOOPED and k != BASS:
                rows[i].setdefault(k, (254, None, None, None, None))
        lst = sorted(by[i], reverse=True)
        lows = [x for x in lst if x[0] <= c.get('bass_hi', 52)]
        if lows:
            p, d, a = min(lows)
            rows[i][BASS] = (p, idx[c['bass']], vol(a, 0.95), None, None)
            busy[BASS] = i + d
            lst.remove(min(lows))
        for p, d, a in lst:
            free = [k for k in pitched if busy[k] <= i and k not in rows[i]]
            if not free:
                free = [k for k in pitched if k not in rows[i]]
                if not free:
                    break
                free = [min(free, key=lambda k: busy[k])]
            k = free[0]
            ins = c['lead'] if k == LEAD else c['mid']
            sc = 1.0 if k == LEAD else c['mid_vol']
            rows[i][k] = (p + (c['lead_oct'] if k == LEAD else c.get('mid_oct', 0)), idx[ins], vol(a, sc), None, None)
            busy[k] = i + d
    prev = None
    if not c.get('pad'):
        ch = []
    for k, (root, q) in enumerate(ch):                                 # acorde a cada meio compasso
        i = k * 8
        if i >= n or (root, q) == prev:
            continue
        prev = (root, q)
        note = 48 + root if root >= 5 else 60 + root
        rows[i][PADC] = (note, idx['padM' if q == 'M' else 'padm'], c['pad_vol'], None, None)
    if c['drum']:
        for chn, key, ins, note in ((KICK, 'kick', c['drum'][0], 60), (SNR, 'snare', c['drum'][1], 60), (HAT, 'hat', c['drum'][2], 60)):
            if not ins:
                continue
            for i in range(n):
                if dr[key][i]:
                    nt = 48 if name == 'parque' else note             # parque: tímpano grave
                    rows[i][chn] = (nt, idx[ins], int(30 + 30 * dr[key + '_v'][i]), None, None)
    pats = [rows[i:i + 64] for i in range(0, n, 64)]
    while len(pats[-1]) < 64:
        pats[-1].append({})
    pats[-1][-1][7] = (None, None, None, 0x02, 0)
    orders = list(range(len(pats)))
    e = c['echo']
    msg = '[[SNESMOD]]\nedl %d\nefb %d\nevol %d %d\nefir 127 0 0 0 0 0 0 0\neon 5 6\n' % (e[0], e[1], e[2], e[2])
    T = dict(name=name, bpm=int(round(c['bpm'])), chvol=[60, 54, 44, 56, 36, 44, 58, 64])
    path = os.path.join(TR.RES, name + '.it')
    size = IT.write_it(path, 'oheroz ' + name, samples, insts, pats, orders, speed=6, tempo=T['bpm'],
                       chvol=T['chvol'], chpan=[32, 32, 44, 32, 30, 22, 40, 32], message=msg)
    print('%-10s %6d bytes .it, %d compassos, %d notas de melodia' % (name, size, nb, sum(1 for m in mel if m)))
    return samples, insts, pats, orders, T


if __name__ == '__main__':
    for nm in (sys.argv[1:] or list(CFG)):
        out = build(nm)
        print('  previa python:', TR.render(*out, secs=30))
