"""Demo da musica de chefe: trap + instrumentos orientais + guitarra + batidao de funk.
Feita so com o que o SNES toca: 7 canais, amostras curtas, 32 kHz, eco do proprio console."""
import numpy as np, subprocess, os

SR = 32000
BPM = 143
STEP = 60.0 / BPM / 4          # semicolcheia
BAR = STEP * 16
rng = np.random.RandomState(7)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12.0)
def env(n, a, d):              # ataque linear, queda exponencial
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e

# ------------------------------------------------------------- instrumentos
def kick808(dur=0.6):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t / 0.045)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t / 0.35)
    s += 0.6 * np.sin(ph) * np.exp(-t / 0.02)          # clique
    return np.tanh(s * 2.2) * 0.9

def clap():
    n = int(SR * 0.25); t = np.arange(n) / SR
    nz = rng.randn(n)
    e = np.exp(-t / 0.06) * (1 + 0.6 * (np.sin(2 * np.pi * 90 * t) > 0.7))
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03)
    s = nz * e + tone
    s = np.diff(np.concatenate([[0], s]))               # mais agudo
    return s / np.abs(s).max() * 0.55

def hat(open_=False):
    n = int(SR * (0.18 if open_ else 0.05)); t = np.arange(n) / SR
    s = rng.randn(n)
    s = np.diff(np.concatenate([[0], np.diff(np.concatenate([[0], s]))]))
    s *= np.exp(-t / (0.06 if open_ else 0.012))
    return s / np.abs(s).max() * 0.22

def tom(f0=130):
    n = int(SR * 0.3); t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * 0.55

def bass808(notes, total):
    """notes: [(inicio s, midi, dur s)] -> 808 sustentado com deslize entre notas."""
    out = np.zeros(total); prev = None
    for st, m, du in notes:
        n = int(du * SR); t = np.arange(n) / SR
        f1 = midi(m)
        f0 = midi(prev) if prev is not None else f1
        f = f1 + (f0 - f1) * np.exp(-t / 0.05)         # glide
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.sin(ph) + 0.25 * np.sin(2 * ph)
        e = np.minimum(1, t / 0.005) * np.exp(-t / 1.2)
        e[-min(n, 300):] *= np.linspace(1, 0, min(n, 300))
        s = np.tanh(s * 1.8) * e * 0.55
        i = int(st * SR); out[i:i + n] += s[:max(0, total - i)]
        prev = m
    return out

def koto(m, du):
    """Corda dedilhada (Karplus-Strong) com um pequeno puxao de nota no ataque, estilo koto."""
    f = midi(m); n = int(SR * max(du, 0.35))
    per = SR / f
    L = int(per); buf = rng.uniform(-1, 1, L) * 0.9
    out = np.zeros(n); idx = 0
    for i in range(n):
        out[i] = buf[idx]
        nxt = (idx + 1) % L
        buf[idx] = 0.996 * 0.5 * (buf[idx] + buf[nxt])
        idx = nxt
    t = np.arange(n) / SR
    out *= np.exp(-t / 0.9)
    # brilho de corda puxada: um pouco de onda quadrada no ataque
    out += 0.15 * np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.05)
    return out * 0.5

def flute(m, du):
    """Flauta tipo shakuhachi: seno com sopro e vibrato que entra devagar."""
    n = int(SR * du); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.4)
    ph = 2 * np.pi * np.cumsum(midi(m) * vib) / SR
    s = np.sin(ph) + 0.15 * np.sin(2 * ph) + 0.08 * rng.randn(n) * np.exp(-t / 0.15)
    e = np.minimum(1, t / 0.08) * np.minimum(1, (du - t) / 0.08).clip(0, 1)
    return s * e * 0.28

def guitar(root, du, mute=False):
    """Power chord distorcido (fundamental + quinta + oitava)."""
    n = int(SR * du); t = np.arange(n) / SR
    s = np.zeros(n)
    for k, mul in ((0, 1.0), (7, 0.8), (12, 0.6)):
        f = midi(root + k)
        for det in (-0.004, 0.004):
            s += mul * (2 * ((t * f * (1 + det)) % 1) - 1)
    s = np.tanh(s * 3.0)
    d = 0.07 if mute else 0.8
    e = np.minimum(1, t / 0.004) * np.exp(-t / d)
    # filtro passa-baixa simples para tirar o chiado
    a = np.exp(-2 * np.pi * (1800 if mute else 3200) / SR)
    y = np.zeros(n); acc = 0
    for i in range(n):
        acc = acc * a + s[i] * (1 - a); y[i] = acc
    return y * e * 0.32

