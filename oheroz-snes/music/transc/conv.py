"""Converte a transcricao (basic-pitch) de uma trilha do usuario em eventos por semicolcheia para o tracker."""
import pickle, numpy as np, librosa, warnings
warnings.filterwarnings('ignore')
NN = 'C C# D D# E F F# G G# A A# B'.split()


def grid(name, bpm, downbeat_shift=0, max_bars=None):
    y, sr = librosa.load('ref/trilha_%s.mp3' % name, sr=22050)
    _, beats = librosa.beat.beat_track(y=y, sr=sr, start_bpm=bpm, tightness=400)
    bt = librosa.frames_to_time(beats, sr=sr)
    # extrapola para tras/frente
    d = 60.0 / bpm
    while bt[0] > d * 0.5:
        bt = np.concatenate([[bt[0] - d], bt])
    steps = []
    for i in range(len(bt) - 1):
        for k in range(4):
            steps.append(bt[i] + (bt[i + 1] - bt[i]) * k / 4)
    steps = np.array(steps[downbeat_shift * 4:])
    nb = len(steps) // 16
    if max_bars:
        nb = min(nb, max_bars)
    return y, sr, steps[:nb * 16], nb


def drums(y, sr, steps):
    H, P = librosa.effects.hpss(y)
    S = np.abs(librosa.stft(P, n_fft=1024, hop_length=256))
    f = librosa.fft_frequencies(sr=sr, n_fft=1024)
    t = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=256)
    out = {}
    for nm, lo, hi in (('kick', 30, 150), ('snare', 1500, 4500), ('hat', 7000, 11000)):
        e = S[(f >= lo) & (f < hi)].sum(0)
        on = np.maximum(0, np.diff(e, prepend=e[0]))
        v = np.array([on[(t >= s - 0.03) & (t < s + 0.05)].max(initial=0) for s in steps])
        thr = np.percentile(v, 75) * 1.2
        out[nm] = (v > thr) & (v > 0.15 * v.max())
        out[nm + '_v'] = np.clip(v / (v.max() + 1e-9), 0, 1)
    return out


def notes_on_grid(name, steps):
    notes = pickle.load(open('transc/%s.pkl' % name, 'rb'))
    ev = []
    for s, e, p, a in notes:
        i = int(np.argmin(abs(steps - s)))
        if abs(steps[i] - s) > 0.09:
            continue
        j = int(np.argmin(abs(steps - e)))
        ev.append((i, max(1, j - i), p, a))
    return ev


def voices(ev, nsteps, mel_lo=60, bass_hi=52):
    by = [[] for _ in range(nsteps)]
    for i, d, p, a in ev:
        if i < nsteps:
            by[i].append((p, d, a))
    mel, mid, bas = [None] * nsteps, [None] * nsteps, [None] * nsteps
    amax = max(a for _, _, _, a in ev)
    for i, lst in enumerate(by):
        hi = [x for x in lst if x[0] >= mel_lo and x[2] > 0.25 * amax]
        if hi:
            mel[i] = max(hi)
        lo = [x for x in lst if x[0] <= bass_hi]
        if lo:
            bas[i] = min(lo)
        m = [x for x in lst if bass_hi < x[0] and (not mel[i] or x[0] < mel[i][0])]
        if m:
            mid[i] = max(m, key=lambda x: x[2])
    return mel, mid, bas


def chords(y, sr, steps, per=8):
    H, _ = librosa.effects.hpss(y)
    C = librosa.feature.chroma_cqt(y=H, sr=sr, hop_length=512)
    t = librosa.frames_to_time(np.arange(C.shape[1]), sr=sr, hop_length=512)
    T = {}
    for r in range(12):
        for q, iv in (('M', (0, 4, 7)), ('m', (0, 3, 7))):
            v = np.zeros(12)
            v[[(r + k) % 12 for k in iv]] = 1
            T[(r, q)] = v / np.linalg.norm(v)
    out = []
    for i in range(0, len(steps), per):
        a, b = steps[i], steps[min(len(steps) - 1, i + per)] if i + per < len(steps) else steps[-1] + 0.5
        c = C[:, (t >= a) & (t < b)].mean(1)
        c = c / (np.linalg.norm(c) + 1e-9)
        out.append(max(T, key=lambda k: T[k] @ c))
    return out