# -------------------------------------------------------------- composicao
# progressao em si menor: Bm  G  A  F#m
ROOTS = [47, 43, 45, 42]                      # graves para o 808 (oitava 2)
GTR = [47, 43, 45, 42]
MEL = [  # (passo, nota, duracao em passos) por compasso, escala menor com cara oriental
    [(0, 71, 3), (3, 74, 3), (6, 78, 2), (8, 79, 2), (10, 78, 2), (12, 74, 2), (14, 73, 2)],
    [(0, 71, 6), (6, 66, 2), (8, 71, 4), (12, 74, 4)],
    [(0, 73, 3), (3, 76, 3), (6, 81, 2), (8, 79, 2), (10, 78, 2), (12, 76, 2), (14, 74, 2)],
    [(0, 73, 6), (6, 78, 2), (8, 78, 8)],
]
SECTIONS = [('intro', 4), ('trap', 8), ('funk', 8), ('trap2', 4)]
nbars = sum(n for _, n in SECTIONS)
total = int(SR * BAR * nbars) + SR * 2
ch = {k: np.zeros(total) for k in ('kick', 'snare', 'hat', 'bass', 'koto', 'gtr', 'flute')}

def put(name, s, t):
    i = int(t * SR); j = min(total, i + len(s)); ch[name][i:j] += s[:j - i]

K, C, HC, HO = kick808(), clap(), hat(), hat(True)
bass_notes = []
bar = 0
for sec, nb in SECTIONS:
    for b in range(nb):
        t0 = bar * BAR; ci = bar % 4; root = ROOTS[ci]
        # melodia: koto em tudo; na intro uma flauta por cima
        for st, m, du in MEL[ci]:
            mm = m + (12 if sec == 'trap2' and b >= 2 else 0)
            put('koto', koto(mm, du * STEP + 0.3), t0 + st * STEP)
        if sec == 'intro':
            put('flute', flute(MEL[ci][0][1] + 12, BAR * 0.9), t0)
            if b == 3:                                   # virada antes de cair o beat
                for s in range(8, 16): put('snare', C * (0.3 + s / 25), t0 + s * STEP)
        if sec in ('trap', 'trap2'):
            for s in (0, 7, 10):
                put('kick', K, t0 + s * STEP)
                bass_notes.append((t0 + s * STEP, root + (12 if s == 10 and b % 2 else 0), STEP * (7 if s == 0 else 3 if s == 7 else 6)))
            put('snare', C, t0 + 8 * STEP)
            for s in range(0, 16, 2):
                put('hat', HC, t0 + s * STEP)
            if b % 4 == 3:                               # rolagem de chimbal do trap
                for k in range(6): put('hat', HC * 0.8, t0 + (12 + k * 4 / 6) * STEP)
            if b % 2 == 1 or sec == 'trap2':             # guitarra: palhetada abafada
                for s in range(0, 16, 2):
                    put('gtr', guitar(GTR[ci], STEP * 2, mute=True), t0 + s * STEP)
        if sec == 'funk':
            # batidao do funk (tamborzao): BUM . . tcha . . BUM . BUM . . tcha . . BUM .
            for s in (0, 6, 8, 14): put('kick', K * 0.9, t0 + s * STEP)
            for s in (3, 11): put('snare', C * 0.9, t0 + s * STEP)
            for s in (7, 10, 13): put('snare', tom(150 if s != 10 else 110), t0 + s * STEP)
            for s in range(0, 16, 1):
                if s % 4 == 2: put('hat', HO, t0 + s * STEP)
            bass_notes.append((t0, root, BAR * 0.95))
            if b % 2 == 0:                               # acorde de rock sustentado
                put('gtr', guitar(GTR[ci], BAR * 0.9), t0)
        bar += 1
ch['bass'] = bass808(sorted(bass_notes), total)

# --------------------------------------------------------------- mixagem
vol = dict(kick=1.0, snare=0.8, hat=0.8, bass=0.85, koto=0.9, gtr=0.7, flute=0.9)
pan = dict(kick=0, snare=0, hat=0.3, bass=0, koto=-0.25, gtr=0.25, flute=-0.1)
L = np.zeros(total); R = np.zeros(total)
for k, s in ch.items():
    s = s * vol[k]
    L += s * (1 - max(0, pan[k])); R += s * (1 + min(0, pan[k]))
# eco do SNES (atraso de 240 ms com realimentacao) so nos instrumentos melodicos
d = int(0.24 * SR)
wet = (ch['koto'] * 0.9 + ch['flute'] + ch['gtr'] * 0.3)
echo = np.zeros(total)
for i in range(d, total):
    echo[i] = 0.35 * (wet[i - d] + echo[i - d] * 0.45)
L += echo * 0.6; R += np.roll(echo, 120) * 0.6
mix = np.stack([L, R], 1)
mix /= np.abs(mix).max() * 1.05
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
# cara de SNES: resolucao reduzida e agudos suavizados (filtro gaussiano do console)
mix = np.round(mix * 2048) / 2048
k = np.exp(-np.linspace(-2, 2, 5) ** 2); k /= k.sum()
mix = np.stack([np.convolve(mix[:, c], k, mode='same') for c in range(2)], 1)
fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
out = os.path.dirname(os.path.abspath(__file__))
pcm = (mix * 32000).astype('<i2').tobytes()
raw = os.path.join(out, 'demo_chefe.raw'); open(raw, 'wb').write(pcm)
mp3 = os.path.join(out, 'oheroz-demo-musica-chefe.mp3')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', raw,
                '-b:a', '192k', mp3], check=True)
os.remove(raw)
print(mp3, nbars, 'compassos', round(total / SR, 1), 's')
